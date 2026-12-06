---
card: format-json
title: JSON Representation Authoring
use_when: authoring the prompt natively as one valid JSON document
---
# JSON Representation Authoring

JSON is the representation authoring language of **explicit typed records, phase-state contracts, and modular variant editing**. See `examples/acting-mic-json/prompt.json`.

## Directing
- **Use JSON for crisp state & event contracts—and weave any creative pattern freely:** Causal chains, typed `support_chain`/`contact` graphs, VDL `motion_density` & `kinetic_chain` budgets, spatial attractors, and phase-state `pre_state -> action -> post_state` contracts are format-free—combine only the fields your scene needs inside clean JSON objects and arrays.
- **Keep values visually concrete & context-scaled:** Booleans and numbers organize structure, but video models synthesize pixels from concrete visual descriptions—never assume `"physics_accurate": true` does anything on its own. Write uncompressed world, light, custody, and `support -> initiation -> contact -> reaction -> recovery` string values when multi-beat complexity calls for it (`~2,800–3,800` chars on `dreamina-web`; `~3,000–6,000+` chars on uncapped `fal`/API routes), while keeping minimal single-beat scenes lean without filler.
- **Strict RFC 8259 syntax:** Double quotes, no trailing commas, no comments, and ordered JSON arrays `[...]` for anything temporal.

## Rules
1. **A typed value is not a command.** Booleans or numbers in JSON do not force a video generator to obey constraints mechanically—pair clean keys with vivid visual strings.
   - Do: "Do not expect the model to obey a field because it is typed (`true`, a number)."
   - Source: [json § what this means when you write one] (none); [representation-semantic-fidelity § not adopted] (adopt)
2. **Specific words in the values.** JSON braces never sharpen a vague adjective; put concrete anatomy, contact surfaces, and light into string values.
   - Do: "JSON does not make a vague word exact. Put specific, timed detail in the values."
   - Source: [json § what this means when you write one] (none)
3. **Time order lives in an array.** Place shots, phases, and sequential beats inside JSON arrays `[...]` so temporal order is explicit.
   - Do: "Keep a timeline in an array, in order."
   - Source: [json § what this means when you write one] (none)
4. **One label per person.** Define each actor or tracked prop under `"cast"` / `"props"` with a stable key and reuse that exact identifier across every beat record.
   - Do: "Each subject gets one stable label defined by two or three static features and reused at every mention"
   - Source: [hybrid] (none); [seedance] (none)
5. **No negative key.** Never include `"negative_prompt"` or `"negative"` noun arrays inside the JSON prompt; describe wanted surfaces positively.
   - Do: "Do not put a `negative_prompt` key inside the prompt text."
   - Source: [json § what this means when you write one] (none); [seedance] (none)
6. **JSON is a first-class prompt language.** Author JSON directly with expressive visual values—rejecting mandatory prose compilation.
   - Do: "JSON is a first-class prompt language here: write it directly, with plain-word values."
   - Do: "Rejected as a mandatory rule."
   - Source: [json] (none); [representation-semantic-fidelity § not adopted] (adopt)
7. **JSON excels at controlled variants.** Swap a single camera, lighting, or prop field cleanly across test runs while holding the rest of the JSON structure identical.
   - Do: "JSON helps most when you re-run and edit variants."
   - Source: [json § what this means when you write one] (none)
8. **Compare formats holding scene meaning constant.** When testing JSON against YAML, XML, or prose, keep participants, contacts, camera, and duration identical.
   - Do: "No format wins in general. Test on the target model with the same scene in each format."
   - Source: [json § what this means when you write one] (none)
9. **Sub-second timing stays out.** Route `on twos`, `hit-stop`, and frame counts to `edit-note.txt` rather than JSON fields.
   - Do: "Do not write them in the prompt as if they were controls."
   - Source: [production-stage-carrier § the edit note] (adopt)

## Render checks
- The beats come in the order of each `beats` array, shot by shot. [json § what this means when you write one]
- No key name ("start", "beats") or brace shows as on-screen text. [json]
- Each `cast` name stays with the same look, side and facing. [seedance]
- No excluded thing appears. [seedance]
- The render follows one version of the scene, not a blend. [representation-semantic-fidelity § what to look for in the render]
