---
name: codebase-intent-gap-analysis
description: Compare a user's stated intent and implementation plan with the code a repository actually executes. Use before autonomous implementation, large refactors, architecture migrations, or claims of completion to produce an evidence-backed intent contract, runtime map, directory-boundary review, gap matrix, and dependency-ordered remediation plan. Distinguish working production paths from fixtures, tests, placeholders, and documentation; never invent completeness scores.
---

# Codebase Intent Gap Analysis

Audit intent, plan, and executable repository truth before changing code.

## Operating mode

- Default to read-only analysis. Mutate files only when the user explicitly asks to update a plan, directory contract, or implementation.
- Preserve unrelated changes. Read repository instructions and `git status` before interpreting any file.
- Treat documentation as intended state and reachable runtime wiring as actual state. Neither substitutes for the other.
- Use exact paths, symbols, commands, and outputs as evidence. Mark unverified claims `UNKNOWN`.
- Never produce a numeric readiness, maturity, or completeness score.

## Workflow

1. **Capture intent.** Extract outcomes, users, constraints, non-goals, acceptance criteria, requested technologies, and autonomous-operation expectations. Label inferred items as assumptions.
2. **Inventory the repository.** Run `python3 scripts/inventory.py --repo <root> [--plan <plan-file>]`. Read governing instructions, manifests, entrypoints, deployment definitions, schemas, tests, ADRs, and current changes.
3. **Trace actual behavior.** Follow at least one critical path from public entrypoint to durable outcome. Use code intelligence or Graphify when available. Confirm registrations, consumers, persistence, error paths, and runtime startup; do not infer wiring from filenames.
4. **Compare requirement by requirement.** Apply the statuses and evidence rules in [references/gap-rubric.md](references/gap-rubric.md). Record what evidence would prove each requirement, what exists, the smallest safe remediation, dependencies, and an executable verifier.
5. **Check the directory contract.** Map every planned capability to one owner, public contract, adapter boundary, and test location. Flag parallel mechanisms, junk drawers, mixed responsibilities, unowned files, generated/source duplication, and planned directories with no admitted implementation slice.
6. **Order the work.** Sequence gaps by prerequisites and risk reduction. The first slice must create a real production path, not more disconnected scaffolding.
7. **Validate the report.** Write the report using the required template, then run `python3 scripts/validate_report.py <report.md>`. Fix validation failures before presenting a verdict.

## Autonomous implementation gate

When the user authorizes autonomous implementation, read [references/autonomy-gates.md](references/autonomy-gates.md) completely before editing. Work one admitted slice at a time and re-run the gap audit after each slice. A status changes to `WORKING` only after its production wiring and verifier both pass.

## Required output

Produce these sections in order:

1. `Intent Contract`
2. `Actual Runtime`
3. `Gap Matrix`
4. `Directory Contract`
5. `Remediation Order`
6. `Verification Record`
7. `Residual Unknowns`

Lead with the highest-impact factual gap. Keep hypotheses separate from verified findings.
