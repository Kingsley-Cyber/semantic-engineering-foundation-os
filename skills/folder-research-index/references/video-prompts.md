# AI video prompts (mode `video prompts`, phase 5c)

For folders whose outputs are prompts for generative video or motion models (text-to-video, image-to-video, video-to-video, motion or choreography specs) and the owner's render reports.

## 0. Scope and terms (read first)

**This reference is domain-agnostic.** It applies to:
- any generative video or motion model and endpoint;
- any subject: fights, dance, sports, stunts, product demos, UGC, animals, vehicles, crowds;
- any number of performers and props;
- any way of writing a pose: plain words, Labanotation or other notation, LMA quality words, quaternions, Euler angles, keypoints, BVH or glTF.

The procedures are written in general terms. Concrete numbers and names come from one worked project and are always marked as examples ("e.g.", "Worked example"); the project's paths are listed in §8, §10 and §11. When the subject is not a human body, map each term to its equivalent: a vehicle's wheels are its supports, a creature's limbs its joints.

| Term | Meaning here |
|---|---|
| performer | any articulated body the prompt moves (a person, a creature, a robot) |
| prop | any object that is held, thrown, struck or carried |
| contact | a body part touching a surface, a prop or another performer; a *support* carries weight, a *strike* is a momentary intended contact |
| carrier | the way a pose is written (words, notation, quaternions, degrees …) |
| packaging | how a carrier is laid out (every joint vs moving joints only, component order, key frames vs dense frames) |
| stock shape | a pose the model draws reliably (for a humanoid: a limb down, out or straight up; knee up; wide stance; facing a side) |
| rig / skeleton hierarchy | joints, parent → child, with segment lengths; it turns rotations into positions so tools can check contacts |
| master | the checked source file that one layer owns and the other layers are generated from or checked against |
| canonical prompt | the owner-confirmed format that new prompts follow, guarded by a checker and a hook |

## 1. What is different about video prompts

- **Two audiences in one text.**
  - The **render model reads the words**: names, states, contact words, sentences.
  - **Tools (and later a rig, exporter or conditioning channel) read the numbers.**

  A render can obey a contact word and ignore where and when. So the words must be right, and the numbers must say the same thing as the words.
- **Text is not conditioning.** A prompt reaches the model as text only. Exact geometry needs a conditioning channel (pose, depth, tracks). Never claim the numbers "drive" the render.
- **Observed quality is the owner's report, n = 1, model, endpoint and seed often unknown.** A good render of a prompt with many changes credits no single change (laws 6–7).
- **Length is information, not a target.** Never compress, shorten field names or cut to a character box until the owner has confirmed the format (schema) and asked. Ask before shortening for a box limit.
- **No renders, no generation spend** without the owner (law 13). The owner renders; the agent builds, checks and records.

## 2. The documents a video-prompt family needs (subsections V1–V15)

| # | Document | Where | Template | Proof |
|---|---|---|---|---|
| V1 | **Format spec** (the prompt language): JSON Schema or grammar, lint rules the schema cannot express, declared conventions (§3), vocabulary of contact, state and event names | `docs/representations/<format>.md` + `<format>.schema.json` + `<format>.minimal.txt` | §representation | validator log: minimal and realistic examples pass, a failing example fails for the stated reasons |
| V2 | **Output (family) spec**: purpose, preface pattern, block order and sizes, fixed vs variable parts, the two audiences, target model and endpoint limits (`unknown` if not recorded) | `docs/outputs/<family>.md` + `records/output_spec/` | §output | — |
| V3 | **Mechanics or physics checker**: rebuilds the bodies on a declared rig and checks contacts, plants, penetration, joint direction, strikes and props. Every constant is declared in the script. Statuses PASS · FAIL · UNDER · WARN (stylised or an owner decision) · INFO | `tools/mechanics_check.py` (or the folder's equivalent) | §checker | runs on the owner's original (shows the defects) and on each variant (shows the fixes) |
| V4 | **Decoder (numbers → words)**: prints what each value means in plain language, so the words can be compared with the numbers | `tools/explain_*.py` | — | its output for the best prompt is logged and quoted in the manual |
| V5 | **Resolver or builder** (when numbers are fixed by rules): numbered rules; every change logged (rule · field · before · after · why); deterministic rebuild; the checker is the judge | `prompts/<family>/build_*.py` + `fixes_*.md` + logs | §resolver | 0 FAIL or each FAIL is an open owner decision; rebuild byte-identical; **the rebuilt geometry reviewed, not only the green checks** |
| V6 | **Render experiments**: the exact rendered prompt frozen with its hash and the owner's verbatim report | `experiments/<id>/manifest.md` + `records/experiment/` | §render-experiment | no guessed field |
| V7 | **One-change variants**: the next render changes one thing on the best render's file, built by a script that asserts which lines changed | `prompts/<family>/build_<base>_<change>.py` | §one-change | exactly the declared lines differ; checks still pass |
| V8 | **Authoring manual** for other models: everything a new session or weaker model needs to write a prompt of the same level | `docs/outputs/<family>-manual.md` | §video-manual | the gold prompt embedded byte-identical; formulas checked by script |
| V9 | **Manual test**: a weaker model given only the manual writes a new prompt with a different choreography; the checkers judge it; its list of unclear points goes back into the manual | `docs/outputs/manual-test/` | §manual-test | schema and checker logs of its prompt; a claim record |
| V10 | **Handoff items**: next render instruction (same model and seed, one-line report format), open owner calls, draft-schema confirmation | `HANDOFF.md` | §handoff | — |
| V12 | **Layer master + exports** (when the final prompt is assembled from several layers, each owned by a different session or tool): a layer-pure master holding only what this layer owns, its presentation split into its own file, every performer posed and checked as a body, generated exports in the other layers' vocabularies, and a comparison tool | `prompts/<family>/master/build_master.py` + `<name>_master.json` + `exports/` + `tools/<name>_exports.py` + `tools/compare_to_master.py` | §9 below | the master fails no check; its schema rejects the other layers' fields; exports rebuild byte-identical; each export compares to the master with 0 differences and a planted change is caught |
| V13 | **Render probes** ("does the model read X?"): short clips with stock shapes the model can draw, one carrier per arm, a mirrored-values control, decision rules written before the renders | `prompts/<probe>/build_<probe>.py` + `README.md` (answer key, score sheet, rules) + `experiments/<probe>/` | §10 below | the builder asserts what differs between arms and that the number poses rebuild as the answer key says |
| V14 | **Canonical promotion** (the owner says a prompt works and should be canonical): canonical folder of generated copies, format spec + JSON Schema, a checker with negative tests, a git pre-commit hook, an optional Claude Code trigger, a relational breakdown | `prompts/canonical/` + `docs/representations/<format>.*` + `tools/check_<format>.py` + `.githooks/pre-commit` + `hooks/` + `docs/outputs/canonical-<format>.md` | §11 below | the canonical prompt passes; known-bad variants fail for the stated reasons; the hook blocks a planted failure; the canonical copy is in `COPIES.json` |
| V15 | **Findings document** for follow-on research | `docs/findings/<topic>.md` + one claim record per finding | templates §findings-doc | every citation resolves to a non-empty line; risky ones spot-read |
| V11 | **Lean form** (only when the owner asks): less repetition, not less information. Declarations in fewer words, no restated hold values, a manoeuvre's long sentences on its first key only, compact numbers. Never: rounding, short keys, dropped joints, contacts, beats or effects, or shortened words a render depended on | `prompts/<family>/build_<name>_lean.py` | §video-manual part 14 | equivalence asserted: identical values after expanding the hold rule, identical checker output, schema passes |

## 3. Declared conventions (V1). A format is incomplete without all of them

1. **World frame:** handedness, up axis, units, which side +X is for the performer, the start facing, floor and solid planes.
2. **Rotation representation:**
   - quaternions, not Euler (gimbal lock, angle wraps);
   - component order `[w,x,y,z]` vs `[x,y,z,w]`, with the export reorder;
   - unit, active, a sign convention (e.g. w ≥ 0).
3. **Composition:** world vs parent-local, and the order of composed rotations (e.g. `turn × wheel`).
4. **Axis legend per joint type:** what + and − do. **Limb frames can differ from the world frame**, so state it and give the sign table; a reader deriving signs with the world right-hand rule will get limb swings backwards.
5. **Rest pose:** what identity means.
6. **Rig:** segment lengths and offsets in metres, for every body whose contacts are checked.
7. **Hold and interpolation:** what an unlisted value does; SLERP along the shorter arc; segments under 180°.
8. **Contact vocabulary and persistence:** exact words, what each requires physically, and whether planted parts may slide.
9. **Prop frames:** each prop's own axes, so its rotation means something.
10. **Event naming:** one event, one name (see R6).

## 4. Rules for video prompts (apply with laws 1–13)

| # | Rule |
|---|---|
| R1 | Words and numbers agree. Check with the decoder (V4). |
| R2 | Declare every convention (§3) before any number. |
| R3 | Every contact word is physically true in the numbers: a support at the floor or wall, planted parts not sliding. |
| R4 | Strike, catch and grip points sit at the performer's limb ends. Targets (other performers, props) are placed there; positions win and velocities are derived. |
| R5 | Nothing passes through another body, the floor or a wall. |
| R6 | **One event, one name.** An effect stated in several tracks under different names may render twice. One track names it; the others point to it. |
| R7 | Every prop flight declares its model (straight / parabola with g); positions and velocities agree with it. |
| R8 | Manoeuvres must be physically possible as written. Example: a cartwheel rolls across its axle, so to travel toward a target it must be side-on (turn × wheel). |
| R9 | After a good render, change one thing per render on a copy of that exact file; freeze every rendered prompt with its report. |
| R10 | No compression until the owner confirms the schema and asks. |
| R11 | Report render quality only as the owner stated it (verbatim, n, model if given). Agent readings of frames are labelled interpretations. |
| R13 | Test numbers on physically valid data. A probe built on numbers that fail the checker is unfair to the numbers; re-author them on the declared rig first. |
| R14 | Write the decision rules and the answer key before any render, and score against them. Compare patterns that hold across renders; single-render differences may be seed noise. |
| R15 | Every checker has negative tests: known-bad inputs that must fail for the stated reasons, logged next to the passing ones. |
| R12 | One layer per session (when the owner says so): never merge another layer's content into this one. The master owns its items, and every other layer is generated from it or checked against it. Exports are rebuilt, never hand-edited. |

## 5. Records to create

| Record | What it holds |
|---|---|
| `output_spec` | one per prompt family (V2) |
| `representation` | one per format (V1); kind `house_format`, admission `DEVELOPING` while the owner has not confirmed it |
| `experiment` | one per render (V6) |
| `trace` | one per owner report or instruction (verbatim) |
| `decision` | per design choice and per next variant (V7): the hypothesis it tests and what result would decide it |
| `claim` | checker results (`source_derived`, citing log lines); render-derived hypotheses (`hypothesis`); the manual test (`observation`, authority = the agent that ran it) |
| edges | `out encodes rep` · `out observed_in exp` · `out decided_by dec` · `rep derived_from <older format>` |

## 6. Proof commands (pattern)

```bash
python3 tools/<format>_check.py <prompt.txt>            # V1: schema + lint rules
python3 tools/mechanics_check.py <prompt.txt> --all     # V3: body/physics checks, every result line
python3 tools/explain_<format>.py <prompt.txt>          # V4: numbers → words
python3 prompts/<family>/build_<variant>.py             # V5/V7: rebuild + its own assertions
```

## 7. Common defects found in owner-written motion prompts (check for each)

| Defect | Symptom in a render |
|---|---|
| quaternion order or handedness undeclared | a move turns the wrong way |
| sign errors (elbows or knees bending backward) | — |
| support contacts not touching (hands or feet in the air at "on the floor" keys) | — |
| planted parts sliding between keys | skating |
| a manoeuvre travelling along its own rotation axis | it reads as a different manoeuvre (e.g. a cartwheel read as a flip) |
| bodies interpenetrating at close range (strike windups) | — |
| strike targets not at the limb end | misses |
| roots on a wall plane | — |
| prop positions and velocities disagreeing | — |
| an effect named several times | the hit duplicated |
| a second performer moving with no stated motion | — |
| timings that force a prop to crawl | — |
| a hand's contents unstated | an extra prop (e.g. a second blade in the free hand) |
| smear frames at an impact | multiples drawn as a duplicated body (e.g. two copies of the struck performer) |
| camera shot names that contradict the keys | the shot name wins (e.g. a "spin kick" shot turned an aerial cartwheel into a flying kick) |
| a short-clip model given a long spec | the whole sequence compressed into the model's own clip length and simplified (e.g. a 10 s spec rendered in 5 s) |
| prop direction given only as position numbers | the prop enters from the wrong side; state each prop's screen direction in words relative to the camera |
| a limb returned to rest only by an identity (rest) value | the limb stays where it was; say the return in words (e.g. "arms hanging") |
| anatomically impossible joint values (e.g. for a human: a shoulder swung back past 90°, a hip past 60°) | the limb smears or disappears |
| dense per-frame data (e.g. a frame every 0.2 s) | more length, no more control than key frames |
| a successful prompt's numbers never checked on a rig | impossible bodies (e.g. hands under the floor, floating poses); re-author before using them as a baseline |
| a second performer (or any body) modelled as a point or a cylinder around its root | overlaps go unseen (e.g. a fist or a head inside the other body's shoulder or chest). Pose every body and check capsules and head spheres (e.g. a 0.12 m head needs 0.22 m from a trunk line) |
| a body's straight line between keys ignoring its own launch | the body cuts below its ballistic path; add the arrival key (e.g. hitting a wall) |
| a notation lookup whose degrees come from the labels, not the numbers | a word disagrees with its numbers; re-derive every lookup row from its numbers |

## 8. Worked example (one project: `~/Downloads/untitled folder/research-concept-foundations`, 2026-10-07; earlier copy `~/Downloads/LABAN/Books/research-concept-foundations`, superseded)

| Item | Path |
|---|---|
| format (draft) | `docs/representations/labelled-motion-spec-v2.1.md`, `.schema.json`, `.minimal.txt`, `.validation.log` |
| checkers | `tools/schema_check.py`, `tools/mechanics_check.py`, `tools/explain_prompt.py` |
| resolver | `prompts/courtyard-10s-v2/build_v2_resolved.py` (rules M1–M9, 103 logged changes in `fixes_v2_resolved.md`; original 46 FAIL → 0 FAIL) |
| rendered "elite" | `experiments/v2-resolved-10s/` |
| one-change variant | `prompts/courtyard-10s-v2/build_v2_resolved_fx1.py` (the 7 s impact named once; 2 lines differ) |
| manual | `docs/outputs/labelled-v2-prompt-manual.md` (16 parts) |
| lean form | `prompts/courtyard-10s-v2/build_v2_lean.py` → `courtyard_10s_v2_lean.txt` (20% shorter than fx2, equivalence asserted) |
| render chain | elite → fx1 (impact named once) → fx2 (one blade; Seedance 2.0 Mini, owner: "looks well and works") |
| manual test | `docs/outputs/manual-test/`: Claude Haiku with only the manual and no tools wrote a schema-valid prompt with 0 mechanics failures; its 9 unclear points were added to the manual |
| layer master (V12) | `prompts/courtyard-10s-v2/master/`: master (109 pass, 0 fail, B posed), `presentation_layer.json`, `exports/` from `tools/master_exports.py`, `tools/compare_to_master.py`; doc `docs/outputs/quaternion-master-layer.md` |

## 9. Layer master + exports (V12)

Use this when the final prompt is assembled from several layers. In the worked example these were quaternions (this layer), LabanXML (another session), LMA, a prop-state compiler and presentation, and the owner assembles the prompt.

1. **Ownership statement.** Get the owner's list of what the layer owns, verbatim, and the answers to three questions:
   - Where does presentation go?
   - How much of the second performer is carried?
   - What is delivered?

   Record them as a trace and decisions.
2. **Master build** (`build_master.py`):
   - Input: the latest rendered prompt.
   - Rules: P (presentation out: preface, camera shots, anime, effects, render wording) · posing rules for every other performer (root rotation at every key, joints where it acts or is acted on) · any fix to the main performer found by the new checks · prop additions.
   - Every change is logged (rule, field, before, after, why).
   - The script asserts its own proof: nothing from the other layers remains; the main performer is unchanged except the logged fixes; the checker gives 0 FAIL.
   - The rebuild is byte-identical.
3. **Checker extension.** Rebuild every performer on the same rig and check:
   - its own contacts (feet, airborne, wall, seated, lying);
   - floor and wall;
   - clearance as capsules plus head spheres;
   - targets carried by the posed body (a chin moves with the spine);
   - props at the posed hand.

   Keep outputs for older prompts byte-identical.
4. **Master schema.** Use `additionalProperties: false`, so another layer's field fails validation. Add a timeline rule: beat windows run 0 → duration and every key lies in its window.
5. **Exports** (`tools/<name>_exports.py`), one per consuming layer, in that layer's own vocabulary:
   - notation cells (with the exact value beside every quantised word);
   - the support column;
   - prop events (held states get the hand position from the rig);
   - timed events.

   Re-derive the consuming layer's own lookup table from its numbers and print every disagreement.
6. **Comparison tool** (`tools/compare_to_master.py`). It reads the other layer's native file (e.g. LabanXML) or an export-shaped JSON and reports MATCH / DIFFER / MISSING / EXTRA / UNSPEC, with exit 1 on a difference. Prove it two ways: self-test 0 differences, and one planted change caught.
7. **Records.** One decision per owner answer, an output spec and a representation for the master, and claims for each new finding. The owner decides whether fixes made in the master go into the next render prompt; never push them into the rendered prompts yourself.

## 10. Render probes (V13): does the model read X?

Use when the owner asks whether a carrier (words, notation, quaternions, a hierarchy, a packaging) actually controls the render.

1. **Stock shapes only.** Pick poses the model can draw (for a humanoid: a limb down, out or straight up; knee up; wide stance; facing a side; for other subjects, their equivalent coarse states). Then a miss means "not read", not "could not hit the angle".
2. **One carrier per arm.** Separate them inside one clip (e.g. poses 1 and 3 in words only, poses 2 and 4 in numbers only), or across matched prompts that differ in one factor. The builder asserts the separation: no digits in word poses, no pose words in number poses.
3. **Asymmetry.** Make left/right asymmetric poses and near-mirror pairs. Guessing or side-swapping then shows.
4. **Controls:**
   - a *mirrored-values* arm (flip the sign of the forward/back component, words unchanged) shows whether values are read or only their presence;
   - a *numbers-removed* arm shows whether the numbers add anything.
5. **Decision rules and answer key in the README before any render** (R14), as the viewer sees it: the camera side defines left and right.
6. **Score one frame inside each hold window** (contact sheets with ffmpeg: `fps=5,tile=5x5`). Label the reading as interpretation. Freeze each render with its hash and the owner's words.
7. **Stage the renders:** about 1–5 per round, expanding only while a question stays open. Treat single-render differences as possible noise: different seeds change even the character design.

Worked example: `research-concept-foundations` (2026-10-07/08). Read probe, angle ladder, packaging test (5 arms) and schema test (5 arms on a complex move, including a mirrored control). Results:
- words read best;
- quaternions steer the gross pose, never exact angles;
- mirrored values reversed a move;
- impossible values broke a limb.

## 11. Canonical promotion (V14)

When the owner says a prompt works and should be canonical:

1. **Freeze the result:** the prompt plus the owner's words. Record a decision (authority = the owner) and give the output spec and representation admission CANON.
2. **Canonical folder** (`prompts/canonical/`): the canonical file is a generated copy of the builder's output, listed in `COPIES.json`, never hand-edited.
3. **Format spec + JSON Schema** for the structured part. A schema cannot express the layout, the word-to-number relations or the physics, so the checker holds those:
   - every timed number inside a word window;
   - prop directions in words;
   - strikes reach their target;
   - supports touch;
   - nothing slides or passes through the floor;
   - anatomy limits.
4. **Negative tests (R15):** the near-miss variants from the experiments must fail for the stated reasons, logged in a validation log.
5. **Git pre-commit hook** (`.githooks/pre-commit`, enabled with `git config core.hooksPath .githooks`). It runs the checker on every canonical file. Prove it two ways: it passes the canonical file, and a planted failure is blocked (exit 1).
6. **Claude Code `UserPromptSubmit` trigger** pointing future sessions at the format: build and pipe-test it in `hooks/`. Installing it changes `~/.claude/settings.json`, so leave that to the owner.
7. **Relational breakdown** (`docs/outputs/canonical-<format>.md`):
   - every part: who reads it, why it is there (finding), owner layer, checked by;
   - the relations that must hold, each mapped to its checker rule, with unchecked relations named as gaps;
   - the layer pipeline;
   - the evidence chain;
   - the authoring procedure.
8. **Graph edges:** output `encodes` representation, `decided_by` the decision, `observed_in` the render, `supported_by` each finding it rests on.

