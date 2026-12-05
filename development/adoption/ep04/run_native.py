"""Record an adopter command and its actual exit on the captured scratch tree."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("adopter", choices=("language", "urcp"))
    parser.add_argument("label")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    directory = Path(__file__).resolve().parent
    root = Path("/tmp/sef-ep04") / args.adopter
    manifest = json.loads((directory / (args.adopter + "-source.json")).read_text())
    identities = {}
    for name, expected in manifest["files"].items():
        path = root / name
        identities[name] = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        if args.label.startswith("before") and identities[name] != (expected or {}).get("sha256"):
            raise SystemExit("Scratch source differs: " + name)
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    result = subprocess.run(command, cwd=root, capture_output=True, text=True)
    receipt = dict(cwd=str(root), command=command, exit=result.returncode,
                   source_manifest_sha256=hashlib.sha256((directory / (args.adopter + "-source.json")).read_bytes()).hexdigest(),
                   input_sha256=identities, stdout=result.stdout, stderr=result.stderr)
    destination = directory / (args.adopter + "-" + args.label + ".json")
    destination.write_text(json.dumps(receipt, indent=2) + "\n")
    print(result.stdout, end="")
    print(result.stderr, end="", file=sys.stderr)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
