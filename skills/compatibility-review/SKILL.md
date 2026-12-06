---
name: compatibility-review
description: "Verify that a scoped change preserves established project behavior, data, role mappings and overrides."
---

# Compatibility review

Read foundation.toml, declared interfaces, owner customizations and the before/after change.
Identify callers and stored data affected by the change. Exercise original behavior and new behavior through public paths.
Check repeat initialization, existing role names, source preservation and local overrides where the change touches them.
Run unchanged applicable tests. Never modify expected outputs or skip a failing case to claim compatibility.
Confirm declared tool versions and runtime constraints. Report each tested platform and each untested platform explicitly.
Record actual failures, command output and affected contract. Propose the smallest implementation correction or reviewed migration.
