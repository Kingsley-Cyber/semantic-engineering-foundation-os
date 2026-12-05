#!/usr/bin/env python3
"""Stop hook: validate OKF and remind about open session logs. Never infinite-loop."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def _read_payload() -> dict:
    try:
        return json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        return {}


def _truthy(value: object) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"true", "1", "yes"}
    return bool(value)


def block(reason: str) -> int:
    sys.stdout.write(json.dumps({"decision": "block", "reason": reason}) + "\n")
    return 0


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


def _frontmatter_value(text: str, key: str) -> str:
    for line in text.splitlines()[:40]:
        if line.startswith(f"{key}:"):
            return line.split(":", 1)[1].strip().strip("\"'")
    return ""


def _section_body(text: str, heading: str) -> str:
    import re

    match = re.search(
        rf"^## {re.escape(heading)}\s*\n(.*?)(?=^## |\Z)",
        text,
        flags=re.MULTILINE | re.DOTALL,
    )
    if not match:
        return ""
    body = match.group(1)
    body = re.sub(r"<!--.*?-->", "", body, flags=re.DOTALL)
    return body.strip()


def _open_session_issues(root: Path) -> list[str]:
    from datetime import datetime

    today = datetime.now().astimezone().strftime("%Y-%m-%d")
    day_dir = root / ".claude" / "logs" / today
    if not day_dir.is_dir():
        return []
    issues = []
    for path in sorted(day_dir.glob("*.md")):
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        ended = _frontmatter_value(text, "ended")
        verification = _section_body(text, "verification")
        missing = []
        if not ended:
            missing.append("ended:")
        if not verification:
            missing.append("verification")
        if missing:
            rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path)
            issues.append(f"{rel} is missing {', '.join(missing)}")
    return issues


def _okf_errors(root: Path) -> list[str]:
    bundle = root / "knowledge"
    if not bundle.is_dir():
        return []
    scripts = _scripts_dir(root)
    if str(scripts) not in sys.path:
        sys.path.insert(0, str(scripts))
    try:
        from _okf import validate_bundle  # type: ignore

        report = validate_bundle(bundle)
    except Exception as exc:  # noqa: BLE001
        return [f"OKF validator failed to run: {exc}"]
    return [f"{e.path}: [{e.code}] {e.message}" for e in report.errors]


def main() -> int:
    payload = _read_payload()
    if _truthy(payload.get("stop_hook_active")):
        return 0

    try:
        root = _repo_root(payload)
    except Exception:
        return 0

    errors = _okf_errors(root)
    if errors:
        preview = "\n".join(f"- {e}" for e in errors[:12])
        more = "" if len(errors) <= 12 else f"\n- … and {len(errors) - 12} more"
        validate_cmd = (
            "python .claude/scripts/validate_okf.py"
            if (root / ".claude" / "scripts" / "validate_okf.py").is_file()
            else f"python {(_scripts_dir(root) / 'validate_okf.py')}"
        )
        return block(
            "OKF v0.3 closed-world validation failed. Fix the bundle before stopping.\n"
            f"{preview}{more}\n"
            f"Run: {validate_cmd}"
        )

    session_issues = _open_session_issues(root)
    if session_issues:
        reminder = (
            "Open session log(s) from today are missing ended: and/or verification: "
            + "; ".join(session_issues)
            + ". Close with: python .claude/scripts/new_session.py --close <path> --verification \"...\""
        )
        if os.environ.get("CLAUDE_KR_STRICT_SESSION") == "1":
            return block(reminder)
        sys.stdout.write(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "Stop",
                        "additionalContext": reminder,
                    }
                }
            )
            + "\n"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
