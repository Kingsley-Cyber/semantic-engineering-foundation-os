---
x-documents: [C-baseline, K-foundation, K-session-state, OP-init]
---
# Baseline 1.0.0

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

`BASELINE_VERSION` owns the authored version. Copier renders that value into manifest and answers metadata.
This reconciles PLAN 5.3's manifest requirement with 5.4's single version authority; neither generated value is edited independently.
Future reviewed migration must preserve those identities and project customizations. P8 upgrade execution is not implemented here.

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
