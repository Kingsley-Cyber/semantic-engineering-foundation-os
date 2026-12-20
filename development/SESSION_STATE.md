# Session state

Updated 2026-12-20 after PR 2: the semantic layer compiles Git-native plans into RDF, reasons with OWL, then checks SHACL drift.
PR 1 cleanup remains the base: `./sef` loads PyYAML, the OKF fallback parser reads wrapped canon cards,
the kernel reads `POL-continuity-thresholds` at runtime, `sef gaps` prints a summary, and this repo has `foundation.toml`.
Earlier session records are in [SESSION_LOG.md](SESSION_LOG.md), moved there verbatim (D-048).

## Current phase

- PR 2 adds `ontology/sef.ttl`, `ontology/shapes.ttl` and `kernel/semantic.py`.
  `sef check` runs OWL reasoning and then SHACL. `sef resume` reads the live reasoned graph.
  `sef semantic compile|validate|query|impact` is available. Checkpoints emit PROV-O receipts.
- PR 1 cleanup is in review. `./sef` declares PyYAML. Missing optional packages exit with a `sef:` message.
  The `_okf.py` fallback parser keeps wrapped quoted descriptions, `status` and `sources`.
  `kernel/sef.py` loads continuity thresholds from `POL-continuity-thresholds`. A new project with no card uses the D-019 fallback.
  `sef gaps` prints counts and examples by default. `--full` writes the raw edge dump.
  `foundation.toml` lets `./sef resume --repo .` and `./sef check --repo .` run on this repository.
- I-085 / D-051 extends `kernel/knowledge.py` and `kernel/graph.py` with closed-world `type: Schema` validation
  (`int`, `float`, `bool`, `str`, `enum`, `list`, `dict`, `node_ref`, `card_ref`), typed `x-relations` edges
  (including SKOS `broader`/`narrower`/`related`), `./sef knowledge export`, and Python `load_concepts()` /
  `get_concept()`. `SCHEMA-engineering-policy` and `POL-continuity-thresholds` are mechanically promoted into
  `knowledge/_canon/` (7 canonical cards total, 1 held verified draft).
- I-084 / D-050 adds `kernel/knowledge.py` (`sef knowledge census`, `verify`, `promote`, `retrieve`) so grounded,
  hash-backed cards promote mechanically (`promote --auto`) without bottlenecking on manual owner micro-approval,
  while cards with open empirical waits (`x-awaiting`, such as `observed-launch-failures.md` waiting on OS-20) or
  disputes (`x-contested`) stay held in `knowledge/_drafts/` as verified drafts unless overridden by `--decision D-###`.
- Seven canonical cards live in `knowledge/_canon/`, including `SCHEMA-engineering-policy` and `POL-continuity-thresholds`.
  `observed-launch-failures.md` remains a verified draft awaiting OS-20.
- `kernel/graph.py` (`sef index` and `sef gaps`) natively indexes OKF tiers, `x-documents` edges, `x-source-hashes`
  staleness subjects and `knowledge_tiers` counts.
- `sef knowledge retrieve` ranks by epistemic and role specificity (fixing Q4's alphabetical distractor) and attaches
  governing canon-quarantine policy (`skills/okf-authoring/SKILL.md`) when canon queries reject drafts (fixing Q6).
- `tools/eval_forced_graph.py` (`development/evidence/forced-a11/receipt.json`) evaluates forced `sef context`
  packets on the frozen URCP A11 tasks: 100% gold recall and all 9 criteria met in 7 and 8 files (`-80.6%` and
  `-69.2%` vs 36 and 26 plain reads; `-91.2%` tokens).
- I-083 makes `ideation-session` work for anyone: any language, age, skill level, field and setup. It needs
  no other skill, and its board file is optional. Its new test cases are in its `evals/` folder.
- I-082 adds the `ideation-session` skill to the hub (`skills/ideation-session/`, source S10). After the merge,
  `install.py` links it at `~/.claude/skills` and `~/.agents/skills`. Its test cases are in its `evals/` folder.
- The build is complete. ExecPlans EP-00 to EP-09 are `done`. No ExecPlan is active and no launcher runs.
- On the owner's word, the PR stack is merged to `main` in order, the repo-completion PR last (OS-1).
- Per-phase results are in [README.md](../README.md#what-each-phase-delivered) and `PLAN.md` §9.2.
- The repo-completion pass audited the repo end to end. Its report is [REPO_AUDIT.md](REPO_AUDIT.md).
- It fixed two holes in SEF's graph check: dropped ledger rows, and a stale `graph.json` that passed.
- The harness is linked live from the hub checkout `~/.sef-hub` (OS-2). Grow it there with `tools/harness_inventory.py` (`README.md`, The harness hub).
- It also fixed stale docs, the `sef --help` text, two CI gaps and two unverified tool integrations.
- The skill-hub build (I-081, D-049) lets the harness grow: `tools/harness_inventory.py` has `status`, `add`,
  `sync` and `save`, and `install.py` links new bindings without an uninstall.
- It copied the newer live `CLAUDE.md` and `AGENTS.md` into `global/`, and added `abductive-ideation` and
  `md_reader.py`. `local-gpu-offload` and `video-playbook` stay with their own repositories.

## Authority

- Only `accepted` rows in [DECISIONS.md](DECISIONS.md) are owner decisions. The newest accepted row is D-045.
- The build contract is [CODEX_BUILD.md](CODEX_BUILD.md). The judgment rules (D-028, D-045) are in `AGENTS.md`.

## Remaining gaps

Every open owner step, with its commands, checks and undo steps, is in [OWNER_STEPS.md](OWNER_STEPS.md).

| Gap | Owner step |
|---|---|
| A fresh Codex session through the linked harness, after its usage limit resets (2026-12-10). | OS-21 |
| Live Claude-host proofs for the kernel (P2) and the baseline (P3). | OS-3, OS-5 |
| URCP's 3 pre-existing test failures; apply the `language` and URCP patches; the `language` recovery extension. | OS-6, OS-7, OS-8 |
| The A9 revision-number limitation, accepted by D-042. | OS-16 |
| Optional owner semantic spot-check of the seven mechanically promoted `knowledge/_canon/` cards (I-084, D-050, D-051). | OS-17 |
| The live upgrade (A5) and the weekly audit scheduler. | OS-18, OS-19 |
| A later natural failure caught by the P9 check. | OS-20 |

## Next action

Review PR 2 on top of PR 1. Then the owner works down `OWNER_STEPS.md`.
OS-21 repeats the Codex start check once its usage limit resets on 2026-12-10.

## Stop conditions

- Never push to `main`, force-push, delete branches or change repo visibility.
- Never write an `accepted` row: only the owner accepts.
- Never write into `~/.claude`, `~/.codex`, `~/.agents` or another repository without the owner's word.
