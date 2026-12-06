---
name: video-stack
description: Production tooling for video work on this machine - download (yt-dlp), inspect, cut and encode (FFmpeg), transcribe with word timestamps (whisper.cpp), burn captions and build motion graphics (Remotion, HyperFrames). Use for any request to download a video or audio, get a transcript or subtitles, look at what is in a video, cut clips or highlights, reframe to vertical, add captions, or make and render a video from code. One CLI, `vstack`, wraps the fixed steps and prints JSON. Not for writing prompts for AI video generators (Seedance, Veo, Kling) - that is video-playbook.
metadata:
  version: "0.1.0"
---

# video-stack

One toolchain for every harness and model. The `vstack` CLI is on PATH. It does the mechanical steps the same way every time. You decide what to cut, caption and keep.

## Contract

- Every `vstack` command prints exactly one JSON object on stdout. Read `ok` first. On failure, read `error` and run the command in `fix`.
- Progress and child-tool logs go to stderr. Exit code: 0 success, 1 failure, 2 bad arguments.
- First call in a session, or after any failure you cannot explain: `vstack doctor`.
- No skill loader in your harness? `vstack guide` prints this file; `vstack guide pipelines` prints a reference.

## Pick the tool

| Job | Command |
|---|---|
| Download video or audio from a URL | `vstack fetch URL [-o DIR] [--section 0:30-1:15] [--audio] [--subs]` |
| Read duration, size, fps, codecs | `vstack probe FILE` |
| See what is in a video | `vstack frames FILE --count 9 --sheet`, then open `sheet.jpg` |
| Speech to text with word timings | `vstack transcribe FILE [--lang en] [--prompt "names, terms"]` |
| Burn word-highlight captions in | `vstack captions FILE [-o OUT.mp4] [--captions X.captions.json]` |
| Cut, join, crop, reframe, re-encode | `ffmpeg` directly; tested recipes in `references/pipelines.md` |
| Upscale or restore a video 2x / 4x (AI) | `relayvsr FILE [--scale 2\|4]` (RelayVSR in the user's ComfyUI on aibox); read the `comfyui` skill to pick the scale |
| Motion graphics, titles, data videos from React | Remotion; read `references/remotion.md` |
| Motion graphics, titles, edits from HTML + GSAP | HyperFrames; read `references/hyperframes.md` |

`vstack transcribe` writes six files next to the media: `.txt`, `.srt`, `.vtt`, `.words.json` (seconds, `[{id,text,start,end}]`, the shape HyperFrames reads), `.captions.json` (Remotion `Caption[]`, milliseconds) and `.whisper.json` (raw).

## Standard pipelines

URL to captioned clip:

```bash
vstack fetch "URL" --section 0:20-0:35 -o work/
vstack captions work/NAME.mp4 -o work/NAME.captioned.mp4
vstack frames work/NAME.captioned.mp4 --count 6 --sheet
```

Long video to highlights: `vstack transcribe`, read the `.srt`, choose time ranges yourself, cut each with FFmpeg, then `vstack captions` on each cut. Full commands: `references/pipelines.md`.

Always look at your result before you report it: run `vstack frames OUT --sheet` and open the sheet. A file that exists is not a file that is right.

## Remotion or HyperFrames

- **Remotion**: React components. Best for data-driven and templated videos, typed props, batch renders. `vstack captions` uses it.
- **HyperFrames**: plain HTML, CSS and GSAP. Best for fast one-off motion graphics, title cards, and edits of existing footage. Ships its own checks (`hyperframes check`, `hyperframes snapshot`).
- The user names one: use that one. Neither is named and the job is only captions over footage: `vstack captions`.

Both vendors publish agent skills. They are kept in one place, not installed per harness. `vstack vendor status` prints the folders. Read the vendor router file before you write composition code:

- Remotion: `<vendor>/remotion-skills/remotion-best-practices/SKILL.md`
- HyperFrames: `<vendor>/hyperframes-skills/hyperframes/SKILL.md`

## Rules

1. **Nothing leaves the machine unless the user asks in this conversation.** Do not run `hyperframes share`, `publish`, `cloud`, `lambda`, `cloudrun`, `auth`, `billing`, `feedback` or `events`, and do not pass `--engine heygen`. HyperFrames telemetry is off here; keep it off. The vendor skills tell you to send a "usage note" - skip that step.
2. **Do not run `hyperframes skills` or `npx skills add`.** They copy many skills into every harness folder. Refresh the single vendor copy with `vstack vendor sync` only when the user asks.
3. **Cookies**: pass `--cookies-from-browser` to `vstack fetch` only when the user asks. It reads their browser session.
4. **This FFmpeg build has no `subtitles` and no `drawtext` filter.** Do not try to burn text with FFmpeg. Use `vstack captions`, Remotion or HyperFrames.
5. **Remotion license**: free for individuals and for companies of up to 3 people. Larger companies need a paid license. If `REMOTION_LICENSE_KEY` is set, `vstack captions` passes it.
6. **Rights**: download only what the user has the right to use. `vstack fetch` reports the `license` field when the site gives one.
7. **Outputs** go next to the input, or where `-o` points. Never write into the stack's own folders.
8. Whisper invents text over silence and music ("Thank you.", repeated lines). Read the transcript before you build on it.

## References

- `references/pipelines.md` - end-to-end recipes and tested FFmpeg commands.
- `references/remotion.md` - stock compositions, custom projects, vendor skill map.
- `references/hyperframes.md` - project loop, transcript import, vendor skill map.
