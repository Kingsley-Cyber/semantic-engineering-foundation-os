#!/usr/bin/env python3
"""PreToolUse hook: deny dangerous Bash commands and secret-file reads/edits."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# Official PreToolUse deny payload (exit 0 + JSON).
def deny(reason: str) -> int:
    payload = {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }
    sys.stdout.write(json.dumps(payload) + "\n")
    return 0


NO_VERIFY_RE = re.compile(r"(^|\s)--no-verify(\s|$)")
GIT_PUSH_FORCE_RE = re.compile(
    r"\bgit(?:\s+-C\s+\S+)*\s+push\b.*(?:\s--force(?:-with-lease)?\b|\s-f\b)",
    re.IGNORECASE,
)
GIT_RESET_HARD_RE = re.compile(r"\bgit(?:\s+-C\s+\S+)*\s+reset\b[^\n]*--hard\b", re.IGNORECASE)
# rm -rf / or rm -rf ~ (and HOME / USERPROFILE equivalents), not /tmp or project paths.
RM_FLAGS = r"(?:-[A-Za-z]*f[A-Za-z]*|--force(?:\s+--recursive|--recursive)?|--recursive(?:\s+--force)?)"
RM_ROOT_RE = re.compile(
    rf"\brm\s+{RM_FLAGS}\s+(?:--no-preserve-root\s+)?(?:[\"']?/(?:[\"'\s]|$)|[\"']?~(?:/|[\"'\s]|$)|[\"']?\$\{{?HOME\}}?(?:/|[\"'\s]|$)|[\"']?%USERPROFILE%(?:\\|/|[\"'\s]|$))",
)

SECRET_NAMES = {
    "id_rsa",
    "id_dsa",
    "id_ecdsa",
    "id_ed25519",
    "credentials.json",
}
SECRET_SUFFIXES = {".pem"}
ALLOWED_ENV_NAMES = {
    ".env.example",
    ".env.sample",
    ".env.template",
    ".env.example.local",
}


def _file_paths(tool_input: dict) -> list[str]:
    paths = []
    for key in ("file_path", "path", "filePath"):
        val = tool_input.get(key)
        if isinstance(val, str) and val:
            paths.append(val)
    # Some tools accept a list.
    for key in ("file_paths", "paths"):
        val = tool_input.get(key)
        if isinstance(val, list):
            paths.extend(str(v) for v in val if v)
    return paths


def is_secret_path(raw: str) -> bool:
    name = Path(raw).name
    lower = name.lower()
    if lower in ALLOWED_ENV_NAMES or lower.startswith(".env.example"):
        return False
    if lower == ".env" or lower.startswith(".env."):
        return True
    if lower in SECRET_NAMES:
        return True
    if Path(raw).suffix.lower() in SECRET_SUFFIXES:
        return True
    return False


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        return 0
    tool = str(payload.get("tool_name") or "")
    tool_input = payload.get("tool_input") or {}
    if not isinstance(tool_input, dict):
        tool_input = {}

    if tool in {"Bash", "PowerShell", "WSL"}:
        command = str(tool_input.get("command") or "")
        if command:
            if NO_VERIFY_RE.search(command):
                return deny("Blocked: --no-verify is not allowed. Hooks and git hooks must run.")
            if GIT_PUSH_FORCE_RE.search(command):
                return deny("Blocked: git push --force / -f requires an explicit user request.")
            if GIT_RESET_HARD_RE.search(command):
                return deny("Blocked: git reset --hard is destructive and was not approved.")
            if RM_ROOT_RE.search(command):
                return deny("Blocked: rm -rf of / or home is never allowed.")

    if tool in {"Read", "Edit", "Write"}:
        for raw in _file_paths(tool_input):
            if is_secret_path(raw):
                return deny(
                    f"Blocked: refusing to {tool.lower()} secret file {raw}. "
                    "Use a .env.example (or equivalent) instead."
                )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
