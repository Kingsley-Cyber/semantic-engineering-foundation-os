---
type: Architecture
title: "Consolidated knowledge and decision register"
description: "Deliverable 2: how the 346-claim register was built from S1–S9, how it was checked, and how it feeds requirements and decisions."
tags: [sef, architecture, register, provenance]
status: draft
generated: false
verified: false
created: "2026-12-04"
updated: "2026-12-06"
sources:
  - id: S1
    title: "Harness engineering proposal"
    url: ../sources/2026-12-04_S1_harness-engineering-proposal.md
  - id: S2
    title: "Owner: skill OS idea"
    url: ../sources/2026-12-04_S2_owner-skill-os-idea.md
  - id: S6
    title: "Upstream reuse proposal"
    url: ../sources/2026-12-04_S6_upstream-reuse-proposal.md
  - id: S7
    title: "Master mission"
    url: ../sources/2026-12-04_S7_master-mission-architecture-intelligence.md
  - id: S8
    title: "Owner: prompt index, OKF, contexts, dates"
    url: ../sources/2026-12-04_S8_owner-prompt-index-okf-contexts-dates.md
  - id: S9
    title: "Compose an agent control plane (external proposal)"
    url: ../sources/2026-12-04_S9_compose-agent-control-plane-proposal.md
x-deliverables: [D2]
x-documents: [RG-requirements, RG-decisions, RG-changes, RK-model-extraction, RK-e1-missing-source, CQ-owner-text-curation]
---

# Consolidated knowledge and decision register

> **As built (2026-12-06).** This chapter is the P0b design record of 2026-12-04. Where the build
> (EP-00…EP-09) changed a present-tense statement, an *As built* note follows it. The
> [as-built map](index.md#as-built-2026-12-06) shows where each part now lives.

[^S7] §4 asks that the conversation's intelligence be preserved, not summarized away. The register
does that at claim level. It lives in `architecture/register/register.yaml` and is shown in full
in the [generated register](registries/register.md).

## What is in it

346 claims from the nine sources. Each claim has an ID (`R-S<source>-<n>`), a speaker
(`owner`, `assistant` or `external`), a kind, a one-line statement, and a quote.

| Source | Claims | Speaker |
|---|---|---|
| S1 | 39 | external |
| S2 | 22 | owner |
| S3 | 40 | assistant |
| S4 | 40 | external |
| S5 | 40 | external |
| S6 | 47 | external |
| S7 | 66 | external |
| S8 | 10 | owner |
| S9 | 42 | external |

Kinds: 65 requirements, 57 concerns, 41 principles, 41 recommendations, 33 tools,
32 procedures, 27 distinctions, 14 open questions, 12 examples, 11 refinements, 6 decisions,
5 preferences, 1 contradiction (rejected), 1 superseded.

## How it was built, and what can be trusted

| Field | Made by | Provenance |
|---|---|---|
| `quote` | Local model proposed it; code found it in the source body (whitespace-normalized) and checks it again on every compile. | `explicit` |
| `statement` | Local model (qwen4-35b-a3b on the owner's GPU box). | `inferred` |
| `kind`, `speaker` | Model for kind; speaker set by source. | `inferred` |
| `derives_from` links from requirements | 240 of 274 proposed by model clustering; 34 set by hand. | mixed, marked per edge |

Checks that ran and what they found:

- **Quote check.** 4 model quotes were not in their source and were dropped. Every remaining quote
  is checked on each compile; a source edit fails the build (`test_quote_not_in_source_fails`,
  `test_source_body_tamper_fails`).
- **Owner text over-split.** S2 is 104 words; the model made 22 claims from it, one of which was not
  about the system at all. It was rejected (`R-S2-01`). [^S2]
- **Editorializing.** The model added a judgment about the owner's wording to S8 (`R-S8-10`). It was
  rejected. Two S8 statements were rewritten by Claude (`x-curated: assistant`). [^S8]
- **Cross-source relations.** The model proposed 30 claim-to-claim relations. 7 were inside one
  source and about 10 were plain agreement; 17 were kept, each with a note: 13 `refines`,
  3 `contradicts`, 1 `supersedes`.

- **S9 (added later).** 43 claims extracted, all quotes found. One malformed item (a kind outside the list and the
  statement "x") was dropped; two "decisions" were relabelled as recommendations, because an outside assistant's
  proposal decides nothing; one claimed "contradiction" was rejected, because the source gives a conditional choice. [^S9]

Rule that follows (`CQ-owner-text-curation`): owner words are curated by a person or by Claude,
never only by a local model.

## From claims to requirements

64 requirement claims were consolidated into 37 canonical requirements (`REQ-*`) in
`architecture/graph/intent.yaml`. Each requirement refines a goal and derives from the claims that
support it. The compiler reports any requirement claim that no requirement absorbs; today that list
is empty. Four requirements are cross-cutting (minimal tooling, no invented capabilities, visible
unresolved questions, creative freedom): they constrain components instead of being fulfilled by
one.

## Tensions between sources

Four contradictions were found. The owner settled three (D-010, D-012); one waits for `OD-16`:

| Tension | Proposed settlement | State |
|---|---|---|
| S1 avoids adopting a large third-party framework; S6 adopts four upstream tools at once. [^S1] [^S6] | Adopt per responsibility, as optional modules (`REQ-minimal-justified-tooling`). | accepted (D-010) |
| S6 says a self-built plan revision is unnecessary (OpenSpec has it); S5 wants an SEF change inbox. | `OD-16` decides. | open |
| S3 keeps the kernel to simple mechanics; S5 envisions a graph-assisted engineering OS. | Kernel stays mechanics; the graph is one generated file from authored records (`PR-simplicity`). | accepted (D-010) |
| S9 asks for autonomous scheduling; PLAN non-goal NG-3 rules out an orchestration framework now. [^S9] | Not in SEF now; an optional module after P6 at most (`OD-29`). | accepted (D-012) |

`gaps` lists them under "contradiction with a proposed settlement, awaiting owner decision". A
contradiction leaves that list only when an accepted decision settles it.

## Decisions and ideas

- `development/DECISIONS.md` is the decision register. Only rows with status `accepted` are owner
  decisions (D-001, D-002, D-005…D-014 at P0b; *As built:* 27 accepted rows through D-045). Rows marked
  `assistant` are working choices.
- `development/IDEAS.md` is the change register until `OD-16` picks a change-record format. Every
  owner input gets an `I-###` row with the owner's words. *As built:* D-019 settled `OD-16`: project repos
  use OpenSpec `changes/` through `sef change propose` (EP-06); `IDEAS.md` stays this repo's inbox.
- `prompts/` indexes prompts that steer the work. A prompt has no authority by itself.

## Evidence gap E-1

S7 refers to conversation turns that are not in `sources/`. Until the owner exports them, claims
that depend on them stay marked source-missing (`RK-e1-missing-source`).

[^S1]: S1 R-S1-22: avoid adopting an enormous third-party agent framework.
[^S2]: S2, the owner's skill OS idea, 104 words.
[^S6]: S6 R-S6-13: adopt OpenSpec, Code Review Graph, Agent Skills and Copier immediately.
[^S7]: S7 §4, consolidate the complete conversation.
[^S8]: S8, owner note on prompt index, OKF, contexts and dates.
[^S9]: S9, compose an agent control plane from existing repos (external proposal, pasted without own text).
