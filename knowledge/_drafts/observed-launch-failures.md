---
type: Concept
title: Observed launch failures must block verified claims
description: 'Inferred lesson: require matching observed receipts before marking a
  mechanically governed requirement VERIFIED.'
tags:
- sef
- knowledge
- failure
status: draft
generated: false
verified: true
x-claim-status: inferred
x-design-status: proposed
x-awaiting: 'OS-20: natural failure recurrence in live use'
x-documents:
- OP-check
- OP-drift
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
verified_at: '2026-12-10'
x-source-hashes:
  FIRST: 0fb6fefda64396319745abcf9a7ae0367a0df7e86c17caa3fb1d6a774a0a6978
  SECOND: f918622b6713a8c576688955423cb2b6af4b417358f68c3ad75c31c60da08979
  CONTRAST: 136219b65df7be20cef90332022a328477bf20c8eeb9a2dd47b437ab9fea564f
  CONTRACT: 31821d23262ac62aaf6a789362c9632af2b4e93ec4631d37920de051ffce30fd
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
