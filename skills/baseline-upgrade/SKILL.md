---
name: baseline-upgrade
description: "Prepare a reviewed migration between SEF baseline versions while preserving project customizations."
---

# Baseline upgrade

Read foundation.toml, .copier-answers.yml, the target baseline version and current project diff.
Compare generated baseline changes with the mapped roles, adopted modules and project_overrides.
Classify each change as safe, needs review or conflicts with an override; retain the exact affected paths and reasons.
Prepare a migration diff, verification commands and an undo procedure in the authorized workspace.
Use sef snapshot before an authorized application and sef check afterward. Existing tests and owner data remain intact.
The installed v1 baseline has no sef upgrade implementation. Do not claim preparation applied a migration.
Apply only within existing task authorization. External repositories need their owner's explicit write authorization.
