---
x-documents: [CQ-taskdb-no-autopush, CQ-taskdb-boundary, W-adopt]
---
# Optional Beads trial

Beads completed an isolated task lifecycle. This does not establish a benefit from parallel agents.
Beads remains outside the baseline under D-009.

`beads-trial.json` records actual commands, exits, versions and outputs.
The trial used bd 1.3.0 and Dolt 2.3.5 in `/tmp/sef-ep04-beads`.
Every Beads operation used `--sandbox`, which installed help defines as disabling Dolt auto-push.
Before creating a task, `bd config set dolt.auto-push false` persisted that setting.
Both `config get` and `config show --json` confirmed it. No Dolt remote was configured.

The authored canary `seftrial-hfo` moved from open to in_progress through `update --claim`, then closed.
Separate `show` commands observed those stored states. Configuration remained false after closure.
`bd init` created its own scratch Git repository and initialization commit.
It set the scratch `beads.role`; it did not use either adopter's Git directory or task database.
The trial used `--skip-hooks` and `--skip-agents`. No host installation was performed.

## Authority boundary

| Fact | Owner |
|---|---|
| Operational task identity, assignee, claim, status and dependencies | Beads, only where the project already selects it |
| Single-agent execution sequence | Existing ExecPlan or OpenSpec tasks.md |
| Intent, decisions, admission and authorization | Existing repository governance |
| Acceptance, evidence freshness and completion judgment | Existing repository checks and owner review |
| Continuity mappings and working-byte snapshot | SEF manifest and kernel |

Closing a bead does not accept a decision, prove an outcome or replace the authoritative plan.
Language retains CHECKLIST as its completion ledger. No Beads store enters its patch.
URCP retains its control-plane task routing. The absent live database remains OS-6, not a reconstructed backlog.

## Reproduce and undo

Use a new scratch directory and the commands recorded in `beads-trial.json`.
Keep `--sandbox`, `--skip-hooks` and `--skip-agents`; set and inspect auto-push before task creation.
Use the returned task ID for claim, show and close. Do not reuse the recorded ID in another database.
No live adoption command includes Beads installation or migration.
After preserving receipts, removing only `/tmp/sef-ep04-beads` undoes the isolated trial.
