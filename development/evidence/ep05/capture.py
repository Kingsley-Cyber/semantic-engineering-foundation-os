"""Capture Git-visible working bytes without changing the source repository."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def capture(source, destination, receipt):
    source, destination = Path(source).resolve(), Path(destination).resolve()
    if destination.exists():
        raise ValueError("Capture destination must not exist")
    names = subprocess.check_output(
        ["git", "-C", str(source), "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
    ).decode().split("\0")
    hashes, missing = {}, []
    for name in sorted(set(names) - {""}):
        path = source / name
        if path.is_symlink():
            raise ValueError(f"Review symlink before capture: {name}")
        if not path.exists():
            missing.append(name)
            continue
        data = path.read_bytes()
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        target.chmod(path.stat().st_mode & 0o777)
        hashes[name] = hashlib.sha256(data).hexdigest()
    result = {
        "source": str(source), "destination": str(destination),
        "head": subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"]).decode().strip(),
        "status": subprocess.check_output(["git", "-C", str(source), "status", "--porcelain"]).decode(),
        "files": hashes, "missing_tracked": missing,
        "scope": "Git tracked plus nonignored untracked working bytes; ignored caches excluded",
    }
    Path(receipt).write_text(json.dumps(result, indent=2) + "\n")
    print(f"Captured {len(hashes)} files; {len(missing)} missing tracked paths")


if __name__ == "__main__":
    capture(*sys.argv[1:])
