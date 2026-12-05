---
card: format-hybrid
title: Hybrid Representation Authoring
use_when: authoring one prompt document that combines two or three structured languages (YAML+XML, XML+JSON, YAML+JSON, or YAML+XML+JSON)
---
# Hybrid Representation Authoring

Hybrids pair structured authoring languages **by semantic strength inside one unified document**—giving each language a distinct, non-overlapping job. See `examples/fight-parry-hybrid-yaml-xml/prompt.yaml`, `examples/alley-chase-hybrid-xml-json/prompt.xml`, and `examples/tea-pour-hybrid-yaml-json/prompt.yaml`.

## Directing
- **Semantic division of labor (why use a hybrid):**
  - `YAML + XML` (YAML host carrying XML via `|` block scalar): YAML owns persistent world, light, cast, weapon/hand invariants, and spatial layout; XML owns ordered `<shot>` spans and role-bound `<strike>` / `<defense>` / `<reaction>` choreography.
  - `XML + JSON` (XML `<prompt>` host carrying a `<scene>` JSON record + `<shots>` XML timeline): JSON locks typed cast/affordance contracts; XML directs sequential camera and motion spans.
  - `YAML + JSON` (YAML host carrying JSON phase/state arrays via `|`): YAML sets atmosphere and capture rig; JSON tracks crisp state-transition records.
  - `YAML + XML + JSON`: YAML world/rig host + JSON cast/state contract + XML temporal shot choreography.
- **Zero prose duplication, zero CDATA, context-scaled depth:** Never state the same fact twice in two blocks without an explicit override, never wrap inner blocks in `<![CDATA[`, and scale visual/causal detail to the sequence's real complexity (`~2,800–3,800` chars on `dreamina-web`; `~3,000–6,500+` chars on uncapped `fal`/API routes for multi-shot choreography, skipping hybrids altogether when a single simple shot needs only one format). Both outer host and inner embedded blocks must parse cleanly!

## Rules
1. **One document.** Embed the secondary language cleanly inside the host document (`|` literal block in YAML, or child element text in XML) unless separate files were explicitly requested.
   - Do: "Write one document: one format is the host and it carries the other inside it as one block."
   - Source: [hybrid § what this means when you write one] (none)
2. **Each fact in one place.** Assign persistent scene facts to one section and temporal progression to the other; cross-section disagreement is a semantic bug even when both parsers succeed.
   - Do: "Write each fact once. A shot that changes a scene fact says that it overrides it."
   - Do: "Contradiction is a meaning error even when each section parses."
   - Source: [hybrid § what this means when you write one] (none); [representation-semantic-fidelity] (adopt)
3. **The same names in every part.** Bind exact character, hand, and prop handles across the host cast/state block and every inner timeline beat.
   - Do: "the id and name in the host cast are the label every shot uses"
   - Source: [hybrid] (none); [seedance] (none)
4. **Each format gets a job.** Add a second or third format only when it contributes distinct structural clarity rather than repeating the first block in different punctuation.
   - Do: "Order lives in YAML sequences, JSON arrays and XML child elements alike. No format owns order."
   - Do: "A second format adds control only if it adds compatible meaning that the first lacks."
   - Source: [hybrid] (none); [representation-semantic-fidelity § what the rule says] (adopt); [representation-semantic-fidelity] (adopt)
5. **A format is a language.** Treat every section of a hybrid as native semantic authoring—using keys, attributes, and nesting to pack meaning cleanly rather than dumping identical prose paragraphs into tags.
   - Do: "A structured format is a language, like English or Chinese."
   - Source: [hybrid] (none)
6. **Say which fields the model reads.** Stay honest in planning notes about which structured fields guide text attention vs. media reference bindings vs. ignored metadata.
   - Do: "Before you send a hybrid, say for each structured field whether the model reads it, reads it only as prose, or ignores it"
   - Source: [representation-semantic-fidelity § say which fields the target reads] (adopt)
7. **No CDATA.** Embed XML or JSON via clean YAML `|` scalars or plain XML element bodies—never `<![CDATA[` wrappers.
   - Do: "No `<![CDATA[` wrappers."
   - Source: [hybrid] (none)
8. **First-class hybrid delivery.** Never force prose compilation on a requested hybrid; watch character count only on `dreamina-web` (`4,000` chars), not on `fal` or API routes.
   - Do: "The papers here say nothing about which pair (YAML+XML, XML+JSON, YAML+JSON) renders best."
   - Do: "Rejected as a mandatory rule."
   - Source: [hybrid § what this means when you write one] (none); [representation-semantic-fidelity § not adopted] (adopt)

## Render checks
- The render follows one version of the scene, not a blend of two parts. [representation-semantic-fidelity § what to look for in the render]
- The beats come in the order of the shots block. [hybrid § what this means when you write one]
- No key or tag name ("shots", "strike", "start") shows as on-screen text. [yaml]
- Each cast name keeps the same look and does the actions its shots give it. [representation-semantic-fidelity § what to look for in the render]
- No excluded thing appears. [seedance]
