"""Apply or reverse the EP-04 patches only against their recorded working bytes."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess


HERE = Path(__file__).resolve().parent


def identity(path):
    if path.is_symlink():
        raise ValueError("Symlink is outside this recorded patch contract: " + str(path))
    if not path.exists():
        return None
    if not path.is_file():
        raise ValueError("Expected a regular file: " + str(path))
    data = path.read_bytes()
    return dict(sha256=hashlib.sha256(data).hexdigest(), bytes=len(data), mode=path.stat().st_mode & 0o777)


def target(root, name):
    path = root / name
    if Path(name).is_absolute() or ".." in Path(name).parts or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("Path escapes adopter: " + name)
    if Path(name).parts[0] == ".git":
        raise ValueError("Patch must not change Git metadata")
    return path


def git(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    if result.returncode:
        raise ValueError(result.stderr.strip())
    return result.stdout


def verify_source(root, manifest):
    result = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "HEAD"], capture_output=True, text=True)
    if (result.stdout.strip() or None) != manifest["head"]:
        raise ValueError("Source HEAD changed; review a new patch")
    for name, expected in manifest["files"].items():
        if identity(target(root, name)) != expected:
            raise ValueError("Source drift: " + name)


def prepare(root, manifest):
    source = Path(manifest["source"])
    verify_source(source, manifest)
    if root.exists():
        raise ValueError("Scratch destination already exists")
    if not root.resolve().is_relative_to(Path("/tmp").resolve()):
        raise ValueError("Preparation is restricted to /tmp scratch storage")
    if manifest["head"]:
        subprocess.run(["git", "clone", "--no-hardlinks", "--no-checkout", str(source), str(root)], check=True)
        git(root, "read-tree", manifest["head"])
    else:
        root.mkdir(parents=True)
        subprocess.run(["git", "init", str(root)], check=True, capture_output=True)
    for name, expected in manifest["files"].items():
        if expected is not None:
            path = target(root, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source / name, path)
    verify_source(root, manifest)
    verify_source(source, manifest)


def change(root, manifest, bundle, patch, reverse=False, check_only=False):
    if hashlib.sha256(patch.read_bytes()).hexdigest() != bundle["patch_sha256"]:
        raise ValueError("Patch bytes differ from reviewed bundle")
    if not reverse:
        verify_source(root, manifest)
    for name, values in bundle["changes"].items():
        expected = values["after" if reverse else "before"]
        if identity(target(root, name)) != expected:
            raise ValueError("Changed patch target: " + name)
    direction = ["--reverse"] if reverse else []
    git(root, "apply", "--check", *direction, str(patch))
    if check_only:
        return
    git(root, "apply", *direction, str(patch))
    for name, values in bundle["changes"].items():
        expected = values["before" if reverse else "after"]
        if identity(target(root, name)) != expected:
            raise ValueError("Unexpected patch result: " + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "source-check", "check", "apply", "undo"))
    parser.add_argument("adopter", choices=("language", "urcp"))
    parser.add_argument("--repo", required=True, type=Path)
    args = parser.parse_args()
    manifest = json.loads((HERE / (args.adopter + "-source.json")).read_text())
    try:
        if args.action == "prepare":
            prepare(args.repo, manifest)
        elif args.action == "source-check":
            verify_source(args.repo, manifest)
        else:
            bundle = json.loads((HERE / (args.adopter + "-patch.json")).read_text())
            change(args.repo, manifest, bundle, HERE / (args.adopter + ".patch"),
                   reverse=args.action == "undo", check_only=args.action == "check")
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, str(exc) + "\n")
    print(args.action + " verified: " + args.adopter)


if __name__ == "__main__":
    main()
