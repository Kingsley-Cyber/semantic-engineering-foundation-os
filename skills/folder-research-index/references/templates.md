# Templates

## §source (records/source/<id>.md)
```record
id: src.<slug>
type: source
schema_version: 1
name: <title>
claim_type: source_direct
refs: []
author: <authors>
year: <year>
path: <relative path to the original>
sha256: <hex>
usage: <licence or restriction, e.g. private research copy, do not redistribute>
summary: <venue, pages, language; printed page = PDF page − N>
```

## §digest (research/<author-year-slug>.md) — one per source

Superseded in v1.7 by the **document breakdown** (`references/document-breakdown.md`); a digest is breakdown levels L0–L4 and is checked with `breakdown_check.py --level digest`. The list below stays for digests written before v1.7.

1. Front matter: title (original + English), authors, year, venue, printed_pages, languages, pdf, text_layer, digest_date, digest_by "<agent> (session digest; not peer reviewed)", coverage, notes.
2. `# ` title, then "Read this first": 6–10 plain-English lines (proposes, solves, does not do).
3. `## ` per chapter/section in the source's order and numbering; `### ` / `#### ` below. Non-English headings: original then English.
4. Under every heading: `Source: <textlayer>:<first>-<last> · printed p. <x>[-<y>]`.
5. Faithful summary (or full translation when short); definitions as bullets; defining tables, schemas, DTDs, code, XML verbatim; figures described only after reading the page image; quotes ≤ 25 words, ≤ 1 per section.
6. End sections: `## Index of terms` · `## What this document does not cover` (each absence grep-verified; state the grep) · `## Digest notes` (garbled pages, uncertain readings with alternatives, omissions).
7. Markers: `[reader note]`, `[translation note: …]`, `(transcribed from figure, printed p. N)`.

Subagent prompt skeleton: "Write a faithful hierarchical English digest of ONE source. Work only from the source. SOURCE: <pdf>, <text layer> (cite as `<file>:<line>` + printed page). Figures are not in the text layer: open the PDF page before describing. OUTPUT: <path>; do not modify other files; do not commit. STRUCTURE: §digest above. RULES: fidelity over polish; never add claims; do not render or evaluate. REPORT: path, wc -w, heading count, pages opened, uncertainties."

## §decision (records/decision/<id>.md)
```record
id: dec.<nnn>-<slug>
type: decision
schema_version: 1
name: <short>
claim_type: project_decision
refs: [<record ids or passages that motivated it>]
question: <what had to be decided>
choice: <what was chosen>
alternatives: [<a> | <b>]
rationale: <why, one line>
consequences: <what it changes or forbids>
authority: <user name | agent (provisional)>
date: <YYYY-MM-DD>
```

## §experiment (experiments/<id>/manifest.md + records/experiment/<id>.md)
```record
id: exp.<slug>
type: experiment
schema_version: 1
name: <short>
claim_type: observation
refs: [<prompt or artifact record ids>]
artifact: <relative path of the frozen input>
artifact_sha256: <hex>
changed_variable: <what differs from the control>
bundled: <yes | no>
observations: <verbatim from the observer>
unknowns: [<model> | <platform> | <n> | <settings>]
authority: <who observed>
status_efficacy: <reported_good | reported_poor | unknown>
```
Never fill unknowns with guesses. Never score what the observer did not score.

## §finding with attribution (also for merging two audits or two agents' outputs) (docs/findings/<slug>.md)
Table columns: `topic · documented originally (by whom, where) · added later (by whom) · re-verified now (script or passage) · status`. Then: accepted claims, rejected claims (with reason), open gaps. Every arithmetic claim names the script that reproduces it.

## §findings-doc (docs/findings/<topic>.md) — dedicated findings for follow-on research (V15)

Sections, in this order:

1. **BLUF:** five plain lines.
2. **Evidence base:** one row per render or run. Columns: id · prompt file + sha256 · output file + sha256 · model · date · owner's words verbatim · n · seed status.
3. **Findings** with stable ids, grouped by question. Each gives:
   - statement;
   - evidence (`file:line`);
   - evidence type (owner report / agent reading / checker result / hypothesis);
   - strength (n, model, confounds);
   - counter-evidence;
   - status (RAW / DEVELOPING / TESTED);
   - what would change it;
   - next test.
4. **Revised and contradicted claims:** earlier claim → now → date → evidence.
5. **Current recipe:** each rule with what supports it.
6. **Open questions:** each with its prompt files, built?, the number of renders, and the decision rule. No test is authorized to render; each ends at "prompts ready".
7. **Glossary.**

Proof: a script resolves every `path:line` citation to a non-empty line; the risky ones are read by eye. One claim record per finding, with refs computed from the finding headings, so edits that shift lines do not break the records.

## §handoff (HANDOFF.md)
1. Contract (checkable statements, each ✓/✗ with its proof command).
2. Status in five lines.
3. Where things are (link to INDEX.md).
4. Open loops (id, question, owner, what unblocks it).
5. Decisions waiting on the user.
6. Next three actions, exact.
7. Reproduce: the one command and what it checks.

## §representation (docs/representations/<id>.md + records/representation/<id>.md) — "if you invented the language"
1. **Identity:** name, version, kind (`published · repaired · profile · derived · house_format · extension · input`), who defined it, primary source passages.
2. **Purpose:** what it is for, in one paragraph; what question it answers.
3. **Grammar / schema:** the file (DTD, XSD, JSON Schema, EBNF, line grammar) and its path; for a published schema, the pristine copy byte-identical to the source; repaired/profile versions beside it with a change list (each change: why, passage).
4. **Vocabulary:** table `term · kind (element/attribute/symbol/keyword/value) · allowed values · meaning · passage`.
5. **Semantics:** what each construct means, units, frames, defaults, ordering, time model.
6. **Cannot say:** each gap grep- or passage-verified; the extension slot that carries it, if any.
7. **Extension mechanism:** namespace or prefix, how extensions are labelled, what makes a document still valid against the unmodified schema.
8. **Validation:** exact command, validator version, what passes and what fails (with a failing example).
9. **Minimal valid example** plus one realistic example, both checked.
10. **Known defects and disagreements:** published defects preserved as printed; disagreements between sources or between the spec and its own examples.

## §output (docs/outputs/<family>.md + records/output_spec/<id>.md) — prompts, templates, generated text
1. **Family and purpose.** 2. **Fixed parts** (verbatim, and why they are fixed). 3. **Variable part** (what changes per variant, from which representation). 4. **Legend or reading instructions** given to the consumer model. 5. **What is stripped or kept** per variant, with reason. 6. **Lean vs full** (tier, what is dropped). 7. **Sizes** against each target's documented limit (cite the target profile; `unknown` if none). 8. **Build:** generator script and command; byte-identical regeneration. 9. **Comparison design:** control, the one changed variable per variant, what would count as a difference, run order. 10. **Results:** link experiment records only; no scores here.

## §projection (docs/projections/<from>-to-<to>.md) — preservation / loss audit
1. **Contract:** required constraints that must survive (numbered).
2. **Field table:** rows = source fields, columns = target representations, cells = `N` native · `I` disclosed interpretation · `X` labelled extension · `W` weakened · `L` lost · `–` outside domain.
3. **Required-constraint checks:** each constraint × representation, pass/fail, with the element or line that carries it.
4. **Dossier per W/L cell:** passage, the uncertainty, the route (native syntax / disclosed interpretation / extension), and whether a better route exists.
5. **Generator rules:** each mapping with its code line (`file:line`) and code.
6. **Proof:** regeneration diff, validator runs, check script output.

## §trace (records/trace/<id>.md)
```record
id: trace.<yyyy-mm-dd>-<slug>
type: trace
schema_version: 1
name: <short>
claim_type: trace
refs: []
session: <session id, chat name, or transcript path>
date: <YYYY-MM-DD>
quote: <verbatim, one line; split long traces into several records>
authority: <who said it: user | agent name>
```
A trace is evidence of what was said, not of what is true. Promote to `project_decision` only when the user confirms.

## §render-experiment (experiments/<id>/manifest.md) — a render of an AI video prompt (extends §experiment)
Manifest table rows: `artifact` (the exact rendered prompt, byte-identical copy) · `artifact_sha256` · `control` (the previous best render) · `changed variable` (or `bundled: N changes`, link the change log) · `observation (verbatim)` · `observer` (+ date) · `agent reading (interpretation, not the owner's score)` · `unknowns` (model · endpoint · seed · n · which frame came from which prompt) · `scores` (`none recorded` unless the owner scored). Close with: "Because N changes are bundled, the result cannot be credited to any single change" when bundled. Freeze before building the next variant.

## §checker (tools/<name>_check.py) — mechanics / physics checker for motion prompts
Docstring lists every declared convention and every constant (rig lengths, tolerances: floor, wall, reach, slide, body gap). Statuses: `PASS · FAIL · UNDER` (a contact depends on a value the prompt leaves free) `· WARN` (stylised or an owner decision; never silently "fixed") `· INFO` (a derived value). Prints the rig and tolerances at the top and a summary line last; `--all` prints PASS lines (needed for citations); `--json` for machines; exit 1 on FAIL. Run it on the owner's original first and log the result: that log is the defect list.

## §resolver (prompts/<family>/build_<name>.py) — numbers fixed by rules
Docstring: numbered rules (M1…), each one line, in the order applied. Every change goes through one logger: `rule · t · field · before · after · why`. Outputs: the prompt, a `fixes_*.md` table generated from the log, the checker log (`--all`). Final assertions: parses, preface and untouched blocks unchanged, checker 0 FAIL / 0 UNDER. Rebuild twice and compare hashes. Then **review the rebuilt geometry** (positions of heads, hands, feet; spacing; heights): a green checker can still hide a collapsed or absurd pose. Add a check for each such finding and rebuild.

## §one-change (prompts/<family>/build_<base>_<change>.py) — next render variant
```python
SRC, OUT = "<best rendered prompt>.txt", "<best>_<change>.txt"
EDITS = [("<exact old text>", "<exact new text>")]       # one concept, as few lines as possible
src = open(SRC).read(); out = src
for old, new in EDITS:
    assert out.count(old) == 1; out = out.replace(old, new)
open(OUT, "w").write(out)
changed = [i for i, (a, b) in enumerate(zip(src.split("\n"), out.split("\n"))) if a != b]
assert len(changed) == <N>                                # exactly the declared lines differ
# then: re-run the format check and the mechanics check on OUT; both must still pass
```
Pair it with a decision record: the hypothesis (what the change should fix), and what the owner should look for in the render.

## §video-manual (docs/outputs/<family>-manual.md) — authoring manual for other models
Self-contained, so one file can be handed to a new session or a weaker model. Parts, in order:
1. **The idea in one page:** the two audiences (words for the render model, numbers for tools), layers, the "words = numbers" rule, no compression.
2. **Laws** with the evidence for each (renders, checker results, owner decisions).
3. **Anatomy:**
   - file layout and the preface pattern;
   - blocks in order with sizes;
   - field reference: type, units, allowed values, example;
   - exact contact, state and event vocabulary, with the physical requirement of each;
   - the rules string clause by clause.
4. **Conventions and math:**
   - frame picture;
   - rotation basics and composition;
   - **lookup tables** (angle → value);
   - per-joint sign table and the frame subtleties (e.g. limb frames vs world);
   - mirroring rule;
   - precomputed values for named manoeuvres;
   - rig;
   - height, reach and two-link formulas;
   - prop flight formulas;
   - the opponent's geometry;
   - body-physics thresholds.

   Every formula is verified by script against the checker's rebuild.
5. **Procedure** (numbered, from inputs to the render protocol).
6. **Error → fix table:** every checker message, its cause and its fix.
7. **Template** with placeholders, aligned with the schema.
8. **Key-by-key walkthrough of the best prompt**: what each key shows and why its numbers are what they are (from the decoder).
9. **Hand checklist** for models without tools.
10. **Dependencies:** a graph, plus a table "if you change X, re-derive Y because Z", plus the tool chain.
11. **Findings**, each typed observed / derived / hypothesis with evidence.
12. **Schema updates** from the owner's original, with validation results.
13. **The gold prompt verbatim** (assert byte-identity with the file), plus the next variant's diff, plus "what not to copy blindly" (open owner calls).
14. **Lean form** (if the owner asked): what may be dropped, what never, and the equivalence proof.
15. **Test of the manual** (§manual-test).
16. **Reproduce** commands.

## §manual-test (docs/outputs/manual-test/README.md + claim record)
Run: a subagent on a **weaker model** (e.g. Haiku), allowed to read **only the manual** and write one output file, no commands, all math by hand. Give it a **new choreography that differs from the gold prompt** (mirrored manoeuvres, other limbs, other strikes) and ask it to list what it found unclear and what it guessed. Then:
1. Copy its file unchanged into `manual-test/`.
2. Run the format check, the mechanics check (`--all`) and the decoder; log all three.
3. Record a table: model · allowed · task · output (+ sha) · schema result · mechanics summary · what was exercised.
4. List its unclear points, each with the manual part that now answers it.
5. Write a `claim` record (`observation`, authority = the agent that ran it).

If a checker flags something the manual's wording allowed, fix the checker or the manual, and say which.
