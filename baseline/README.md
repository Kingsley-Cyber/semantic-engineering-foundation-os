---
x-documents: [C-baseline, K-foundation, K-session-state, OP-init]
---
# Baseline 1.1.0

`sef init` generates this template through Copier 9.19.1, pinned in `render.py`.
The kernel uses its current Python when that version is installed; otherwise uv runs the pinned script.
After dependencies are cached, local generation needs no network. OpenSpec is not downloaded during initialization.

```sh
uv run --python 3.11 --with copier==9.19.1 python sef init --repo /path/to/project
uv run --python 3.11 python sef check --repo /path/to/project
uv run --python 3.11 python sef resume --repo /path/to/project
```

Default modules are governance, development_harness and verification. PLAN 5.3 makes knowledge conditional on project need.
Choose modules explicitly with `--modules governance,development_harness,knowledge_engineering,verification`.
Use `--modules none` for the continuity core. Each module can be selected independently.
Use `--state context/SESSION_STATE.md` and repeated `--role authority=SOURCE_AUTHORITY.md` arguments for existing roles.
Explicit roles must point to existing project content. `--override NAME` records an intentional project customization.

Initialization stages the template, checks destinations, and preserves existing file bytes.
Preserved differing files enter `foundation.project_overrides`. Existing manifests return unchanged; initialization is not an upgrade.
Conflicting state or Claude skill authorities fail with reconciliation instructions.
New skills are versioned copies from this repository's `skills/`; `.claude/skills` links to `.agents/skills`.
Existing skill copies are owner files and remain unchanged. Live homes and external repositories are not installation targets.

`BASELINE_VERSION` owns the authored version. `.copier-answers.yml` alone records the installed version.
`foundation.toml` retains roles, modules and overrides. Its top-level schema version is unrelated to the baseline version.

## Audit and reviewed migration

Run dependency commands with Python 3.11, Copier 9.19.1 and PyYAML:

```sh
uv run --python 3.11 --with copier==9.19.1 --with pyyaml python sef audit --all
uv run --python 3.11 --with copier==9.19.1 --with pyyaml python sef upgrade prepare --repo /path/to/project --output /tmp/project-upgrade
uv run --python 3.11 --with copier==9.19.1 --with pyyaml python sef upgrade apply --repo /path/to/project --bundle /tmp/project-upgrade
uv run --python 3.11 --with copier==9.19.1 --with pyyaml python sef upgrade undo --repo /path/to/project --bundle /tmp/project-upgrade
```

Registry paths are relative to registry.toml or absolute. `--registry PATH` selects a different registry.
Audit reports every registered path and exits 1 for missing adoption, failed checks, drift or a version mismatch.
State freshness uses existing identity observations. Without an observation, it reports unknown; age has no arbitrary cutoff.
`--offline` records upstream availability as unknown. Normal audit queries package registries and preserves lookup failures.
Audit never changes project content or dependency pins.

Preparation supports the reviewed 1.0.0 to 1.1.0 transition. Unknown versions or incomplete answers fail explicitly.
Legacy v1 answers lack Git provenance. The bridge reads the actual EP-07 template revision from this repository's Git history.
It adds the originally installed skill copies to an isolated Git template and invokes Copier's supported run_update API.
Use a full Git checkout; shallow clones without that revision cannot reconstruct the old template.
Copier merges only a scratch copy. Inspect plan.json, preserved_paths, changes.diff and every conflict before application.
Existing overrides and mapped authority are excluded from template changes. A new path overlapping a declared override blocks application.
Unresolved Copier merges also block application. The new upgrade guide and shared skill expose the implemented workflow.

Application checks source identities and HEAD, snapshots the target, applies reviewed paths and checks structure.
It updates Copier answers last. A failure restores affected bytes and preserves its receipt.
Undo checks affected paths against the applied identities and snapshot, then restores only those paths.
Later unrelated work survives. Interrupted application retains a snapshot and an applying receipt for manual recovery.
No native test command is invented; callers must run their unchanged project suites before and after migration.
Live adoption and scheduling remain owner steps. See development/evidence/ep08/OWNER_PROCEDURE.md.

The development module includes OpenSpec 2.3.0's exercised `spec-driven` configuration and change directories.
Its project rules require SEF impact analysis before implementation. Commands and the Node requirement appear in generated openspec/README.md.
No global OpenSpec setup is required. Generation does not invent or accept a product change.

Governance generalizes the domain-independent parts of `language/GOALS.md`, `ACCEPTANCE_CRITERIA.md`,
`REWARD_HACKING_CONTRACT.md`, `CHECKLIST.md`, `AUTO_COMPACT.md` and `SOURCE_AUTHORITY.md`.
The language repository remains unchanged. Its cinematic goals and proposed performance thresholds are not baseline requirements.
Universal skills reuse the responsibilities of builder, verifier, session-ops, kr-modeling and okf-authoring.
Their host-specific paths and cinematic modeling rules do not enter the portable wrappers.

Official interfaces: [Copier API](https://copier.readthedocs.io/en/stable/reference/main/),
[OpenSpec](https://github.com/Fission-AI/OpenSpec), and [Agent Skills](https://agentskills.io/specification).
