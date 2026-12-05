# Prompt levels: how each render prompt was styled, and why

Seven prompts, one 10 s choreography (`assets/courtyard_spec_verbatim.txt`). Built by `scripts/build_prompts.py` from the notation files. Same first line, same three-line footer; only the MOVEMENT block changes.

## Fixed parts (identical in every prompt)

- **Preface (line 1):** `10s anime fight, 24fps, moonlit bamboo courtyard, stone wall at back. A: lean, dark coat, red scarf. B: broad, grey armor. Render spec exactly.` The scene stays constant so render differences come from the movement language, not the set.
- **Footer (last 3 lines):** `CAMERA: …` (one entry per beat plus one per impact, with `hold N frames` and `slow-mo`), `ANIME: …` (impact frames, smears, speed lines, anticipation holds, fx, ink), `RULES: …` (one kunai, B never stands after 5.0, wall solid, hold impact poses). Presentation is not movement notation, so it is kept out of the language block and shared by all arms; check 7 (impact holds) stays scorable everywhere.
- **Language header (line 2):** `MOVEMENT LANGUAGE: <name> …` followed by one legend sentence that teaches the model how to read the block (what a line is, what the symbols mean, what "no support" means, units). Reasoning: a video model has seen almost no Labanotation or MovementXML; the legend turns an unknown format into a readable one without adding content.

## The levels

| id | language | chars | content tier | styling decisions |
|---|---|---|---|---|
| P0 | layered JSON (spec v3) | 3,984 | Tier 3 full | the control; already rendered "elite" once (layered-motion-spec session) |
| P1 | LMA | 3,579 | intent only (Tier 1 vocabulary, but every contact event stated in words) | per beat: `Body:` (connectivity, which parts), `Effort:` (four factors), `Shape:`, `Space:`; Flow written as "Bound at <time>" at every impact; sides and targets spelled out (LEFT fist, RIGHT heel, B's chin) so the eight checks remain scorable; no coordinates, no symbols |
| P2 | Labanotation as words | 4,175 | Tier 3 (every joint) | one line per measure, `SUPPORT | left columns | right columns | bows`; directions as the 9 words, levels high/mid/low, `(30 lean)` style degree hints only where the symbol grid would lose the pose; strikes as `DOUBLE BOW <part>-<target> + accent`; `NO SUPPORT` for airborne; `hold sign` for retention; `path:` for travel |
| P3 | LabanXML (profile vocabulary) | 15,391 | Tier 3 | comments and whitespace stripped; one `<laban>` per performer labelled `PERFORMER A:` / `PERFORMER B:`; Effort, quats, camera removed (they belong to other languages or the footer); strikes and kunai kept as `cpcs:` elements because the native DTD cannot say them |
| P3b | LabanXML lean | 6,535 | Tier 2 (support, path, strikes, kunai; no gesture columns) | same as P3 minus `<left>`/`<right>`; **rendered well** (King, 2026-10-06) |
| P4 | MovementXML | 20,280 | Tier 3 | native document minus `cpcs:keypose`/intent/axes/legend/rules/presentation; default attributes dropped where the thesis defines a default (`unit` on coordinates inherits the stage unit, `path="relative"`, `action="normal"`); `cpcs:prop-state` and `cpcs:solid` kept (no native carrier) |
| P4b | MovementXML lean | 12,077 | Tier 2 (support, contacts, strikes, kunai, root coordinates; gesture channel reduced to touch/carry/contract) | **rendered well** (King, 2026-10-06) |

Tiers are the layered-motion-spec's own depth tiers: 1 intent only, 2 intent + root + contacts, 3 full joints.

## Reasoning behind the shared choices

1. **Cartwheel side = the hand order (left hand down first → leftward) in every prompt.** Under the owner's frame decision (+X = performer's left) the spec's rotation numbers say rightward; the two layers of the spec disagree. The prompts follow what a viewer can see and score; the archival MovementXML follows the rotation and says `right`. Disclosed in both places.
2. **No Effort in P2/P3/P4.** Effort is LMA. Leaving it in would confound "does the notation language move the model" with "does Effort move the model".
3. **Strike = momentary contact + strongest accent.** Labanotation has no strike sign; the double bow (duration 0) plus accent 3 is the closest documented reading (etd2344 3.9, 3.8.5). Written as an interpretation, never as native.
4. **Wall-run = support taken by an object.** MovementXML `carry` with the wall prop as `parts` and the foot as `other-parts` (Fig. 3.20 pattern); Labanotation words "support taken by the wall".
5. **Kunai flight = extension everywhere.** No notation moves a prop. Contacts with it (deflect, catch, pommel strike) are native (`touch`/`carry`, bows).
6. **Lean variants exist to separate language from length.** Working hypothesis (Claude, provisional; no owner statement found): each model has a specification ceiling; past it, text dilutes constraints. The XML languages are long because XML is long, so a full-XML loss could be length, not language. P3b/P4b keep the language and drop the joint layer. Result so far: the lean XML prompts rendered well; full ones not yet reported.

## Run order used (cheapest information first)

P2 vs P0 → P1 vs P2 → P4b vs P0 (Seedance) → P3b vs P2 → P3/P4 full only if the lean ones hold. Score each render 0/1 on the eight checks (`lookup-preservation-table-and-checks.md`), plus two notes: did the model ignore the block (generic fight), did it misread a term (e.g. a hold sign rendered as a camera freeze).
