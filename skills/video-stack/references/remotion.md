# Remotion on this stack

Remotion renders React components to video. Version here: 4.0.547. Vendor skills: `<vendor>/remotion-skills/` (path from `vstack vendor status`).

## Stock composition: `Captioned`

`vstack captions` renders the `Captioned` composition in the stack's Remotion workspace. You do not need a project for captions over footage.

```bash
vstack captions IN.mp4 -o OUT.mp4 --combine-ms 800 --highlight "#00E5FF" --position center
```

What the command does: ffprobe reads size, frame rate and length; whisper.cpp makes the words (or you pass `--captions`); Remotion draws one page of words at a time and colours the word being spoken; the source audio is kept. Output is H.264 + AAC at the source size and frame rate.

Do not edit the workspace for a one-off video. Make a project.

## Custom video: make a project

```bash
npx create-video@latest --yes --blank --no-tailwind my-video
cd my-video
npx remotion add @remotion/captions @remotion/media     # only when you need them
```

Then read the vendor router before you write markup: `<vendor>/remotion-skills/remotion-best-practices/SKILL.md`. It points to the right file for each job:

| Job | Vendor file |
|---|---|
| New project or composition | `remotion-create/SKILL.md` |
| Markup: sequencing, timing, transitions, fonts, audio, effects | `remotion-markup/SKILL.md` and its topic files |
| Captions: the `Caption` type, display, SRT import | `remotion-captions/SKILL.md` |
| Trim, crop, read metadata in the browser | `remotion-multimedia/SKILL.md` |
| Render video, stills, transparent video, OTIO | `remotion-render/SKILL.md` |
| Maps and routes | `remotion-maps/SKILL.md` |
| License rules | `remotion-license/SKILL.md` |

## Facts that save time

- Local media must be in the project's `public/` folder. Reference it with `staticFile("name.mp4")`. Chrome blocks absolute file paths.
- Use `<Video>` from `@remotion/media` for footage.
- `vstack transcribe` already writes Remotion `Caption[]` as `NAME.captions.json`. Do not install another transcriber. Each word after the first keeps its leading space; Remotion captions are whitespace sensitive.
- Always pass the composition id: `npx remotion render MyComp out/video.mp4 --props=./props.json`. List ids with `npx remotion compositions`.
- Check your own work without a full render: `npx remotion still MyComp out/f90.png --frame=90`, then open the PNG.
- H.264 needs even width and height.
- The first render downloads Chrome Headless Shell once. Let Remotion manage its browser.
- The vendor guidance says to open Remotion Studio for preview and to render only when the user asks for the file. In a headless run, render stills to check, then render when the task calls for a file.

## License

Free for individuals and for companies of up to 3 people. Larger companies need a company license (https://www.remotion.dev/docs/license). With a key, set `REMOTION_LICENSE_KEY`; `vstack captions` passes it as `--license-key`. For direct renders, add `--license-key=...` yourself.
