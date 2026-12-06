---
card: acting-dialogue
title: Acting and Dialogue
use_when: a person or animal/creature reacts, listens, thinks, looks, or speaks, and subtle behavior or voice carries the scene
---
# Acting and Dialogue

Covers natural human performance layers—attention, gaze, head, face, breath, posture, gesture, and spoken dialogue delivery. Pair with `cards/ugc-capture.md` for creator/talking-head clips or `cards/hands-object.md` when demonstrating a prop while speaking.

## Directing
- **Kill the default "talk-show host" AI tell—set a `civilian` or `casual creator` register first:** Video models default to high, flat broadcast-presenter energy, pasted mouth-only smiles, symmetric presenting hands, and locked lens stares. Unless the brief literally asks for a TV host, direct a **low/neutral energy baseline** that spikes briefly on the real beat or key word and drops back, with relaxed/off-center posture, asymmetric gestures, and natural glances to the prop or off-axis.
- **Convert static realism lists into a beat-keyed schedule:** Never write `"blinks, breathes, natural expressions"`. Key involuntary micro-behaviors to specific moments (`pre-line breath` -> `eyes -> head -> torso` lead -> `small forward lean + accent on the key word` -> `blink right after` -> `cheeks lift and eyes crease` on an earned smile -> `shoulders settle`), giving each beat its own non-uniform schedule.
- **Cross-species seven layers (for animals & creatures):** Map the same functions to species-true signals—flank/gill breathing, ears/eyes orienting before the head, tail/crest/hackle affect, four-support or body-wave root-to-tip motion, bilateral asymmetry, and positive coat/feather/scale texture.
- **Direct subtext, suspense vs. surprise, and shot scale from story intent:** Separate what the viewer knows from what each character knows (*suspense* shows the concealed ring under the table to the viewer while the listener stays unaware; *surprise* holds the reveal back). Turn inner feelings (`"betrayed"`, `"distrust"`) into concrete prop handling, interrupted reaches, or averted gaze; remember that shot juxtaposition shifts emotional valence conditionally rather than forcing arbitrary emotions onto a blank face, and that a wide frame can express isolation or grief better than a reflex close-up.
- **Keep exact dialogue locked; direct delivery & sound glue separately:** Preserve user lines verbatim, fit clip duration comfortably (`seconds ≈ words / wpm * 60`), interweave breath and recovery with speech, and keep continuous room tone or purposeful J-cut/L-cut bridges across cuts without unasked score.

## Rules
1. **Start from an event.** Tie each micro-behavior to the moment that triggers it—an inhale before speaking, eyes tracking an object, shoulders dropping after a line—rather than pasting generic realism adjectives.
   - Say: "He takes a small breath, then says, "This is the one I keep.""
   - Say: "After the sentence his shoulders drop slightly."
   - Source: [event-motivated-behavior] (try)
2. **Pick the layers the scene needs.** Select only the performance layers visible in the framing (attention, eyes, head, face, breath, posture, hands) and let them unfold in a natural staggered order rather than all on the same frame.
   - Say: "His eyes settle on the blue star, and his head follows only slightly."
   - Source: [layered-performance-timing] (adopt)
3. **Write visible behaviour in plain words.** Keep FACS AU codes, Effort labels, and abstract emotion nouns out of the prompt; describe subtle physical motion with anatomical clarity.
   - Say: "A small inner-brow rise appears and his lips press together briefly."
   - Say: "He does not smile fully."
   - Source: [layered-performance-timing § Seven rules] (adopt)
4. **Visible display is not private state.** Direct only what the lens sees; express dramatic irony through framing and where the character's gaze does or does not land.
   - Say: "his shoulders drop and he breathes in short pulls"
   - Source: [event-motivated-behavior § Visible display is not private state] (try)
5. **Let the shot scale decide.** Match micro-expressions to close/medium framing, or shift the performance into posture and silhouette in wide shots rather than silently losing the beat.
   - Source: [layered-performance-timing § When the shot cannot show the detail] (adopt)
6. **Lock the words; direct the delivery apart.** Keep exact spoken wording intact while directing tone, stress, cadence, and mouth sync cleanly beside it.
   - Say: "A says the exact line: "You telegraphed it.""
   - Say: "A says it in a quiet, conversational voice, with light emphasis on "telegraphed"."
   - Source: [dialogue-delivery] (adopt); [dialogue-delivery § Seven rules] (adopt)
7. **Fit the line to the clip.** Estimate speaking time (`T = words / wpm * 60`) so the clip duration leaves breathing room without rushing or clipping the line.
   - Source: [speech-duration] (try); [dialogue-delivery § Seven rules] (adopt)
8. **No fillers on a schedule.** Use a pause or hesitation only when character thought motivates it; never inject mechanical filler syllables or emotion-to-pitch formulas.
   - Source: [dialogue-delivery § Seven rules] (adopt)
9. **Join speech and body through events.** Let speech overlap naturally with physical recovery or gesture, with lip movement matching the spoken line.
   - Say: "A starts speaking while still recovering from the last move."
   - Say: "The mouth movement matches the words."
   - Source: [dialogue-delivery] (adopt)
10. **Printed text is not speech.** Clarify when words on signage, cards, or packaging are silent visual graphics so the model does not voice them aloud.
    - Say: "the printed word NEW is on-screen text, not spoken dialogue"
    - Source: [dialogue-delivery § Seven rules] (adopt)
11. **Two speakers: write the turns.** Choreograph turn-taking, listening reactions, and deliberate interruptions explicitly.
    - Source: [dialogue-delivery § Turn-taking] (adopt)
12. **Count gaze, face and line units.** When estimating clip density, treat a gaze shift (`0.5`), a unified facial expression change (`1.0`), and a short spoken line (`0.5`) lightly so subtle performance beats are budgeted realistically.
    - Source: [dropped-actions § How to count] (adopt)
13. **Civilian energy baseline, beat-keyed schedule, and species signals.** Anchor candid humans in a quiet civilian/casual baseline rather than broadcast-host hype, engage cheeks and eyes together on genuine smiles (`cheeks lift and eyes crease`), schedule micro-behaviors across the beat instead of static lists, and map the same aliveness layers to species-true animal signals.
    - Source: [civilian-register-and-schedule] (adopt)
14. **Subtext, information inequality, and acoustic continuity.** Express inner tension through observable prop/gaze behavior rather than abstract mood labels, protect private evidence when building suspense, and sustain room tone across conversational cuts.
    - Say: "He rereads the page, withdraws his hand, then resumes a neutral expression."
    - Source: [viewer-state-and-information-flow] (adopt)

## Render checks
- The face changes only after the cause is seen (the gaze comes first). [layered-performance-timing]
- The layers arrive in the written order, not all in the same frame. [layered-performance-timing]
- The requested side of the face moves, and the response stays as small as written. [layered-performance-timing]
- A face detail too small for the shot is reported as unknown or a framing problem. [layered-performance-timing]
- The locked words are spoken exactly, with no unasked filler or breath noise. [dialogue-delivery]
- The line fits its interval and does not rush. [dialogue-delivery]
- The emphasis is on the named word; the mouth and the sound match when visible. [dialogue-delivery]
- The inhale comes before the line, and the settle after the sentence. [event-motivated-behavior]
- The gaze moves with the object and returns; it does not lock or wander. [event-motivated-behavior]
- The speaker's voice stays the same across the clip. [dialogue-delivery]
