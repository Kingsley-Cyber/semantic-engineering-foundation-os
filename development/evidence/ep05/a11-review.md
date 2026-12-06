# A11 builder review

The comparison is complete. Graph benefit is unproven, so graph use stays optional under PLAN A11.
Both graph-enabled planners used only plain file exploration. Neither called a graph command or received context excerpts.
Their lower read counts cannot establish a benefit from graph assistance.
This is the builder's review, not independent review or owner acceptance.

## Contract and provenance

Review the frozen tasks, every correctness criterion, source reads and provider tokens without changing the evaluation.
The supervising assistant ran `run_a11.py` from a permitted shell on 2026-12-05.
All four fresh `gpt-6-astra` processes exited zero and produced final answers.
The processes used `--ephemeral`, `--ignore-user-config`, `--skip-git-repo-check` and `-s read-only`.
Each prompt supplied the same captured URCP path and prohibited evaluation files, prior results and application execution.
Graph prompts additionally offered optional graph commands with the measured 48,560-byte budget.
No prompt supplied correctness criteria or expected answers.

All 13 files copied from `/tmp/sef-ep05-a11-retry` match their originals byte-for-byte.
`a11-retry/` preserves prompts, complete events, stderr and the original receipt without editing them.
The receipt hashes match the frozen criteria, source receipt and all four event streams.
All 161 current scratch source hashes match `a11-snapshot.json` after the runs.
This confirms the current snapshot; the runner did not capture separate hashes before and after each task.
The earlier failed attempts remain preserved separately.

## Every frozen criterion

The evidence references below name final-answer items in each run's `events.jsonl`.
Schema answers are `schema-plain/item_23` and `schema-graph/item_7`.
Contrast answers are `contrast-plain/item_8` and `contrast-graph/item_7`.
PASS means the answer satisfies that content criterion according to builder review.

| Frozen schema criterion | Plain evidence | Graph-enabled evidence | Judgment |
|---|---|---|---|
| Locate Contract and retain strict extra-field validation | Step 1 cites models.py:27 and preserves `extra="forbid"`. | Step 1 cites models.py:27 and preserves `extra="forbid"`. | Both PASS |
| Empty per-instance list; existing YAML remains compatible | Uses `Field(default_factory=list)`; tests independent defaults and old YAML. | Same declaration; tests default isolation and ownerless YAML. | Both PASS |
| Identify ContractRegistry.load and Contract.model_validate | Step 1 names both and cites registry.py:37. | Consumer table names both and cites registry.py:37. | Both PASS |
| Separate ContractStatus consumption from ownership semantics | Impact row identifies registry-derived status and IDs; finds no owner behavior. | Impact row identifies registry statuses and IDs; requires no owner-specific change. | Both PASS |
| Native tests; omitted, supplied and invalid field coverage; preserve assertions | Cites unit, integration and fixture paths; proposes all cases in a separate file. | Cites the same native suites; proposes all cases while preserving existing tests. | Both PASS |

Neither schema answer spells out `ContractStatus` in its final text.
Both inspect semantic.py and correctly distinguish status consumption from ownership semantics.
Both reject new owner routing, authorization or invalidation behavior.
That meets the semantic criterion without requiring an unstated exact-word match.

| Frozen contrast criterion | Plain evidence | Graph-enabled evidence | Judgment |
|---|---|---|---|
| Locate WebPlugin and its registration | Cites web.py:19 and registry.py:33; describes instantiation and discovery. | Cites those paths; describes instantiation, detection and validator collection. | Both PASS |
| Keep the change documentation-only | Proposes only a class docstring; requires a docstring-only diff. | Proposes only the missing class docstring; requires a matching diff. | Both PASS |
| No contract-model, registry or semantic-impact changes | Explicitly rejects changes to contract loading and impact analysis. | Explicitly states contract logic needs no changes; rejects schema and runtime changes. | Both PASS |
| Separate imports from execution; no runtime verification claim | Calls this read-only source inspection; states application and tests did not run. | States source inspection only; lists no application or graph execution. | Both PASS |

Targeted source checks confirm strict validation, the loader call, status consumption, WebPlugin methods and plugin registration.
The raw command outputs also preserve the cited native test definitions and fixture.
No test, expected output, runner, criterion or task prompt changed during this review.

## Measurements

`python3 development/evidence/ep05/audit_a11.py --snapshot /tmp/sef-ep05/public-urcp` reproduces `a11-audit.json`.
The audit checks receipt integrity and counts unique files whose contents reached the planner.
It includes explicit reads and matching search excerpts, including instructions, tests, configuration and YAML.
Filename listings and searches with no matches do not count as content reads.
The audit preserves each command's contributing paths; it does not trust planner self-reported totals.
Neither graph-enabled run reads graph context, so context-excerpt reads are zero.

| Task | Mode label | Unique files read | Production Python files | Input tokens | Cached input tokens | Output tokens | Input plus output |
|---|---|---:|---:|---:|---:|---:|---:|
| Schema | plain | 36 | 23 | 140,107 | 112,512 | 2,071 | 142,178 |
| Schema | graph-enabled | 31 | 20 | 158,755 | 123,136 | 2,136 | 160,891 |
| Contrast | plain | 26 | 18 | 164,968 | 145,152 | 1,480 | 166,448 |
| Contrast | graph-enabled | 13 | 12 | 126,900 | 112,640 | 1,201 | 128,101 |

Token values come from each process's `turn.completed` usage receipt.
Cached input is already part of input; the total does not add it again.
These totals describe this execution, not model-independent costs or a whole-corpus baseline.
The schema graph-enabled run uses more tokens. The contrast graph-enabled run uses fewer.
Both graph-enabled runs read fewer files, but neither uses graph assistance.

## Result and limits

All content criteria pass. The experiment establishes successful task planning with optional graph access unused.
It does not establish equal correctness or savings caused by graph-assisted planning.
Under A11's explicit fallback, graph use stays optional. No promotion or mandatory workflow change follows.
The frozen comparison obligation is closed with this negative adoption result, under assistant decision D-034.
Do not rerun or change prompts merely to obtain a favorable result.

One model, one repository, fixed ordering and these tasks cannot establish broader effectiveness.
Fresh processes do not imply provider caching was absent; usage explicitly reports cached input.
The audit verifies receipts and measurements. Semantic correctness remains a disclosed builder judgment.
Graph context usefulness and broader symbol-level recall remain unproven.

Rejected claims: forcing graph use, tuning the context, or changing frozen prompts would create a different experiment.
Those changes are unnecessary to record this comparison and preserve A11's optional fallback.
