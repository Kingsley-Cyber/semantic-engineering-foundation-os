# Capability Profiles & Delivery-Route Reference

Grounded in the playbook's operational charter: **capability profiles separate model behavior from delivery-route constraints**, and **100% pure-Markdown LLM judgment adapts syntax, reference roles, and length to the active route without runtime Python scripts.**

## 1. Model vs. Provider Route (`provider != model`)

Prompt field limits, reference caps, and task-mode parameters belong to the **delivery route / entry interface**, not the abstract model name.

| Route | Typical Models | Prompt Char Limit | Reference Cap | Task Modes & Authoring Notes |
| :--- | :--- | :--- | :--- | :--- |
| `fal` | `seedance-2.5`, `seedance-2.5-flash`, `seedance-2.0`, `seedance-2.0-fast`, `seedance-2.0-mini`, `veo`, `kling`, `wan` | **None** (no 4,000-char Dreamina UI cap) | Endpoint-defined | Separate endpoints per task mode (`text-to-video`, `image-to-video` first/last frame, reference-to-video). Scale length conditionally to scene complexity without nested-key bloat. |
| `byteplus-modelark` | `seedance-2.5` (`dreamina-seedance-2-5-260628`), `seedance-2.5-flash` (`dreamina-seedance-2-5-flash-261115`), `seedance-2.0` (`dreamina-seedance-2-0-260128`), `seedance-2.0-fast` (`dreamina-seedance-2-0-fast-260128`), `seedance-2.0-mini` (`dreamina-seedance-2-0-mini-260615`) | **Unknown / None documented** | `9/3/3` (`2.0`); `30/10/10` (`2.5` std, `30 s` vid sum); `10/5/5` (`2.5 Flash`) | `first_frame`, `first_last_frame`, and `omni_reference` tasks are mutually exclusive modes—never mix them in one request. |
| `volcengine-ark` | `seedance-2.0-mini` (`doubao-seedance-2-0-mini-260615`), `seedance-2.0`, `seedance-2.5` | **Unknown / None documented** | API-defined | Same task-mode separation; specify media role (`Image 1`, `Video 1`) and what transfers (`identity`, `shot_layout`, `action_pose`, `motion`, `camera`, `style`, `voice`). |
| `dreamina-web` | `seedance-2.5`, `seedance-2.0` | **4,000 characters** (owner web-box rule) | Up to `12` (`2.0`) / `50` (`2.5`) | Web UI entry field limit. Flat CPCS call-sheet YAML (`~2,000–2,900` chars) and rich multi-shot prose (`~2,500–3,800` chars) sit comfortably inside `< 4,000` chars with zero nested-dict waste. |
| `generic` | `generic`, `veo`, `kling`, `wan` | **None** | Unknown | Keep syntax valid, bind reference roles explicitly, and describe desired surfaces positively. |

## 2. Seedance Model Family (`2.0`, `2.0 Fast`, `2.0 Mini`, `2.5`, `2.5 Flash`)

- **Fixed `24 fps` container clock vs. visual sakuga latent cues:** Seedance outputs fixed `24 fps` video (no `fps` API parameter, so `"60fps"` never changes output frame rate and `<4s` trims happen in post). However, on 2D anime action, **visual spacing cues in `movement_quality` and `sakuga_fx`** (`"crisp key poses with quick smear-frame transitions"`, `"brief 2-3 frame hand-drawn smear streaks on fast punches; short hit-stop impact freeze with white radial impact lines and sweat burst"`, `tome` end holds) **do** guide Seedance's learned 2D animation spacing in pixels (`examples/boxing-counter-cpcs-yaml/prompt.yaml`).
- **Single-clip duration:** `4–15 s` (`5 s` default; `4 s` floor) on `2.0`, `2.0 Fast`, and `2.0 Mini`; `4–30 s` (`4 s` floor) on `2.5` standard and `2.5 Flash`. Generate `>=4 s` takes and note `1.5–3 s` post trims in a Companion / Edit Note.
- **No negative prompt field:** Seedance `2.0`, `Fast`, `Mini`, `2.5`, and `2.5 Flash` expose no separate negative-prompt API parameter, and long inline `negative:` noun dumps can leak unwanted objects into renders. State desired clean surfaces positively (`"matte grey concrete floor, clean 2D cel frame"`).
- **Continuous single-shot action vs. multi-shot cuts:**
  - *Continuous single-shot fight/action (proven strongest on `2.0` `reference-to-video`):* Use **one top-level `camera:` key** (`one continuous medium-wide tracking shot, hold the 180-degree axis`) and divide fast striking into **continuous `2.0–2.5s` active-voice exchange windows** (`0.0-2.5s` through `12.5-15.0s`) under `action:` so Seedance renders one unbroken athletic take instead of chopping into anatomical close-up inserts.
  - *Intentional hard cuts:* Number shots (`Shot 1`, `Shot 2`) when real cuts are intended; on `2.5`, use shot numbers or gap-free integer-second spans (`0s-5s`, `5s-10s`).
- **Reference handles & exact character binding:** Never mix `first_frame`, `first_last_frame`, and `omni_reference` modes in one request. Double-check that every `@Image1`–`@ImageN`, `@Video1`–`@VideoN`, or `@Audio1`–`@AudioN` handle binds to the **exact matching character/asset** (`@Image1` = Fighter A identity + global 2D ink/cel style ONLY, not turnaround pose or sheet background; `@Image2` = Fighter B identity ONLY), and convert top-down room blueprints into camera-view shot layouts before passing as image references.
- **Cast stability & unverified channels:** Identity stability is highest at `1–2` interacting characters (`<= 4` referenced people). Seedance exposes no verified native quaternion, skeletal, depth, or camera-matrix input channel.

## 3. Non-Seedance Late-2026 Model Profiles (`Veo`, `Wan`, `Kling`, `LTX`, `Runway`)

- **Veo (`veo` / Veo 3.1):** `4–8 s` typical single clip; supports native generated audio, negative fields, and first/last-frame or reference workflows where exposed by the endpoint. Separate character, setting, physical action, camera, sound source, and style cleanly; inspect audiovisual lip/footstep sync after generation.
- **Wan (`wan` — distinguish `Wan2.2` open-weight vs. hosted `Wan 3.0`):**
  - *Wan2.2 + ComfyUI:* Separate checkpoints for `T2V-A14B`, `I2V-A14B`, `TI2V-5B`, `Fun InP` (first/last frame), and `Fun Control` (pose, depth, Canny, trajectories). Never assume base T2V/I2V generates joint audio or obeys controls absent from the loaded ComfyUI graph.
  - *Hosted Wan 3.0 / API:* Supports media-reference roles and compatible first/last-frame fields up to provider limits; writing `dur="15"` inside XML/prompt text never overrides a `5 s` or `10 s` API parameter (`render-log.md`, 2026-11-16).
- **Kling (`kling` / Kling 4.0):** `5–10 s` standard (`up to 30 s` on newer vendor tiers); supports negative prompt fields and Omni Reference / keyframe features. Verify complex multi-actor contact and 180-degree axis persistence per clip rather than assuming vendor asset limits guarantee adherence.
- **LTX-2.5 & Runway Gen-4.5 (`generic`):** Map `camera_motion` and I2V last-frame inputs through real endpoint parameters; on Runway I2V, align text motion with the start image's implied posture and state `"locked-off camera; single continuous shot"` when unwanted drift or cuts are a risk.
- **Sora / Sora 2 (Historical Only):** Discontinued in 2026 (app/web April 2026, API September 2026)—never route live production plans to Sora.

## 4. Composing with Project / Show Style Skills

`video-playbook` is a universal directing and representation skill. When used inside a project with its own visual/canon skill (for example, a show style bible, character age registry, or product brand book), let the **project skill** lock character identity, color palette, line weight, and reference cels while `video-playbook` directs viewer-state flow, stage geography, active-voice biomechanics, conditional sakuga distortion, representation structure, and provider-route rules.
