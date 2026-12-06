#!/usr/bin/env python3
"""Translate host JSON to the shared continuity mechanics.

sef-implements: C-kernel
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from kernel.sef import KernelError, hook


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", required=True, choices=("claude", "codex"))
    args = parser.parse_args()
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            raise KernelError("Hook input must be an object")
        print(json.dumps(hook(payload, args.host)))
        return 0
    except (KernelError, OSError, ValueError) as exc:
        print(f"SEF hook failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
