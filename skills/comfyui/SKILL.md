---
name: comfyui
description: Use the user's own ComfyUI on aibox (RTX PRO 6000, 96 GB) from this Mac. Use for any request to upscale, restore or enhance a video (RelayVSR 2x or 4x through the `relayvsr` command), to run a ComfyUI workflow or template, or to check which ComfyUI nodes and models are installed. Also use before importing low-resolution footage into DaVinci Resolve. Not for paid cloud generation (Artlist, partner API nodes) unless the user asks.
---

# comfyui

The user runs ComfyUI on their own GPU server, **aibox**. Code owns the mechanics (upload, graph, download, join). You decide which footage needs it, which scale, and whether the result looks right.

## Facts about this setup (checked 2026-11-29)

| Fact | Value |
|---|---|
| Server | aibox: Ubuntu, NVIDIA RTX PRO 6000 Blackwell 96 GB, 132 GB RAM, ComfyUI 0.46.0, 1,937 nodes |
| Address from the Mac | `http://localhost:8080/comfyui` (Caddy proxy adds the API key; SSH tunnel on 127.0.0.1:18080). No key needed in your calls |
| Web UI | `gpu comfy` opens it. ComfyUI starts on demand (about 20 s) and unloads when idle |
| GPU is shared | Local LLMs use the same GPU. `gpu status` shows what is loaded; `gpu unload` frees it (refuses while a job runs) |
| Source of truth | `~/Downloads/local-ai-stack-email (1)/local-ai-stack/`: `docs/DECISIONS.md` (D44 = RelayVSR), `docs/CONTROL.md` (every command), `scripts/` |
| Files on aibox | uploads in `/srv/ai/comfyui/input/`, results in `/srv/ai/comfyui/output/` (`relayvsr/` for upscales). Both grow; deleting them is the user's call |

## Upscale a video: `relayvsr`

RelayVSR is built into this ComfyUI (no custom nodes): a large Wan-based model runs on every 15th frame and a small Flash decoder carries it to all frames. Frame rate, frame count and audio pass through.

```bash
relayvsr clip.mp4                        # 2x -> clip_relayvsr_x2.mp4 next to the input
relayvsr clip.mp4 --scale 4 -o out.mp4   # 4x
relayvsr clip.mp4 --scale 2 --detail 0.6 # keep less decoder detail (less colour drift)
relayvsr long.mp4 --chunk 8              # parts of 8 s, joined with ffmpeg; 0 = automatic
```

`relayvsr` is `~/.local/bin/relayvsr`, a launcher for `local-ai-stack/scripts/relayvsr.py`. It prints progress lines and ends with `<output path>  total N s`. Long clips are cut automatically (ComfyUI keeps every output frame in RAM; about 200 frames of 4K per part).

### Which scale (measured 2026-11-29)

| Footage | Use | Why |
|---|---|---|
| Real camera footage, grainy or compressed | `--scale 4` (shrink afterwards if 4x is too big) | The x4 model restores: it removed heavy grain and sharpened edges on a CRF-32 sample, and kept the average colour of a bicubic upscale |
| AI-generated video (Seedance, MiniMax H3, Kling, ...) | `--scale 2` | The x2 model is LightX2V-tuned for generated video. It keeps grain and texture rather than cleaning it |
| Strong saturated colour, graphics, flat CG | `--scale 4`, or `--scale 2 --detail 0.5` | On a saturated CG clip x2 raised saturation 16% and lowered red and blue by about 10 levels. `--detail 0.5` halved that; x4 was +5% |

Speed on aibox: a 5 s 540x720 clip took 10.5 s at 2x and 27 s at 4x; a 4 s 640x360 clip took about 5 s at 2x and 15 s at 4x.

### Rules

1. **Look before you report.** Compare one frame of the result with a bicubic upscale of the same frame (`vstack frames OUT --sheet`, or an ffmpeg `hstack`). Check colour as well as sharpness.
2. Keep the source. `relayvsr` never overwrites its input; do not delete originals.
3. **DaVinci Resolve Free** timelines stop at UHD (3840x2160). A 4x of 1080p is 8K: shrink it to UHD with ffmpeg before `import_media`, or use 2x.
4. Upscale before editing, not after: run `relayvsr` on the clips, then import the upscaled files into Resolve (see the `davinci-resolve` skill).
5. One job at a time on a busy GPU. If `gpu status` shows a large LLM loaded and the job fails for memory, ask before you run `gpu unload`.

## Other video upscalers installed

| Node | Notes |
|---|---|
| `SeedVR2VideoUpscaler` (custom node) | Heavy restoration of bad footage. About 30x slower than RelayVSR (D44). Use only when RelayVSR x4 is not enough |
| FlashVSR (`WanVideoAddFlashVSRInput`, WanVideoWrapper) | Alternative. D44 chose RelayVSR over it: faster, less memory, better paired scores (FlashVSR scores better on some no-reference metrics) |
| Partner API nodes (Clarity, Magnific, Flux Video Upscale, WaveSpeed FlashVSR, Pruna, LTX API) | **Paid cloud services.** Never run them unless the user asks in this conversation |
| NVIDIA RTX Video Super Resolution | **Not installed.** Faster but adds no detail (D44) |

## Run any other workflow

Use `scripts/relayvsr.py` as the reference implementation of the API loop:

1. `GET /comfyui/object_info/<NodeClass>`: confirm a node exists and read its inputs. An empty `{}` means not installed.
2. `GET /comfyui/templates/index.json` lists the shipped templates; `GET /comfyui/templates/<name>.json` returns one (UI format, with the model files it needs).
3. `POST /comfyui/upload/image` (multipart, field `image`, any file type) puts an input in ComfyUI's input folder.
4. `POST /comfyui/prompt` with `{"prompt": <API-format graph>}` returns a `prompt_id`.
5. Poll `GET /comfyui/history/<prompt_id>` until it has `outputs` (or `status_str: "error"`).
6. `GET /comfyui/view?filename=..&subfolder=..&type=output` downloads each result.

Ready-made scripts for images live in `local-ai-stack/scripts/` (`zimage.py`, `h3image.py`, `nemotron-image.py`, `hidream_o1.py`). Read a script's docstring, or `docs/CONTROL.md`, before you call it.
