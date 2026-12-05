---
card: hands-object
title: Hands and Objects
use_when: hands open, close, lift, attach, pour, type, or manipulate an object or its parts
---
# Hands and Objects

Covers causal human-object interaction (HOI): product demos, UGC unboxing, latches/zippers, pouring, tool use, and handoffs. Pair with `cards/ugc-capture.md` for phone or POV rigs.

## Directing
- **Name the exact grip shape (never vague `"holds it"`):** Match the hand's shape to the object's affordance so fingers have a concrete mechanical job—`power grip` (wrapped on a bottle or handle), `precision pinch` (thumb + index on a zipper pull, coin, or clip), `tripod` (pen), `hook` (strap or rail), `lateral/key pinch` (card or key), or `palm support` (steadying a base)—while keeping the object rigid.
- **Anchor both hands persistently:** Give each hand a stable anatomical side + visual anchor (`left wrist with the matte black watch`, `bare right hand`) and reuse that identity rather than role labels like `"the zipper hand"`.
- **Two-agent handoff overlap & cutting across impossible insertions:** On a person-to-person handoff, show both grips holding opposite parts of the object simultaneously for a beat before the giver releases. When a deep insertion (sliding a phone into a tight pocket/pouch) risks finger-mesh fusion, either keep it short, close, and single-handed, or **cut cleanly across the insertion** (`open empty -> match cut -> resting inside`).
- **Separate closure, opening, and visibility:** Unlatching a clasp or pulling a zipper slider only releases the fastener—it does *not* swing the lid/panel open or reveal the contents. Direct release -> opening movement -> camera sightline as distinct causal steps.
- **Respect the contact lifecycle & omit empty holders:** Approach -> contact -> manipulate -> release -> withdraw/regrasp. Release an occupied hand's first item before reaching across space to a new part. Once an item is out in a hand (earbuds, glasses, pen, tool, card), omit its empty secondary case, pouch, sleeve, or cap unless the hand actively manipulates that holder—naming an empty holder spawns a duplicate item inside it—and keep hand custody explicit across turns.
- **Camera sightline:** Ensure the camera support leaves needed hands free and looks into the working side—e.g., over-the-shoulder or high 3/4 framing to show thumbs typing on a phone screen.

## Rules
1. **Name the parts first.** Introduce the object's relevant parts, hinges, or fasteners before hands manipulate them so parts do not morph mid-shot.
   - Say: "A small walnut box, one front brass flip clasp, a lid hinged at the rear that opens away from the camera."
   - Say: "The clasp releases first. Then the lid rises."
   - Source: [object-affordance-state] (adopt); [object-affordance-state § Parts, then state] (adopt)
2. **State the property; do not infer it from the name.** If weight, fragility, rigidity, or emptiness matters to how a hand handles the prop, state it visibly.
   - Say: "She lifts the small, empty plastic crate onto the shelf with one hand."
   - Source: [object-affordance-state § Feasibility has three answers] (adopt)
3. **Released, open and visible are three states.** Keep fastener state, panel geometry, and interior visibility distinct—unzipping teeth is not pulling a bag open.
   - Say: "Only the teeth passed by the slider separate."
   - Source: [object-affordance-state § Refinements from] (adopt); [manipulation-state-failures] (try)
4. **Name each hand by side and anchor.** Keep one visual identity per hand across the whole clip even as its task changes.
   - Say: "The left hand, with the black watch, braces the bag."
   - Source: [persistent-hand-identity] (adopt)
5. **Give each phase its hands, its change and what stays.** Make clear which hand stabilizes, which hand manipulates, what changes state, and what remains still during each phase.
   - Say: "Start with the front panel aligned and the inside hidden."
   - Source: [object-affordance-state § A manipulation in phases] (adopt)
6. **Write contact as a lifecycle.** Trace approach, contact, manipulation, and release cleanly so limbs stay connected and intentional.
   - Say: "The right thumb approaches the front clasp and flips it up."
   - Say: "As the lid turns, the right fingers keep hold of its edge and slide a little toward the far corner."
   - Source: [contact-lifecycle] (adopt); [contact-lifecycle § Three points that make the phases usable] (adopt)
7. **Release, reach, regrasp between two parts.** Let a hand release its first part and travel visibly before taking a new grip; a held prop moves with its hand until set down and released.
   - Say: "The right hand lets go of the pull, moves to the panel lip and grips it."
   - Say: "she sets the jar on the counter and lets go"
   - Source: [manipulation-state-failures] (try); [object-affordance-state § A held object moves with the hand] (adopt)
8. **Bind each action to one person, one object and one part** whenever multiple actors or props share the frame.
   - Say: "The mechanic in the grey cap stands on the left side and holds the handlebar and the seat still with both hands for the whole shot."
   - Source: [instance-grounded-interaction] (adopt)
9. **The camera must see the part that changes.** Free both hands via the rig when needed, angle the opening toward the lens, and keep moving flaps from blocking the view.
   - Say: "Chest-mounted phone, pitched down toward the counter. The opened mouth of the tote faces the camera."
   - Source: [camera-sees-the-outcome] (adopt)
10. **Few hand-contact changes per clip.** Keep grip switches economical per shot; when a sequence requires many delicate handoffs across cuts, note the contact-density risk and offer per-shot Plan B prompts if helpful.
    - Say: "The right hand grips the zipper pull. The left hand, with the black watch, braces the bag."
    - Source: [extra-hands] (adopt); [persistent-hand-identity] (adopt)
11. **Carry the state across a cut.** Start each shot with the exact grip and part-state left at the end of the preceding shot.
    - Source: [scene-state-continuity] (adopt); [manipulation-state-failures § The failure cards] (try)
12. **Match grip shape, overlap handoffs, and cut across fusion-prone insertions.** Give each hand an affordance-matched grip (`power grip`, `precision pinch`, `tripod`, `hook`, `lateral pinch`, `palm support`), overlap both grips briefly during person-to-person handoffs, and cut across deep pouch insertions rather than lingering on an impossible contact frame.
    - Say: "HER bare right hand precision-pinches the brass coin between thumb and index finger while HIS left hand wraps underneath in an open palm support; both hands touch opposite edges of the coin for a beat before HER fingers open and withdraw."
    - Source: [grip-and-handoff] (adopt)

## Render checks
- Every part the hands act on exists in the first frame, and no unnamed part appears. [object-affordance-state]
- The part moves the way its mechanism allows; the state before shows, and the state after follows. [object-affordance-state]
- The panel does not move and the inside does not show while the slider still moves. [manipulation-state-failures]
- The release happens before the new grip; the reaching hand stays joined to its forearm. [contact-lifecycle]
- The contact shape fits the part (a pinch on a small latch, not a flat palm). [contact-lifecycle]
- The anchor stays on the correct hand; a returning hand matches the hand that left. [persistent-hand-identity]
- The hand count never goes above two per person. [extra-hands]
- The camera shows the result, not only the act of opening; no hand holds the camera. [camera-sees-the-outcome]
- After a cut, the first frame matches the last frame of the shot before. [manipulation-state-failures]
