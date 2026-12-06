# MovementXML — what counts as documented native syntax (Hatol 2006, `etd2344.pdf`)

## Schema vs prose vs figures

The thesis has three layers of "native syntax" and they disagree:

| Layer | Where | Status |
|---|---|---|
| Appendix A XML Schema | pp. 56–70 | A sketch. Transcribed here as `movementxml-appendixA.xsd`. It rejects the thesis's own figures: `<parts>` is an empty complexType (Fig. 3.9, 3.10 put body parts inside it), `direction`/`level`/`degree`/`distance` are the empty type `descriptor` (Fig. 3.12, 3.13, 3.16, 3.27, B.1 give them text content), `repeat` has an empty sequence and no `exclude-path` (Fig. B.1), `base-measure` is the empty `staff-segment` type (prose 3.4.3 gives it a starting pose), `measure` has no `number` attribute (prose 3.4.2 lists one), `staffs` admits one `staff` (prose: "a collection of staffs"). Proof: `validation.log`. |
| Chapter 3 prose | pp. 10–43 | The usable definition: element names, attributes, value sets, semantics. |
| Figures | 3.1–3.27, B.1–B.2 | Concrete syntax; Fig. B.1/B.2 use `<part>` where the prose and Fig. 3.9/3.10 use `<parts>`. |

Consequence: "schema-valid MovementXML" cannot be claimed for any document that carries a body part or a numeric descriptor. The documents here claim **prose/figure vocabulary conformance** (checked by `vocab_check.py`, output in `validation.log`) and **well-formedness** only.

## Native constructs that matter for this choreography (page refs are the thesis's printed pages)

| Need | Native construct | Ref |
|---|---|---|
| time in seconds | `measure beats beat-type="second" beat-duration meter`; `start`/`duration` in beats | 3.4.2 p. 18 (lists second as a beat type), 3.6 pp. 21–22 |
| cartwheel vs flip | `cartwheel direction="left|right|any"` (sagittal axis) vs `somersault direction="forward|backward|any"` (lateral axis) | 3.7.2 pp. 24–25 |
| airborne | absence of support, or explicit `lift` when support-channel movements continue (aerial turn) | 3.5.1 p. 20, 3.7.5 p. 26, Fig. 3.11–3.12 |
| whole body | `body-part-range` head→toe | 3.10.2 p. 38, Fig. 3.21 |
| hands bear weight | movements in the **support** channel naming `hand` (every movement must name its body part) | 3.5.1, 5.4.1 p. 50 |
| exact position | `coordinate x y z unit` (origin centre of floor, +x front, +y stage right, +z up); `set-location` | 3.8.9 p. 32, 3.12.1 p. 41, Fig. 3.4 |
| facing / 3-D orientation | `set-orientation` with `side` (direction+level) and `target`; facing pins gain a level in 3-D | 3.12.2 p. 42, 5.4.9 p. 53 |
| limb direction | `direction` float −179.99..180 (Table 3.3), `level` float (Table 3.4: high 90, mid 0, low −90) | 3.8.1–3.8.2 pp. 29–30 |
| bend | `fold`/`unfold`, `contract`/`extend` with `degree` −7..7 | 3.7.6–3.7.7 pp. 26–27, 3.8.3 |
| contact / strike | `touch` (contact bow; duration 0 = transient, the double bow), `accent` 1–3 (a sudden, momentary rise in energy) | 3.9 pp. 32–34, 3.8.5 p. 31 |
| weight on an object | `carry`: `parts` support `other-parts` (Fig. 3.20: bench supports knee) | 3.9.4 p. 34 |
| props | `define-stage-prop name prop-type` + `initial-location`; names unique | 3.2.3 p. 15, Fig. 3.5 |
| another performer's part | `body-part @performer` | 3.10.1 p. 35 |
| foot parts | `foot part="toe-pad|full-heel|…"` | 3.10.1 p. 37 |
| retention | `hold type="body|space|spot"`, `return-to-normal` | 3.7.3–3.7.4 p. 25 |
| path | `set-path type strict direction` + `distance unit` | 3.12.3 pp. 42–43, Fig. 3.16, 3.27 |

## What MovementXML has no construct for (grep counts over the thesis text layer)

velocity 0 · speed 0 (one non-technical use) · camera 0 · Effort 0 (one non-technical use) · wall 0 · fps 0 · flow 0 · quality 0. `quaternion` appears only on p. 1, where the thesis positions itself *against* quaternion playback data. Prop **motion** has no channel: props are stage objects used as targets; the thesis never moves one. Dynamics vocabulary is `accent` (1–3) only.

## Where an extension can sit

The channel elements `support gesture location state complex` and `description`, `other-parts`, `initial-location`, `defined-movements` are untyped in the printed schema (= `xs:anyType`), so a namespaced child there is schema-valid (`probe_ns_complex.xml validates`). `parts` is an empty type and `score`'s child sequence is closed, so extensions cannot sit there. Semantically none of these slots *means* "extension"; the documents here label every `cpcs:*` element as a CPCS extension and never as native.
