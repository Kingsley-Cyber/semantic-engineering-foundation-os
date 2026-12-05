#!/usr/bin/env python3
"""Report decision IDs newly marked accepted between two Git revisions.

sef-implements: C-records
"""

import argparse
import re
import subprocess
import sys


def accepted_rows(text):
    rows = {}
    for line in text.splitlines():
        match = re.match(r"^\s*\|\s*(D-\d+)\s*\|[^|]*\|\s*accepted\s*\|", line)
        if match:
            rows[match.group(1)] = line.strip()
    return rows


def read_revision(revision, path):
    return subprocess.run(
        ["git", "show", "--end-of-options", "{}:{}".format(revision, path)],
        check=True, capture_output=True, text=True, encoding="utf-8",
    ).stdout


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--path", default="development/DECISIONS.md")
    args = parser.parse_args(argv)
    try:
        before = accepted_rows(read_revision(args.base, args.path))
        after = accepted_rows(read_revision(args.head, args.path))
    except subprocess.CalledProcessError as exc:
        print(exc.stderr.strip(), file=sys.stderr)
        return 2
    added = [row for decision, row in after.items() if decision not in before]
    for row in added:
        print(row)
    return 1 if added else 0


if __name__ == "__main__":
    sys.exit(main())
