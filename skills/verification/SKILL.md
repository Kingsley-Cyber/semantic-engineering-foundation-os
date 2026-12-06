---
name: verification
description: "Verify a claimed project outcome against original authority, real behavior and unchanged tests."
---

# Verification

Read foundation.toml, the complete owner contract and original acceptance requirements.
Inspect the implementation and evaluation diff for weakened assertions, skipped checks, hardcoded answers and concealed failures.
Never modify existing tests or evaluation code without explicit owner instructions.
Run the relevant checks through real public paths and inspect durable results. Separate fixtures and mocks from runtime proof.
Record exact commands, exit codes, artifact identities, environment, observed outcomes and limits in the mapped evidence location.
sef check establishes structure only. Evaluate semantic usefulness against the intended workflow when the contract requires it.
Report each unmet or unproven requirement alongside passing observations. A model self-critique is not independent review.
