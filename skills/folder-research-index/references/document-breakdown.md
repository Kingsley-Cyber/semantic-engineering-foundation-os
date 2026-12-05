# Document breakdown (mode `document`, phase 3): read one document, understand it, make it executable

Works on any research document in any field and any language: paper, thesis, report, standard, specification, patent, manual, book chapter, slide deck, web page, dataset card, transcript. Nothing here assumes a subject. Project-specific use comes only through the optional **lens** (a question the reader brings), and everything the lens produces is labelled as interpretation.

The breakdown answers six questions, in this order, and never mixes them:

| layer | question | text kind (law 4) |
|---|---|---|
| L0 Identity | What is this document, exactly, and can I prove it is unchanged? | extracted |
| L1 Structure | How is it organised, and where is each part in the text layer? | extracted |
| L2 Faithful content | What does it say, section by section? | digest / transcribed |
| L3 Extraction | What are its definitions, claims, quantities, methods, figures and references? | digest, each item with a locator |
| L4 Verification | What did I check, what disagrees inside the document, what is absent, what is uncertain? | verified / `[reader note]` |
| L5 Insight | What does it let a reader do, not do, and decide; what should be built or tested next? | interpretation, always labelled |
| L6 Executable takeaways and records | Which parts become code, schemas, lookups or checks, and which become records? | artifacts with proofs |

L0–L4 are the source's voice. L5–L6 are the reader's. A breakdown that mixes them is wrong even when every sentence is true.

## 1. Procedure (one document)

1. **Preserve** (phase 2): hash the original, extract the text layer (`scripts/extract_text.py`, byte-reproducible, page map, OCR sidecars). For `.md/.txt/.html` sources, `scripts/breakdown_scaffold.py` makes a text layer copy with stable line numbers.
2. **Scaffold:** `python3 scripts/breakdown_scaffold.py <source> <out.md> --textlayer <txt> [--printed-offset N] [--lens "<question>"]`. It fills L0, proposes L1 from detected headings with line ranges, and lists candidates for L3 (captions, definitions, quantities with units, equations, reference list span). Candidates are hints, never content: an agent confirms each against the page.
3. **Read the whole document**, the text layer and the page images for every figure, table, equation and listing the scaffold flags. Fix the heading map to the document's real structure.
4. **Fill L2** section by section: faithful summary, or full translation when the document is short or not in the reader's language. Verbatim for definitions that matter, tables, schemas, grammars, code, equations (quotes ≤ 25 words otherwise).
5. **Fill L3** as tables, every row with a locator (`<textlayer>:<a>-<b>` + printed page).
6. **Fill L4:** grep-verify every "does not cover"; list internal disagreements (prose vs figures, prose vs schema, abstract vs body, numbers that do not add up); re-run any arithmetic with a script; mark uncertain readings with the alternative.
7. **Fill L5** only after L0–L4 are complete. Every L5 line starts with its type: `[insight]`, `[limit]`, `[implication for <lens>]`, `[open question]`, `[next read]`.
8. **Fill L6:** each executable takeaway names its artifact path and its proof command; build the cheap ones now (a formula as a script, a vocabulary as JSON, a schema as a validator, a rule as a check with a negative test). Write records (template §source, passages from `scripts/passages.py`, `claim`, `concept`, `figure`, edges).
9. **Check:** `python3 scripts/breakdown_check.py <out.md> --textdir <dir> [--level digest|full]`. Then `scripts/passages.py` and `scripts/records.py check`.

Many documents: one subagent per document, all given the same breakdown template, the same lens, and the instruction "work only from this source".

## 2. The breakdown file (research/<author-year-slug>.md)

```
---                                   (front matter: L0)
title / title_en, authors, year, version_or_edition, venue_or_publisher, doc_type,
languages, pages (pdf) + printed range + offset, source_path, sha256, text_layer,
usage, lens (or none), breakdown_date, breakdown_by "<agent> (not peer reviewed)",
coverage (complete | partial: what was skipped), notes
---
# <title>
## Read this first                    6–10 plain lines: what it is, what it claims, what it does not do
## Structure map                      L1: table heading → Source range → printed pages
## <the document's own sections>      L2: one ## per chapter/section, its numbering; each starts with
                                       Source: <textlayer>:<a>-<b> · printed p. N
## Definitions and vocabulary         L3: term · definition (verbatim if short) · locator
## Claims                             L3: id · claim · kind · evidence the document gives · locator
## Quantities, parameters, units      L3: name · value · unit · conditions · locator
## Methods and algorithms             L3: name · inputs · steps · outputs · assumptions · locator
## Figures, tables, equations         L3: id · what it shows (after reading the page) · locator · transcription status
## References that matter             L3: the cited works the argument rests on, with why
## Verification                       L4: checks run (with commands), internal disagreements, arithmetic re-checks
## What this document does not cover  L4: each absence with the grep that proved it
## Insight                            L5: typed lines ([insight] [limit] [implication for <lens>] [open question] [next read])
## Executable takeaways               L6: takeaway · artifact path · kind (script/schema/lookup/check/record) · proof · built?
## Index of terms                     alphabetical, term → locator
## Breakdown notes                    garbled pages, OCR, uncertain readings with alternatives, omissions
```

Claim kinds (L3): `definition` · `design` (a choice the authors made for their system, stated as a decision) · `empirical_result` (measured; give n, setting) · `method` · `assertion` (stated without evidence in the document) · `limitation` (the authors' own) · `future_work`. The document's confidence is quoted, never upgraded.

## 3. Rules

| # | rule |
|---|---|
| B1 | Locator or it did not happen: every L2 heading, every L3 row, every L4 check points at text-layer lines and a printed page. |
| B2 | Read the page image before describing any figure, table, equation or listing; transcribe code, schemas and grammars verbatim and say "transcribed from figure, p. N". |
| B3 | The document's voice and the reader's voice never share a line. L5 lines carry their type tag. |
| B4 | Absences are proven, not assumed: name the grep (keywords in every language the document uses). |
| B5 | Internal disagreements are data (law 10): report both sides with locators; do not resolve them silently. |
| B6 | Numbers are re-derived when they can be: write the script, quote its output, say if it differs. |
| B7 | Executable takeaways must be cheap to prove: each has a proof command; anything not built says `not built` and why. |
| B8 | A previous reader's verdict about the document (another agent, a review, an abstract) is a claim to re-check (law 10), not a fact. |
| B9 | Translate in full when the document is short or the reader cannot read its language; mark every uncertain reading `[translation note: …]` with the alternative. |
| B10 | The lens never edits L0–L4. If the lens question is not answered by the document, L5 says so. |
| B11 | One number, one value: a count or quantity that appears in more than one section (L3 tables, Verification, notes) is derived once, by a script where possible, and every mention agrees. |
| B12 | Absence greps are commands, not descriptions: write them as a backticked command run from the text-layer folder (e.g. `` `grep -c -i -w 'camera' doc.txt` ``) with the hit count beside it; `breakdown_check.py --rerun-greps` re-runs them. Use word boundaries: substrings give false hits. |
| B13 | Content that exists only in a figure (code, XML, a schema listing) is cited by its caption line plus `(transcribed from figure, p. N)`; that satisfies B1. |
| B14 | Verbatim blocks required by B2 (schemas, grammars, code, equations, tables) are exempt from the 25-word quote limit. In Markdown tables, escape a literal pipe as `\|`. |

## 4. Subagent prompt (copy, fill the angle brackets)

"Break down ONE document using `references/document-breakdown.md` (layers L0–L6, rules B1–B10). Work only from this source; do not import outside knowledge. SOURCE: <path>, text layer <txt> (cite as `<file>:<line>` + printed page; printed = PDF − <offset>). Start from the scaffold at <out.md> (made by breakdown_scaffold.py); its candidates are hints to confirm, not content. Read the page image before describing any figure, table, equation or listing. LENS (for L5 only, labelled): <question or 'none'>. OUTPUT: <out.md>; do not modify other files; do not commit. Run `python3 scripts/breakdown_check.py <out.md> --textdir <dir> --level full --rerun-greps --run-proofs <takeaway-dir>` until it passes. REPORT: path, word count, check result, pages viewed as images, uncertainties, executable takeaways built vs not built."

## 5. Proof

- `breakdown_check.py --level full --rerun-greps --run-proofs <dir>` passes: required sections present, every heading has a resolving `Source:` line, every L3 table row has a locator, every L5 line is typed, no `TODO(agent)` left, every absence grep re-runs to its stated count, every takeaway proof command exits as stated.
- The checker cannot judge whether a locator points at the right passage or whether numbers agree across sections (B11): read the risky ones by eye.
- `passages.py` resolves every range; `records.py check --strict` passes for the records written.
- Each built executable takeaway's proof command exits 0 (and its check has a negative test, video-prompts R15 / law 7).

Worked example (one project's use, for illustration only): the four movement-notation sources of `laban-notational-xml` were digested this way (L0–L4); their executable takeaways became DTD validators, a derived vocabulary JSON, grammars with checkers and a page-map script.
