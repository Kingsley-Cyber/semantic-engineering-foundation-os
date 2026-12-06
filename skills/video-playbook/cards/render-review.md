---
card: render-review
title: Render Review
use_when: the owner brings back a rendered video clip and asks what failed, whether it passed, or how to repair the prompt
---
# Render Review

Guides post-render evaluation, failure attribution (planning fault vs. model execution fault), surgical single-variable repair, and proposing a `render-log.md` entry.

## Directing
- **Judge observed fidelity honestly:** Score every essential user obligation independently as *success*, *failure*, or *indeterminate / occluded* (occlusion is never an automatic pass).
- **Separate director inventions from user requirements:** If an unrequested camera flourish or extra prop detail missed, note it without failing the user's core brief; if an essential user action vanished (e.g., microphone never clipped on), even a gorgeous clip fails.
- **Do not penalize the raw clip for `edit-note.txt` items:** Stepped twos, hit-stop, and post-trims belong to the editing stage, not the raw 24 fps render.
- **Surgical repair across Frame, Shot, and Assembled Sequence (`A -> B -> C`):** Clips can look great individually yet fail sequence comprehension across cuts (flipped axis, leaked secret, broken `eye-trace`). Patch only the responsible clause, montage order, or reference role—never try to fix a missing causal beat by piling on flattering adjectives—and escalate to references or shot splitting (`plan-b/`) when prose hits its ceiling.

## Rules
1. **Watch, then two passes.** View once at real-time playback, then check a still at delivery crop against identity/world anchors, then scrub motion transitions for weight transfer and overlap.
   - Do: "First check a still against the approved frame."
   - Source: [render-review § the review, step by step] (adopt)
2. **Hard gates before aesthetics.** Verify identity and limb/hand count, spatial continuity, critical contacts, causal state changes, beat order, and camera sightline before rating visual polish.
   - Source: [control-ceiling § hard gates come before any aesthetic score] (try); [render-review § the primary outcome is complete essential-action success] (adopt)
3. **Check every named event.** Confirm that every essential action appears in causal order without reactions preceding contact.
   - Do: "A picture that looks good is not proof that the sequence was done."
   - Source: [dropped-actions] (adopt)
4. **Score each requirement.** Keep *represented*, *delivered*, and *observed fidelity* separate, reporting each obligation as success, failure, or indeterminate without turning your own creative embellishments into user failures.
   - Do: "A detail the director invented never becomes the user's requirement."
   - Source: [requirement-ledger § three outcomes] (try)
5. **Route the failure.** Attribute appearance/identity drift to reference images or role binding, and dropped/garbled actions to staging density or single-clip capacity.
   - Do: "A still failure points to the source image or its role."
   - Source: [render-review § keep the two scores apart] (adopt)
6. **Find the symptom's page.** Pinpoint the last clean frame and first broken frame, then consult the playbook's failure patterns (thin-line anime atlas, manipulation state cards, extra-hands) as testable hypotheses.
   - Do: "Read each cause as a candidate to test, not as a proven cause."
   - Source: [control-ceiling § repair the earliest broken layer] (try); [thin-line-anime-failures § the atlas] (adopt); [manipulation-state-failures § the failure cards] (try)
7. **Hands and object parts.** On extra-hand bugs, lower grip-switch complexity and reinforce left/right wrist anchors; on premature bag/lid opening, separate fastener release from panel motion into explicit phases.
   - Do: "Reduce the identity burden."
   - Do: "Write each state change as its own phase, with the hand contact that causes it"
   - Source: [extra-hands] (adopt); [manipulation-state-failures] (try); [render-review § check a manipulation frame by frame] (adopt)
8. **Patch only the responsible part.** Isolate the exact clause, tag, or reference responsible while locking everything that already worked; a total rewrite discards your baseline.
   - Source: [render-review § repair] (adopt); [control-ceiling § failure signatures point to the layer to repair] (try)
9. **One changed input per retry.** Hold the champion prompt fixed except for one targeted change so you know what caused the improvement.
   - Do: "Retry with one changed input and write down which visible defect improved."
   - Source: [render-review] (adopt); [render-review § repair] (adopt)
10. **Stop rewording at the ceiling.** When repeated phrasing tweaks fail on the same motion or angle, switch carriers—add a pose/motion reference clip, split shots (`plan-b/`), or finish timing in the edit.
    - Do: "Before adding words to a failing prompt, ask whether prose can carry the missing thing."
    - Source: [control-ceiling § the stopping rule] (try)
11. **A dropped action needs a fitting remedy.** Match the fix to why the beat vanished (reach gap, occluded angle, or clip overload), offering shot-by-shot generation when a single clip is overpacked.
    - Do: "Do not cut the scene by default."
    - Source: [dropped-actions § remedies depend on the failure] (adopt)
12. **Sequence-level (`Level C`) review & no adjective band-aids.** Review assembled shots together for viewer knowledge, screen direction, `eye-trace`, and montage inference—repairing missing evidence or cut order rather than adding decorative words.
    - Do: "Do not try to fix a missing causal beat by adding more flattering or dramatic adjectives to the prompt."
    - Source: [render-review] (adopt); [viewer-state-and-information-flow] (adopt); [spatial-blocking-and-stage-map] (adopt)
13. **Log the take.** Draft a concise `render-log.md` entry for the owner (date, model + route, symptom, and *planning fault* vs. *execution fault*) without editing playbook files yourself.
    - Source: [render-review § the review, step by step] (adopt)

## Render checks
- Every essential requirement holds, with its visibility and final state. [render-review]
- Each requirement is reported as success, failure or indeterminate. [render-review]
- The still passes at the final crop, not only at full size. [render-review]
- At least one drawing shows a changed overlap or a weight transfer. [render-review]
- A beautiful clip with a broken contact or a broken identity fails. [control-ceiling]
- The count is right and negations hold. [requirement-ledger]
- Every named action appears, in the named order. [dropped-actions]
- The hand count never goes above two per person. [extra-hands]
- An object part moves only after the hand contact. [manipulation-state-failures]
- The retry changed one input, and the log line names the defect that improved. [render-review]
