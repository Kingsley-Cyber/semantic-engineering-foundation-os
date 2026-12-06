---
card: format-yaml
title: YAML Representation Authoring
use_when: authoring the prompt natively as one semantic YAML document
---
# YAML Representation Authoring

YAML is the representation authoring language of **persistent scene state, clean hierarchical invariants, prop affordances, and variant-friendly direction**. See `examples/ugc-slingbag-yaml/prompt.yaml`.

## Directing
- **Choose the cleanest YAML topology for the scene—defaulting fights & Seedance `r2v` to Flat Call-Sheet YAML (`~2,000–2,900` chars):**
  - *CPCS Flat Call-Sheet YAML (proven strongest on Seedance 2D anime fights & `reference-to-video`)*: Flat top-level keys—`look`, `reference`, `setting`, `cast`, `action` (continuous `2.0–2.5s` active-voice exchange windows for fast striking, or ordered beats), `facial_acting`, `movement_quality`, `sakuga_fx`, `camera` (one continuous medium-wide shot for unbroken fights), and `audio` (`examples/boxing-counter-cpcs-yaml/prompt.yaml`). Focuses 100% of cross-attention on style and continuous motion with zero nested-dict waste!
  - *Phase-State & Affordance YAML*: `capture` + `object.parts` + `- phase:` tracking `stabilizing_hand`, `acting_hand`, and `state_after` for latches, zippers, and containers (`examples/ugc-slingbag-yaml/prompt.yaml`).
  - *Flowing Causal-Chain / Bounded-Distortion / VDL YAML (`.yaml` / `.vdl`)*: `carried_state -> action -> feeds_into` or scoped `bounded_distortion` / `motion_density` beats when multi-shot cuts or extreme perspective bursts warrant structured beat blocks (`examples/sakuga-overpass-causal-yaml/prompt.yaml`, `examples/sakuga-corridor-distortion-yaml/prompt.yaml`, `examples/neon-alley-unified-vdl/prompt.vdl`).
- **Never split contacts into `contact: {a:, b:, mode:}` or `chain: a->b->c` sub-dicts:** Isolating body parts in `{a:, b:}` sub-objects detaches nouns from active verbs—triggering bare-skin anatomical insert cuts (e.g., `"exposed ribs"` lifting shirts) or hugging priors (`"armpits"`). Write initiation, tells, clothed contact surfaces, and reactions as connected active-voice sentences inside `action`.
- **Keep causal steps & axis anchors inline—avoid detached ID pointer indirection:** Putting `C01..C23` in a separate map and referencing bare IDs (`execute: [C18, C19]`) 150 lines later flips the 180° screen axis mid-clip, while bare snake_case symbols (`A_spinning_aerial_kick`) drop mid-turn landmarks.
- **Visual picture in the prompt; rubrics in companion notes:** Never put fake float vectors (`normal: [0, 0, -1]`), broad `negative:` noun dumps, rejected `decision.alternatives`, `confidence: 0.85`, simulator codes (`Lane 6`), or `failure_if:` strings in the prompt.
- **Put time order in `- ` sequences or chronological time windows (`0.0-2.5s`), quote strings safely, and skip YAML `&anchors`:** Avoid `&anchor` / `*alias` and bare YAML 1.1 boolean traps (`on`, `off`, `no`, `yes` as unquoted keys).

## Rules
1. **YAML holds what stays.** Use top-level mappings for clip-wide invariants—world, light, capture rig, cast, and object parts—making single-variable A/B variants effortless.
   - Do: "Use YAML for what stays the same across the clip: world, cast, style, sound. It suits variants: change one field."
   - Source: [yaml § what this means when you write one] (none)
2. **Time order lives in a list.** Represent shots, phases, and sequential beats in `- ` YAML sequences rather than relying on mapping key order.
   - Do: "Put anything in time order in a list (`- `) with its time. Never rely on key order."
   - Do: "Order lives in YAML sequences, JSON arrays and XML child elements alike."
   - Source: [yaml § what this means when you write one] (none); [representation-semantic-fidelity § what the rule says] (adopt)
3. **Keys guide semantic attention; values show visible picture.** Video generators do not execute arbitrary YAML keys as API flags—make key names semantically transparent and keep values visually concrete.
   - Do: "Write values as plain words the model can picture."
   - Source: [yaml § what this means when you write one] (none)
4. **Each value in full.** Write explicit values without YAML `&anchors`, `*aliases`, or duplicate keys so both parsers and models read every block unambiguously.
   - Do: "Write each value out in full. Do not use anchors, aliases or duplicate keys."
   - Source: [yaml § what this means when you write one] (none)
5. **One label per person.** Define each character or tracked prop once under `cast` / `objects` and reuse that exact handle across every sequence item.
   - Do: "Each subject gets one stable label defined by two or three static features and reused at every mention"
   - Source: [hybrid] (none); [seedance] (none)
6. **No negative key.** Never add a `negative:` list of unwanted picture nouns; state desired surfaces and framing positively.
   - Do: "Do not write a `negative:` key with picture nouns. Describe the wanted result."
   - Source: [yaml § what this means when you write one] (none); [seedance] (none)
7. **First-class structured carrier.** YAML is sent directly as authored—never flatten it into prose unless the user asks for natural language—and log empirical render adherence when evaluated.
   - Do: "If a YAML prompt keeps beat order in a render, log it. Today the only evidence is the director's own report."
   - Do: "Rejected as a mandatory rule."
   - Source: [yaml § what this means when you write one] (none); [representation-semantic-fidelity § not adopted] (adopt)
8. **Keep nesting purposeful.** Nest to group real semantic scopes (e.g., `hands: {left: ..., right: ...}`), avoiding gratuitous deep indentation.
   - Do: "The papers here say nothing about nesting depth for a video model."
   - Source: [yaml § what this means when you write one] (none)
9. **Sub-second timing stays out.** Keep `on twos`, `hit-stop`, and frame counts in `edit-note.txt`, never as fake YAML timing flags.
   - Do: "Do not write them in the prompt as if they were controls."
   - Source: [production-stage-carrier § the edit note] (adopt)

## Render checks
- The beats come in the order of each `action:` list, shot by shot. [yaml § what this means when you write one]
- No key name ("start", "beats", "shots") shows as on-screen text or a caption. [yaml]
- Each `cast` name stays with the same look, side and facing. [seedance]
- No excluded thing appears. [seedance]
- The render follows one version of the scene, not a blend. [representation-semantic-fidelity § what to look for in the render]
