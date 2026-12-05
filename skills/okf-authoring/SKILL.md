---
name: okf-authoring
description: Author and validate OKF v0.3 Markdown (frontmatter, sources, footnotes, reserved index/log, canon quarantine). Use when writing or editing knowledge files, schemas-as-docs, or creative bibles.
---

# OKF v0.3 authoring

Write knowledge as Markdown files in a bundle (default `knowledge/`). Each document is a retrieval chunk source: YAML frontmatter for filters, `#` headings for chunks, and standard Markdown links for edges.

## Frontmatter

```yaml
---
type: <ConceptType>           # required (Character, Beat, Event, Ontology, Schema, SKOSConcept, …)
title: <Human-readable title>
description: <One-line summary for index and retrieval snippets>
tags: [<domain>, <topic>]
status: draft | stable | deprecated
# superseded_by: path/to/replacement.md   # required when status is deprecated
# stale_after: "YYYY-MM-DD"               # RFC-3339 date or date-time
generated: false
verified: true
sources:
  - id: <stable-key>
    title: <Source label>
    url: <URL or bundle-relative path>
---
```

Preserve unknown keys (prefer `x-*`). Prefer `property graphs / YAML / OKF` over heavy OWL.

## Body conventions

- Each `# Heading` is a semantic chunk. Keep sections focused.
- Use `# Schema` for field specs, `# Examples` for instances, `# Computation` for sanctioned derivations.
- Per-claim provenance: `[^source-id]` footnotes that match `sources[].id`.
- Link with standard Markdown (`[label](./other.md)`). The surrounding sentence names the predicate. **Never use `[[wikilinks]]`.**
- Unresolved Markdown links are an intentional backlog of unwritten concepts (warnings, not errors).
- Reserved files in every bundle: `index.md` (`okf_version: "0.3"`) and `log.md` (append-only history).

## Canon quarantine

- `knowledge/_canon/` — locked. `status: stable` and `verified`. No silent edits from brainstorms.
- `knowledge/_drafts/` — exploratory. `status: draft` only.
- Promotion is explicit: move or copy the document, switch status, update `index.md` and `log.md`, and record it in the session log.

## Validate

```bash
python3 .claude/scripts/validate_okf.py
python3 .claude/scripts/validate_okf.py --json
```

Closed-world: missing `type` or `status`, `deprecated` without `superseded_by`, bad dates, unresolved footnotes, and wikilinks are errors. Broken Markdown links are warnings (stubs).
