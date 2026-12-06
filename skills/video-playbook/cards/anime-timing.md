---
card: anime-timing
title: Anime Timing, Cel Lowering & Conditional Sakuga Distortion
use_when: the request involves 2D hand-drawn anime, cel-shaded animation, or stylized animated action/drama; load into context on any anime scene and apply distortion or graphic cues conditionally only when shot velocity or psychology warrants them
---
# Anime Timing, Cel Lowering & Conditional Sakuga Distortion

Overlay card for 2D hand-drawn anime and stylized animation: separating what the video generator draws (cel/surface tokens, key poses, living `tome` holds, and—**only when peak force or psychology earns it**—bounded perspective/shape distortion and single-cue velocity graphics) from what post-production edits (`on twos`, `hit-stop`, exact flash frame counts, short trims). **Nothing here is auto-applied:** grounded on-model anatomy, readable silhouettes, and still holds are the baseline; invoke distortion, smears, or multiples conditionally on peak high-speed or psychological-shock beats where rigid geometry would feel stiff.

## Directing
- **Direct expressive distortion as a bounded contract (never unguarded morphing):** Separate four mechanisms prompts often mix up—**articulated pose**, **camera-projected perspective**, **shape deformation** (`squash/stretch`, torso bend, local volume cheat), and **graphic substitution** (`smears`, `multiples`, `impact frames`). Every intentional distortion must specify **what region changes**, **why** (speed, approaching depth, load/release), **active phase** (`approach`, `peak turn`, `transit`), **protected invariants** (`shoulder -> elbow -> wrist` chain, wrist cuff/skull silhouette, limb/weapon ownership, planted foot), and **on-model recovery** where established proportions and clean linework return. Unwanted AI morphing is shape change with no phase boundary or failed recovery (`examples/sakuga-corridor-distortion-yaml/prompt.yaml`).
- **Connected depth-ratio foreshortening (`Kanada perspective`) & curvilinear hallway orbits:**
  - *Oversized foreground fist/kick:* Enlargement comes from **camera-to-limb depth ratio** (never `"14mm fisheye"` tokens). Lock the camera **beside** a concrete target/pad rather than colliding into the lens, state the visible relationship (`huge foreground glove, smaller head behind, shortened projected forearm with one traceable wrist-elbow-shoulder chain`), and return to normal scale on recoil.
  - *Orbit vs. roll vs. actor spin:* Keep **camera orbit** (reveals new sides of a planted fighter), **camera roll** (tilts horizon), **pan**, and **in-place actor spin** distinct. On an upright hallway camera arc, allow **only peripheral wall/ceiling lines** to bow briefly during peak movement while preserving landmark adjacency (`door, pipe, ceiling light`) and settling into a clean ending layout.
- **5-smear taxonomy, limb multiples, collision stop & single-cue discipline:** Pick **one primary velocity representation** per beat—never stack giant foreshortening + limb multiples + camera orbit + long flash at once:
  - *Directional / Contour-selective smear:* Stretch only the trailing forearm/sleeve edge along the path while keeping the leading fist/cuff crisp.
  - *Rotational smear:* Draw a brief curved band along a staff/blade/leg sweep around a declared pivot while hands keep identical grip order on one rigid weapon.
  - *Limb multiples:* Place 2–3 thin partial contour echoes on **one** moving limb while keeping the supporting leg/pelvis solid, using a scoped contract (`"brief position echoes of the same right forearm; one anatomical arm before and after"`) rather than a contradictory `"no duplicate limbs"` negative, and vanishing completely before recovery.
  - *Collision smear boundary:* Terminate every incoming smear cleanly at the contact surface—never let a trail continue through a wall, shield, or guard.
- **The CPCS Kinetic Trio (`facial_acting` + `movement_quality` + `sakuga_fx`) vs. container `fps` edits:** Video generators output a fixed file frame rate (e.g., `24 fps` on Seedance—writing `"60fps"` never changes container `fps`, and `<4s` clip trims happen in post). However, on 2D anime action, **visual sakuga spacing phrases in dedicated top-level keys (`facial_acting`, `movement_quality`, `sakuga_fx`) DO activate learned 2D spacing and impact drawings in pixels** when paired with choreographed contact (`examples/boxing-counter-cpcs-yaml/prompt.yaml`):
  - `facial_acting:` Contrast calm focused reads (`"flat cold eyes, jaw set, sharp exhale on impact"`) against strained effort and delayed shock (`"gritted-teeth pressure, then wide-eyed silent gasp as the body shot sinks in"`).
  - `movement_quality:` Anchor snappy key-pose spacing (`"fast snappy weighted 2D anime — crisp key poses with quick smear-frame transitions, coherent drawn head/torso turns, explosive counter, calm tome reset"`).
  - `sakuga_fx:` Scope visual streaks and impact holds (`"brief 2-3 frame hand-drawn smear streaks on fast punches; short hit-stop impact freeze on the knockout blow with radiating white impact lines and sweat burst; pure 2D cel effects, zero photoreal blur"`), keeping **temporary rough angular contours** strictly inside peak turns (never calling a finished clip `"genga"`), restoring clean cel lines in guard, and separating graphic impact flashes from physical dust (`thin flat cel-drawn dust crescent lagging the sweeping foot`).
- **Provider-native style lowering, living `tome` / Dezaki holds & 7-way cutout diagnosis:** Lower vague era codes (`2016_sakuga_anime`, `dark_jacket`) into explicit cel/compositing tokens (*flat matte two-tone cel + crisp ink* vs. *modern digital-composited anime + rim bloom*). Separate frozen vs. moving layers on `tome` holds or stylized held climactic illustrations (*"postcard memories"*), and mark psychological reality switches (`subjective_distortion`) with a clear owner and entry/exit cue. If a character looks like a **sliding puppet / cutout**, test seven spatial/timing causes **before** blaming outline weight: (1) foot-tile slip, (2) room turning while torso stays frontal, (3) missing multiplane parallax, (4) smoke hiding contact, (5) cross-layer lighting mismatch, (6) turnaround sheet overriding shot layout, and (7) delayed dust/room timing. Convert top-down floor plans into camera-view shot layouts and package `Entry -> Peak -> Exit` pose references without mixing `first_frame` and `omni_reference` modes.

## Rules
1. **Give each control its stage.** Let the generator produce key poses, character linework/cel look, and camera trajectories, while routing frame-stepped cadence, impact frames, hit-stop, and post-shake to `edit-note.txt`.
   - Do: "Do not write them in the prompt as if they were controls."
   - Source: [production-stage-carrier] (adopt)
2. **The prompt asks for poses.** Anchor strikes with a distinct, readable contact pose and a settled end pose, keeping fps numbers and sub-second frame counts out of the prompt text.
   - Say: "The strike lands on B's guard at the centre of frame and both figures hold the contact pose. Locked-off camera."
   - Say: "One clearly drawn contact pose, held briefly, and it is one contact."
   - Source: [production-stage-carrier] (adopt); [anime-exposure-timing § on Seedance the timing goes to the edit note] (adopt)
3. **The edit note carries timing.** Record stepped exposure (`twos`/`threes`), impact frames, hit-stop, and post-shake in `edit-note.txt` beside the prompt, marked planned with frame counts left open for the cut.
   - Say: "the stepping, the impact frame, the hit-stop and the shake, labelled planned."
   - Source: [production-stage-carrier § the edit note] (adopt); [anime-exposure-timing § on Seedance the timing goes to the edit note] (adopt)
4. **Name the hold.** Distinguish dead freezes from living anime holds—keep secondary motion (cloth, dust, ropes, breathing) alive during a drawing hold, and ensure a held contact reads as one single hit.
   - Say: "A brief held drawing of A reading B's shoulder, while the ring ropes and B's lead glove keep moving."
   - Say: "The contact drawing is held briefly and is still one contact."
   - Source: [anime-exposure-timing § the four holds] (adopt); [invariant-preserving-stylization] (adopt)
5. **Smears are conditional.** Request a subtle smear along a fast swing path only when appropriate to the style, explicitly preserving anatomy and single-contact clarity.
   - Say: "At most one subtle smear along the path of the hook arm, if the model allows it."
   - Say: "the smear is not a second arm or a second punch."
   - Source: [anime-exposure-timing § smears are conditional] (adopt); [invariant-preserving-stylization § a smear is one limb's transition] (adopt)
6. **Keep the base action.** Protect anatomical chain order, contact count, and ground support even under bold 2D stylization.
   - Say: "A's elbow, shoulder and wrist stay in their normal order."
   - Source: [invariant-preserving-stylization] (adopt)
7. **Every effect has a cause.** Ground dust bursts, sparks, or stone fractures in the exact physical contact point and force that triggers them—never drop floating effects or studio/artist aliases.
   - Do: "Pick a directive only when the scene needs its effect and its cause exists."
   - Say: "A's heel strike cracks the stone floor at the contact point."
   - Source: [anime-action-directives § each effect needs its cause] (try); [anime-action-directives § an artist name is an alias] (try)
8. **Use the slots sparingly.** Across subject, environment, primary action, secondary motion, cadence, camera, lighting, and cel shading, pick only the few accents a beat genuinely needs rather than overloading every slot at once.
   - Source: [anime-action-directives § the eight slots] (try); [anime-action-directives § the slot x moment grid] (try)
9. **Scope every negative.** Avoid broad negative lists that leak unwanted textures into thin-line cel art; describe clean ink lines and flat cel planes positively, using narrow single-failure guards only when necessary.
   - Do: "Describe the wanted surface in positive words; do not list unwanted surfaces in a negative list."
   - Say: "No persistent extra limbs."
   - Source: [thin-line-anime-failures] (adopt); [anime-action-directives § scope every negative] (try)
10. **Style terms are not controls.** Words like `"sakuga"` or `"on twos"` do not execute exposure sheets—choreograph the visible physical performance instead.
    - Source: [anime-exposure-timing § on Seedance the timing goes to the edit note] (adopt)
11. **Lower the risk of thin-line & cutout failures.** Favor clean lighting, planted floor-tile anchors, and readable end silhouettes; test foot slip, viewpoint mismatch, parallax, occlusion, lighting, reference roles, and timing before blaming outline thickness, changing one variable per retry.
    - Do: "Change the one variable that its row names, and keep the rest of the shot fixed."
    - Do: "Thick outlines and background blur are candidate factors only after comparison."
    - Source: [thin-line-anime-failures § the atlas] (adopt); [thin-line-anime-failures § Seven competing causes] (adopt)
12. **Bounded sakuga distortion, connected foreshortening & collision smear stops.** Separate pose articulation, camera perspective, shape stretch, and graphic smears/multiples; pick one primary velocity cue, keep `wrist -> elbow -> shoulder` connected on near-camera strikes, separate camera orbit from roll or actor spin, stop incoming smears at contact, restrict rough angular contours to peak turns, and enforce full on-model recovery.
    - Say: "the fist dominates the foreground; the head is smaller behind it; wrist-elbow-shoulder connectivity remains traceable."
    - Say: "brief position echoes of the same right forearm; one anatomical arm before and after the burst."
    - Do: "do not let an incoming trail silently define the outgoing motion after a collision."
    - Source: [bounded-sakuga-distortion] (adopt); [projected-depth-scale-ratio] (try)

## Render checks
- Each strike ends on a held, readable contact pose that the edit can use. [production-stage-carrier]
- The contact drawing is one contact; no second impact appears during the hold. [anime-exposure-timing]
- A held drawing is not a dead hold: some layer still carries time. [anime-exposure-timing]
- A landed blow changes the bodies; camera shake does not replace that change. [anime-exposure-timing]
- Intentional distortion stays inside its active phase, keeps wrist/elbow/shoulder connected, stops incoming smears at contact, clears echoes, and recovers established proportions and clean linework. [bounded-sakuga-distortion] [invariant-preserving-stylization]
- Each effect starts at its cause and returns to the baseline; physical dust and graphic flashes stay distinct. [anime-action-directives] [bounded-sakuga-distortion]
- Lines stay thin at the delivery size; no new hatching on the jaw or neck, and feet stay planted on their floor tile without sliding-puppet drift. [thin-line-anime-failures]
- No surface named in a negative list appears. [thin-line-anime-failures]
