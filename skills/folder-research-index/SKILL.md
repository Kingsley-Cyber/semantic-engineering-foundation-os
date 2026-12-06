---
name: folder-research-index
description: Break down any single research document, or turn any working folder (research PDFs and papers, specs and schemas, notations or invented formats, prior work products, prompt libraries including AI video-generation prompts, experiment and render outputs, conversation traces) into a reproducible, graph-seedable foundation. Inventories and hashes every file, extracts text with stable passage IDs (printed vs PDF page kept apart, OCR sidecars, figure crops), breaks each document down in seven layers (identity, structure, faithful content, extracted definitions/claims/quantities/methods/figures, verification, typed insight for an optional lens question, executable takeaways with proofs) in any field or language, specifies every representation or format like a language (grammar, vocabulary, semantics, limits, validator), audits what each projection preserves or loses, documents how outputs and prompts were built and decided (for AI video prompts: a format schema, a mechanics checker, a numbers-to-words decoder, frozen renders, one-change variants, and an authoring manual proven by a weaker model), freezes experiments, decomposes knowledge into strict typed records with claims traced to passages, compiles a graph as a derived snapshot, verifies every reference, and leaves one INDEX plus a HANDOFF. Use when the user asks to break down, read, summarise, digest or get insight from a research document (paper, thesis, report, standard, spec, manual, any language), or to index, document, organize, audit, make reproducible, hand off, or seed a graph or concept cards from a folder or project, or says "document everything so another session can continue". Trigger: /folder-research-index.
---

# folder-research-index (v1.7)

Index broadly, claim narrowly, keep every claim attached to its passage. The folder's existing owners and structure win; this skill fills gaps and never builds a competing architecture.

## 0. Laws (do not bend)

1. **Sources are immutable.** Never edit, rename, re-encode or "fix" an original. Hash it (SHA-256); record identity, author, date/version, location, usage restriction.
2. **Reuse the owner.** Inspect first. Extend an existing index, schema, template, audit or repo. Two structures for one job is a defect: report overlaps, pick one owner per job, ask the user only when owners genuinely conflict.
3. **One source of truth per artifact; copies are generated.** Every copy (an installed skill, a vendored script, a mirrored doc) is listed in `COPIES.json` and verified against its source by `snapshot.py verify`. Never hand-edit a copy.
4. **Four kinds of text, never mixed:** extracted (text layer / OCR sidecar), transcribed (read from the page image, marked), digest (summary or translation, marked), interpretation (`[reader note]`). Uncertain characters are marked, never guessed.
5. **Six kinds of claim, typed on every record:** `source_direct` · `source_derived` · `project_decision` (name who) · `hypothesis` · `observation` (name who observed) · `trace` (from a conversation or log; name the session and date; quote, do not paraphrase numbers).
6. **Four separate statuses:** source support · admission (RAW → DEVELOPING → TESTED → CANON) · implementation (none · documented · generated · validated) · observed efficacy (unknown · reported_good · reported_poor · not_tested). A good result never promotes the other three.
7. **Four kinds of validity, never conflated:** mathematical, schema (name the validator and the schema version), semantic (represented meaning consistent), observed quality. A success does not prove each ingredient caused it.
8. **Published syntax and defects are preserved.** Published, repaired, profile, derived and house formats are separate files with separate names; none is called native or standard-compliant unless a validator says so on disk.
9. **Adaptations are separate records.** A concept or construct changed to make something work gets its own record with `adapts`, `change`, `reason`, `loss`; the original is never overwritten, and the adaptation is never typed `source_direct` or coded `N`.
10. **Disagreement is data.** When sources, audits or agents disagree, keep both with `rank` / `disputed_by` / `supersedes`; never silently pick one.
11. **Derived artifacts are not truth.** Indexes, graphs, inventories, passage maps and digests are rebuilt; `SNAPSHOT.json` ties them to the hashes of what built them and the tool versions used.
12. **No invented numbers.** No scores, sample sizes, thresholds or confidences nobody measured or stated.
13. **No external action without authorization:** no renders, generation spend, publishing, pushing, or promotion into another store.

## 1. Pick the mode (phases that apply)

| mode | when | phases |
|---|---|---|
| **document** | one research document (any field, any language, any format) to read, understand and turn into insight and executable takeaways | 2, **3** (`references/document-breakdown.md`), 6 (its records) |
| **sources** | papers, books, PDFs, specs to understand | 1, 2, 3, 6–9 |
| **representations** | notations, schemas, file formats, DSLs, invented languages, conversions between them | 1, 2, 3, **4**, **5**, 6–9 |
| **outputs** | prompt libraries, templates, generators, renders, experiment runs | 1, 4 (output specs), **5b**, 6–9 |
| **video prompts** | prompts for any generative video or motion model, for any subject (motion/choreography specs, fights, dance, sports, product, UGC), and the owner's render reports; domain-agnostic, with project examples labelled | 1, 4 (format + output specs), 5b, **5c**, 6–9 |
| **handoff** | a project another session or engineer must resume | 1, 5b (decisions), 8, 9 |
| **full** | the folder mixes all of the above | 1–9 |

Modes combine. State the mode and the acceptance contract before changing anything.

## 2. Procedure

Read `references/layout.md` before phase 2, `references/record-format.md` before phase 6, `references/templates.md` when a phase names a template.

| phase | do | proof (must pass) |
|---|---|---|
| **1 Inspect + contract** | `scripts/inventory.py <root>` → `INVENTORY.md`. Read existing READMEs, AGENTS, indexes, templates. List owners, overlaps, copies. Write the **smallest acceptance contract** (checkable statements) at the top of `HANDOFF.md`. | every file inventoried; every overlap has one owner; copies listed in `COPIES.json` |
| **2 Preserve sources** | source record per original (template §source). `scripts/extract_text.py <pdf> <dir> --printed-offset N` → byte-reproducible text layer + page map + OCR sidecars for empty pages. `scripts/figures.py` crops every consequential figure, table, equation or schema listing to PNG with a figure record. | every source hashed; every page has text, an OCR sidecar, or a transcription note |
| **3 Break down** | one breakdown per document (`references/document-breakdown.md`: layers L0–L6, rules B1–B10), one subagent per document. `scripts/breakdown_scaffold.py <source> <out.md> --textlayer <txt> [--printed-offset N] [--lens "<question>"]` pre-fills identity, a structure map with line ranges and candidate lists; the agent confirms every item against the page. Every heading carries `Source: <file>:<a>-<b> · printed p. N`; finer passages use `Passage: <file>:<a>-<b> <label>`. A plain digest is levels L0–L4 (`--level digest`). | `scripts/breakdown_check.py <out.md> --textdir <dir> --level full` (or `digest`) passes; `scripts/passages.py <dir> <textdir>` → every range resolves |
| **4 Specify representations** | one **representation spec** per notation, schema, format or invented language (template §representation): purpose, kind (published · repaired · profile · derived · house_format · extension · input), grammar/schema file, vocabulary with passages, construct semantics, what it cannot say, extension slots, validator + version, minimal valid example, known defects. For outputs: one **output spec** per prompt/template family (template §output). | each spec's example passes its declared validator; published schemas byte-identical to the source |
| **5 Audit projections** | for each conversion A → B: **projection audit** (template §projection): field × representation table with codes N/I/X/W/L/–, required-constraint checks, a dossier for every W/L cell (passage, uncertainty, route: native / disclosed interpretation / extension). Regenerate every generated artifact and diff. | regeneration byte-identical; every W/L cell has a dossier; every required constraint has a row |
| **5b Decisions + experiments** | decision records (rationale, alternatives, authority, consequences). Freeze each experiment (template §experiment): artifact + hash, control, the one changed variable (or `bundled: yes`), target profile (model, endpoint, limits) or `unknown`, observations verbatim, unknowns. Re-run every arithmetic claim with a script under `tools/` before recording it. | every arithmetic claim names its script; no experiment has a guessed field |
| **5c Video prompts** | Read `references/video-prompts.md` and produce the documents V1–V15 listed below the table. No renders and no compression without the owner. | the format check and the mechanics check pass on the best prompt (or each failure is an open owner decision); every variant differs from its base by exactly the declared lines; the manual's gold prompt is byte-identical; the weaker model's prompt passes both checks |
| **6 Records** | macro → domain → subdivision → concept, never conflating headings, theories, representations, measurements, output formats. Strict records (`references/record-format.md`); edges carry `authority`, `activation_if`, `scope` where they constrain routing. Reusable knowledge apart from scene/experiment state. | `scripts/records.py check <records> --strict` passes (fields, vocabularies, refs, endpoints, integrity cycles reported, orphans and claim-less concepts flagged) |
| **7 Graph** | `scripts/records.py build <records> <out>` → `graph.json` + `graph.html`. | two builds byte-identical |
| **8 Index, snapshot, handoff** | `INDEX.md` linking every area. `HANDOFF.md` (template §handoff). `scripts/lint_refs.py <root>` over all Markdown. `scripts/snapshot.py write <root>` → `SNAPSHOT.json` (hashes of records, passages, generated artifacts, copies; tool versions). | lint passes; `snapshot.py verify <root>` passes (copies equal sources, generated artifacts unchanged) |
| **9 Report** | contract (✓/✗ with proof), changes, observable proof, rejected scope, remaining gaps. | — |

Phase 5c documents (AI video prompts; templates in `references/templates.md`):

1. **V1** format spec: schema + lint rules + declared conventions.
2. **V2** output spec for the prompt family.
3. **V3** mechanics checker on a declared rig.
4. **V4** numbers→words decoder.
5. **V5** rule-based resolver with a change log; then review the rebuilt geometry, not only the green checks.
6. **V6** every render frozen with the owner's verbatim report (§render-experiment).
7. **V7** the next render as one change on the best render (§one-change).
8. **V8** authoring manual for other models (§video-manual).
9. **V9** weaker-model test of the manual (§manual-test).
10. **V10** handoff items: next render instruction, open owner calls, draft-schema confirmation.
11. **V11** lean form, only when the owner asks: same information in fewer words, with the equivalence proven by checks.
12. **V12** layer master + exports, when the final prompt is assembled from several layers (e.g. quaternions, LabanXML, LMA, a prop compiler, presentation): one layer-pure master per layer that the others are generated from or checked against, with generated exports and a comparison tool (§9 of `references/video-prompts.md`).
13. **V13** render probes, when the question is "does the model read X": arms that separate the carriers, decision rules written before the renders, a mirrored-values control, an answer key, patterns compared across renders (§10).
14. **V14** canonical promotion, when the owner says a prompt works and should be canonical: a canonical folder of generated copies, a format checker with negative tests, a git pre-commit hook guarding it (§11).
15. **V15** findings document for follow-on research: evidence base, typed findings with status and next test, revised claims, recipe, staged open tests (templates §findings-doc).

Stop when the contract is met and proven.

## 3. When the folder already has work products

- A previous agent's verdicts ("unsupported", "validated", "not possible") are claims to re-check against sources; record both if they disagree (law 9).
- Two audits, indexes or templates of the same thing: diff, merge into the owner, keep the other as a pointer marked superseded. Delete nothing.
- Successful prompts or outputs are evidence: freeze (copy + hash) **before** changing their representation.
- A render report is evidence about the exact prompt that produced it:
  - freeze that prompt with the report verbatim (model, endpoint and seed, or `unknown`);
  - build the next variant as one change on that file;
  - never credit a bundled result to one change.
- Pasted conversation or memory traces become `trace` records with session and date; promote to `project_decision` only when the user confirms.
- A generated copy that drifted from its source: regenerate from the source; if the copy holds newer content, merge it into the source first and say so.

## 4. Files

```
references/layout.md         folder layout, created only where the folder lacks one
references/document-breakdown.md  read one document in any field: layers L0–L6, rules B1–B10, file layout, subagent prompt
references/record-format.md  strict record syntax v1.1, types, fields, closed vocabularies
references/templates.md      source, digest, representation, output, projection, decision, experiment,
                             finding (attribution), trace, handoff; render-experiment, checker, resolver,
                             one-change, video-manual, manual-test (AI video prompts)
references/video-prompts.md  AI video prompts: the documents V1–V15, declared conventions, rules R1–R15,
                             records, proof commands, common defects, worked example
scripts/inventory.py         walk + hash + classify → INVENTORY.md / inventory.json
scripts/extract_text.py      byte-reproducible pdftotext layer, page map, OCR sidecars
scripts/figures.py           crop a PDF page or region to PNG for a figure record
scripts/breakdown_scaffold.py  any source (.pdf/.txt/.md/.html) → breakdown skeleton: identity, structure map, candidates
scripts/breakdown_check.py   breakdown complete? Source lines resolve, L3 rows located, L5 typed, L6 proved
scripts/passages.py          harvest Source:/Passage: lines → passages.json; stable line-range ids
scripts/records.py           check [--strict] | build : records → graph.json + graph.html
scripts/lint_refs.py         every link, file:line (path-qualified when ambiguous) resolves; .lintignore for frozen evidence
scripts/snapshot.py          write | verify : hashes + tool versions + COPIES.json sync
```
Python ≥ 3.9 standard library. `pdftotext`/`pdfinfo`/`pdftoppm` (poppler) for PDFs; `tesseract` optional.
