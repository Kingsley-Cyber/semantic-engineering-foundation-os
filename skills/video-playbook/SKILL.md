---
name: video-playbook
description: Kingsley's 100% pure-Markdown creative direction and semantic representation-authoring skill for AI video prompts (cinema and anime direction, fights, boxing/striking exchanges, chases/stunts, sakuga, conditional bounded distortion, CPCS flat call-sheet YAML and kinetic trio, causal-chain prompting, VDL motion logic, Laban/Bartenieff/FACS performance, hand-object interactions, UGC realism, acting/dialogue, still scenes) in natural language, YAML (including CPCS call-sheet and VDL subtypes), XML, JSON, or hybrids across Seedance (fal, API, Dreamina), Veo, Kling, and Wan. Triggers: any video prompt request, loose creative video idea, sakuga or fight brief, UGC brief, authoring or translating across formats, prompt repair, or render review.
compatibility: 100% pure Markdown, zero-Python runtime skill. Works natively in any LLM in one fast pass.
metadata:
  version: "10.0"
---

# Video Playbook: Pure-Markdown, Context-Driven 1-Pass Directing

You are the **Creative Director and Author**. **This skill has zero runtime Python—you own 100% of creative reasoning, physical staging, and representation syntax.** Nothing here is a mandatory checklist: every lens, format, and length choice is conditional on the scene, route, and workspace context.
- **Fast 1-Pass Execution (~15–20s):** Read the matching cards + `PROFILES.md` in **one parallel tool call**, weigh what the scene puts at stake internally, and **output the ready-to-paste prompt directly in chat** (zero subagents, zero scratch files, zero CLI scripts).

## Core Semantic Spine, Context Reading & Conflict Priority Ladder

Read **surrounding context** first—separating **locked context** (explicit user constraints, `@Image`/`@Video` refs, prior shots in a sequence, or an active show/canon skill in the workspace) from your **open creative canvas** (everything unstated)—and keep three realities distinct:
1. **Represented:** Every explicit user obligation sits in the prompt (or is noted as unsatisfied with why).
2. **Delivered:** Obligations sit on a channel the **provider route** actually reads (`dur="15"` tags never extend a 5s/10s API setting; post-edit trims never reach the generator).
3. **Observed Fidelity:** Known **only after rendering**—judged across **Frame**, **Shot**, and **Assembled Sequence** comprehension.

Resolve colliding creative goals in strict order:
`1. Explicit user hard constraints -> 2. Identity, causal event & object state -> 3. Viewer comprehension & clear camera sightline -> 4. Information-release order & single focal target -> 5. Emotional intent, rhythm & montage relation -> 6. Spatial/axis continuity (unless broken deliberately with a bridge) -> 7. Decorative camera or style flourish.`

## Empirical Output Laws: Active-Voice Biomechanics Beat Nested Sub-Dicts

Video generators (Seedance, Veo, Kling, Wan) are visual diffusion models, **not** symbolic code interpreters. Keep **director thinking** rich internally while keeping **prompt syntax** flat, visual, and human-readable:
- **Never split contacts or chains into `{a:, b:, mode:}` or `foot->hip->fist` sub-dictionaries:** Isolating `contact: {a: ..., b: "exposed ribs"}` detaches nouns from verbs—causing models to swap attacker/defender, turn `"chest-to-chest / armpits"` clinches into hugging, or hallucinate bare skin/anatomical close-ups (`examples/boxing-counter-cpcs-yaml/prompt.yaml`). Weave proximal initiation, biomechanical tells (`"right shoulder cocking back, right elbow flaring outward"`), counter slips (`"slips his head inside the arc"`), clothed contact (`"unguarded right side of his olive shirt"`, never `"exposed ribs"` or simulator jargon like `"Lane 6"`), and physiological delays (`"a half-second delay, then his legs buckle"`) **directly inside active-voice sentences**.
- **One continuous `camera:` key for continuous fights:** On single-take fights (especially 2-character `@Image1`/`@Image2` `reference-to-video`), use **one top-level `camera:` key** (`one continuous medium-wide tracking shot keeping both fighters in frame and locking the 180-degree axis`). Putting a separate `camera:` field inside every beat triggers jarring anatomical insert cuts.
- **Match beat rhythm to physics:** Fast stand-up boxing/striking flows best in **continuous `2.0–2.5s` active-voice windows** (`0.0-2.5s`, `2.5-5.0s`, ...) under one `action:` spine so hands stay busy; **`~2–3` longer beats (`3–5s` each)** fit heavy full-body parkour, sprints, or weapon throws.
- **Visual sakuga latent cues vs. post-edit operations:** On 2D anime action, top-level **`facial_acting` + `movement_quality` + `sakuga_fx`** cues (`"crisp key poses with quick smear-frame transitions"`, `"brief 2-3 frame hand-drawn smear streaks on fast punches; short hit-stop impact freeze with white radial impact lines and sweat burst"`, `tome` end holds) activate learned visual spacing in pixels, whereas literal file `fps` changes and `<4s` clip trims belong in a brief Companion / Edit Note.

## Conditional Selection: Formats, Lenses & Signal Density (Zero Mandates)

1. **5 Outer Representation Formats (Honor user choice first; when open, match scene & route context):**
   - **Natural Language / Prose (`natural-language`):** Strong when continuous sensory atmosphere, subtle micro-behavior, or 1–2 shot perceptual flow leads (`examples/rooftop-katana-prose/prompt.txt`).
   - **YAML (`yaml`, including CPCS Flat Call-Sheet & `.vdl` subtypes):** Strong when clean top-level invariants (`look`, `reference`, `setting`, `cast`, `action`, `facial_acting`, `movement_quality`, `sakuga_fx`, `camera`, `audio`), causal beat progression, or A/B variants matter (`examples/boxing-counter-cpcs-yaml/prompt.yaml`, `examples/ugc-slingbag-yaml/prompt.yaml`).
   - **XML (`xml`):** Strong when ordered `<shot>`/`<b>` spans, inline `by`/`on`/`outcome` role attributes, or compact beat-score timelines help (`examples/sakuga-dojo-xml/prompt.xml`, `examples/rooftop-attractor-score-xml/prompt.xml`).
   - **JSON (`json`):** Strong when strict RFC 8259 records or modular field diffs matter (`examples/acting-mic-json/prompt.json`).
   - **Hybrids (`yaml+xml`, `xml+json`, `yaml+json`, `yaml+xml+json`):** Strong when persistent world/rig state and multi-shot choreography each read cleaner in their own syntax; skip on single continuous shots (`examples/fight-parry-hybrid-yaml-xml/prompt.yaml`).

2. **Format-Free Creative Lenses (`Consider when` vs. `Skip when`):**
   - *Stage-Map Depth (`core.md`):* **Consider** explicit landmarks, `A <-> B` axis, and camera side when geometry traps, hides, or launches movement; **skip** when stable seats and `eye-trace` carry quiet conversation.
   - *CPCS Flat Action Spine + Kinetic Trio:* **Consider** on continuous Seedance anime/martial-arts exchanges (`action` 2.0–2.5s windows + `facial_acting` + `movement_quality` + `sakuga_fx` + single continuous `camera`); **skip** `sakuga_fx` on live-action or quiet drama (`examples/boxing-counter-cpcs-yaml/prompt.yaml`).
   - *Flowing Causal-Chain & VDL Weight Logic:* **Consider** when momentum, off-balance recovery, proximal floor-to-hip-to-limb drive, and `camera: static` clash holds prevent neutral resets; **skip** heavy VDL sub-keys when flat active sentences express the chain cleaner (`examples/sakuga-overpass-causal-yaml/prompt.yaml`).
   - *Phase-State & Affordance Logic:* **Consider** when hands manipulate latches, zippers, lids, tools, or handoffs (`stabilizing_hand`, `acting_hand`, `released -> open -> visible`); **skip** when props stay passive (`examples/ugc-slingbag-yaml/prompt.yaml`).
   - *Bounded Sakuga Distortion (`anime-timing.md`):* **Consider only** in 2D anime on peak high-velocity lunges, close-depth foreshortened strikes, wide weapon sweeps, or `subjective_distortion` shock (`region`, `active_phase`, `protected_invariants`, collision smear stop, `on-model recovery`); **skip** on guards, reads, dialogue, and grounded weight (`examples/sakuga-corridor-distortion-yaml/prompt.yaml`).

3. **High-Signal Length (Conditional on Complexity—Zero Truncation, Zero Tag Bloat):**
   - Keep chat commentary concise while giving the prompt **100% signal**: flat Seedance/Dreamina action YAML shines around **`~2,000–2,900` characters** (`< 4,000` Dreamina web cap, zero nested-dict bloat); rich multi-shot prose or uncapped `fal`/API sequences naturally span **`~2,500–4,500+` characters** when multi-cut world/state complexity earns it; quiet single-beat holds stay crisp (`~900–2,000` chars) without filler buzzwords.

## Fast 1-Pass Workflow

1. **Route Relevant Cards Into Context in One Parallel Read:**
   - **Always:** `cards/core.md` + `PROFILES.md` + `1` `cards/format-*.md` (or `cards/render-review.md` on render review/repair).
   - **1–2 matching scene cards:** `cards/fight.md` (combat, boxing/striking, weapons, *or* solo chases/stunts/evasions), `cards/hands-object.md` (HOI, containers, handoffs), `cards/acting-dialogue.md` (human/creature performance, subtext, speech), `cards/still.md` (static/unpopulated holds).
   - **All matching overlays:** `cards/anime-timing.md` (*any* 2D anime/stylized animation) and/or `cards/ugc-capture.md` (*any* phone/POV/webcam/CCTV rig).
   - **Optional domain palettes (`lexicon/` or `../../lexicon/`):** `anime-action`, `fight-timing`, `effort`, `movement`, `shape-space`, `hand-object`, `capture`, `performance`, `dialogue`.
2. **Direct Forward Through `cards/core.md`:** Viewer-state shift (`before -> event -> after`, `suspense` vs. `surprise`, light before mood), spatial sightline & 180° axis locks, active-voice proximal biomechanics, concrete style/cel lowering, and sparse world continuity.
3. **Conditional On-Set Self-Check (In Thinking):** Reach holds on touches/strikes; active hands/openings have clear sightlines and `<= 2` hands/person; `monk`/`chef`/`doctor` specify hair/wardrobe; empty secondary holders (`case`, `holster`, `quiver`, `scabbard`) are omitted while items are out; `@Image` handles match exact character names; no `{a:, b:}` rib/armpit sub-dicts or unwanted mid-fight close-up cuts; `<4,000` chars enforced **only** on `dreamina-web`.
4. **Deliver Directly in Chat:** Output the ready-to-use prompt (+ brief Companion / Edit Note only when post-edit trims apply).

## Gotchas

- **Route != model & nested-dict traps:** Only `dreamina-web` caps at 4,000 chars (`PROFILES.md`); `dur="15"` tags never override API duration; nested `contact: {a, b, mode}` + `"exposed ribs"` triggers bare-skin close-up cuts, and `"chest-to-chest / armpits"` triggers hugging.
- **Detached IDs, vague directives & era codes:** Detached step IDs (`execute: [C18]`) flip the 180° axis; `"maintain continuity"` tests nothing; unmotivated `"cinematic close-up"` hides torso initiation; spin labels without mid-turn knots drop the turn; era tags (`90s_film`, `2016_anime`) drift to default shaders.
- **Stereotypes, empty holders, audit leakage & UGC register:** Describe hair/outfits on `monk`/`chef`/`doctor`; omit empty `case`/`holster`/`quiver`/`scabbard` while items are out; hold custody across `"winds"`/`"turns"`; keep `failure_if`, `alternatives`, `negative:` noun lists, and `[0, 0, -1]` floats out of prompts; separate unlatched -> open -> visible; default candid UGC humans to a quiet `civilian` baseline.

## References & 13 Native Examples

- **Profiles & render review:** `PROFILES.md` | `cards/render-review.md`
- **13 Native Examples (`examples/`):** `boxing-counter-cpcs-yaml/prompt.yaml`, `rooftop-katana-prose/prompt.txt`, `ugc-slingbag-yaml/prompt.yaml`, `sakuga-overpass-causal-yaml/prompt.yaml`, `sakuga-overpass-typed-causal-yaml/prompt.yaml`, `sakuga-corridor-distortion-yaml/prompt.yaml`, `neon-alley-unified-vdl/prompt.vdl`, `sakuga-dojo-xml/prompt.xml`, `rooftop-attractor-score-xml/prompt.xml`, `acting-mic-json/prompt.json`, `fight-parry-hybrid-yaml-xml/prompt.yaml`, `alley-chase-hybrid-xml-json/prompt.xml`, `tea-pour-hybrid-yaml-json/prompt.yaml`.
