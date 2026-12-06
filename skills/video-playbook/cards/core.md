---
card: core
title: Every Scene
use_when: every prompt, before the scene and format cards
---
# Every Scene

Read this card first alongside `PROFILES.md`, your 1–2 matching scene cards, any medium/rig overlay (`anime-timing`, `ugc-capture`), and your format card. Weigh every mindset below **conditionally against the request, sequence, and workspace context**—deriving spatial, physical, and camera choices from what the shot puts at stake rather than backfilling unneeded scaffolding.

## Directing
- **Mindset 1 — Creative Cinema, Viewer-State & Information Flow (`viewer shift -> camera`):**
  - Start every shot from **what changes in what the viewer knows or feels** (`before -> event -> after`); if a brief gives only a mood, infer one minimal observable shift and label it an assumption in your notes.
  - Separate **information range** (*suspense* gives the audience the hidden key/danger before the character; *surprise* withholds it until the reveal) from **depth** across four view types (`objective`, `optical_pov`, `aligned`, `subjective_distortion`): name whose eyes or mind own `optical_pov` or `subjective_distortion` (panic, trauma, nightmare, shock), mark any switch into or out of subjective distortion with a reaction beat or light/color/sound cue so viewers read psychology rather than an AI error, and never leak offscreen secrets early.
  - Remember Kuleshov juxtaposition shifts valence conditionally rather than forcing arbitrary emotion onto a blank face; turn subtext (`"betrayed"`) into concrete prop/gaze behavior (`"He rereads the page, withdraws his hand, then resumes a neutral expression"`).
  - Know *why* Shot B follows Shot A (`continuation`, `cause_effect`, `question_answer`, `contrast`, `parallel`, `ellipsis`, `resolution`), build tension from an unanswered dramatic question rather than shaky cameras or loud score, spend duration on consequential choice/contact/realization/aftermath while compressing dead travel (`ellipsis`), evolve visual motifs (`repeat | invert | intensify | resolve`), place plausible light sources before mood words, sustain room tone/J-L cuts across edits, and **default camera motion to `locked`** unless movement tracks velocity, reveals occluded evidence, or unsettles on purpose.
- **Mindset 2 — Spatial Continuity, Stage Map, Camera Sightline & Cut Grammar:**
  - **Choose `Attentional Continuity` vs. `Hard Stage Map`:** For quiet table conversation, stable left/right seats, eyelines, and `eye-trace` suffice. For pursuits, doorway escapes, hidden-prop transfers, or fights, establish a minimal stage map first: landmarks/exits, performer start/end positions, interaction axis (`A -> B`), camera side, and `left-to-right` / `right-to-left` travel.
  - **Separate reference frames & state testable anchors:** Keep `actor-local`, `object-local`, `world`, `camera`, and `screen` apart (frontal views mirror mover-right to screen-left; separate tracking-camera parallax from actor world speed). Write checkable spatial locks locally in each cut (`"Door remains rear right; runner travels left-to-right"`, never `"maintain continuity"`).
  - **One primary focal target, shot scale vs. perspective distortion & sightline:** Assign **one primary visual target per beat** freed from background competition, and keep **shot scale** (how much of the subject fills the crop) distinct from **focal length, camera distance, and perspective distortion**. Remember close-ups heighten subtext while erasing room geography (pair tight inserts with contextual wide/medium views), and match shot scale and angle to movement evidence (a fist close-up hides pelvis/torso initiation; profile angles show sagittal lunges/walks; frontal/3-4 angles show lateral slips). Verify four sightline checks: rig support leaves needed hands free, camera pitch looks into openings, openings tilt toward the lens, and moving flaps/bodies never block the result (if deliberately occluded for surprise, supply sound, reaction, or a subsequent reveal).
  - **Hard-cut handoffs & 4 deliberate 180° axis-crossing bridges:** Hard cuts make models regenerate scene state—re-state active hand holdings, sides, and facing at the start of every incoming cut. Cross the 180° line only on purpose (power reversal or disorientation) bridged visibly via (1) a continuous crossing camera move, (2) an on-axis neutral shot, (3) a prominent room landmark, or (4) a re-establishing view.
- **Mindset 3 — Laban/Bartenieff + Surgical PDDL (90% living body, 10% causal boundary):**
  - Separate weight-bearing **support** from **gesture**; drive `kinetic_chain` proximal-to-distal (`floor -> foot -> pelvis -> torso -> limb`); anchor `body`, `space`, and `spot` holds; evolve `address -> approach -> touch -> carry`; scope Effort locally in plain visible words; check `at start` / `over all` / `at end` boundaries; join beats via overlap, recovery-as-preparation, pause, interruption, or reversal; and write mid-turn phase knots on 360° spins/flips (`0° == 360°`).
- **Mindset 4 — Sparse World Model (6 Fact Choices) & Clean Companion Plane:**
  - Filter persistent scene facts through six choices: `include` small continuity-critical facts (which hand holds the glass), `reference` static look sheets, `summarize` groups (`"shards on the floor near the table base"` rather than 30 coordinates), `defer` until relevant (a puddle until stepped through), `discard` striking non-causal details (table wood grain), and mark `unknown` without guessing—keeping unobserved, absent, unknown, and occluded distinct, and never rewriting the authored plan to excuse a failed render.
  - Express support chains, tells, clothed contact surfaces, and causal links **inside active-voice sentences** rather than isolated `{site_a, site_b, mode}` sub-dictionaries (which detach nouns from verbs and trigger anatomical close-up inserts); keep post-edit trims, rejected `decision` alternatives, and `failure_if` rubrics in a brief post-prompt **Companion / Edit Note**.

## Rules
1. **Viewer-state shift, information range & motivated camera.** Start from what the viewer learns or feels next, separate narration range from depth, turn subtext into observable behavior, weight duration toward consequential beats, place light sources before mood words, and lock the camera when movement has no purpose.
   - Say: "locked-off medium two-shot; only performers move."
   - Do: "Identify plausible light source positions before emotional adjectives. Preserve visibility of decisive evidence."
   - Source: [three-questions] (adopt); [viewer-state-and-information-flow] (adopt)
2. **Testable stage geography, single focal target & bridged axis cuts.** Separate world map from screen direction, write checkable spatial anchors per cut, assign one primary focal target per beat, pair geography-erasing close-ups with contextual shots, and bridge deliberate 180-degree crossings via continuous movement, on-axis views, landmarks, or re-establishing shots.
   - Say: "Door remains rear right; runner travels left-to-right"
   - Do: "Assign one *primary* target per perceptual beat. When detail is small, enlarge or isolate it and reduce competition."
   - Do: "Camera movement may obscure blocked action; a locked wide shot can better communicate a transfer than a dramatic close-up."
   - Source: [spatial-blocking-and-stage-map] (adopt); [continuity-across-cuts § the axis and motivated cuts] (adopt)
3. **Camera sightline, movement-evidence scale & hard-cut handoffs.** Ensure the camera support frees needed hands, looks into openings without moving parts crossing the lens, frames the body part that initiates motion, and re-anchors hand holdings and screen sides at the start of each shot after a hard cut.
   - Do: "State at the start of each shot what was true at the end of the last shot"
   - Source: [camera-sees-the-outcome] (adopt); [camera-sees-the-outcome § movement evidence decides the shot scale] (adopt); [continuity-across-cuts] (adopt)
4. **Each action is a contract.** Anchor state changes with `at start`, `over all`, and `at end`, writing causal mechanisms rather than bare order.
   - Say: "The left hand already grips the bottle. While the right hand twists the lid, the left hand keeps the bottle steady. The lid ends in the right hand."
   - Source: [action-contract] (adopt); [action-contract § one label for a whole sequence] (adopt); [action-contract § name the kind of link] (adopt)
5. **Simultaneous actions & living transitions.** Compose concurrent actions across body columns and join beats through overlap, recovery-as-preparation, pause, interruption, or reversal—never resetting robotically to neutral.
   - Say: "While it is still travelling, A slips to his own right with both feet planted."
   - Say: "She sits on the bench, stands up, and walks to the door."
   - Source: [overlapping-actions] (adopt); [overlapping-actions § BABEL] (adopt); [coarticulated-motion] (adopt); [coarticulated-motion § four ways to join two actions] (adopt); [coarticulated-motion § the transition is a movement] (adopt)
6. **Reference-frame holds & relationships.** Specify `body`, `space`, or `spot` holds across actor-local, world, and screen frames, and distinguish `address`, `approach`, `touch`, and weight-bearing `carry`.
   - Say: "The left hand grips the bottle and carries its weight. The right hand twists the lid; the left hand resists the turn. The lid separates into the right hand."
   - Source: [reference-frame-holds] (adopt); [relationship-driven-choreography] (adopt)
7. **Lock what defines the action; leave harmless variation free.** Avoid joint-angle clutter, scope local Effort/speed envelopes, unpack motifs in causal sequence, and write quality as visible proximal-to-distal body mechanics.
   - Say: "His weight moves from the back leg forward, the hips turn before the shoulder, and the fist arrives last."
   - Source: [contextual-motion-realization] (adopt); [one-action-many-styles] (adopt); [action-conditioned-realization] (try); [movement-motifs] (adopt)
8. **Sparse world state: six fact choices & persistent consequences.** Persist causal changes across shots (`include`, `reference`, `summarize`, `defer`, `discard`, `unknown`), keeping unobserved, absent, unknown, and occluded apart and keeping authored plan separate from observed result.
   - Say: "A thin crack appears where B's shoulder hits."
   - Source: [sparse-world-state] (adopt); [sparse-world-state § what enters the scene record] (adopt)
9. **Versions, requirements & depth on demand.** Vary one meaningful axis on versions, protect explicit user obligations, write mid-turn knots on full turns, and scale geometric detail to shot readability.
   - Say: "A rotates backward one full turn, his feet passing over his head."
   - Do: "The ledger stays in the notes, never in the prompt."
   - Source: [creative-treatment-selection § is a choice really open] (adopt); [creative-treatment-selection § offer versions as a lattice] (adopt); [requirement-ledger] (try); [requirement-ledger § three outcomes] (try); [reference-video-distillation] (try); [geometry-on-demand § how much machinery] (try); [control-ceiling § detail level is an inverted U] (try)
10. **Review the four qualities & positive surfaces.** Verify physical stageability, contact/state clarity, camera sightline, and cross-block agreement; describe surfaces positively with zero leaked control labels (`AU12`, `Punch Effort`, `on twos`, `hit-stop`).
    - Do: "Before sending, ask: could a person do this?"
    - Do: "Describe the wanted surface in positive words; do not list unwanted surfaces in a negative list."
    - Do: "The model-facing prompt carries visible behaviour in ordinary language."
    - Source: [four-prompt-qualities] (adopt); [thin-line-anime-failures § words in a negative list can leak] (adopt); [action-outcome-branching] (adopt); [layered-performance-timing § Seven rules] (adopt); [anime-exposure-timing § on Seedance the timing goes to the edit note] (adopt)

## Render checks
- Viewer inference, reveal order, and stage landmarks hold across cuts. [viewer-state-and-information-flow] [spatial-blocking-and-stage-map]
- The event reads the same as the intent (who did what to whom). [three-questions]
- The grip exists before the action; the end state matches the effect. [action-contract]
- A carry continues through the walk; no neutral stance between actions; holds stay anchored. [overlapping-actions] [coarticulated-motion] [reference-frame-holds]
- A change happens at its cause and is still there when the camera returns. [sparse-world-state]
- Every motif part appears in cause order; each essential requirement: success, failure or indeterminate. [movement-motifs] [render-review]
- The reference's idea survives, not its identity; the intended result is visible on screen. [reference-video-distillation] [four-prompt-qualities]
