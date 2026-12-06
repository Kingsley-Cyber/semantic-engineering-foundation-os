---
card: fight
title: Fight, Chase & Continuous Kinetic State
use_when: two or more people strike, block, parry, grab, lock, throw, or use weapons, OR a solo performer sprints, vaults, slides, evades, or handles weapons under momentum
---
# Fight, Chase & Continuous Kinetic State

Covers armed/unarmed combat and high-momentum chases, vaults, and stunts as a **continuous causal chain** rather than disconnected move cards. Pair with `cards/anime-timing.md` on any 2D anime or stylized animated scene, and scale which mechanics below you invoke to the scene's actual context (full two-fighter tactical/advantage state on duels; momentum carry, active geography, and custody continuity on solo chases or stunts).

## Directing
- **Empirical #1 Law — Write biomechanics in active-voice sentences, NEVER nested `{a:, b:, mode:}` or `chain:` sub-dicts:** Isolating `contact: {a: ..., b: "exposed ribs"}` or `chain: foot->hip->fist` into separate YAML/JSON sub-objects detaches body parts from active verbs—causing video models to swap attacker and defender, render `"chest-to-chest / under armpits"` clinches as tender hugging, or lift shirts to show bare abs in disembodied close-up cuts! Express proximal drive, shoulder/elbow tells (`"right shoulder cocking back, right elbow flaring outward"`), counter reads (`"slips his head inside the arc as the overhand sails past"`), clothed targets (`"buries a left shovel hook into the unguarded right side of his olive shirt"`, never `"exposed ribs"` or simulator jargon `"Lane 6"`), and physiological reaction delays (`"a half-second delay, then his legs buckle"`) **as one continuous active-voice physical story** (`examples/boxing-counter-cpcs-yaml/prompt.yaml`).
- **One continuous medium-wide `camera:` for continuous fights + tempo-matched windows:**
  - *Camera:* On single-take fights (especially 2-character `@Image1`/`@Image2` `reference-to-video`), use **one top-level `camera:` key** (`one continuous medium-wide tracking shot keeping both fighters in frame and holding the 180-degree axis`)—**never** put separate `camera:` fields inside each beat or cut to close-ups of ribs/stomachs mid-strike unless multi-shot montage cuts are explicitly wanted.
  - *Tempo:* Match beat duration to movement scale: **fast stand-up boxing/striking** needs **continuous `2.0–2.5s` rhythmic exchange windows** (`0.0-2.5s`, `2.5-5.0s`, ...) so hands stay busy at real speed (and keep pocket clinches crisp—`quick wrist-trap and shoulder shuck`—rather than 5-second chest-to-chest hugs); **`~2–3` longer beats (`3–5s` each)** fit heavy full-body sprints, vaults, or weapon throws.
- **Defeat "state disposal at action boundaries" across 8 advantage dimensions:** Make every window/beat the **only plausible continuation** of what the last left behind—tracking advantage across **`initiative`, `position`, `balance`, `reach`, `weapon`, `information`, `energy`, `tempo`** so one fighter can win `reach` or `tempo` while losing `balance` or `position`.
- **7-step tactical & perceptual chain + false-belief traps:** Weave `1. Intention -> 2. Visible tell (shoulder load, elbow flare) -> 3. Action -> 4. Contact outcome -> 5. Physical consequence -> 6. Information consequence -> 7. Next choice` into the prose, separating **world truth** from **character belief** on feints and reads while skipping `"emotion decals"` (`angry`, `desperate`) unless affect visibly alters speed, guard, or recovery.
- **Guard all 8 named persistence failures & six coarticulation joins:** Prevent `uncaused advantage reversal`, `knowledge teleportation`, `injury amnesia`, `fatigue reset`, `geography amnesia`, `ownership reset`, `pose reset`, and `emotion decals`—joining beats via weight shifts, counter-motion wind-up, momentum carry, **recovery-as-preparation**, interruption, and overlapping evasion.
- **Active fight geography, reach & weapon/cast priors:** Every named wall, rail, stair, or rope must physically constrain or enable a beat (otherwise cut it). Land jumps within striking reach (`"two steps ahead of B"`), state hair/headwear on archetypes (`"monk"` defaults bald), omit empty weapon holders (`scabbard`, `holster`, `sling`, `quiver`) once drawn, and keep drawn-weapon custody explicit across wind-ups and vaults.

## Rules
1. **Staging first.** Establish who is where, facing, range, support, and weapon/hand holdings before the exchange launches.
   - Do: "Name who is there and where, who holds what, which contact is active"
   - Source: [scene-state-continuity] (adopt)
2. **One side of the line.** Hold the camera on one side of the action axis unless a crossing is visibly motivated; choose angles that reveal the strike's plane (profile for sagittal kicks/lunges, frontal/3-4 for lateral slips and hooks).
   - Say: "A remains frame-left of B for the entire exchange"
   - Source: [continuity-across-cuts § the axis and motivated cuts] (adopt); [camera-sees-the-outcome § movement evidence decides the shot scale] (adopt); [conservation-laws § the eight laws] (try)
3. **Continuous combat state, split advantage & false-belief reads (no state disposal).** Derive each action from the physical and informational consequences of the last beat across `initiative`, `position`, `balance`, `reach`, `weapon`, `information`, `energy`, and `tempo`—letting world truth and fighter belief diverge on feints while guarding against pose resets, injury/fatigue amnesia, ownership resets, or emotion decals.
   - Say: "only after the body contact does B fold"
   - Do: "Two actors can hold different advantages simultaneously."
   - Do: "The false belief is dramatically useful."
   - Source: [continuous-combat-state] (adopt); [continuous-combat-state § Eight named persistence failures] (adopt); [dropped-actions] (adopt)
4. **Recovery as preparation.** Let the return or follow-through of one move become the guard, weight load, or line for the next rather than stopping at neutral.
   - Source: [coarticulated-motion] (adopt)
5. **Close the gap.** Cross distance through visible travel (steps, lunge, dash, vault) before close-range strikes, grabs, or body locks.
   - Say: "he crosses the two meters to B in three visible steps"
   - Source: [conservation-laws § the eight laws] (try)
6. **A strike is path, quality and drive.** Separate trajectory from Effort weight/tempo, grounded in floor-to-pelvis-to-limb drive without leaking technical Effort labels.
   - Say: "The fist travels a tight curve, his eyes stay on the ribs, and the blow lands hard and fast."
   - Source: [contextual-motion-realization § path and its expressive quality are separate] (adopt); [body-state § how much of the chain reaches the prompt] (try)
7. **Contact, then reaction.** Write contact before recoil, and commit cleanly to one branch (*lands*, *blocked*, or *misses*) so downstream state matches the resolved outcome.
   - Say: "only after the shin visibly meets B's guard does B's head turn"
   - Say: "the jab misses A's head by a hand's width. No impact reaction, no flinch from a hit."
   - Say: "The jab is blocked on the forearm and never reaches B's torso."
   - Source: [conservation-laws § a contact is two clauses] (try); [action-outcome-branching] (adopt); [action-outcome-branching § one punch, five outcomes] (adopt); [contextual-motion-realization § path and outcome stay separate] (adopt)
8. **Contact modes, grabs, and caused release.** Track how contacts stick, slide, trap, or open: a throw releases the hands as the opponent leaves, whereas a held slam keeps the grip.
   - Do: "Release: contact ends on purpose."
   - Source: [contact-lifecycle § how long a contact lasts] (adopt); [relationship-driven-choreography] (adopt)
9. **Momentum and active geography (not set dressing).** Let committed weight carry until a planted foot or obstacle arrests it, ensure named walls/ropes/stairs constrain or enable a beat, and treat `"backward"` as toward that fighter's own back.
   - Say: "carries his momentum forward; he cannot stop until his trailing foot plants"
   - Do: "If the environment never constrains or enables a later beat, it is set dressing rather than fight geography."
   - Source: [conservation-laws § the eight laws] (try); [continuous-combat-state] (adopt); [continuous-combat-state § state that carries over] (adopt); [reference-frame-holds § resolve the frame first] (adopt)
10. **Carry the continuity payload across cuts.** Open every cut from the exact position, support, grip, and injury/balance state left at the outgoing cut.
    - Do: "State at the start of each shot what was true at the end of the last shot"
    - Source: [continuity-across-cuts] (adopt); [scene-state-continuity § occlusion, and a compact capsule] (adopt); [continuous-combat-state § state that carries over] (adopt)
11. **Stable hands, weapon endpoints & force-vector recoil.** Keep anatomical hand identity and weapon hand consistent until an explicit transfer or drop; stage armed clashes (blades, staffs, spears, clubs, shields) at the weapon endpoints rather than the hands, with knockback traveling along the strike's force vector.
    - Say: "The sword stays locked in A's right hand throughout the spin."
    - Source: [extra-hands] (adopt); [persistent-hand-identity] (adopt); [conservation-laws] (try); [grip-and-handoff] (adopt)
12. **Own side, world speed, and screen side.** Keep performer-local right/left distinct from screen-left/right (watching frontal mirror inversion), and separate tracking-camera parallax from actor world speed.
    - Say: "B raises B's own right forearm. From this camera it is on the left of the frame."
    - Source: [reference-frame-holds] (adopt); [reference-frame-holds § six things a direction word can name] (adopt)
13. **Motion density & readable beats.** Aim each beat around one primary exchange (~2–3 clear body clauses, zero joint angles); never cut the user's fight for density—note the risk and offer per-shot `plan-b/` prompts when multi-shot splicing helps.
    - Do: "Do not cut the scene by default."
    - Source: [dropped-actions § the motion-unit budget] (adopt); [control-ceiling § detail level is an inverted U] (try); [body-state] (try)

## Render checks
- Every named action appears, in the named order, with no neutral pose reset or state disposal between exchanges. [dropped-actions] [continuous-combat-state]
- A reaction never starts before its contact; a miss shows no knockback; a block and a clean hit read differently. [conservation-laws] [action-outcome-branching]
- The hip and torso move before the arm; planted support feet hold without sliding. [body-state] [reference-frame-holds]
- The end pose comes from the exchange, not the start pose again. [continuous-combat-state]
- None of the eight persistence failures appear: no uncaused advantage reversal, knowledge teleportation, injury amnesia, fatigue reset, geography amnesia, ownership reset, pose reset, or emotion decal. [continuous-combat-state]
- The partner does not move before the contact; the trunk answers it through the support chain. [contact-lifecycle]
- Left and right limbs stay with the same fighter; screen direction holds across cuts. [reference-frame-holds] [continuity-across-cuts]
- The hand count never goes above two per person. [extra-hands]
