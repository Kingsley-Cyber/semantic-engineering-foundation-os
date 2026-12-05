# Autonomous Anti-Slop Gates

## Contents

1. Admission
2. Slice execution
3. Evidence and honesty
4. Stop conditions
5. Handoff

## 1. Admission

Before editing:

1. Read repository instructions, accepted ADR index, directory contract, and applicable domain contracts.
2. Run the repository's baseline validation and record pre-existing failures.
3. Select exactly one dependency-admissible gap from the current gap matrix.
4. Name its owner, public contract, inputs, outputs, persistence effect, failure modes, verifier, and rollback boundary.
5. Refuse the slice if it creates a second authority, duplicate provider, duplicate schema, or parallel workflow mechanism.

Do not create directories or interfaces for later work unless the admitted slice immediately uses and tests them.

## 2. Slice execution

- Implement the smallest complete vertical behavior, not horizontal scaffolding across many modules.
- Cross bounded contexts only through versioned public contracts or ports.
- Persist external bytes before derived representations when lineage is required.
- Keep nondeterministic/LLM work outside deterministic policy, scoring, identity, and workflow state transitions.
- Make retries, idempotency, timeouts, cancellation, and partial failure explicit at the owning boundary.
- Preserve user changes and avoid drive-by formatting or dependency updates.

Forbidden completion substitutes:

- `pass`, `NotImplementedError`, empty success payloads, fake adapters, or TODO-backed production routes;
- tests that call internals when acceptance requires a public entrypoint;
- mocks that prove orchestration without a production registration path;
- changing a test, fixture, golden, or gate merely to match broken output;
- adding a library or service without startup, health, configuration, and an exercised consumer;
- claiming a capability from a file, class, queue, config key, or diagram alone.

## 3. Evidence and honesty

For every changed requirement, record:

- implementation path and owner;
- public entrypoint and reachable call path;
- durable/observable outcome;
- exact verification command and result;
- new operational cost, dependency, or risk;
- remaining gap status.

Use only the status vocabulary in `gap-rubric.md`. Keep pre-existing failures distinct from regressions. Never lower a gate to make a slice pass.

## 4. Stop conditions

Stop autonomous work and report `BLOCKED` when:

- a law, accepted ADR, or public contract conflicts with the requested behavior;
- safe progress needs a credential, access grant, destructive migration, or business choice not already authorized;
- the same blocking condition survives three bounded repair attempts;
- verification cannot distinguish the new path from fixtures or mocks;
- a required dependency is unmaintained, license-incompatible, or cannot meet the security boundary;
- unrelated dirty changes overlap the exact files that must change and cannot be preserved safely.

Difficulty, elapsed time, or an incomplete milestone alone is not a blocker.

## 5. Handoff

At the end of each slice:

1. Re-run targeted tests and the repository validation command.
2. Re-run the intent gap report and change only statuses justified by new evidence.
3. List changed files, verification results, residual risks, and the next admissible slice.
4. Do not call the larger plan complete while any required row is not `WORKING`.
