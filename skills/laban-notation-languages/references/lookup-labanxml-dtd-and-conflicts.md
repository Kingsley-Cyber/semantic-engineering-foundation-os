# LabanXML — what counts as documented native syntax (from the PDFs in this folder)

Sources: `ncd09047.pdf` (Nakamura & Hachimura 2006, LabanXML paper, DTD on pp. 52–53, Mayim example Fig. 5 p. 50), `kaken.nii.ac.jp_23501098seika.pdf` (2014 grant report, 図4 LabanXML example, section (3) on the move to "Labanotation XML"), `16.pdf` (LabanEditor 2002, LND text format and divided columns).

## Two conflicting native sources inside the same paper

| Construct | Annex DTD (pp. 52–53) | Published examples (Fig. 5 p. 50; kaken 図4) | Used here |
|---|---|---|---|
| time signature | `attribute (beat, beat-type)` | `<attribute><time><beat>4</beat><beat-type>4</beat-type></time></attribute>` (extra `time` wrapper; also in the prose p. 49) | DTD form (validatable) |
| repetition | `notation (repeat*, measure+)`, `repeat (repeatpart)` | `<repeat times="4"><measure num="1">…</measure></repeat>` | not needed by the choreography |
| support column | `support?` = at most one per measure | two `<support side="left" num="2">`, `<support side="left" num="4">` … per measure, with a `num` attribute the DTD lacks | DTD form: one `<support>` per (variable-length) measure |
| relationship | `relationship (others, %bodyp;)` — `others` is referenced but never declared | `<relationship type="grasp"><left>…</left><others><right>…</right></others></relationship>` (`type` attribute, children in a different order) | pristine documents cannot use it (xmllint: "No declaration for element others"); the CPCS profile DTD declares `others` |
| level values | prose p. 51: `high, middle, low` | examples: `L`, `M` | prose words |
| direction values | not enumerated anywhere; Fig. 2 symbols give the 9-way grid (place, forward, right-forward, right, right-back, back, left-back, left, left-forward) | `Left`, `Place`, `Right`, `circular right` | 9-way words, lower-case |
| rpin / hc / hook / vl / contraction | `#PCDATA`, no vocabulary | `rpin` = relationship pin, values `Forward`, `Backward` (kaken 図4) | `contraction` used as CDATA for fold degree (interpretation, disclosed) |

Hatol's thesis (etd2344, p. 7 and pp. 46–49) independently records that LabanXML's `rpin, hc, hook, vl` name page symbols rather than their meaning, rates its transferability as limited, and gives it no extensibility (Table 5.1).

## Things LabanXML (2006) has no construct for at all

- performers / staffs (one `<laban>` root per score; no performer element) → one document per performer here
- objects / props / floor / wall → none; `relationship` is between body parts only
- Effort, dynamics, speed, velocity → none (grep count 0 in ncd09047 and kaken for effort/dynamic/speed)
- absolute time → none; `beat`/`beat-type` are musical, `ticknum`/`duration` are tick counts
- camera, stylisation → none

## Status of the format itself

The 2014 grant report (section (3), p. 3) states that LabanXML stayed a prototype and never became a working system, and that the authors replaced it with a new design called Labanotation XML, in which each symbol is its own element and the symbol set is extended through a database (a DSL approach). No DTD or schema of that successor is in this folder, so nothing here can be validated against it.

## How extensions behave under the DTD (measured with xmllint, see validation.log)

- A namespaced *element* added under any native element is **invalid** against the pristine DTD, and the XML spec forbids re-declaring `laban`/`support` in an internal subset (xmllint: "Redefinition of element"). Element-level extension therefore needs a **modified DTD** = the CPCS profile DTD in this folder.
- Namespaced *attributes* on native elements can be declared in an internal subset (ATTLIST declarations merge) and validate against the unmodified external DTD. (Corrected 2026-10-07: the committed profile declares its `cpcs:` items in the external profile DTD, not an internal subset; the attribute names once listed here occur nowhere.)
