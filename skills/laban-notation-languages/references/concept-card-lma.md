# Concept card: LMA (Laban Movement Analysis)

**What it is.** A vocabulary for the *quality* of movement, not its geometry. Four pillars: **Body** (which parts initiate, how they connect), **Effort** (dynamics), **Shape** (how the body's form changes toward or away from space), **Space** (where the movement goes in the kinesphere). Effort has four factors with two poles each: Weight (light / strong), Time (sustained / sudden), Space (indirect / direct), Flow (free / bound). Pairs of factors form States, triples form Drives; the eight "Effort actions" (float, punch, glide, slash, dab, wring, flick, press) are Weight+Time+Space combinations. Bartenieff Fundamentals add connectivity patterns (breath, core-distal, head-tail, upper-lower, body-half, cross-lateral). Shape qualities: rising/sinking, spreading/enclosing, advancing/retreating.

**What it can say about a fight.** How a strike *feels* (strong, sudden, direct, bound at impact), how a body organises itself (upper-lower drive into an uppercut; cross-lateral sprint), where the body opens or closes. It is the "why it feels explosive" layer.

**What it cannot say.** Which limb points where, which part bears weight, timing in seconds, positions, prop states, camera. An LMA-only prompt leaves all of that to the model's priors.

**Source status (important).** None of the four PDFs in the LABAN folder documents LMA. The only dynamics term in them is Labanotation's *accent* (etd2344 3.8.5, p. 31, a sudden momentary rise in energy, three grades). So every LMA statement in this work is the spec's own Effort vocabulary plus the CPCS registry's closed sets (Effort factors, 8 actions, Shape qualities, Bartenieff connectivity, initiation chain kinds). It cannot be verified against the PDFs and must never be written into a Labanotation, LabanXML or MovementXML column as if it were native there.

**How it was used.** Prompt P1 (LMA) and the `lma/` layer of the comparison: one Effort baseline per performer, Flow switching to Bound at each impact time, then Body / Effort / Shape / Space per beat with the contact events stated in plain words so the eight required checks stay scorable. See `prompt-levels.md`.

**Mapping from the layered spec.** `laban.A` = action chain + Effort line; `laban.B` likewise. Per-beat Effort is an *interpretation* derived from the chain and the contact tokens (`>` = strike = Bound). Keep that labelled as interpretation.

**Pitfalls.** Treating a Labanotation hold sign or a MovementXML `hold` as an Effort statement (they are body retentions). Letting Effort words leak into XML prompts "for context" (that confounds the language test). Claiming LMA fidelity from these PDFs.
