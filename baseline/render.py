# /// script
# requires-python = ">=3.11"
# dependencies = ["copier==9.19.1"]
# ///
"""Generate the project baseline through Copier. sef-implements: C-baseline"""
from __future__ import annotations

from datetime import date
import importlib.util
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile

MODULES = ("governance", "development_harness", "knowledge_engineering", "verification")
# PLAN 5.3 makes knowledge conditional on the project's domain.
DEFAULT_MODULES = ("governance", "development_harness", "verification")
SKILLS = {
    "repository-bootstrap": None, "session-recovery": None,
    "architecture-planning": "development_harness", "implementation": "development_harness",
    "architecture-review": "development_harness", "baseline-upgrade": "development_harness",
    "knowledge-integration": "knowledge_engineering",
    "verification": "verification", "compatibility-review": "verification",
}


def generate(root, roles, modules, mappings, overrides):
    request = dict(root=str(root), roles=roles, modules=modules, mappings=mappings, overrides=overrides)
    script = Path(__file__).resolve()
    if importlib.util.find_spec("copier"):
        command = [sys.executable, str(script)]
    else:
        command = ["uv", "run", "--script", str(script)]
    proc = subprocess.run(command, input=json.dumps(request), text=True, capture_output=True)
    if proc.returncode:
        raise RuntimeError("Baseline generation failed: " + proc.stderr.strip())


def render(request):
    from copier import run_copy
    from importlib.metadata import version
    if version("copier") != "9.19.1":
        raise ValueError("Baseline requires Copier 9.19.1; run through uv with baseline/render.py.")
    source = Path(__file__).resolve().parent
    root = Path(request["root"]).resolve()
    modules = list(DEFAULT_MODULES) if request["modules"] is None else request["modules"]
    if len(modules) != len(set(modules)) or any(m not in MODULES for m in modules):
        raise ValueError("Use each supported module once: " + ", ".join(MODULES))
    roles = request["roles"]
    defaults = {"authority": ["GOALS.md"]}
    if "governance" in modules:
        defaults["authority"].append("governance")
        defaults["checklist"] = ["governance/CHECKLIST.md"]
    if "development_harness" in modules:
        defaults.update(plan=["development/PLANS.md", "development/active"],
                        decisions=["development/DECISIONS.md"], failures=["development/FAILURES.md"],
                        blockers=["development/BLOCKERS.md"], changes=["openspec/changes"])
    if "verification" in modules:
        defaults.update(traceability=["development/TRACEABILITY.md"], evidence=["development/evidence"])
    if "knowledge_engineering" in modules:
        defaults["knowledge"] = ["knowledge"]
    roles = dict(defaults, **roles)
    mapped = {}
    for mapping in request["mappings"]:
        role, separator, path = mapping.partition("=")
        if not separator or role not in {*defaults, *roles} or role == "state":
            raise ValueError("Use --state for state, or --role ROLE=PATH for an adopted role.")
        if not path or Path(path).is_absolute() or ".." in Path(path).parts or Path(path).parts[0] in {".git", ".sef"}:
            raise ValueError("Role paths must stay inside the project: " + path)
        target = root / path
        if not target.resolve().is_relative_to(root) or not target.exists():
            raise ValueError("Explicit role must name existing project content: " + path)
        mapped.setdefault(role, []).append(path)
    roles.update(mapped)
    command = [sys.executable, str(source.parent / "sef")]
    data = dict(project_name=root.name, state_path=roles["state"],
                roles_toml="".join(f"{key} = {json.dumps(value)}\n" for key, value in roles.items()),
                modules=modules, overrides=request["overrides"],
                baseline_version=(source / "BASELINE_VERSION").read_text().strip(),
                sef_command=subprocess.list2cmdline(command) if os.name == "nt" else shlex.join(command),
                created_date=date.today().isoformat())
    with tempfile.TemporaryDirectory(prefix="sef-baseline-") as temporary:
        stage = Path(temporary) / "project"
        run_copy(str(source), stage, data=data, defaults=True, quiet=True)
        for name, module in SKILLS.items():
            if module is None or module in modules:
                skill = source.parent / "skills" / name
                if not skill.is_dir():
                    raise ValueError("Missing baseline skill source: " + name)
                shutil.copytree(skill, stage / ".agents/skills" / name)
        # An explicitly mapped authority supersedes the generated authority guide.
        if "authority" in mapped:
            (stage / "governance/AUTHORITY.md").unlink(missing_ok=True)
        for original, generated in (("SOURCE_AUTHORITY.md", "governance/AUTHORITY.md"),
                                    ("ACCEPTANCE_CRITERIA.md", "governance/ACCEPTANCE_CRITERIA.md"),
                                    ("CHECKLIST.md", "governance/CHECKLIST.md")):
            if any(original in paths for paths in roles.values() if isinstance(paths, list)):
                (stage / generated).unlink(missing_ok=True)
        files = sorted(p for p in stage.rglob("*") if p.is_file())
        preserved = []
        for path in files:
            relative = path.relative_to(stage)
            target = root / relative
            if not target.resolve().is_relative_to(root):
                raise ValueError("Template destination escapes project: " + str(relative))
            for parent in target.parents:
                if parent == root:
                    break
                if parent.exists() and not parent.is_dir():
                    raise ValueError("Template directory is a file: " + str(parent.relative_to(root)))
            if target.exists():
                if not target.is_file():
                    raise ValueError("Template file conflicts with a directory: " + str(relative))
                if path.read_bytes() != target.read_bytes():
                    preserved.append(relative.as_posix())
        link = root / ".claude/skills"
        if not link.parent.resolve().is_relative_to(root):
            raise ValueError("Claude directory escapes project")
        if link.parent.exists() and not link.parent.is_dir():
            raise ValueError("Claude directory conflicts with a file")
        if link.is_symlink():
            if link.resolve() != (root / ".agents/skills").resolve():
                raise ValueError("Conflicting .claude/skills link; reconcile it explicitly with .agents/skills.")
        elif link.exists():
            raise ValueError("Conflicting .claude/skills directory; reconcile it explicitly with .agents/skills.")
        # Include preserved owner files in generated metadata, without changing their bytes.
        overrides = sorted(set(request["overrides"] + preserved))
        manifest = stage / "foundation.toml"
        text = manifest.read_text().replace("project_overrides = " + json.dumps(request["overrides"]),
                                            "project_overrides = " + json.dumps(overrides))
        manifest.write_text(text)
        import yaml
        answers = stage / ".copier-answers.yml"
        recorded = yaml.safe_load(answers.read_text())
        recorded["overrides"] = overrides
        answers.write_text(yaml.safe_dump(recorded, sort_keys=False))
        # New state describes the complete baseline, so write it after all other content.
        state = stage / roles["state"]
        for path in files:
            if path in (manifest, state):
                continue
            target = root / path.relative_to(stage)
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as output:
                    output.write(path.read_bytes())
        ignore = root / ".gitignore"
        content = ignore.read_text() if ignore.exists() else ""
        if "/.sef/local/" not in content.splitlines():
            ignore.write_text(content + ("\n" if content and not content.endswith("\n") else "") + "/.sef/local/\n")
        link.parent.mkdir(parents=True, exist_ok=True)
        if not link.is_symlink():
            link.symlink_to("../.agents/skills", target_is_directory=True)
        with (root / "foundation.toml").open("xb") as output:
            output.write(manifest.read_bytes())
        target = root / roles["state"]
        try:
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as output:
                    output.write(state.read_bytes())
        except OSError:
            # Keep initialization retryable if the final state write fails.
            (root / "foundation.toml").unlink()
            raise


if __name__ == "__main__":
    try:
        render(json.load(sys.stdin))
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
