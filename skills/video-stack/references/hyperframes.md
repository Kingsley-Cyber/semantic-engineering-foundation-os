# HyperFrames on this stack

HyperFrames renders HTML, CSS and GSAP timelines to video. Version here: 0.9.104, installed as the global `hyperframes` command. Vendor skills: `<vendor>/hyperframes-skills/` (path from `vstack vendor status`).

## Differences from the vendor skills on this machine

The vendor skills assume their own installer. Three things are different here:

1. **Run the global `hyperframes` binary.** The vendor text says to run every command through `scripts/plugin-cli.mjs`. Do not. That launcher fetches a different CLI release.
2. **Send nothing to HeyGen.** Telemetry is off. Skip the "usage note" (`hyperframes events ...`) and `hyperframes feedback`. Do not run `share`, `publish`, `cloud`, `lambda`, `cloudrun`, `auth`, `billing` or `templates`, and do not use `--engine heygen`, unless the user asks in this conversation.
3. **Always pass `--skip-skills` to `init`.** Never run `hyperframes skills`. It copies skills into every harness folder.

## Project loop

```bash
hyperframes init my-video --example blank --non-interactive --skip-skills
cd my-video
# write index.html (and compositions/*.html)
hyperframes lint
hyperframes check --json            # the gate: lint, runtime, layout, contrast. Fix every error.
hyperframes snapshot --at 0.5,2,3.5 # PNGs under .hyperframes/artifacts/snapshots/ - open them
hyperframes render --quality draft -o out.mp4    # draft while iterating; looks; delivery for the final
```

Then confirm the file: `vstack probe out.mp4` and `vstack frames out.mp4 --sheet`.

Read `<vendor>/hyperframes-skills/hyperframes/SKILL.md` before you write a composition. It holds the render contract. The rules that break renders most often:

- Every timed element has `class="clip"`, `data-start` and `data-duration` (seconds).
- Each composition builds one paused GSAP timeline and registers it: `window.__timelines["<data-composition-id>"] = tl`.
- No `Date.now()`, unseeded `Math.random()`, network fetches, timers or `repeat: -1`. Everything on screen is a function of timeline time.
- Do not tween `display`, `visibility` or `autoAlpha` on a `.clip`; animate a child element.
- Asset paths are `assets/...` with no leading slash.
- The blank template loads GSAP from a CDN, so a render needs network access.

| Job | Vendor file |
|---|---|
| Contract, work loop, what each kind of video needs | `hyperframes/SKILL.md` and `hyperframes/references/` |
| CLI commands, JSON output, failure recovery | `hyperframes-cli/SKILL.md` |
| Ready-made blocks: transitions, captions, charts | `hyperframes-registry/SKILL.md` |
| Music, sound, voice, cutouts, grades | `media-use/SKILL.md` |
| Rebuild an existing video as a project | `reverse-any-video/SKILL.md` |
| Port a Remotion project | `remotion-to-hyperframes/SKILL.md` |
| Slide decks | `slideshow/SKILL.md` |

## Words and captions

Two ways to get word timings into a project. Both use the same whisper.cpp engine.

```bash
# A. Reuse vstack output (large-v3-turbo, any language)
vstack transcribe footage.mp4
hyperframes transcribe footage.words.json --json     # imports it; the JSON names the path it wrote

# B. Let HyperFrames transcribe (default model small.en, English only)
hyperframes transcribe footage.mp4 --model small.en --json
```

`small.en` translates other languages into English. For non-English speech use route A, or pass `--model small --language CODE`.

Caption layout rules (group size, safe areas, exit kills) are in `hyperframes/references/captions.md`.

## Local extras

- `hyperframes tts` (Kokoro voice) and local music generation are not installed. `hyperframes doctor` prints the install lines. Install them only when the user asks.
- `hyperframes remove-background` downloads a 168 MB model on first use.
- `hyperframes doctor` checks Chrome, FFmpeg and Node.
