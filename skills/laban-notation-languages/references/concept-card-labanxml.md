# Concept card: LabanXML (Nakamura & Hachimura 2006)

**What it is.** An XML encoding of the Labanotation *score* (the symbols on the page), designed for MusicXML compatibility, written at Ochanomizu / Ritsumeikan and implemented in LabanEditor2. Published with a DTD (ncd09047 pp. 52–53) and one example (Mayim, Fig. 5 p. 50); a 2014 KAKENHI report adds a second example (図4) and says the format stayed a prototype and was replaced by a redesign called Labanotation XML.

**Structure (annex DTD).** `laban` → `attribute (beat, beat-type)` + `notation (repeat*, measure+)`. `measure @num` → `relationship*, path*, left?, support?, right?`. `left` → at most one each of `hand, arm, body, leg`; `right` → the same plus a **required** `head`. `support @side @ticknum @duration` → repeated symbol groups `(bodypart?, direction, level, contraction?, rpin?, hc?, hook?, vl?)` then `turn*`. Each body-part element carries `@ticknum @duration` and the same symbol groups. `path (direction)`. `relationship (others, hand?, arm?, body?, leg?)` where `others` is never declared. All leaf values are CDATA with no enumerations; the prose gives `level` = high / middle / low (p. 51) and nothing else.

**Where the DTD and the examples disagree.** `time` wrapper inside `attribute`; `repeat times="4"` containing measures; `relationship type="grasp"` with `others` wrapping `right`/`left`; a `num` attribute on `support`; several `support` elements per measure; level values `L`/`M`; `rpin` values Forward/Backward. Table in `lookup-labanxml-dtd-and-conflicts.md`. Treat the DTD as the validatable authority and name the example forms as the second, conflicting source.

**What it cannot say (natively).** A second performer (one root, no performer element). Any object (no props; relationships are between body parts). A strike (no accent; `relationship` cannot even be instantiated against the DTD because `others` is undeclared). Effort or speed. Absolute time (musical beats only).

**Conventions used in this work.** One document per performer. `beat 20 / beat-type 20` = ticks of 0.05 s, one measure per key interval, `ticknum 0`, `duration` in ticks (disclosed, not native). Several joints of one column grouped inside one element with `bodypart` sub-groups = the divided-column convention. Coarse 9×3 direction/level words; the exact degrees and quaternions live only in the CPCS profile documents.

**Extension behaviour (measured with xmllint).** Namespaced *attributes* on native elements can be declared in an internal DTD subset and the document still validates against the unmodified external DTD. Namespaced *elements* cannot: XML forbids re-declaring `laban` or `support` in the internal subset, so element-level extension needs a modified "profile" DTD (`assets/labanxml-2006-cpcs-profile.dtd`), which is explicitly not native.

**How it was used.** Prompts P3 (full) and P3b (lean, Tier 2: support column, path, strikes and kunai only). P3b rendered well (King, 2026-10-06). The strikes and the kunai in those prompts ride on `cpcs:` elements because the native DTD cannot carry them.

**Validate.** `xmllint --noout --valid file.xml` with the document's DOCTYPE pointing at the DTD in the same folder.
