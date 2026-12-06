---
x-documents: [W-upgrade, OP-upgrade, OP-audit]
---
# Owner application and weekly audit

Live A5 and scheduler installation remain unobserved. Scratch execution cannot close these outcomes.
Run these commands from `/Users/king/Documents/semantic-engineering-foundation-os` in a normal terminal.
Keep the full checkout: the reviewed legacy bridge needs EP-07's historical template revision.

## Language prerequisite and migration

OS-7 remains the first prerequisite. Follow development/adoption/ep04/OWNER_PROCEDURE.md to review and apply language's continuity patch.
That patch maps existing authority but does not install a versioned baseline or Copier answers.
The separate prerequisite patch materializes continuity-core baseline metadata and shared core procedures.
It preserves every pre-existing native file after OS-7, including the mapped state and authority.
Review `existing/prerequisite.patch`, `existing/prerequisite.json`, `existing/live-upgrade/plan.json` and `changes.diff` before application.
No recovery evaluation is authorized here. OS-8 and A9 retain their separate restrictions.

```sh
UV_CACHE_DIR=/tmp/sef-ep08/uv uv run --python 3.11 --with pyyaml python development/evidence/ep08/existing.py apply-prerequisite --repo /Users/king/Documents/ChatGPT/language --output development/evidence/ep08/existing
UV_CACHE_DIR=/tmp/sef-ep08/uv uv run --python 3.11 --with copier==9.19.1 --with pyyaml python sef upgrade apply --repo /Users/king/Documents/ChatGPT/language --bundle development/evidence/ep08/existing/live-upgrade
UV_CACHE_DIR=/tmp/sef-ep08/uv uv run --python 3.11 --with pyyaml python sef check --repo /Users/king/Documents/ChatGPT/language
UV_CACHE_DIR=/tmp/sef-ep08/uv uv run --directory /Users/king/Documents/ChatGPT/language --python 3.11 --with pyyaml python -B -m unittest discover -s tests -v
UV_CACHE_DIR=/tmp/sef-ep08/uv uv run --python 3.11 --with pyyaml python sef audit --all
```

Verify the application receipt says applied, records a snapshot, and reports unchanged structural-check results.
Verify `.copier-answers.yml` records 1.1.0 and foundation.toml has no installed version under `[foundation]`.
Compare preserved roles, modules and override paths with the reviewed bundle. Retain native suite output and all failures.
Any source drift refuses application. Recapture and review; never edit hashes or force the prepared patch.
URCP remains unadopted and audit will continue reporting that issue until its own reviewed adoption occurs.

Undo the migration before reversing the prerequisite or OS-7:

```sh
UV_CACHE_DIR=/tmp/sef-ep08/uv uv run --python 3.11 --with copier==9.19.1 --with pyyaml python sef upgrade undo --repo /Users/king/Documents/ChatGPT/language --bundle development/evidence/ep08/existing/live-upgrade
UV_CACHE_DIR=/tmp/sef-ep08/uv uv run --python 3.11 --with pyyaml python development/evidence/ep08/existing.py undo-prerequisite --repo /Users/king/Documents/ChatGPT/language --output development/evidence/ep08/existing
python3 development/adoption/ep04/adoption.py undo language --repo /Users/king/Documents/ChatGPT/language
```

Each undo refuses changed affected paths and preserves unrelated later work. Snapshot refs remain recovery data.
An interrupted application leaves an applying receipt and snapshot. Inspect those before restoring only the affected paths manually.
The authored prerequisite and guarded patch composition are evidence tooling; they are not a general baseline-adoption command.

## Weekly invocation on macOS or Linux

The tested wrapper is baseline/weekly-audit.sh. `registry.toml` lists paths and owns no installed versions or project state.
The schedule uses cron's `@weekly` cadence, matching PLAN 5.4. Choose its normal weekly execution time without a freshness cutoff.
First inspect the wrapper and run it directly:

```sh
UV_CACHE_DIR=/tmp/sef-ep08/uv baseline/weekly-audit.sh
crontab -l > /tmp/sef-crontab-before.txt
```

If no crontab exists, create an empty backup file instead. Do not discard an existing crontab after an unexpected read failure.
Copy the backup to `/tmp/sef-crontab-reviewed.txt`. Add this line and preserve every existing entry:

```cron
@weekly PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin /Users/king/Documents/semantic-engineering-foundation-os/baseline/weekly-audit.sh > /tmp/sef-weekly-audit.log 2>&1
```

On Linux, replace the checkout path and uv's PATH with the actual installation paths before installing.
Install and verify:

```sh
crontab /tmp/sef-crontab-reviewed.txt
crontab -l
```

Verify the next scheduled log contains a timestamp, every registry entry and upstream lookup results.
Exit 1 currently means missing adoption, not scheduler failure. Keep that report visible.
To undo, remove only this exact SEF line through `crontab -e`. Preserve unrelated entries added afterward.
No scheduler was installed during the build.

## Windows

The public Python audit command is portable; Windows execution and scheduling remain untested.
From PowerShell, replace the path with the actual checkout before using Task Scheduler:

```powershell
schtasks /Create /TN SEF-Audit /SC WEEKLY /TR "uv run --python 3.11 --with pyyaml python C:\SEF\sef audit --all --registry C:\SEF\registry.toml"
schtasks /Run /TN SEF-Audit
schtasks /Query /TN SEF-Audit /V /FO LIST
schtasks /Delete /TN SEF-Audit
```

Review the task's executable resolution and last result in the actual host before claiming weekly audit works there.
