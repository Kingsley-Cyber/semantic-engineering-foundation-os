# EP-05 research and provider choice

Code Review Graph 2.4.0 supplies the selected Python code view. The graph remains optional pending A11.

## Contract and method

The missing capability is source-backed Python dependency navigation connected to repository intent and evidence.
`source.json` identifies 160 working files from URCP, including its native contracts, implementation and tests.
No source file was invented for this comparison. No live repository, host configuration or hook was changed.
`bakeoff.json` records commands, exits, elapsed seconds and full output for both providers on that capture.
Times describe these warm local executions; they are not performance targets or portable benchmarks.

The schema target is `src/urcp/contracts/models.py`; the unrelated target is `src/urcp/plugins/web.py`.
Source inspection confirms Contract has `extra="forbid"` and ContractRegistry.load calls `Contract.model_validate`.
The semantic impact module consumes ContractStatus. Two native test files import the schema module.
All four importers appear in grep, graft's raw import edges and CRG's importers query.
CRG's unrelated query returns the plugin registry and its domain test. Neither is a schema importer.
graft's `callers Contract` finds only `test_cycles_surfaced`, missing production validation through `Contract.model_validate`.
This establishes a file-level schema impact, not complete symbol-level reference resolution or runtime execution.

## Selected boundary

CRG resolves module imports to source paths. graft leaves those targets as dotted module names.
Choosing CRG avoids implementing another Python import resolver inside SEF.
Keep CRG 2.4.0 pinned and use its existing parser, Python resolver and postprocessing.
Build its extraction database in disposable scratch; publish one normalized SEF SQLite index atomically.
SEF owns repository records, relationship semantics, source hashes, freshness and bounded context.
The prototype compiler remains the authored-record adapter for SEF's existing architecture bundle.
Do not install provider hooks or add another provider to the runtime.

## Primary research

[RepoGraph](https://arxiv.org/html/2410.14684v2) reports improvements across four SWE-bench systems using repository-level code graphs.
Its construction and ablation sections distinguish code granularity and retrieval choices.
Those results motivate source navigation; they do not establish SEF planning correctness.

[Aider's repo map](https://aider.chat/docs/repomap.html) ranks a dependency graph and selects symbols under a token budget.
Borrow deterministic selection and source locations. Do not adopt Aider as another runtime.

[SCIP](https://github.com/scip-code/scip) defines a language-independent index protocol with definitions, references and implementations.
It requires a language indexer. It is a possible precision upgrade if measured Python gaps require it.

[Talk Like a Graph](https://arxiv.org/abs/2310.04560) finds encoding, task and graph structure affect model reasoning.
Inference for SEF: emit typed adjacency and source excerpts, then measure actual planning on the selected tasks.

## Reuse survey

`upstreams.json` records checked URLs, licenses, activity, open issues and published advisories from GitHub.
Zero published advisories does not establish absence of vulnerabilities.
All candidates below are operational tools or protocols. No managerial dependency is needed for this slice.

| Candidate | Observed interface and local footprint | Disposition |
|---|---|---|
| [CRG](https://github.com/tirth8205/code-review-graph) | 2.4.0; build/query/impact; scratch environment 437640 KiB | Select Python extraction; MIT |
| [graft](https://github.com/trailhq/Trail-Code) | 0.18.0; build/callers/raw wiring; installed tree 396552 KiB | Comparison only; MIT |
| [codegraph](https://github.com/optave/ops-codegraph-tool) | 3.17.0; build/export/context/impact; 277756 KiB | Existing alternative; no demonstrated need for another integration |
| [graphify](https://github.com/Graphify-Labs/graphify) | 0.9.104; code-only extraction and semantic mode; 161864 KiB | Existing knowledge tool; avoid a duplicate code view |
| URCP context | Native compiler normalizes authority and budgets capsules | Reuse its declared authority boundary, not its default token quota |
| [SCIP](https://github.com/scip-code/scip) | Protocol and separate indexers; no local install | Reference for precise symbols |
| [Tree-sitter](https://github.com/tree-sitter/tree-sitter) | Used by CRG's installed language pack | Reuse through CRG |
| [Aider](https://github.com/Aider-AI/aider) | Repo-map design; last push 2026-05-22 in API receipt | Design reference only |

Footprints use `du -sk`; shared package files and caches make these unsuitable as marginal-download estimates.
The initially guessed graphify URL returned 404. Installed package metadata supplied the corrected upstream URL.

## Admission

Admit public indexing and queries in `kernel/graph.py`, with CLI dispatch in `kernel/sef.py`.
Inputs are Git-visible source bytes, mapped foundation roles and existing authored graph records.
Output is `.sef/local/graph.sqlite`; source records remain the only authority.
Errors include provider failure, parse gaps, unresolved names, ambiguous aliases, changed inputs and insufficient context budget.
Verifier: real URCP impact contrast plus public-command regression checks, unchanged continuity tests and graph checks.
Rollback removes the new implementation commit and disposable index. It leaves repository records intact.

## Environment observations

Local GPU requests failed with HTTP 500 before producing output: qwen4 twice and qwen3.8 once.
Reading fell back to direct inspection under D-028. No successful model evaluation is claimed.
An A11 provider failure must stay visible and cannot establish adoption value.
