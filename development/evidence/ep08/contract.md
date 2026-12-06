---
x-documents: [W-upgrade, OP-upgrade, OP-audit]
---
# P8 contract

Explicit outcome: audit adopted repositories and migrate baseline 1.0.0 to 1.1.0 without losing project decisions.
D-045 authorizes only the specified version assertion replacement in tools/test_baseline.py.
All other original tests, sources and the protected launcher retain their bytes.

## Frozen acceptance

- Audit reads registry.toml and reports every entry, including absent paths and missing adoption metadata.
- Audit reports structural failures, installed/target versions, state age and identity-based drift without writing project content.
- Upstream checks report pinned and available versions, or the actual lookup failure. They never upgrade dependencies.
- A weekly scheduler invokes the public audit command. Installation outside this repository remains an owner step.
- Public preparation records source identities, a readable diff and safe/review/override-conflict classifications.
- Copier's supported update API supplies the merge. Missing v1 provenance requires an explicit, recorded compatibility bridge.
- Public application takes a snapshot, preserves roles/modules/overrides and unrelated tracked/untracked changes, and runs structural checks.
- Copier answers alone own the installed baseline version. Failed preparation/application cannot advance it.
- Changed source inputs and override conflicts refuse application. Unresolved Copier conflicts remain visible.
- Public undo restores affected bytes and the old version while preserving later unrelated work. Changed affected files refuse undo.
- A captured existing repository receives concrete guarded preparation, with adoption prerequisites and exact live apply/verify/undo commands.
- Scratch proof establishes exercised mechanics only. A5 live application, external scheduling and earlier owner outcomes remain open.

## Admitted boundaries

kernel/sef.py owns dispatch. baseline/audit.py owns registry inspection. baseline/upgrade.py owns Copier preparation and application.
registry.toml lists paths only. foundation.toml owns roles/modules/overrides; .copier-answers.yml owns the installed version.
Prepared bundles and snapshot receipts are evidence, not project-state authorities.
The legacy bridge uses the repository's existing 1.0.0 source revision, verified before use.
Only the exercised 1.0.0 to 1.1.0 transition is admitted; unknown provenance must fail explicitly.

## Verification cases

Use real Git and pinned Copier through sef. Keep every unsuccessful receipt.
An adopted scratch case includes a mapped state file, local README override, edited agent guidance and unrelated untracked content.
Contrast cases cover missing adoption, stale state, failed checks, source drift and an override intersecting a template change.
Run migration and actual undo, including refusal after editing an affected file.
Retain unchanged native checks before and after application to the captured existing repository.
No language recovery evaluation or semantic success claim is part of P8.
