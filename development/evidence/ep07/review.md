# EP-07 retrieval review

Both methods find all five topic cards and their original gold sections. Both reject unpromoted cards for Q6.
Plain search satisfies this bounded seed's card-discovery requirement. No new search index or service is justified.
Graph traversal returns fewer files, but Q4 still places the designated distractor before its card.
Q6 does not retrieve its designated policy document. Correct card rejection does not prove policy-source retrieval.

This is builder review of an authored corpus. It is neither independent review nor a blind holdout.

## Contract and provenance

PLAN P7 requires 5–10 cards; D-043 admits the minimum five. The retrieval skill requires at least five questions including contrast.
queries.json freezes six questions, the corpus, gold headings, distractors and retrieval procedures before card authoring.
source-inventory.json binds that file and preserves ten original sources plus 479 protected paths.
No original test, frozen query, source record, runtime file or protected launcher changed.

`retrieval/commands.json` records 44 successful subprocesses, their exact argv, working directory, exits and raw output paths.
The public path uses `uv run --python 3.11 --with code-review-graph==2.4.0 --with pyyaml python`.
run_retrieval.py invokes `sef index` and `sef relationships` with that Python, plus the frozen rg and cat commands.
`retrieval/results.json` records every candidate, returned identity, rejection, card position, gold position and distractor position.
archive-provenance.json binds 268 archived files. audit.py checks their bytes, source preservation, traversal and metric arithmetic.

## Retained unsuccessful attempts

retrieval-attempt1 preserves the first driver and all emitted receipts. Its outer process exited 1 during Q6 parsing.
A document without frontmatter parsed as a YAML string; accessing its status caused AttributeError.
The correction treats absent frontmatter as absent admission metadata. It cannot turn that document into a canonical card.

retrieval-attempt2 completed its commands but retained explicit-file argument order from rg despite --sort path.
The frozen method requires path order. The final driver sorts captured identities before applying the same scope filter.
All second-attempt results and its driver remain available. They are not substituted for the final comparison.
No query, gold section, distractor, card or acceptance criterion changed between attempts. No further retrieval round ran.

## Measurements

Precision means documents supplying a specific answer fact divided by all returned documents.
Partial contributions count; judgments.json states each reason and identifies historical or incomplete sources.
This does not measure answer completeness, authority, runtime correctness or model success.
Ordering is deterministic path/traversal order, not learned relevance ranking. No top-k cutoff or success threshold applies.

| Query | Plain relevant / returned | Graph relevant / returned | Card position, plain / graph | Gold source positions, plain / graph | Designated distractor position, plain / graph |
|---|---|---|---|---|---|
| Q1 | 3/12 | 2/2 | 7 / 1 | S1: 10 / 2 | architecture/10: 3 / absent |
| Q2 | 6/9 | 4/4 | 5 / 1 | S1: 7 / 4; round-3 review: 4 / 3 | architecture/10: 2 / absent |
| Q3 | 9/13 | 4/4 | 9 / 2 | S1: 11 / 3; S5: 13 / 4 | architecture/05: 2 / absent |
| Q4 | 4/13 | 3/4 | 7 / 3 | S5: 13 / 4 | architecture/05: 2 / 2 |
| Q5 | 5/8 | 3/3 | 4 / 1 | S4: 7 / 3; upgrade skill: 5 / 2 | architecture/05: 2 / absent |
| Q6 | undefined; empty | undefined; empty | no card / no card | OKF skill: absent / absent | draft rejected / draft rejected |

Every designated plain-search distractor precedes its topic card. Graph removes those candidates except for Q4's architecture/05.
The nearby architecture/10 document supplies partial Q2 preservation facts, despite lacking the current EP-06 outcome.
Likewise architecture/05 supplies a Q5 preservation rule, while its historical P3 status cannot establish current implementation.
Their partial relevance does not alter their frozen distractor designation or measured positions.

## Semantic review

Q1: the harness card and S1 section 2 distinguish development continuity from product operating intelligence.
Claude Code and Codex occupy the development-agent group. Host names alone do not imply different product knowledge.
Architecture/10 describes host continuity; using it as the two-harness answer would confuse these boundaries.
The source remains a proposal; retrieval does not prove any product runtime implementation.

Q2: the card, S1 section 6 and PLANS.md preserve authority, state, decisions, failures, evidence and next action.
The actual round-3 review reports the prior revision 1 omission. The card preserves D-042's partial A9 acceptance.
D-042 supersedes the old review's blocked-phase instruction, not its failed observation. No fourth recovery round is authorized.
The accepted-decision file is linked by the card but excluded from the frozen corpus expansion.
Therefore the receipt contains the card's cited summary, not a freshly retrieved D-042 source document.

Q3: the card and S5 section 3 explicitly separate designed, implemented and observed truth.
S1 section 5 links requirements to implementation, contracts, evidence and remaining limits.
Architecture/10's ladder supplies additional mechanical completion rules; a ladder rung cannot replace the actual outcome contract.
The answer is no: module existence and structural success alone cannot establish VERIFIED behavior.

Q4: the card and S5 section 7 define declared, extracted, observed, inferred, stale and unresolved relationships.
An import cannot establish a runtime call; model-inferred responsibility cannot establish accepted authority.
The current kernel retains provider_kind and checks supporting source hashes; direct implementation inspection confirmed those card claims.
Architecture/03 separates status from origin and orders origins. That structure differs from S5's combined reliability table.
Do not flatten these representations or treat extracted edges as accepted responsibilities.
Architecture/05 appears earlier than the card in both methods but does not answer the import/runtime contrast.

Q5: the card, S4 section 8 and baseline-upgrade skill supply version, module, override and reviewed-migration guidance.
The skill explicitly says v1 prepares only; kernel/sef.py registers no upgrade command.
S4's example places a version in the manifest; accepted PLAN section 5.4 assigns that authority to Copier answers.
The card states that refinement and preserves the need for authorized application, verification and undo.
No successful migration or live adoption follows from this retrieval.

Q6: the same canon filter rejects nine plain candidates and four graph candidates.
Every candidate fails the required location/status/verified combination. Graph file status implemented cannot grant knowledge admission.
No canonical card or complete-recovery guarantee is returned. A9 remains partial.
The governing OKF skill is outside the canon-card scope and absent from both candidate sets.
Its designated gold-source retrieval is therefore missing; the rejection rule comes from the frozen consumer procedure.
Do not regrade that missing source as retrieved or alter the query to improve coverage.

## Review assistance and limits

Local-GPU extraction supplied review leads; the builder checked deciding source sections and retained per-file judgments.
The model mislabeled architecture/10 as Q3's designated distractor; queries.json names architecture/05. That lead is rejected.
Its suggestion to revise Q6's filter is rejected. The frozen filter stays unchanged and missing policy retrieval remains reported.
It also omitted partial source contributions later confirmed in S4 section 2, S5 section 8 and architecture/10's state fields.
The resulting precision values are builder judgments, not an independent model score or objective quality measurement.

The builder authored each card knowing the frozen questions and supplied its documents edge.
This establishes discoverability of the authored seed through the existing public graph path; it cannot prove general graph superiority.
Ordinary chunked RAG remains unavailable. No RAG consumer or new search service was installed.
application.md records actual use while writing P8. It claims no causal time, token or quality gain.
OS-17 retains owner review and promotion. All cards stay draft and verified false.
