#!/usr/bin/env python3
"""offload: send model-shaped work from any coding agent (Claude Code, Codex, Gemini CLI, OpenCode, Cursor)
to the local GPU server (aibox, llama-swap, OpenAI-compatible API). Python 3.9+, standard library only,
macOS / Linux / Windows.

  offload status                         is the server up, what is loaded, VRAM, recent speed
  offload models [--json]                every chat model: loaded?, speed, VRAM, context, role
  offload pick KIND [--tokens N] [--vision]   the model offload would use for a kind of job
  offload ask "PROMPT" [-k KIND|-m MODEL] [-f FILE]... [--image IMG]... [--json] [--effort E]
  offload map "INSTRUCTION" FILE... [-o out.jsonl] [-k KIND] [--json] [-w N]   one call per file
  offload batch in.jsonl [-o out.jsonl]  one call per line: {"id", "prompt" | "messages", "files"?, "system"?}
  offload stats [--days N]               how much work went to the GPU (calls, tokens, seconds)

Kinds: fast, extract, code, reason, long, vision, second, write (see models.json).
stdout carries only the answer (ask) or JSONL (map, batch); one [offload] line with model, time and
speed goes to stderr. Exit codes: 0 ok, 1 bad use, 2 model error, 3 server not reachable (do the work
yourself or run `gpu tunnel on`), 4 no suitable model loaded and loading one would evict another.

Server address: $LOCALAI_URL, else LOCALAI_URL in $LOCALAI_HOME/config (default ~/.config/local-ai/config),
else http://127.0.0.1:18080. Key: $LOCALAI_API_KEY, else the file $LOCALAI_HOME/key. The key is never printed.
"""
from __future__ import annotations

import argparse
import base64
import concurrent.futures as cf
import glob
import hashlib
import json
import os
import pathlib
import re
import statistics
import sys
import threading
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
CARD_FILE = HERE.parent / "models.json"
CONF_DIR = pathlib.Path(os.environ.get("LOCALAI_HOME", pathlib.Path.home() / ".config" / "local-ai"))
CACHE = pathlib.Path(os.environ.get("OFFLOAD_CACHE", pathlib.Path.home() / ".cache" / "local-gpu-offload"))
STATS = CACHE / "stats.jsonl"
EFFORTS = ("off", "low", "high", "xhigh")
_lock = threading.Lock()


class Fail(Exception):
    def __init__(self, msg, code=2):
        super().__init__(msg)
        self.code = code


# ---------------------------------------------------------------- config and HTTP

def base_url():
    url = os.environ.get("LOCALAI_URL")
    if not url:
        try:
            for line in (CONF_DIR / "config").read_text().splitlines():
                if line.startswith("LOCALAI_URL="):
                    url = line.split("=", 1)[1].strip()
        except OSError:
            pass
    return (url or "http://127.0.0.1:18080").rstrip("/")


def api_key():
    key = os.environ.get("LOCALAI_API_KEY")
    if key:
        return key.strip()
    try:
        return (CONF_DIR / "key").read_text().strip()
    except OSError:
        raise Fail(f"no API key: set LOCALAI_API_KEY or create {CONF_DIR / 'key'} (run `gpu init`)", 1)


def http(path, body=None, timeout=30):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(base_url() + path, data, {"Content-Type": "application/json",
                                                           "Authorization": "Bearer " + api_key()})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:600]
        raise Fail(f"HTTP {e.code} from {path}: {detail}", 2)
    except (urllib.error.URLError, ConnectionError, TimeoutError, OSError) as e:
        if isinstance(e, TimeoutError) or "timed out" in str(e):
            raise Fail(f"timeout after {timeout} s on {path}", 2)
        raise Fail(f"local GPU server not reachable at {base_url()} ({e}). Do the task yourself, "
                   "or ask the user to run `gpu tunnel on` / `gpu wake`.", 3)


# ---------------------------------------------------------------- model card and live state

def card():
    return json.loads(CARD_FILE.read_text())


def live():
    """Installed model ids (with context and vision from the API) and the set of loaded ones."""
    models = {m["id"]: m for m in http("/v1/models")["data"]}
    loaded = {r["model"] for r in http("/running").get("running", []) if r.get("state") in ("ready", "starting")}
    return models, loaded


def observed_tps():
    """Median generation speed per model from the last 50 calls logged on this machine."""
    out = {}
    try:
        lines = STATS.read_text().splitlines()[-2000:]
    except OSError:
        return out
    per = {}
    for line in lines:
        try:
            s = json.loads(line)
        except ValueError:
            continue
        if s.get("gen_tps") and s.get("out", 0) >= 50:
            per.setdefault(s["model"], []).append(s["gen_tps"])
    for m, v in per.items():
        if len(v) >= 3:
            out[m] = round(statistics.median(v[-50:]))
    return out


def model_info(mid, c, models):
    info = dict(c["models"].get(mid, {}))
    api = models.get(mid, {})
    info.setdefault("ctx", api.get("context_length") or 32768)
    info.setdefault("vision", bool(api.get("capabilities", {}).get("vision")))
    info.setdefault("vram_gb", None)
    info.setdefault("slots", 4)
    info.setdefault("effort", None)
    info.setdefault("role", api.get("name", ""))
    return info


def loaded_vram(c, loaded):
    other = c.get("other_vram_gb", {})
    return sum(c["models"].get(m, {}).get("vram_gb") or other.get(m, other.get("_unknown", 40)) for m in loaded)


def pick(kind, tokens=0, vision=False, allow_evict=False):
    c = card()
    if kind not in c["kinds"]:
        raise Fail(f"unknown kind {kind!r}; kinds: {', '.join(c['kinds'])}", 1)
    models, loaded = live()
    cands = []
    for mid in c["kinds"][kind]["models"]:
        if mid not in models:
            continue
        info = model_info(mid, c, models)
        if tokens and info["ctx"] < tokens * 1.1:
            continue
        if vision and not info["vision"]:
            continue
        cands.append((mid, info))
    if not cands:
        raise Fail(f"no installed model fits kind={kind} tokens={tokens} vision={vision}", 4)
    used = loaded_vram(c, loaded)
    for mid, info in cands:  # best first: take it if it is loaded, or if it loads next to what is loaded
        if mid in loaded:
            return mid, info, "loaded"
        if info["vram_gb"] is not None and used + info["vram_gb"] <= c["budget_gb"]:
            return mid, info, "fits"
    if allow_evict:
        return cands[0][0], cands[0][1], "evicts"
    raise Fail(f"no model for kind={kind} is loaded, and loading {cands[0][0]} ({cands[0][1]['vram_gb']} GB) "
               f"would evict {', '.join(sorted(loaded)) or 'nothing'} (another session may be using it). "
               "Pick a loaded model with -m, pass --allow-evict, or do the task yourself.", 4)


# ---------------------------------------------------------------- one chat call

def est_tokens(text):
    return int(len(text) / 3.3) + 1


def file_block(path):
    p = pathlib.Path(path)
    try:
        text = p.read_text(errors="replace")
    except OSError as e:
        raise Fail(f"cannot read {path}: {e}", 1)
    return f"### FILE: {path}\n```\n{text}\n```\n"


def image_part(path):
    p = pathlib.Path(path)
    mime = {".png": "image/png", ".webp": "image/webp", ".gif": "image/gif"}.get(p.suffix.lower(), "image/jpeg")
    return {"type": "image_url", "image_url": {"url": f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()}}


def build_messages(prompt, files=(), images=(), system=None):
    text = "".join(file_block(f) for f in files)
    text = (text + "\n" + prompt) if text else prompt
    content = [{"type": "text", "text": text}] + [image_part(i) for i in images] if images else text
    msgs = [{"role": "system", "content": system}] if system else []
    return msgs + [{"role": "user", "content": content}]


def msg_chars(messages):
    n = 0
    for m in messages:
        cnt = m["content"]
        if isinstance(cnt, str):
            n += len(cnt)
        else:
            n += sum(len(p.get("text", "")) + (1500 * 3 if p.get("type") == "image_url" else 0) for p in cnt)
    return n


def strip_fences(s):
    m = re.match(r"^\s*```(?:json)?\s*\n(.*)\n\s*```\s*$", s, re.S)
    return m.group(1) if m else s.strip()


def log_stat(rec):
    try:
        CACHE.mkdir(parents=True, exist_ok=True)
        with _lock, open(STATS, "a") as f:
            f.write(json.dumps(rec) + "\n")
    except OSError:
        pass


def chat(model, info, messages, effort="off", max_tokens=4096, want_json=False, temperature=None,
         timeout=1800, caller="ask"):
    """One completion. Retries once on finish=length with a bigger budget, and up to twice on invalid JSON."""
    body = {"model": model, "messages": messages, "max_tokens": max_tokens}
    emap = info.get("effort")
    if emap and effort in emap:
        body["reasoning_effort"] = emap[effort]
    if temperature is not None:
        body["temperature"] = temperature
    attempts, json_tries, last_err = 0, 0, None
    while True:
        attempts += 1
        t0 = time.time()
        d = http("/v1/chat/completions", body, timeout=timeout)
        dt = time.time() - t0
        ch = d["choices"][0]
        content = (ch["message"].get("content") or "").strip()
        finish = ch.get("finish_reason")
        u, t = d.get("usage", {}), d.get("timings", {})
        rec = {"ts": round(time.time()), "model": model, "caller": caller, "secs": round(dt, 2),
               "in": u.get("prompt_tokens", 0), "out": u.get("completion_tokens", 0),
               "gen_tps": round(t.get("predicted_per_second", 0) or 0, 1), "finish": finish, "effort": effort}
        log_stat(rec)
        if finish == "length" and body["max_tokens"] < 65536 and attempts <= 3:
            body["max_tokens"] = min(body["max_tokens"] * 2, 65536)
            continue
        if finish == "length":
            raise Fail(f"answer cut off at max_tokens={body['max_tokens']}", 2)
        if want_json:
            try:
                parsed = json.loads(strip_fences(content))
                return {"content": json.dumps(parsed, ensure_ascii=False), "json": parsed, **rec}
            except ValueError as e:
                last_err = str(e)
                json_tries += 1
                if json_tries > 2:
                    raise Fail(f"model did not return valid JSON after 3 tries: {last_err}; last answer: {content[:300]}", 2)
                body["messages"] = messages + [{"role": "assistant", "content": content},
                                               {"role": "user", "content": f"That was not valid JSON ({last_err}). "
                                                "Reply with only the JSON value, no prose, no code fences."}]
                continue
        return {"content": content, **rec}


def meta_line(model, how, r):
    return (f"[offload] {model} ({how}) {r['secs']} s, in {r['in']} tok, out {r['out']} tok, "
            f"{r['gen_tps']:.0f} tok/s")


# ---------------------------------------------------------------- commands

def resolve_model(a, tokens=0, vision=False):
    if a.model:
        c = card()
        models, loaded = live()
        if a.model not in models:
            raise Fail(f"model {a.model!r} not installed; see `offload models`", 1)
        return a.model, model_info(a.model, c, models), "loaded" if a.model in loaded else "loads"
    kind = a.kind or ("vision" if vision else ("long" if tokens > 110000 else "fast"))
    return pick(kind, tokens, vision, a.allow_evict)


def default_effort(a):
    if a.effort:
        return a.effort
    return card()["kinds"].get(a.kind or "fast", {}).get("effort", "off")


def cmd_ask(a):
    prompt = a.prompt
    if prompt == "-" or (prompt is None and not a.prompt_file):
        if sys.stdin.isatty():
            raise Fail("no prompt: give it as an argument, with -p FILE, or on stdin", 1)
        prompt = sys.stdin.read()
    prompt = prompt or ""
    if a.prompt_file:
        prompt = pathlib.Path(a.prompt_file).read_text() + ("\n" + prompt if prompt else "")
    system = pathlib.Path(a.system[1:]).read_text() if a.system and a.system.startswith("@") else a.system
    msgs = build_messages(prompt, a.file or [], a.image or [], system)
    tokens = est_tokens("x" * msg_chars(msgs)) + a.max_tokens
    model, info, how = resolve_model(a, tokens, bool(a.image))
    if tokens > info["ctx"] * 0.95:
        raise Fail(f"input is about {tokens} tokens; {model} holds {info['ctx']}. Split it or use `offload map`.", 1)
    r = chat(model, info, msgs, default_effort(a), a.max_tokens, a.json, a.temperature, caller="ask")
    print(r["content"])
    if not a.quiet:
        print(meta_line(model, how, r), file=sys.stderr)


def run_items(a, items):
    """items: list of (id, messages). Runs them on a pool, with an on-disk cache. Writes JSONL."""
    if not items:
        raise Fail("nothing to do", 1)
    biggest = max(est_tokens("x" * msg_chars(m)) for _, m in items) + a.max_tokens
    model, info, how = resolve_model(a, biggest, any(isinstance(m[-1]["content"], list) for _, m in items))
    if biggest > info["ctx"] * 0.95:
        raise Fail(f"largest item is about {biggest} tokens; {model} holds {info['ctx']}", 1)
    workers = a.workers or info.get("slots", 4)
    workers = max(1, min(workers, int(info["ctx"] * 0.85 // biggest)))  # keep the shared KV cache from overflowing
    effort = default_effort(a)
    out = open(a.out, "w") if a.out else sys.stdout
    done = {"ok": 0, "fail": 0, "cached": 0, "in": 0, "out": 0}
    t0 = time.time()

    def one(item):
        iid, msgs = item
        key = hashlib.sha256(json.dumps([model, msgs, effort, a.max_tokens, a.json, a.temperature],
                                        sort_keys=True).encode()).hexdigest()
        cf_path = CACHE / "items" / key[:2] / (key + ".json")
        if not a.no_cache and cf_path.exists():
            r = json.loads(cf_path.read_text())
            r["cached"] = True
            return iid, r
        try:
            r = chat(model, info, msgs, effort, a.max_tokens, a.json, a.temperature, caller=a.cmd)
            r = {"ok": True, **{k: r[k] for k in ("content", "secs", "in", "out", "gen_tps") if k in r},
                 **({"json": r["json"]} if "json" in r else {})}
            cf_path.parent.mkdir(parents=True, exist_ok=True)
            cf_path.write_text(json.dumps(r))
        except Fail as e:
            if e.code == 3:
                raise
            r = {"ok": False, "error": str(e)}
        return iid, r

    with cf.ThreadPoolExecutor(workers) as ex:
        for iid, r in ex.map(one, items):
            row = {"id": iid, "model": model, **r}
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            done["ok" if r.get("ok") else "fail"] += 1
            done["cached"] += 1 if r.get("cached") else 0
            done["in"] += r.get("in", 0) if not r.get("cached") else 0
            done["out"] += r.get("out", 0) if not r.get("cached") else 0
    if a.out:
        out.close()
    print(f"[offload] {a.cmd}: {len(items)} items on {model} ({how}), {workers} workers, {time.time() - t0:.1f} s; "
          f"ok {done['ok']}, failed {done['fail']}, cached {done['cached']}; tokens in {done['in']}, out {done['out']}"
          + (f"; wrote {a.out}" if a.out else ""), file=sys.stderr)
    if done["fail"]:
        sys.exit(2)


def expand(patterns):
    files = []
    for p in patterns:
        hits = sorted(glob.glob(p, recursive=True)) if any(ch in p for ch in "*?[") else [p]
        files += [h for h in hits if pathlib.Path(h).is_file()]
    return files


def cmd_map(a):
    system = pathlib.Path(a.system[1:]).read_text() if a.system and a.system.startswith("@") else a.system
    files = expand(a.files)
    imgs = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
    items = [(f, build_messages(a.instruction, [] if pathlib.Path(f).suffix.lower() in imgs else [f],
                                [f] if pathlib.Path(f).suffix.lower() in imgs else [], system)) for f in files]
    run_items(a, items)


def cmd_batch(a):
    items = []
    src = sys.stdin if a.infile == "-" else open(a.infile)
    for n, line in enumerate(src, 1):
        if not line.strip():
            continue
        d = json.loads(line)
        iid = str(d.get("id", n))
        if "messages" in d:
            msgs = d["messages"]
        else:
            msgs = build_messages(d["prompt"], d.get("files", []), d.get("images", []), d.get("system") or a.system)
        items.append((iid, msgs))
    run_items(a, items)


def cmd_pick(a):
    mid, info, how = pick(a.kind, a.tokens, a.vision, a.allow_evict)
    print(mid)
    print(f"[offload] {how}; {info.get('role', '')}", file=sys.stderr)


def table(rows):
    w = [max(len(str(r[i])) for r in rows) for i in range(len(rows[0]))]
    return "\n".join("  ".join(str(v).ljust(w[i]) for i, v in enumerate(r)).rstrip() for r in rows)


def cmd_models(a):
    c = card()
    models, loaded = live()
    obs = observed_tps()
    rows, data = [("MODEL", "STATE", "TOK/S", "VRAM", "CTX", "VISION", "ROLE")], []
    order = sorted(models, key=lambda m: (m not in loaded, m not in c["models"], m))
    for mid in order:
        if mid in ("local",) or "image" in mid or mid.startswith("comfyui"):
            continue
        info = model_info(mid, c, models)
        tps = obs.get(mid) or info.get("gen_tps")
        src = "seen" if mid in obs else "card"
        d = {"id": mid, "loaded": mid in loaded, "gen_tps": tps, "tps_source": src, "vram_gb": info["vram_gb"],
             "ctx": info["ctx"], "vision": info["vision"], "role": info.get("role", "")}
        data.append(d)
        rows.append((mid, "LOADED" if d["loaded"] else "-", f"{tps or '?'}{'' if src == 'seen' else '*'}",
                     f"{info['vram_gb'] or '?'} GB", f"{info['ctx'] // 1024}k", "yes" if info["vision"] else "-",
                     d["role"][:70]))
    if a.json:
        print(json.dumps({"budget_gb": c["budget_gb"], "loaded": sorted(loaded), "models": data,
                          "kinds": c["kinds"]}, indent=1))
        return
    print(table(rows))
    print(f"\n* = speed from models.json; no star = median of your own recent calls. VRAM budget {c['budget_gb']} GB.")
    print("Kinds: " + "; ".join(f"{k} -> {', '.join(v['models'][:2])}" for k, v in c["kinds"].items()))


def cmd_status(a):
    c = card()
    t0 = time.time()
    models, loaded = live()
    ms = (time.time() - t0) * 1000
    used = loaded_vram(c, loaded)
    print(f"server {base_url()} up ({ms:.0f} ms); {len([m for m in models if m != 'local'])} models installed")
    print(f"loaded: {', '.join(sorted(loaded)) or 'none'} (about {used} of {c['budget_gb']} GB)")
    for k in ("fast", "extract", "code", "long", "vision"):
        try:
            mid, _, how = pick(k)
            print(f"  {k:8s} -> {mid} ({how})")
        except Fail as e:
            print(f"  {k:8s} -> none without eviction ({str(e)[:80]})")


def cmd_stats(a):
    since = time.time() - a.days * 86400
    per = {}
    try:
        lines = STATS.read_text().splitlines()
    except OSError:
        lines = []
    for line in lines:
        try:
            s = json.loads(line)
        except ValueError:
            continue
        if s.get("ts", 0) < since:
            continue
        p = per.setdefault(s["model"], {"calls": 0, "in": 0, "out": 0, "secs": 0.0})
        p["calls"] += 1
        p["in"] += s.get("in", 0)
        p["out"] += s.get("out", 0)
        p["secs"] += s.get("secs", 0)
    if not per:
        print(f"no offloaded calls in the last {a.days} days")
        return
    rows = [("MODEL", "CALLS", "TOKENS IN", "TOKENS OUT", "GPU SECONDS")]
    tot = {"calls": 0, "in": 0, "out": 0, "secs": 0.0}
    for m, p in sorted(per.items(), key=lambda x: -x[1]["in"]):
        rows.append((m, p["calls"], f"{p['in']:,}", f"{p['out']:,}", f"{p['secs']:.0f}"))
        for k in tot:
            tot[k] += p[k]
    rows.append(("TOTAL", tot["calls"], f"{tot['in']:,}", f"{tot['out']:,}", f"{tot['secs']:.0f}"))
    print(table(rows))
    print(f"\nLast {a.days} days. These tokens ran on the local GPU instead of a paid model.")


def main():
    ap = argparse.ArgumentParser(prog="offload", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p, files_ok=True):
        p.add_argument("-k", "--kind", help="fast, extract, code, reason, long, vision, second, write")
        p.add_argument("-m", "--model", help="exact model id (overrides --kind)")
        p.add_argument("--effort", choices=EFFORTS, help="thinking depth; default comes from the kind")
        p.add_argument("--json", action="store_true", help="answer must be valid JSON (validated, retried)")
        p.add_argument("--system", help="system prompt, or @file")
        p.add_argument("--max-tokens", type=int, default=4096)
        p.add_argument("--temperature", type=float)
        p.add_argument("--allow-evict", action="store_true", help="may unload other models to load the pick")

    p = sub.add_parser("ask", help="one prompt, answer on stdout")
    p.add_argument("prompt", nargs="?", help="prompt text; '-' or omitted with piped input = stdin")
    p.add_argument("-f", "--file", action="append", help="attach a text file (repeatable); content never enters your context")
    p.add_argument("--image", action="append", help="attach an image (repeatable)")
    p.add_argument("-p", "--prompt-file", help="read the prompt from a file")
    p.add_argument("-q", "--quiet", action="store_true")
    common(p)

    for name, hlp in (("map", "one instruction over many files"), ("batch", "one call per JSONL line")):
        p = sub.add_parser(name, help=hlp)
        if name == "map":
            p.add_argument("instruction")
            p.add_argument("files", nargs="+", help="files or globs ('src/**/*.py'); images go as images")
        else:
            p.add_argument("infile", help="JSONL file or '-'")
        p.add_argument("-o", "--out", help="write JSONL here (default stdout)")
        p.add_argument("-w", "--workers", type=int, help="parallel requests (default: model slots)")
        p.add_argument("--no-cache", action="store_true")
        common(p)

    p = sub.add_parser("pick", help="which model a kind of job goes to")
    p.add_argument("kind")
    p.add_argument("--tokens", type=int, default=0)
    p.add_argument("--vision", action="store_true")
    p.add_argument("--allow-evict", action="store_true")

    p = sub.add_parser("models", help="all chat models with live state")
    p.add_argument("--json", action="store_true")
    sub.add_parser("status", help="server, loaded models, routing")
    p = sub.add_parser("stats", help="work done on the GPU")
    p.add_argument("--days", type=float, default=7)

    a = ap.parse_args()
    try:
        {"ask": cmd_ask, "map": cmd_map, "batch": cmd_batch, "pick": cmd_pick, "models": cmd_models,
         "status": cmd_status, "stats": cmd_stats}[a.cmd](a)
    except Fail as e:
        print(f"[offload] ERROR: {e}", file=sys.stderr)
        sys.exit(e.code)
    except KeyboardInterrupt:
        sys.exit(130)


if __name__ == "__main__":
    main()
