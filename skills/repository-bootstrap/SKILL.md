---
name: repository-bootstrap
description: "Initialize or reconcile a project with the SEF foundation through sef init, preserving existing authority."
---

# Repository bootstrap

Find the installed SEF checkout and read its baseline/README.md for supported commands.
Read the project instructions and existing foundation.toml before writing. Existing role mappings remain authoritative.
Run the checkout's sef init --repo PROJECT. Use --state for an existing state file and --role ROLE=PATH for other existing roles.
Use --modules only when the owner selected modules. Knowledge engineering is optional; do not infer product requirements.
Conflicting authority requires explicit reconciliation. Never replace owner files or invent accepted decisions.
Run sef check and sef resume against the generated project. Inspect actual roles, adopted modules and preserved overrides.
Record the owner task, evidence, remaining gaps and next authorized action in the mapped state.
Do not claim that structural success proves a useful product. Initialization does not authorize product implementation.
