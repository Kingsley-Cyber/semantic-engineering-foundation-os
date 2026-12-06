---
type: Concept
title: Observed launch failures must block verified claims
description: "Inferred lesson: require matching observed receipts before marking a mechanically governed requirement VERIFIED."
tags: [sef, knowledge, failure]
status: draft
generated: false
verified: false
x-claim-status: inferred
x-design-status: proposed
x-documents: [OP-check, OP-drift]
sources:
  - id: FIRST
    title: First actual startup failure
    url: ../../development/evidence/ep06/recovery/receipt.json
  - id: SECOND
    title: Repeated actual startup failure
    url: ../../development/evidence/ep06/recovery-retry/receipt.json
  - id: CONTRAST
    title: Permitted process completion
    url: ../../development/evidence/ep06/recovery-permitted/receipt.json
  - id: CONTRACT
    title: Frozen mechanical launch contract
    url: ../../development/evidence/ep09/recovery-launch.json
---

# Observed failure

Two EP-06 launches exited 1 without answers. Their retained stderr reports app-server initialization permission failures.[^FIRST][^SECOND]
The launcher implementation existed during both failures. File presence could not establish a completed launch.
The permitted launch exited zero and produced an answer.[^CONTRAST]
That answer did not satisfy the complete semantic recovery criteria. D-042 retains A9 as partial.

# Lesson and exercised check

Inferred lesson: require matching observations before verifying a requirement governed by an explicit mechanical contract.
The frozen contract checks command identity, process exit and answer presence.[^CONTRACT]
`sef observe` archives source bytes. `sef flow` shows intent, static references and original receipts.
`sef drift` reports mismatches, missing observations and changed source identities.
Mapped traceability rows declare `Observed runs`. `sef check` rejects VERIFIED rows unless every declared run matches.
This detector compares typed fields. It does not grade answer prose or infer historical implementation identity.

# Proof limits

Both retained failures exercise the detector. The permitted launch supplies a mechanical matching contrast.
These are historical replays after implementation. They do not establish a later natural failure caught during real use.
OS-20 queues that observation. This lesson remains a draft; no knowledge promotion or owner acceptance is implied.

[^FIRST]: [First receipt](../../development/evidence/ep06/recovery/receipt.json) and [stderr](../../development/evidence/ep06/recovery/stderr.txt).
[^SECOND]: [Second receipt](../../development/evidence/ep06/recovery-retry/receipt.json) and [stderr](../../development/evidence/ep06/recovery-retry/stderr.txt).
[^CONTRAST]: [Permitted receipt](../../development/evidence/ep06/recovery-permitted/receipt.json).
[^CONTRACT]: [Frozen launch expectation](../../development/evidence/ep09/recovery-launch.json).
