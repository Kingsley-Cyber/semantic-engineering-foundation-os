# The work, as 5 Ws + How (so a fresh chat can repeat it)

## WHO
- **Owner (King):** supplied the four PDFs, the layered-motion-spec courtyard choreography and its eight checks, the instruction to re-check a previous agent's "unsupported" judgments against the PDFs, the frame decision (+X = performer's left), and the render results (lean LabanXML and MovementXML prompts rendered well). Owner decides which spec layer wins when they conflict; nothing here resolved that for him.
- **AI (this skill's author):** read the PDFs, transcribed the DTD and the schema, built the four representations from one mapping table, validated them, wrote the preservation table, built the prompts. Every judgment is cited or labelled interpretation.
- **Previous agent:** produced a withheld/unsupported list that was never found on disk, in Code transcripts, or as an artifact. Its items were re-derived field by field rather than inherited.

## WHAT
1. A field-by-field preservation/loss table: 30 spec fields × 4 representations, cell codes N / I / X / W / L / –.
2. An 8-check constraint table, machine-checked by `scripts/checks.py`.
3. Four representations of the same 10 s fight: LMA layer, Labanotation word score, LabanXML (pristine DTD-valid A and B documents + CPCS-profile documents), MovementXML (prose-vocabulary document).
4. Proofs: xmllint DTD validity, a transcribed XSD that rejects the thesis's own figures, a vocabulary checker, `validate_all.sh`.
5. Seven render prompts (P0–P4b) and a scoring sheet.
6. Dossiers for every field a previous agent could have withheld: source passage locator, uncertainty, route.

## WHEN (all 2026-10-06)
check built → citations verified against the text layers → handedness flipped to +X = left on owner instruction → render prompts built → owner reports P3b and P4b "turned out good" → this skill written.

## WHERE
- Sources: `~/Downloads/untitled folder/LABAN/*.pdf` (also `~/Downloads/LABAN/`).
- Work product: `~/Downloads/untitled folder/LABAN/notation_comparison/` (README, per-notation folders, `sources_text/` text layers for line citations, `render_prompts/`).
- Spec and findings of the parent project: `~/Downloads/LABAN/Movement_Variations/layered-motion-spec_1.skill` (+ session-findings files).
- This skill: `~/.claude/skills/laban-notation-languages/` (copies of scripts, DTD/XSD, examples, prompts).

## WHY (the reasons behind each decision)
- **Re-derive instead of inherit:** the owner said not to inherit "unsupported" judgments without checking evidence; the list was unavailable anyway.
- **One mapping table → all representations (`gen.py`):** so every preservation decision is checkable and regenerable, and a frame flip is one argument.
- **Cookbook labels instead of quaternion math:** the spec declares no bone axis or handedness; computing direction/level from the numbers would smuggle in an assumption. The author's labels are the intended reading; exact quats ride in `cpcs:keypose` so nothing is lost.
- **Claim validity only where a tool proves it:** LabanXML DTD validity via xmllint; MovementXML schema validity deliberately *not* claimed because the printed schema rejects the thesis's own figures; vocabulary conformance claimed instead.
- **Extensions namespaced and labelled:** `urn:cpcs:layered-motion-spec:1`. Native readers must never mistake them for the notation. A profile DTD exists because XML forbids redeclaring elements in an internal subset.
- **LMA kept out of Labanotation columns:** none of the PDFs covers LMA; mixing them would fake native support.
- **Prompts share preface and footer:** isolates the movement language as the variable.
- **Lean variants:** separate "the language hurt" from "the length hurt" (owner's specification-ceiling principle).
- **Prompts follow contact order for the cartwheel side:** scoring is visual; hands are visible, rotation signs are not.
- **No render claims:** the AI never rendered; results come from the owner and are logged with status.

## HOW (the repeatable procedure)
1. Put the spec (layered JSON, preface + one JSON block) somewhere; read `assets/courtyard_spec_verbatim.txt` for the shape.
2. Decide the frame handedness with the owner (or state the assumption). Run `python3 scripts/gen.py <spec.txt> <outdir> left|right`. It writes `labanxml/`, `movementxml/`, `labanotation/`, `lma/`, `shared/quantization_log.md`.
3. Copy the DTD/XSD from `assets/` into the output folders if gen.py did not (it writes the profile DTD; the pristine DTD and the XSD are copied).
4. Validate: `xmllint --noout --valid` for LabanXML (pristine must pass the unmodified DTD; profile passes only the profile DTD); `xmllint --noout` + `python3 scripts/vocab_check.py` for MovementXML; `python3 scripts/checks.py <outdir>` for the eight constraints. `scripts/validate_all.sh` runs all of it.
5. Fill the 30-row table with the codes; cite PDF passages by `sources_text/<file>.txt:line` + printed page (paraphrase, do not quote at length).
6. Write dossiers for every field that is W or L anywhere: locator, uncertainty, route (native / interpretation / extension).
7. Build prompts: `python3 scripts/build_prompts.py` next to the notation output (it expects `../labanxml`, `../movementxml`, `../shared`). Check sizes against documented target caps only (Runway seedance2 3,500; Cloudflare Seedance 2,000; BytePlus ≤ 1,000 English words recommended). The earlier "4,000 safe" and "14,000 Seedance" figures are unsourced and were never stated by the owner.
8. Hand the owner the run order and the scorecard; never run renders; log results in `findings-and-run-log.md` with a lifecycle status.
9. If the owner changes a decision (frame, which layer wins, a prop), change the argument or the mapping table, regenerate, re-validate, update the README and the run log. Do not hand-edit generated files.
