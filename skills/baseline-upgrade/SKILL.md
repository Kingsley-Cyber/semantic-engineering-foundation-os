---
name: baseline-upgrade
description: "Prepare, review, apply and undo a SEF baseline migration while preserving project customizations."
---

# Baseline upgrade

Read foundation.toml, .copier-answers.yml, the target baseline version and current project diff.
Copier answers own the installed version; foundation.toml owns roles, modules and overrides.

1. Run `sef upgrade prepare --repo PROJECT --output BUNDLE` in an authorized workspace.
2. Inspect BUNDLE/plan.json and changes.diff. Review each path, source identity, conflict and check result.
3. Run `sef upgrade apply --repo PROJECT --bundle BUNDLE` only within existing write authorization.
4. Verify the recorded snapshot, applied identities, Copier version and `sef check --repo PROJECT` result.
5. If needed, run `sef upgrade undo --repo PROJECT --bundle BUNDLE`; verify the restored version and bytes.

Preparation uses Copier 9.19.1 and preserves its output. It never applies a diff to the source project.
Legacy 1.0.0 answers lack Git provenance; the explicit bridge reconstructs the recorded template in scratch.
Unknown provenance, changed source inputs, override conflicts and unresolved merges refuse application.
Undo refuses changed migration paths and preserves unrelated later work. Snapshots remain available for manual recovery.
External repository writes and scheduler installation require task authorization. Preparation alone is not an applied migration.
