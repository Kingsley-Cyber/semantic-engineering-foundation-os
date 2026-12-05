---
name: architecture-review
description: "Compare intended architecture with executed paths, ownership and boundaries for a scoped change."
---

# Architecture review

Read foundation.toml, mapped authority, the accepted architecture, change design and diff.
Trace affected public paths to consumers and durable outcomes. Inspect errors and persistence where the contract depends on them.
Check that each capability has one authoritative owner and that derived data cannot replace source authority.
Identify broken boundaries, duplicate mechanisms, unused abstractions and missing required behavior with exact source references.
Apply the deletion test: reject a finding if removing its proposed remediation leaves the complete contract satisfied and proven.
Distinguish implementation findings from untested hypotheses. Passing schema checks cannot establish architectural understanding.
Report the smallest necessary remediation and the observable verifier for each admitted finding.
