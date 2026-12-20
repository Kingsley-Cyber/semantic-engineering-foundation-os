---
x-documents: [C-kernel, K-foundation, K-session-state, CQ-kernel-no-precompact, C-query, C-adapters, C-compiler, C-intake, OP-change-propose, OP-gaps, OP-observe, OP-flow, OP-drift]
---
# Continuity kernel

`sef` recovers the next action from repository state. Python 3.11 and Git run its deterministic mechanics.
The root executable uses `uv` and declares PyYAML; `python3.11 sef` also works when PyYAML is installed. Run from any directory with `--repo PATH`.
A missing optional dependency exits with a `sef:` message rather than a raw traceback.

```sh
./sef init --repo /path/to/project
./sef resume --repo /path/to/project
./sef preflight --repo /path/to/project
./sef check --repo /path/to/project
./sef checkpoint --repo /path/to/project
./sef snapshot --repo /path/to/project
```

`foundation.toml` owns the role mapping. State maps to one file; other roles accept paths or path arrays.
Initialization preserves detected state. Competing state files require `init --state relative/path`.
URCP `.control/` points to its existing harness commands. Existing journals and continuity reports remain authoritative.
A project can declare its existing section names in `[check].required_sections`.
Checking validates structure and references; it cannot establish semantic completeness.
Graph projects also run their existing evidence checker and require its PyYAML dependency.

## Observed commands

```sh
./sef observe launch-1 --repo /path/to/project --contract contracts/launch.json --receipt evidence/receipt.json
./sef flow launch-1 --repo /path/to/project
./sef drift launch-1 --repo /path/to/project
```

`observe` copies the contract and receipts into `.sef/observations/<run>/` before deriving relationships.
All input paths are relative to the target repository. Repeating an identical import leaves the archive unchanged.
A conflicting run identity fails. Duplicate receipt bytes cannot establish two events within one run. Use a new run identity for another execution; never overwrite an earlier observation.
This archive is project evidence, suitable for version control after secret review. It is not a signed audit log.

Contract format 1 requires an ID, authority paths, scope, and ordered steps.
Each step declares an ID, argv prefix, implementation paths, expected integer exit, and expected boolean answer presence.
See `development/evidence/ep09/recovery-launch.json` for an exercised contract.
Each receipt retains its argv, integer exit, boolean answer presence, original status, and any additional fields.
Repeat `--receipt` in execution order. No receipt means an unknown observation, never success.

`flow` prints all three views, supporting receipts, failures and source identities.
`drift` exits zero only for a matching mechanical contract; mismatch, unknown and stale results exit nonzero.
Changed source, contract, authority or implementation identities make the comparison stale.
Static references describe files at ingestion. They do not establish which historical code actually ran.
Process completion cannot establish semantic answer correctness.
`sef index` adds observed relationships to the existing optional graph. Rebuilds retain the same receipt identities.

Add an `Observed runs` column to mapped traceability tables for requirements governed by an observed contract.
List run IDs separated by commas or semicolons. `sef check` rejects VERIFIED rows unless every listed run matches.
Empty, absent, mismatching, stale and invalid observations fail that check. Other traceability requirements retain their existing checks.
This detector does not grade prose or promote a draft lesson.

Snapshots preserve the actual index, branches, HEAD and working files. They capture working bytes through a temporary index.
Snapshot metadata lists ignored and large-file exclusions. Git's `core.bigFileThreshold` defines large files, with its documented 512 MiB default.
Twenty refs remain under `refs/sef/snapshots/`, as D-019 requires. Snapshot refs are never pushed.
Use `git archive <ref>` or a separate temporary index to restore elsewhere. Review exclusions before relying on restoration.
A nested Git directory causes explicit failure; this version does not capture submodule contents.
Captures and event logs stay under ignored `.sef/local/`. Checkpoint failures leave metadata marked `incomplete`.

Generate registration without changing host settings:

```sh
./sef hooks --host claude > /tmp/sef-claude-settings.json
./sef hooks --host codex > /tmp/sef-codex-hooks.json
```

The output contains absolute Python and adapter paths. Regenerate it when moving the checkout or Python installation.
Merge the generated hooks with existing registrations when installing. The copied OKF hooks remain separate and unchanged.
Live registration requires the owner; EP-02 exercised isolated settings instead.
Claude accepts `--settings`; Codex reads `$CODEX_HOME/hooks.json` and requires hook trust review.
For vetted automation, Codex documents `--dangerously-bypass-hook-trust`; this does not disable its sandbox.

SessionStart reports state, its age, changes and role pointers. Compaction explicitly requests re-anchoring.
The Stop gate reads `stop_changed_files`, `bypass_prefix` and `block_mode` from the live canon card `POL-continuity-thresholds`.
A project with no such card uses the D-019 fallback of three changed files.
`[hooks].stop_changed_files` in `foundation.toml` can override the Stop threshold for that project.
The same change identity blocks once when `block_mode` is `block_once`. A later distinct change remains eligible; `stop_hook_active` prevents reentry.
A one-line `<bypass_prefix> <reason>` response explains a trivial change without rewriting state.
`sef snapshot` keeps `snapshot_retention` refs from the same card. Codex SessionEnd uses `codex_session_end_timeout_sec`.
UserPromptSubmit adds a one-line stale-state nudge. PreCompact and SessionEnd use checkpoint mechanics.
Recovery also works when PreCompact never runs.

Evidence replay belongs to `tools/sef_graph.py`. Register a selected unittest command with `evidence run --replay`.
Graph check executes every registered command and compares its exit with the recorded result. No numeric sample quota applies.
Replay does not prove evidence coverage or semantic usefulness. It detects changed command outcomes.

Observed limits: macOS CLI and Codex host behavior are recorded in `development/evidence/ep02/`.
Claude hooks ran, but model acceptance needs authentication. Windows behavior remains untested.
Official interfaces: [Codex hooks](https://learn.chatgpt.com/docs/hooks), [Claude hooks](https://code.claude.com/docs/en/hooks).
Git's policy: [core.bigFileThreshold](https://git-scm.com/docs/git-config#Documentation/git-config.txt-corebigFileThreshold).

## Optional graph

Build from Git-visible working files. Indexing needs the pinned provider; queries use Python 3.11's standard library.
Internal directory aliases retain their link-text hash; canonical files enter separately without alias traversal.
This supports the baseline's `.claude/skills` alias. File links and paths escaping the project remain rejected.

```sh
uv run --python 3.11 --with code-review-graph==2.4.0 --with pyyaml python sef index --repo /path/to/project
./sef overview --repo /path/to/project
./sef explain Contract --repo /path/to/project
./sef relationships src/schema.py --repo /path/to/project
./sef consumers src/schema.py --repo /path/to/project
./sef impact src/schema.py --repo /path/to/project
./sef context src/schema.py --task 'Describe this change' --budget-bytes "$TASK_CONTEXT_BYTES" --repo /path/to/project
./sef gaps --repo /path/to/project
./sef gaps --full --repo /path/to/project
```

`gaps` prints a summary by default: missing roles, gap-edge counts, a capped example list, open-node count and knowledge tiers.
`--full` prints every gap edge. `--limit N` caps the example list. `--output PATH` writes the JSON report to a file.

Supply `TASK_CONTEXT_BYTES` from the task's actual context allowance. No default budget applies.
The budget includes the complete UTF-8 JSON output and its terminating newline.
Insufficient budgets fail with the measured required size. Optional omissions remain listed in `OPEN`.
Packages include source contents and hashes. Exact IDs, paths, unambiguous symbol aliases and lexical references resolve deterministically.
Declared `requires` dependencies and governing authority/contracts remain required context.

The only published database is `.sef/local/graph.sqlite`. Rebuild it with `index`; deleting it removes only derived data.
CRG parses Python in temporary storage, resolves imports, and supplies symbol relationships. No provider hooks are installed.
Static import edges use vocabulary type `calls` and preserve `provider_kind=IMPORTS_FROM`.
Imports establish potential consumers, not observed runtime execution. Unresolved and inferred relationships retain their qualifications.
Impact follows the existing vocabulary's direction and transitivity. Non-transitive edges stop after their direct consequence.

Existing authored graph records supply intent, architecture, planning and evidence views through the prototype compiler.
Other repositories use their existing `foundation.toml` roles and document links, without an inferred architecture canon.
Optional `architecture` and `contracts` roles point to their existing records. Missing mapped sources remain visible in `gaps`.
Graph commands never change role mappings or `resume` behavior.

Changed sources make queries return a failing exit with explicit freshness metadata. Context requires a fresh index.
Edges retain source paths, hashes, provider version and reliability. Changed supporting files qualify affected edges as stale.
Source changes during building or packaging fail; failed rebuilds preserve the previous database.
Graph use stays optional: the A11 planning comparison (EP-05) found no voluntary graph-assisted savings when planners ignored the CLI, whereas forced-consumption `sef context` packets (`tools/eval_forced_graph.py`) recall 100% of A11 gold targets in 7–8 files (vs 36 and 26 plain reads).

## Knowledge gate and OKF retrieval

```sh
./sef knowledge census --repo /path/to/project
./sef knowledge verify --write --repo /path/to/project
./sef knowledge promote --auto --repo /path/to/project
./sef knowledge promote pending-card.md --decision D-050 --repo /path/to/project
./sef knowledge export --type EngineeringPolicy --repo /path/to/project
./sef knowledge retrieve --method graph --node K-vocabulary --scope draft-permitted --repo /path/to/project
./sef knowledge retrieve --method graph --node CON-execplan --scope canon --repo /path/to/project
```

`verify` checks OKF v0.3 schema, closed-world `type: Schema` or inline `schema` field specs (`int`, `float`, `bool`, `str`, `enum`, `list`, `dict`, `node_ref`, `card_ref`), `x-relations` edges (including SKOS `broader`/`narrower`/`related`), footnote closure, cited source files, SHA-256 digests, internal links, optional `x-quotes` verbatim substrings and `x-documents` graph node anchors.
`verify --write` marks passing drafts `verified: true` and refreshes `x-source-hashes` on passing drafts and canonical cards whose source checks still pass.
`promote --auto` promotes `type: Schema` drafts ahead of governed instance drafts into `knowledge/_canon/`, sets `status: stable`, updates `knowledge/index.md` and `knowledge/log.md`, and holds cards carrying `x-awaiting` or `x-contested` in `_drafts/` unless an accepted `--decision D-###` overrides the hold.
`export` and Python `kernel.knowledge.load_concepts()` / `get_concept()` return deterministic, schema-validated `data` records from `knowledge/_canon/` for direct runtime code use (failing closed when upstream source hashes are stale).
`sef index` maps OKF frontmatter tiers, concept ID aliases, `typed_data`, `x-relations`, `x-documents` edges and `x-source-hashes` subjects onto `knowledge` view nodes so upstream source edits mark affected canonical cards `stale`.
`sef gaps` embeds `knowledge_tiers` counts (`canon`, `verified_draft`, `unverified_draft`, `deprecated`, `stale_canon`) and active holds.
`retrieve` orders results by epistemic and role specificity (`_canon` before `_drafts` before primary sources before broad multi-node overview chapters) and attaches governing admission policy (`skills/okf-authoring/SKILL.md`) when `canon` scope rejects unpromoted candidates.

## Proposed changes

Capture a project-relative input file after indexing its working bytes:

```sh
./sef change propose optional-label --repo /path/to/project \
  --source changes/label.txt --plan development/PLANS.md \
  --target contracts/record.md --target schema.py \
  --classification 'compatible extension' --delta 'Add an optional label' \
  --compatibility 'Existing callers remain valid' --urgency 'Next checkpoint'
```

The command requires Node.js 22.20.0 or later and uses pinned OpenSpec 2.3.0 through `npx`.
OpenSpec creates the change metadata. SEF adds the verbatim source, previous plan, proposal, design and hashed impact receipt.
The plan must belong to the manifest's plan role. Targets must resolve in a fresh graph.
Duplicate identities fail without overwriting history. Provider failures publish no proposal; interrupted publication retains an `INCOMPLETE` marker.

Classification remains proposed. Independent additions continue work; critical corrections pause affected work immediately.
Compatible extensions enter at the next checkpoint. Future possibilities remain in the discovery backlog.
The host interprets the change and supplies these fields. The command never accepts decisions or edits the active plan.
Reconcile authorized changes in the mapped plan, with explicit acceptance changes and a revision log.
Complete domain spec deltas and tasks inside the OpenSpec change before implementation. Re-index after new proposal files appear.

## Semantic layer

Humans keep editing Markdown, YAML and TOML. `kernel/semantic.py` compiles those files into RDF at runtime.
The OWL ontology lives in `ontology/sef.ttl`. Closed-world drift contracts live in `ontology/shapes.ttl`.
Reasoning (`owlrl`) runs first. SHACL validation (`pyshacl`) runs second.

```sh
./sef semantic compile --repo /path/to/project
./sef semantic validate --json --repo /path/to/project
./sef semantic query --preset active --repo /path/to/project
./sef semantic impact old-plan --repo /path/to/project
```

`sef check` runs the same two-stage drift gate after the structural checks.
`sef resume` queries the reasoned graph for active goals, proposals and policies, superseded-plan warnings, and provenance receipts.
`sef checkpoint`, `sef change propose` and `sef observe` write W3C PROV-O receipts under `.sef/local/provenance/`.
A missing `rdflib`, `owlrl` or `pyshacl` package exits with a `sef:` message.
