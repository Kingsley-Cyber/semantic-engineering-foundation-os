---
name: laban-notation-languages
description: "Teaches the four movement-notation languages from King's LABAN PDFs (LMA, Labanotation, LabanXML 2006, MovementXML 2006) and the proven workflow for rendering one choreography into all of them, checking what each can and cannot say, and writing language-specific video-model prompts. Use for any request that mentions Laban, Labanotation, Kinetography, LabanXML, MovementXML, Effort/Shape, Bartenieff, motion or movement notation, a 'notation comparison', 'preservation/loss table', or turning a layered-motion-spec JSON into a notation or a render prompt; also when checking whether a field is 'unsupported' in a notation. Holds concept cards, lookup tables (vocabulary, quaternion→direction/level, preservation codes, 8 checks), the 5W1H of the 2026-10-06 work, the prompt levels P0–P4b with their styling reasoning, scripts that regenerate and validate everything, and the run log (lean LabanXML/MovementXML prompts rendered well). Trigger: /laban-notation"
---

# laban-notation-languages

One fight, four languages. This skill makes a fresh chat behave as if it had read Hatol 2006, Nakamura & Hachimura 2006, the 2014 KAKENHI report and Kojima 2002, built the courtyard notation comparison, and written the render prompts. Read in this order, then act.

## 0. Read first (2 minutes)
1. `references/concept-card-lma.md`, `-labanotation.md`, `-labanxml.md`, `-movementxml.md` (what each language is, can say, cannot say, how it was used).
2. `references/workflow-5w1h.md` (who decided what and why; the repeatable procedure).
3. `references/findings-and-run-log.md` (current status, open loops, owner's render results).
Then open lookups on demand: `lookup-movementxml-vocabulary.md`, `lookup-movementxml-native-constructs.md`, `lookup-labanxml-dtd-and-conflicts.md`, `lookup-quaternion-to-direction-level.md`, `lookup-preservation-table-and-checks.md`, `prompt-levels.md`, `source-citations.md`.

## 1. Laws (do not bend)
- **Keep the four languages distinct.** LMA is quality words; none of the PDFs covers it, so it never appears as native in a Labanotation/LabanXML/MovementXML column. Labanotation is the symbol system; LabanXML encodes the *page*; MovementXML encodes the *meaning*.
- **Claim conformance only with a proof on disk.** LabanXML: `xmllint --noout --valid` against the unmodified 2006 DTD. MovementXML: never "schema-valid" (the printed schema rejects the thesis's own figures); say "well-formed + documented vocabulary" and run `scripts/vocab_check.py`.
- **Uncertain native syntax is not permission to weaken choreography.** If a notation cannot say a required constraint, carry it in a namespaced `cpcs:` extension (`urn:cpcs:layered-motion-spec:1`), label it as an extension, and record it as X in the table. Never drop or blur a required constraint silently.
- **Every W or L cell gets a dossier:** source locator (`sources_text/<file>.txt:line` + printed page), the uncertainty, and the route (native / disclosed interpretation / extension).
- **Interpretations are labelled.** Strike = momentary contact (double bow, `touch duration="0"`) + `accent 3` is an interpretation. Cookbook-label → degree reading is an interpretation. Tick = 0.05 s in LabanXML is a convention.
- **Do not inherit a previous agent's "unsupported" judgment.** Re-check against the PDFs; the lookups list what IS native (cartwheel, lift, coordinate, touch/carry, props, beat-type second, set-orientation with level).
- **Never render; never claim render improvement.** Renders cost the owner money; results come from the owner and are logged with lifecycle status.
- **Owner decisions are owner decisions.** Frame handedness (currently +X = performer's left) and which spec layer wins a conflict are his. State the assumption you ran under.

## 2. Procedure (what to do when asked)
| ask | do |
|---|---|
| "Is field F supported in notation N?" | Open the concept card for N and the vocabulary lookup; answer N / I / X / L with the thesis or DTD locator; if L, give the extension route. |
| "Render this spec into the notations" | `python3 scripts/gen.py <spec.txt> <outdir> left` (or `right`); copy `assets/labanxml-2006.dtd` and `assets/movementxml-appendixA.xsd` into the output; run `scripts/validate_all.sh`-style checks; write the 30-row table with the codes from `lookup-preservation-table-and-checks.md`; run `scripts/checks.py <outdir>`. |
| "Make prompts to render the languages" | `python3 scripts/build_prompts.py` next to the notation output; read `prompt-levels.md` for the styling rules (same preface + footer, language header + legend sentence, no Effort outside LMA, strikes as double bow + accent, lean = Tier 2); report sizes against the platform ceiling; hand over the run order and scorecard. |
| "Which is better / what did the renders show?" | Read the run log; report only what the owner reported, with n and model if given; name the open loops. |
| "Make a MovementXML for another prompt / choreography" | Do not reuse `scripts/gen.py` (it parses only the courtyard spec). Use the pattern in the repo `~/Downloads/untitled folder/laban-notational-xml/tools/build_lbn23adv_movementxml.py`: save the owner's prompt verbatim, parse its JSON, author an event table whose every row quotes the prompt's own words (asserted), generate lean and full, append to the prompt without changing it, run `tools/check_lbn23adv.py`-style consistency checks and negative tests. State the frame and every assumption. |
| "Flip handedness / change a decision" | Change the gen.py argument or the mapping table, regenerate, re-validate, update README and run log. Never hand-edit generated XML. |

## 3. Facts a fresh chat must not have to rediscover
- Four PDFs: Hatol 2006 MovementXML thesis (etd2344); Nakamura & Hachimura 2006 LabanXML paper with annex DTD (ncd09047); Nakamura 2014 KAKENHI report (LabanXML stayed a prototype; redesign "Labanotation XML"); Kojima et al. 2002 LabanEditor (LND text format). None covers LMA.
- LabanXML DTD vs its own examples disagree (time wrapper, repeat times, relationship type, num on support, undeclared `others`). One `laban` root = one performer; no objects; no absolute time; `<right>` requires `<head>`; one hand/arm/body/leg element per side per measure, so group joints with `<bodypart>` sub-groups (divided column). Namespaced attributes validate via an internal-subset ATTLIST; namespaced elements need the profile DTD.
- MovementXML natively has `cartwheel` (sagittal axis) vs `somersault` (lateral), `lift`, `coordinate x y z unit` (origin centre floor, +x front, +y stage right, +z up), `touch`/`carry` with props, `define-stage-prop` (unique names), `beat-type="second"`, `set-orientation` + level, `body-part-range` head→toe, `accent 1–3`, `body-part @performer`. It has no velocity, camera, Effort, prop motion, fps, roll.
- Spec frame: handedness undeclared; owner chose +X = performer's left; under it the root quat `[0.71,0,0,0.71]` tips the head to the performer's right (rightward cartwheel) while the contacts say left hand first (leftward). Prompts follow the contacts; archival MovementXML follows the rotation. Unresolved by the owner.
- Sizes: P0 3,984 · P1 3,579 · P2 4,175 · P3 15,391 · P3b 6,535 · P4 20,280 · P4b 12,077 chars. Character caps: the only documented ones are Runway seedance2 3,500 and Cloudflare Seedance 2,000 (BytePlus recommends ≤ 1,000 English words, no hard cap). The "4,000 safe" and "14,000 Seedance" figures used earlier have no source and no owner statement; treat them as unverified. P3b and P4b rendered well (owner, 2026-10-06).
- Cell codes: N native documented syntax · I disclosed interpretation · X cpcs extension · W weakened (quantised/partial) · L lost · – outside the notation's domain.

## 4. Files in this skill
```
references/  concept-card-{lma,labanotation,labanxml,movementxml}.md · workflow-5w1h.md · prompt-levels.md
             lookup-movementxml-vocabulary.md · lookup-movementxml-native-constructs.md
             lookup-labanxml-dtd-and-conflicts.md · lookup-quaternion-to-direction-level.md
             lookup-preservation-table-and-checks.md · source-citations.md · findings-and-run-log.md
             example-quantization-log.md
scripts/     gen.py (spec → all notations; arg3 left|right) · build_prompts.py · checks.py · vocab_check.py · validate_all.sh
assets/      labanxml-2006.dtd · labanxml-2006-cpcs-profile.dtd · movementxml-appendixA.xsd · courtyard_spec_verbatim.txt
             example-courtyard.movementxml.xml · courtyard_A.labanxml.xml · courtyard_A.labanxml.cpcs-profile.xml
             example-labanotation-wordscore.md · example-lma.md · render_prompts/P0..P4b
```
Full work product with text layers for citations: `~/Downloads/untitled folder/LABAN/notation_comparison/`.

## 5. Output style for this topic
Answer first; tables for field-by-field results; cite `file:line` + page; label every interpretation; list uncertainties; never bury the owner's open decision.
