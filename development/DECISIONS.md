# Decisions

Append-only. `accepted` = the owner decided. `assistant` = made by an agent to keep work moving;
reversible, and open to owner override. Open questions live in `PLAN.md` §11 until decided.

| ID | Date | Status | Decision | Source | Rationale / notes |
|---|---|---|---|---|---|
| D-001 | 2026-12-04 | accepted | The project is named **Semantic Engineering Foundation OS**. It replaces "skill-os" (S3) and "agent-ready-foundation" (S4). | S4 owner note | Short name SEF-OS, slug and CLI name `sef` are still proposals (OD-1). |
| D-002 | 2026-12-04 | accepted | This repo's plan is where the ideas are documented; more ideas will follow. | S4 owner note: "ensure you document this in the plan of the repo." | Intake process in `PLAN.md` §12. |
| D-003 | 2026-12-04 | assistant | Inputs are stored verbatim in `sources/` with SHA-256 hashes and are never edited. | — | Source-authority principle (`PLAN.md` §3). Copied by script from the session transcript, not retyped. |
| D-004 | 2026-12-04 | assistant | Repo created locally at `~/Documents/semantic-engineering-foundation-os` with `git init`. No commit, no GitHub remote. | — | Commits and remote repos need the owner's word (OD-2, OD-10). |
| D-005 | 2026-12-04 | accepted | Make the first local commit of this repo (plan v0.1.0). | Owner: "Yes, commit it" | One commit only; no remote, no push. Author identity reused from the owner's existing repos via `git -c`, no git config changed. |
| D-006 | 2026-12-04 | accepted | Commit plan v0.2.0 locally (adds S5, ideas I-020…I-031). | Owner: "Yes, commit v0.2.0" | Local only; no remote, no push. Same author identity via `git -c`. |
| D-007 | 2026-12-04 | accepted | Commit plan v0.3.0 and v0.4.0 locally (adds S6–S8, `prompts/`, ideas I-032…I-062). | Owner: "Yes, commit both" (said in the fork session, then "unfork" here) | Local only; no remote, no push. Same author identity via `git -c`. The fork made no file changes. |
| D-008 | 2026-12-04 | accepted | Commit plan v0.5.0 and v0.6.0 locally (adds `architecture/`, `tools/`, S9, ideas I-063…I-072). | Owner: "Yes, commit both" | Local only; no remote, no push. Same author identity via `git -c`. One commit for both versions, as in D-007: the two versions share files and cannot be split cleanly. |
