---
card: format-natural-language
title: Natural-Language Representation Authoring
use_when: authoring the prompt in flowing prose or beat-labelled natural language
---
# Natural-Language Representation Authoring

Natural language is the representation authoring language of **perceptual flow, sensory atmosphere, continuous coarticulation, and nuanced human micro-behavior**. See `examples/rooftop-katana-prose/prompt.txt`.

## Directing
- **Scale prose depth conditionally to scene complexity—never chat-truncated, never backfill-padded:** Do not compress rich multi-beat or multi-shot scenes into a ~1,500-character chat summary (`~2,800–3,800` chars fits `dreamina-web`'s `4,000`-char ceiling; `~3,000–5,500+` chars fits complex `fal`/API sequences via real stage geography, light sources, cloth/surface textures, custody locks, and full `support -> initiation -> trajectory -> contact -> reaction -> recovery` arcs, as in `examples/rooftop-katana-prose/prompt.txt`). Equally, let quiet single-beat or atmospheric holds stay naturally restrained without padding or empty adjectives.
- **Let prose carry breath, texture, and connected transitions:** Use crisp paragraph or shot breaks (`Shot 1 (0s-5s): ...`) when multi-shot cuts are intended, while keeping single-take scenes fluid as ordered phases (`load -> strike -> recover`) inside one continuous block.
- **Anchor clarity inside the flow:** Reuse stable subject handles (`RONIN` / `RED` or a consistent two-feature anchor), specify anatomical vs. screen sides (`screen-left`, `her bare right hand`), and state cause before effect so flowing prose never turns into mushy ambiguity.
- **Weave format-free directing logic invisibly into plain sentences:** VDL beat density (~2–3 rich beats per 10s), proximal-to-distal Laban drive, continuous causal chains (`carried_state -> action -> feeds_into`), spatial attractors, bounded sakuga distortion, and phase-state hand roles belong just as much to prose as to YAML or XML—express them as vivid physical sentences with zero tags or code keys.
- **Respect route profiles:** Only apply the 4,000-character limit when targeting `dreamina-web` (`PROFILES.md`).

## Rules
1. **Prose for mood and cause.** Leverage natural language for atmosphere, tactile detail, and causal flow, using clear shot or beat structure whenever long multi-step sequences could blur together.
   - Do: "Use prose for mood, cause and what the viewer sees. Do not trust it alone for exact numbers or long event lists."
   - Source: [natural-language § what this means when you write one] (none)
2. **Number the shots on Seedance.** For multi-shot Seedance prompts, number each shot clearly and establish framing, staging/action, and audio cleanly within each cut.
   - Do: "On Seedance 2.0, number the shots. In each shot write camera or transition, then action, then position, then audio."
   - Source: [natural-language § what this means when you write one] (none); [seedance] (none)
3. **One stable label per person.** Give every character a consistent, unambiguous identifier anchored by two or three static visual traits, avoiding ambiguous pronouns when two people interact.
   - Do: "Give each person one short label and use it at every mention. State left and right."
   - Do: "Each subject gets one stable label defined by two or three static features and reused at every mention"
   - Source: [natural-language § what this means when you write one] (none)
4. **Labels keep beat order.** Clear shot or beat headings help scope attention across sequential actions without sacrificing natural prose inside each beat.
   - Source: [natural-language] (none)
5. **Describe the wanted result.** Frame exclusions positively (`dry matte stone`, `empty wooden counter`) rather than listing unwanted nouns that can leak into generation.
   - Do: "Describe the result you want. Do not name the thing you do not want."
   - Source: [natural-language § what this means when you write one] (none); [seedance] (none)
6. **Route-aware length.** Only `dreamina-web` imposes the 4,000-character entry ceiling; if compressing for Dreamina web, lock essential user requirements first and trim only decorative redundancy.
   - Do: "Stay inside the target model's character limit (Dreamina: 4,000)."
   - Do: "Mark the protected requirements first."
   - Source: [natural-language] (none); [requirement-ledger § a shortened prompt keeps protected requirements] (try)
7. **Sub-second timing stays out.** Keep `on twos`, `hit-stop`, and frame counts in `edit-note.txt`, leaving clear contact and held poses in the prose.
   - Do: "Do not write them in the prompt as if they were controls."
   - Source: [production-stage-carrier § the edit note] (adopt)
8. **Anchor invariants across many cuts.** Pure unmarked prose across many cuts risks identity and spatial drift—reinforce persistent anchors or pair with YAML/XML structure when cut count climbs.
   - Do: "Prose-only across 5 cuts will drift — add order + invariants."
   - Source: [natural-language] (none)
9. **A word is not control.** Writing a constraint in prose proves representation, not pixel execution—always verify in the render.
   - Do: "After a render, check each control in the picture. A word in the prompt proves nothing."
   - Source: [natural-language § what this means when you write one] (none)

## Render checks
- Each shot's beats appear in the labelled order; a reaction never starts before its contact. [natural-language § what this means when you write one]
- Each label stays with the same person: look, side and facing hold in every shot. [seedance]
- No excluded thing appears; a named unwanted thing in the picture means it leaked. [natural-language]
- No essential requirement was lost in a shortened prompt. [requirement-ledger]
- The held end pose is there; stepping and hit-stop come from the edit, not the model. [production-stage-carrier]
