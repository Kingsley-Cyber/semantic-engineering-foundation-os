---
x-documents: [W-adopt, C-adapters, C-kernel]
---
# EP-04 adoption checkpoint

EP-04 stopped at the original URCP baseline. These patches are unapplied drafts, not verified adoption packages.

## Captured sources

| Repository | Identity | Captured working content | Task authority |
|---|---|---|---|
| language | Unborn main; no commits | 488 files, including untracked sources, tests, knowledge and current evidence | AGENTS, governance, SOURCE_AUTHORITY and CHECKLIST |
| URCP | b645ea51df71890a073395e09b036bb9094b4454 | 162 files, including changed ignore files and existing checkpoint/reconcile records | .control/control-plane.yaml; Beads tasks and harness proof |

The `*-source.json` files contain each source path, hash, mode, size, status and exclusions.
No source content was copied into this repository except patch context and relevant command output.
Complete working copies remain under `/tmp/sef-ep04/language` and `/tmp/sef-ep04/urcp`.
URCP's ignored environments and indexes are excluded. Its actual source has no `.beads` database.
Its retained checkpoint records null task and next action, with unknown proof freshness.
No task was reconstructed from historical documentation.

## Native baseline results

| Command | Result | Receipt |
|---|---|---|
| language: `uv run --python 3.11 --with pyyaml python -B -m unittest discover -s tests -v` | 24 executions pass; inherited methods repeat | language-before-tests-cached.json |
| URCP: `uv run --python 3.12 pytest -q` | 194 pass, three fail | urcp-before-tests.json |

The first language attempt failed at the protected uv home cache, before tests started.
The retry used `UV_CACHE_DIR=/tmp/sef-ep04-uv` and passed. Both exits remain recorded.
All native commands ran against scratch. `run_native.py` checked captured bytes before running them.

URCP failures, before any adoption patch:

1. `test_remaining_work_is_in_beads`: the actual `.beads` task database is absent.
2. `test_mise_tasks_documented_and_executable`: the sandbox denies storing scratch trust in the protected home.
3. `test_status_json_reports_provider_states`: the assertion requires graft UNAVAILABLE; the installed provider reports AVAILABLE.

The third result triggers the owner's test-integrity stop rule.
Do not hide graft, skip the test, change its expected output, or replace actual provider discovery.
The native suite also changed the scratch checkpoint; the live checkpoint still matches its source hash.
The reported failures are not adoption regressions or successful acceptance.

## Draft patch boundaries

Each patch changes only `foundation.toml`, `.gitignore`, `AGENTS.md` and the existing state document.
Language keeps `context/SESSION_STATE.md`; URCP keeps `LIVE-IMPLEMENTATION.md`.
Every original state heading remains structurally required. Each patch appends an explicit Next action section.
Language's addition preserves the newer D069 owner removal; deleted lead groups must not return as pending work.
URCP's addition routes to existing harness recovery and retains the missing task-state gap.
No project runtime, source, test, baseline workflow, installed hook or task database changes.

`adoption.py` checks all recorded source hashes and HEAD before an apply.
It also checks patch identity and affected-file identities before applying or reversing.
These apply/reverse paths have not run. Their presence is not proof of preservation, drift refusal or reversal.
`*-patch.json` records intended before/after identities; these are authored expectations, not observed outcomes.

## Resume after the test conflict is resolved

Keep the original URCP baseline receipt. Use a new scratch destination to avoid its mutated checkpoint.
The following creates a copy only after the live source still matches all recorded identities:

```sh
python3 development/adoption/ep04/adoption.py prepare urcp --repo /tmp/sef-ep04-urcp-resumed
```

If source drift is reported, inspect it and prepare a new reviewed patch; never override the guard.
Finish patch, command, reversal and drift evidence before authoring live apply instructions in OWNER_STEPS.
Do not run an extra language fresh-maintainer evaluation without the owner's explicit extension.
Its state retains three exhausted rounds. EP-03's host authentication and sandbox failures remain unresolved.
Complete the isolated Beads lifecycle trial with auto-push disabled; help output alone is not trial evidence.
Record verified delivery before activating EP-05.

## Verification scope

EV-ep04-source-preservation and EV-ep04-urcp-source-preservation confirm original live file identities after native tests.
EV-ep04-language-baseline-retry records the passing language run.
EV-ep04-urcp-baseline preserves exit 1. No test or acceptance criterion changed.
The adjacent intent-gap report distinguishes existing runtime behavior from unexecuted draft tooling.
