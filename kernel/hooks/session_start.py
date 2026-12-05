#!/usr/bin/env python3
"""SessionStart hook: inject concise repo/session/OKF context. Never fail hard."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def _read_stdin() -> dict:
    try:
        raw = sys.stdin.read()
        return json.loads(raw) if raw.strip() else {}
    except Exception:  # noqa: BLE001
        return {}


def _repo_root(payload: dict) -> Path:
    env_dir = os.environ.get("CLAUDE_PROJECT_DIR")
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    cwd = payload.get("cwd")
    if cwd:
        return Path(cwd).expanduser().resolve()
    return Path.cwd().resolve()


def _scripts_dir(root: Path) -> Path:
    local = root / ".claude" / "scripts"
    if local.is_dir():
        return local
    return Path(__file__).resolve().parent.parent / "scripts"


def _latest_session(root: Path) -> str:
    # Respect repos that already track state with their own ledger / STATUS / DECISIONS.
    if (root / "tools" / "ledger.py").is_file() or (
        (root / "STATUS.md").is_file() and (root / "DECISIONS.md").is_file()
    ):
        return "Repo ledger/STATUS/DECISIONS detected; follow the repo's own state files."
    logs = root / ".claude" / "logs"
    if not logs.is_dir():
        return ""
    files = sorted(logs.rglob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not files:
        return ""
    latest = files[0]
    try:
        text = latest.read_text(encoding="utf-8")
    except OSError:
        return f"Latest session log unreadable: {latest}"
    ended = ""
    session_id = latest.name
    for line in text.splitlines()[:20]:
        if line.startswith("ended:"):
            ended = line.split(":", 1)[1].strip()
        if line.startswith("session_id:"):
            session_id = line.split(":", 1)[1].strip()
    status = "closed" if ended else "open (no ended: yet)"
    try:
        rel = latest.relative_to(root).as_posix()
    except ValueError:
        rel = str(latest)
    return f"Latest session: {session_id} — {status} — {rel}"


def _okf_stub_count(root: Path) -> str:
    bundle = root / "knowledge"
    if not bundle.is_dir():
        return ""
    scripts = _scripts_dir(root)
    if str(scripts) not in sys.path:
        sys.path.insert(0, str(scripts))
    try:
        from _okf import validate_bundle  # type: ignore

        report = validate_bundle(bundle)
        return (
            f"OKF: {'PASS' if report.ok else 'FAIL'} — "
            f"{report.files_checked} files, {len(report.errors)} errors, "
            f"{report.stub_count} unresolved link stubs (backlog, not errors)."
        )
    except Exception as exc:  # noqa: BLE001
        return f"OKF status unavailable ({exc})."


def _snapshot(root: Path) -> str:
    if not ((root / ".git").exists() or (root / "knowledge").is_dir() or (root / ".claude" / "logs").is_dir()):
        return ""
    script = _scripts_dir(root) / "snapshot_graph.py"
    if not script.is_file():
        return ""
    try:
        proc = subprocess.run(
            [sys.executable, str(script), "--phase", "start", "--lite", "--root", str(root)],
            cwd=str(root),
            capture_output=True,
            text=True,
            timeout=45,
            check=False,
        )
        line = (proc.stdout or proc.stderr or "").strip().splitlines()
        return line[0] if line else f"snapshot exit {proc.returncode}"
    except Exception as exc:  # noqa: BLE001
        return f"Graph snapshot skipped ({exc})."


def _gpu_bin() -> str:
    import shutil

    found = shutil.which("gpu")
    if found:
        return found
    home_bin = Path.home() / ".local" / "bin" / "gpu"
    return str(home_bin) if home_bin.is_file() else ""


def _gpu() -> str:
    """aibox (RTX PRO 6000, 96 GB) status for every session; spin it up when it is idle. Never blocks long.

    - Server unreachable: send a wake request in the background.
    - Server up with nothing loaded: start loading the default pool (qwen4-35b-a3b) in the background.
    - Models loaded: report them and never load anything that would evict them.
    """
    gpu = _gpu_bin()
    if not gpu:
        return ""
    detach = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL,
              "start_new_session": True}
    try:
        proc = subprocess.run([gpu, "status", "--json"], capture_output=True, text=True, timeout=10, check=False)
        st = json.loads(proc.stdout) if proc.returncode == 0 and proc.stdout.strip().startswith("{") else None
    except Exception:  # noqa: BLE001
        st = None
    if not st:
        try:
            subprocess.Popen([gpu, "wake"], **detach)  # noqa: S603
        except Exception:  # noqa: BLE001
            pass
        return ("Local GPU (aibox, RTX PRO 6000 96 GB): not answering; a wake request was sent in the background. "
                "Check with `gpu status` before routing work there (CLAUDE.md §5).")
    loaded = [f"{m.get('model')} ({m.get('state')})" for m in st.get("loaded", [])]
    g = (st.get("gpus") or [{}])[0]
    note = ""
    if not loaded:
        try:
            subprocess.Popen([gpu, "load", "qwen4-35b-a3b"], **detach)  # noqa: S603
            note = " Nothing was loaded, so the default pool (qwen4-35b-a3b, 4 slots) is loading now."
        except Exception:  # noqa: BLE001
            pass
    vram = f"{g.get('vram_used_mb', 0) / 1024:.0f}/{g.get('vram_total_mb', 0) / 1024:.0f} GiB"
    return (f"Local GPU (aibox, RTX PRO 6000 96 GB) is up: loaded {', '.join(loaded) or 'none'}; VRAM {vram}; "
            f"load {g.get('load_pct')}%; API {st.get('url')} (OpenAI-compatible; key file ~/.config/local-ai/key, never print it)."
            f"{note} Route bulk model work there first, per CLAUDE.md §5.")


def main() -> int:
    payload = _read_stdin()
    try:
        root = _repo_root(payload)
        parts = []
        gpu_info = _gpu()
        if gpu_info:
            parts.append(gpu_info)
        session_info = _latest_session(root)
        if session_info:
            parts.append(session_info)
        okf_info = _okf_stub_count(root)
        if okf_info:
            parts.append(okf_info)
            parts.append("Canon rule: exploratory drafts stay in knowledge/_drafts/; never silently edit locked canon.")
        ssot = root / "docs" / "SOURCE_OF_TRUTH.md"
        if ssot.is_file():
            parts.append(f"SSOT register: {ssot.relative_to(root).as_posix()}")
        snap = _snapshot(root)
        if snap:
            parts.append(snap)
        if parts:
            output = {
                "hookSpecificOutput": {
                    "hookEventName": "SessionStart",
                    "additionalContext": "claude-kr-kit session context\n" + "\n".join(parts),
                }
            }
            sys.stdout.write(json.dumps(output) + "\n")
    except Exception as exc:  # noqa: BLE001
        fallback = {
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": f"claude-kr-kit SessionStart hook recovered from error: {exc}",
            }
        }
        sys.stdout.write(json.dumps(fallback) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
