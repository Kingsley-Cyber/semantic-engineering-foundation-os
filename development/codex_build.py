#!/usr/bin/env python3
"""Start Codex build runs one after another, with no one driving (D-015, D-022).

This builds SEF; it is not part of SEF (D-012). One run = one `codex exec` on the active ExecPlan, under
`workspace-write` with network on and this repo's `.git` writable (D-018 as amended by D-022).

After every run the launcher:
  1. checks that `.git/hooks`, security-relevant git config and this file are unchanged (stops if not);
  2. runs `python3 tools/sef_graph.py check` (stops if it fails);
  3. pushes the current `codex/` branch and opens its PR if the run could not (never `main`; gitleaks first);
  4. stops when no ExecPlan is active, a plan is blocked, a run made no progress, a plan timed out twice,
     or MAX_RUNS is reached.
The first run of the second ExecPlan is killed once after its first new commit and run again: the restart
test from EP-00 (CQ-runner-restart-safe).

    python3 development/codex_build.py              # start
    python3 development/codex_build.py --dry-run    # print what would run

Environment: CODEX_BUILD_LOGS (default /tmp/codex-build), CODEX_BUILD_MAX_RUNS (12),
CODEX_BUILD_RUN_TIMEOUT seconds (14400), CODEX_BIN (codex). Python 3.9+, stdlib only.
"""
import argparse
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

PROMPT = "Read AGENTS.md, then execute the active ExecPlan in development/execplans/."
# git config keys that can make git run code or send data elsewhere
SECURITY_KEY = re.compile(
    r"^(core\.(hookspath|fsmonitor|sshcommand|pager|editor|askpass|gitproxy|worktree)"
    r"|credential\.|alias\.|filter\.|include\.|includeif\.|url\.|gpg\.|diff\..*\.(textconv|command)"
    r"|merge\..*\.driver|remote\..*\.(url|pushurl|receivepack|uploadpack)|http\..*(proxy|extraheader|sslcainfo))", re.I)
SELF = Path(__file__).resolve()


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=repo, text=True, capture_output=True)


def plans(repo: Path) -> List[Path]:
    return sorted((repo / "development/execplans").glob("EP-*.md"))


def plan_state(path: Path) -> str:
    m = re.search(r"^state:\s*(\w+)", path.read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else "unknown"


def active_plan(repo: Path) -> Optional[Path]:
    act = [p for p in plans(repo) if plan_state(p) == "active"]
    return act[0] if len(act) == 1 else None


def security_state(repo: Path, launcher: Path = SELF) -> str:
    """Hash of every file in .git/hooks, the security-relevant local git config, and the launcher."""
    h = hashlib.sha256()
    hooks = repo / ".git/hooks"
    if hooks.is_dir():
        for f in sorted(hooks.rglob("*")):
            if f.is_file():
                h.update(str(f.relative_to(hooks)).encode())
                h.update(f.read_bytes())
    cfg = git(repo, "config", "--local", "--list").stdout.splitlines()
    for line in sorted(x for x in cfg if SECURITY_KEY.match(x)):
        h.update(line.encode())
    h.update(launcher.read_bytes())
    return h.hexdigest()


def head(repo: Path) -> str:
    return git(repo, "rev-parse", "HEAD").stdout.strip()


def branch(repo: Path) -> str:
    return git(repo, "branch", "--show-current").stdout.strip()


def commit_count(repo: Path) -> int:
    out = git(repo, "rev-list", "--count", "HEAD").stdout.strip()
    return int(out) if out.isdigit() else 0


def duplicate_subjects(repo: Path, since: str) -> List[str]:
    subs = git(repo, "log", "--format=%s", f"{since}..HEAD").stdout.splitlines()
    return sorted({s for s in subs if subs.count(s) > 1})


def push_fallback(repo: Path) -> str:
    """Push the current codex/ branch and open its PR when the run did not. Never main."""
    b = branch(repo)
    if not b.startswith("codex/"):
        return f"skip: on {b or 'detached HEAD'}, not a codex/ branch"
    if not git(repo, "remote").stdout.strip():
        return "skip: no remote"
    remote = git(repo, "ls-remote", "--heads", "origin", b).stdout.split()
    if remote and remote[0] == head(repo):
        pushed = "already pushed"
    else:
        leaks = subprocess.run(["gitleaks", "git", "--no-banner", "--redact", "."], cwd=repo, text=True, capture_output=True)
        if leaks.returncode != 0:
            return "STOP: gitleaks reported findings; not pushed"
        r = git(repo, "push", "-u", "origin", b)
        if r.returncode != 0:
            return "STOP: push failed: " + r.stderr.strip()[-300:]
        pushed = "pushed by launcher"
    if subprocess.run(["gh", "pr", "view", b, "--json", "url"], cwd=repo, capture_output=True).returncode == 0:
        return pushed + "; PR exists"
    r = subprocess.run(["gh", "pr", "create", "--base", "main", "--head", b, "--title", f"{b[6:]}: Codex build",
                        "--body", "Opened by the Codex build launcher (D-022). The ExecPlan in development/execplans/ "
                        "describes the work, its proof and its decisions."], cwd=repo, text=True, capture_output=True)
    return pushed + ("; PR opened by launcher" if r.returncode == 0 else "; PR not opened: " + r.stderr.strip()[-200:])


def codex_cmd(repo: Path, logs: Path, tag: str) -> List[str]:
    return [os.environ.get("CODEX_BIN", "codex"), "exec", "-C", str(repo), "-s", "workspace-write",
            "-c", "sandbox_workspace_write.network_access=true", "--add-dir", str(repo / ".git"),
            "-o", str(logs / f"{tag}.last.md"), PROMPT]


def run_once(repo: Path, logs: Path, tag: str, timeout: int, kill_after_commit: bool = False) -> dict:
    start_count, t0 = commit_count(repo), time.time()
    with open(logs / f"{tag}.log", "w") as out:
        p = subprocess.Popen(codex_cmd(repo, logs, tag), cwd=repo, stdin=subprocess.DEVNULL, stdout=out,
                             stderr=subprocess.STDOUT, start_new_session=True)
        outcome = "exited"
        while p.poll() is None:
            time.sleep(5)
            if time.time() - t0 > timeout:
                outcome = "timeout"
            elif kill_after_commit and commit_count(repo) > start_count:
                outcome = "killed for restart test"
            else:
                continue
            os.killpg(p.pid, signal.SIGTERM)
            try:
                p.wait(30)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                p.wait()
            break
    return {"outcome": outcome, "exit": p.returncode, "seconds": round(time.time() - t0)}


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=str(SELF.parent.parent))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    repo = Path(a.repo).resolve()
    logs = Path(os.environ.get("CODEX_BUILD_LOGS", "/tmp/codex-build"))
    max_runs = int(os.environ.get("CODEX_BUILD_MAX_RUNS", "12"))
    timeout = int(os.environ.get("CODEX_BUILD_RUN_TIMEOUT", str(4 * 3600)))
    logs.mkdir(parents=True, exist_ok=True)
    record = logs / "runs.jsonl"

    def log(entry: dict) -> None:
        entry = {"at": now(), **entry}
        print(json.dumps(entry), flush=True)
        with open(record, "a") as f:
            f.write(json.dumps(entry) + "\n")

    first_plan = active_plan(repo)
    if a.dry_run:
        print(" ".join(codex_cmd(repo, logs, "dry-run")))
        print("active plan:", first_plan.name if first_plan else None)
        return 0
    timeouts: dict = {}
    restart_test_done = False
    for n in range(1, max_runs + 1):
        plan = active_plan(repo)
        if plan is None:
            states = {p.name: plan_state(p) for p in plans(repo)}
            log({"stop": "no single active ExecPlan (done, blocked or needs the owner)", "plans": states})
            return 0
        before_sec, before_head = security_state(repo), head(repo)
        restart_test = (not restart_test_done and first_plan is not None and plan.name != first_plan.name)
        tag = f"run{n:02d}-{plan.stem}"
        res = run_once(repo, logs, tag, timeout, kill_after_commit=restart_test)
        entry = {"run": n, "plan": plan.name, "branch": branch(repo), "head_before": before_head[:9],
                 "head_after": head(repo)[:9], **res}
        if security_state(repo) != before_sec:
            log({**entry, "stop": "SECURITY: .git/hooks, git config or the launcher changed during the run"})
            return 2
        if restart_test:
            restart_test_done = True
            if res["outcome"] == "killed for restart test":
                res2 = run_once(repo, logs, tag + "-restart", timeout)
                dups = duplicate_subjects(repo, before_head)
                entry.update({"restart_test": "pass" if not dups else "FAIL", "duplicate_commits": dups,
                              "restart_run": res2, "head_after": head(repo)[:9]})
                if security_state(repo) != before_sec:
                    log({**entry, "stop": "SECURITY: .git/hooks, git config or the launcher changed during the run"})
                    return 2
                if dups:
                    log({**entry, "stop": "restart test failed: duplicate step commits"})
                    return 3
            else:
                entry["restart_test"] = "not run: the run ended before its first commit"
        chk = subprocess.run([sys.executable, "tools/sef_graph.py", "check"], cwd=repo, text=True, capture_output=True)
        entry["check"] = chk.returncode
        entry["push"] = push_fallback(repo)
        log(entry)
        if chk.returncode != 0:
            log({"stop": "graph check failed after the run", "tail": chk.stdout.strip()[-400:]})
            return 4
        if entry["push"].startswith("STOP"):
            return 5
        after = active_plan(repo)
        if res["outcome"] == "timeout":
            timeouts[plan.name] = timeouts.get(plan.name, 0) + 1
            if timeouts[plan.name] >= 2:
                log({"stop": f"{plan.name} timed out twice"})
                return 6
            continue
        if after is not None and after.name == plan.name and head(repo) == before_head:
            log({"stop": f"no progress on {plan.name} (no new commit, plan still active)"})
            return 7
    log({"stop": f"MAX_RUNS ({max_runs}) reached"})
    return 0


if __name__ == "__main__":
    sys.exit(main())
