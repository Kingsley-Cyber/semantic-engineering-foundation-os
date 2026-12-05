---
card: format-xml
title: XML Representation Authoring
use_when: authoring the prompt natively as one well-formed XML document
---
# XML Representation Authoring

XML is the representation authoring language of **ordered temporal spans, shot/beat boundaries, and inline semantic role attribution**. See `examples/sakuga-dojo-xml/prompt.xml`.

## Directing
- **Flex between two native XML topologies depending on scene & budget:**
  - *Role-Attributed Shot XML* (`<clip>` -> `<shot id="1" span="0s-5s">` -> `<strike by="RED" on="BLUE" limb="right_shin" outcome="blocked">...</strike>`): Best when multi-shot boundaries, explicit attacker/defender role attributes, and full prose clarity matter (`examples/sakuga-dojo-xml/prompt.xml`).
  - *Compact Attractor / Beat-Score XML* (`<video>` -> `<k>` spatial attractor, geography & repeatable attack motif + `<r>` axis/custody invariants + `<b t="..." effort="...">` dense visual beats): Strong for tight character budgets or rapid weapon exchanges (`examples/rooftop-attractor-score-xml/prompt.xml`), **provided you obey four empirical rules:**
    1. **Match `t="..."` spans to actual API clip duration:** Writing `dur="15"` in `<video>` does *not* override a 5s or 10s provider setting—beats past the real clip ceiling simply get dropped.
    2. **Visual mechanics beat symbolic algebra:** Models cleanly decode `<k>` spatial attractors (`gate on screen-left with 2 stone steps`, `WHITE guarding gate`, `2 hands per hilt`, `clear X blade lock`), while ignoring uncalibrated decimals/calculus (`W.5T.7S.9F.6`, `dt/dtau`, `geodesic`)—translate Effort and curves into short concrete body/blade phrases.
    3. **Lock screen-left / screen-right explicitly:** Terse shorthand (`CR +half-body L`) flips the 180° axis between beats—state `WHITE stays screen-left, CRIMSON stays screen-right` explicitly.
    4. **Hold drawn-weapon custody through wind-ups:** Terse verbs (e.g., bare `"CR winds"` mid-fight) can snap any drawn/unholstered weapon (blade, firearm, staff, bow) back into its scabbard/holster/sling—state explicit hand custody (`"drawn weapon stays gripped in..."`) during wind-ups.
- **Weave format-free creative patterns into XML whenever they help:** Causal chains (`carried_state -> action -> feeds_into`), VDL pacing/weight (`motion_density`, `kinetic_chain`, `effort`), and phase-state hand roles (`stabilizing_hand` / `acting_hand`) are not YAML-only—express them freely as XML attributes or child elements whenever the scene calls for them.
- **Keep one root element & valid escaping:** Ensure well-formed XML (`&amp;`, `&lt;`, quoted attributes, matching close tags) and never use `<![CDATA[`.
- **State each fact once—scaling depth to scene context:** Put world geometry, light/surface tokens, and cast wardrobe/custody locks in header tags (`<cast>`/`<world>` or `<k>`), and write full `support -> initiation -> contact -> reaction -> recovery` visual sentences inside beat tags on multi-beat action (`~2,800–3,800` chars on `dreamina-web`; `~3,000–6,000+` chars on uncapped `fal`/API routes when complexity warrants), while keeping simple single-shot clips clean and unpadded.

## Rules
1. **XML carries the ordered shot list.** Structure cuts and beats as ordered child elements (`<shot>`, beat elements) so sequence boundaries are unmistakable.
   - Do: "Use XML for the ordered shot list: one element per shot, in order."
   - Source: [xml § what this means when you write one] (none)
2. **Plain visible motion inside tags.** Tags scope attention and bind roles; write vivid, concrete visual behavior inside element bodies rather than telegraphic code tokens.
   - Do: "Write the action inside each shot as plain sentences."
   - Source: [xml § what this means when you write one] (none)
3. **Tags organize semantics, not vendor execution.** Unless using a vendor's own documented native tag dialect, treat XML tags and attributes as semantic attention structure rather than magic API commands.
   - Do: "Do not invent tags and expect them to act. Only a model's own documented tags are trained."
   - Source: [xml § what this means when you write one] (none); [representation-semantic-fidelity § tag syntax is not the creative knowledge] (adopt)
4. **One label per person.** Bind each character in `<cast>` to one uppercase or distinct `id`/`name` attribute and reuse it in every `by`, `on`, and `performer` attribute and beat text.
   - Do: "Each subject gets one stable label defined by two or three static features and reused at every mention"
   - Source: [hybrid] (none); [seedance] (none)
5. **Each fact once.** Avoid repeating static wardrobe descriptions or camera setup inside every beat tag.
   - Do: "Do not repeat in XML what another part already holds."
   - Source: [xml § what this means when you write one] (none)
6. **No negative tag.** Never include `<negative>` noun lists; express desired clean surfaces and framing positively.
   - Do: "Do not write a `<negative>` tag. Describe the wanted result."
   - Source: [xml § what this means when you write one] (none); [seedance] (none)
7. **First-class XML authoring.** Ship clean XML directly without mandatory prose flattening; watch tag character overhead only when targeting `dreamina-web` (`4,000` chars), not on `fal` or API routes.
   - Do: "Rejected as a mandatory rule."
   - Source: [xml] (none); [representation-semantic-fidelity § not adopted] (adopt)
8. **Balance attributes and text naturally.** Use attributes for compact structural bindings (`n`, `span`, `by`, `on`, `angle`, `move`) and element text for visible physical action.
   - Do: "The papers here say nothing about what goes in an attribute and what goes in the text"
   - Source: [xml § what this means when you write one] (none)
9. **Sub-second timing stays out.** Route `on twos`, `hit-stop`, and frame counts to `edit-note.txt` rather than XML attributes.
   - Do: "Do not write them in the prompt as if they were controls."
   - Source: [production-stage-carrier § the edit note] (adopt)

## Render checks
- The beats come in the order of the elements of each `<shot>`, shot by shot. [xml § what this means when you write one]
- No tag name ("shot", "strike", "start") or bracket shows as on-screen text. [xml]
- Each `<person name>` stays with the same look, side and facing. [seedance]
- No excluded thing appears. [seedance]
- The render follows one version of the scene, not a blend. [representation-semantic-fidelity § what to look for in the render]
