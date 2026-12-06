# Findings and run log (lifecycle: RAW → DEVELOPING → TESTED → CANON; PARKED = valuable, not current)

Append dated entries. Owner-originated statements are marked (owner); AI inferences are marked (AI).

## Findings

- **F1 (TESTED, proof on disk).** The 2006 LabanXML annex DTD can carry a two-performer fight only as two documents, and cannot carry strikes, props or dynamics; the pristine A and B documents validate against the unmodified DTD; the profile documents validate only against a modified DTD (284 errors against the native one).
- **F2 (TESTED, proof on disk).** The MovementXML Appendix A schema rejects the thesis's own figures; schema validity is not claimable. Prose-vocabulary conformance is: 69 distinct native elements, 0 undocumented names in the archival document.
- **F3 (TESTED, by reading).** Native MovementXML carries six of the eight required checks (cartwheel vs somersault, lift, coordinate, touch/carry on a named prop, retained support for "stays down"); two more by disclosed interpretation (wall-run as carry by a prop; aerial cartwheel amount via `direction 360`); impact holds only by extension.
- **F4 (DEVELOPING).** The spec is internally inconsistent under the owner's frame decision (+X = performer's left): rotation numbers say rightward cartwheel, contact order says leftward. Owner has not said which layer wins. (AI flagged, owner to decide.)
- **F5 (TESTED n≥1, owner report).** Lean Tier-2 prompts in LabanXML (P3b, 6,535 chars) and MovementXML (P4b, 12,077 chars) "turned out good" (owner, 2026-10-06). Reading (AI): a notation language the model has rarely seen still renders well when the block carries support, contacts, strikes, prop states and root positions with a one-sentence legend. Not yet separated from the length effect (full P3/P4 not reported) and not yet compared against P0/P1/P2 on the same model.
- **F6 (RAW, AI).** The legend sentence after `MOVEMENT LANGUAGE:` may be doing real work; test by removing it from P4b.

## Open loops

Source of truth: `~/Downloads/untitled folder/laban-notational-xml/HANDOFF.md` §3 (O1–O13, updated 2026-10-07). The list below is the 2026-10-06 snapshot.

- O1. Which spec layer wins for the cartwheel side (quats or contacts)? Owner decision.
- O2. P0 / P1 / P2 renders on the same model as P3b/P4b, scored on the eight checks.
- O3. Full P3 / P4 vs lean: language or length?
- O4. Does P4b hold on a weaker model (the owner's "omni flash" class)?
- O5. Legend-sentence ablation (F6).

## Run log

Format: date · prompt · model · platform · n · per-check score (8) · one-line reading.

- 2026-10-06 · P3b LabanXML lean + P4b MovementXML lean · model not stated · platform not stated · n not stated · per-check not scored · owner: "the leans ones turned out good the 2 files" (verbatim) · reading: F5.

- 2026-10-06 (later) · OPEN · the 14,000-char "Seedance director ceiling" quoted in the prompt work is not stated by any official Seedance page found (BytePlus: ≤ 1,000 English words recommended, no hard cap; Runway seedance2: 3,500 chars; Cloudflare: 2,000 chars). Which endpoint rendered P3b (6,535) and P4b (12,077) is unrecorded; until it is, quote the official per-endpoint figures, not 14,000.
- 2026-10-07 · all renders were made on **fal** (owner); fal states no prompt-length maximum for Seedance 2.0. Model/endpoint and n unknown.
- 2026-10-07 · owner: "the leans are actually all good and the only bad one is lma its terrible"; fal; P1 LMA reported_poor, lean prompts reported_good.
