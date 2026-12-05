# Gap Rubric and Report Contract

## Contents

1. Status vocabulary
2. Evidence threshold
3. Required matrix
4. Verdict rules
5. Report template

## 1. Status vocabulary

Use exactly one status per requirement:

| Status | Meaning |
|---|---|
| `WORKING` | Reachable through the production entrypoint, produces the durable intended outcome, and has a passing verifier through that path. |
| `PARTIAL` | Some real implementation exists, but required behavior, wiring, durability, or verification is incomplete. |
| `TEST_ONLY` | The behavior exists only through tests, fixtures, cassettes, notebooks, mocks, or direct internal function calls. |
| `PLACEHOLDER` | A route, class, config entry, directory, or response exists but intentionally returns dummy, empty, deferred, or not-implemented behavior. |
| `MISSING` | No implementation was found after targeted searches of the expected entrypoints and owners. |
| `BLOCKED` | The implementation cannot proceed without a named external decision, credential, permission, dependency, or environment change. |
| `UNKNOWN` | Available evidence cannot establish the state; include the exact check needed to resolve it. |
| `SUPERSEDED` | A named accepted replacement owns new work; preserve the old mechanism as history. |

Do not use `DONE`, `COMPLETE`, percentages, traffic-light colors, or numeric maturity scores.

## 2. Evidence threshold

`WORKING` requires all four:

1. A reachable production entrypoint.
2. Runtime wiring to a real handler or consumer.
3. A durable or externally observable outcome.
4. A passing test or safe canary that traverses the same path.

For a governance-only requirement, substitute an executable enforcement entrypoint and a durable
authoritative artifact for the production entrypoint and runtime outcome. Governance evidence can
prove that an architecture rule is enforced; it cannot make a runtime capability `WORKING`.

In a `WORKING` matrix row, make the proof machine-checkable by including all four labels in Observed
evidence: `entrypoint:`, `wiring:`, `outcome:`, and `verification:PASS`.

Evidence must cite at least one of:

- `path:line` plus symbol and caller;
- an exact diagnostic/test command with exit status and relevant result;
- a runtime trace, persisted record, or artifact ID;
- a configuration/registration path paired with the implementation it activates.

A filename, test name, diagram, configuration key, or passing mocked unit test alone cannot prove `WORKING`.

For negative findings, record the searches performed. “Not found” without search scope is not evidence.

## 3. Required matrix

Use this exact header:

```markdown
| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
```

Assign stable IDs such as `REQ-001`. Split compound requirements when their statuses differ.

## 4. Verdict rules

- `FAIL`: at least one required business path has a verified `MISSING`, `PLACEHOLDER`, or unsafe `PARTIAL` gap.
- `CONCERNS`: no blocking path is absent, but material non-blocking gaps remain.
- `PASS`: every stated success criterion is `WORKING`; residual unknowns are explicitly out of scope.
- `BLOCKED`: evidence needed for a required verdict cannot be accessed safely.

The verdict is categorical, never numeric.

## 5. Report template

```markdown
# Codebase Intent Gap Analysis

**Verdict:** PASS | CONCERNS | FAIL | BLOCKED
**Repository:** <absolute path>
**Plan:** <path, supplied text, or none>
**Revision:** <commit SHA plus dirty-state note>
**Audited at:** <ISO-8601 timestamp>

## Intent Contract
Outcomes, audience, constraints, non-goals, assumptions, and acceptance criteria.

## Actual Runtime
Entrypoints, executable critical paths, persistence, deployment units, and verification baseline.

## Gap Matrix
<required matrix>

## Directory Contract
Current ownership, target ownership, forbidden dependencies, migration/quarantine paths, and mismatches.

## Remediation Order
Dependency-ordered slices, each with an exit verifier and rollback boundary.

## Verification Record
Exact commands, exit statuses, canary/artifact identifiers, and limitations.

## Residual Unknowns
Unknown, excluded, or externally blocked facts and the exact next check for each.
```
