# Pipelines and FFmpeg recipes

Every command below ran on this stack on 2026-11-27 (FFmpeg 9.0.2, yt-dlp 2026.10.26, whisper.cpp 1.9.6, Remotion 4.0.547, HyperFrames 0.9.104). Replace the upper-case names.

## 1. URL to captioned clip

```bash
vstack fetch "URL" --section 0:20-0:35 -o work/      # JSON: path, title, uploader, probe
vstack captions work/NAME.mp4 -o work/NAME.captioned.mp4
vstack frames work/NAME.captioned.mp4 --count 6 --sheet
```

`vstack captions` transcribes when you pass no `--captions` file. Options: `--combine-ms 1200` (words inside this window share a page; lower it for 2-3 word pages), `--highlight "#FFE600"`, `--position bottom|center|top`, `--lang en`.

To fix a wrong word: edit `NAME.captions.json`, then render again with `--captions NAME.captions.json`. This skips transcription.

## 2. Long video to highlight clips

```bash
vstack fetch "URL" -o work/
vstack transcribe work/NAME.mp4 --prompt "speaker names, product names"
```

1. Read `work/NAME.srt`. Choose the ranges yourself. This is a judgment step; no script does it.
2. Cut each range with the accurate cut (section 5).
3. Run `vstack captions` on each cut. Transcribe the cut again; do not reuse timings from the long file.
4. For 9:16, reframe first (section 5), then caption. Captions scale to the frame.

## 3. Audio only to transcript

```bash
vstack fetch "URL" --audio -o work/
vstack transcribe work/NAME.m4a
```

Site subtitles, when they exist, cost nothing: `vstack fetch "URL" --subs`. They are often auto-generated and have no word timings.

## 4. Look at a video

```bash
vstack frames FILE --count 9 --sheet          # 9 evenly spaced frames and sheet.jpg
vstack frames FILE --every 2 --width 480      # one frame every 2 seconds
vstack frames FILE --at 0:05,12.5,1:02        # exact times
```

The JSON gives the time of every frame. Tiles in the sheet run left to right, top to bottom. The sheet has no time labels because this FFmpeg build cannot draw text.

## 5. FFmpeg recipes

```bash
# Accurate cut (re-encodes; frame exact)
ffmpeg -v error -y -ss 2 -to 5 -i IN.mp4 -c:v libx264 -crf 18 -preset medium -c:a aac -movflags +faststart OUT.mp4

# Fast cut (stream copy; starts on the nearest keyframe, so length can be off by a fraction of a second)
ffmpeg -v error -y -ss 2 -to 5 -i IN.mp4 -c copy OUT.mp4

# Join clips that share codec, size and frame rate. list.txt holds lines: file '/abs/path/a.mp4'
ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy OUT.mp4

# 16:9 to 9:16, centre crop
ffmpeg -v error -y -i IN.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:v libx264 -crf 18 -c:a copy OUT.mp4

# 16:9 to 9:16, whole frame over a blurred copy
ffmpeg -v error -y -i IN.mp4 -filter_complex "[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=30[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" -c:v libx264 -crf 18 -c:a copy OUT.mp4

# Loudness to -14 LUFS (social platforms)
ffmpeg -v error -y -i IN.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:v copy -c:a aac OUT.mp4

# Extract audio
ffmpeg -v error -y -i IN.mp4 -vn -c:a aac -b:a 192k OUT.m4a

# GIF with a generated palette
ffmpeg -v error -y -ss 1 -t 2 -i IN.mp4 -vf "fps=12,scale=480:-2:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse" OUT.gif

# 1.5x speed, pitch kept
ffmpeg -v error -y -i IN.mp4 -filter_complex "[0:v]setpts=PTS/1.5[v];[0:a]atempo=1.5[a]" -map "[v]" -map "[a]" -c:v libx264 -crf 18 -c:a aac OUT.mp4

# Web-safe delivery encode
ffmpeg -v error -y -i IN.mp4 -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart OUT.mp4

# Find silences (prints silence_start / silence_end on stderr)
ffmpeg -v error -i IN.mp4 -af silencedetect=noise=-35dB:d=0.3 -f null - 2>&1
```

Hardware encoders `h264_videotoolbox` and `hevc_videotoolbox` exist on macOS. They are faster and produce larger files at the same quality. Use `libx264` for anything you deliver.

Not available in this build: `subtitles`, `ass`, `drawtext`. Burn text with `vstack captions`, Remotion or HyperFrames.

## 6. Transcription notes

- Default model: `large-v3-turbo` (1.6 GB, multilingual). A warm run takes about 2 s for 8 s of audio on an M1 Max. `vstack models` lists the others; `vstack models pull NAME` downloads one and checks its SHA-256.
- `--lang auto` detects the language. Pass the code when you know it.
- `--prompt` improves the spelling of names and terms.
- Word timings come from whisper token offsets. `timestampMs` in `.captions.json` is the DTW time. `--no-dtw` turns DTW off.
- A word starts at a space. Chinese, Japanese and other scripts without spaces produce one entry per segment; split them yourself by character count.
- Non-speech segments such as `[BLANK_AUDIO]` and `(music)` are removed.

## 7. When a step fails

| Symptom | Do this |
|---|---|
| Any command returns `"ok": false` | Run the `fix` value. No `fix`: read `stderr_tail` in the same JSON. |
| `vstack fetch` fails on YouTube | Update yt-dlp (`brew upgrade yt-dlp` on macOS); sites change often. Pass extra yt-dlp flags after `--`. |
| `whisper model ... is not installed` | `vstack models pull large-v3-turbo` |
| `the Remotion workspace has no installed dependencies` | `vstack setup` |
| Remotion or HyperFrames cannot start Chrome | `npx remotion browser ensure` in the workspace, or `hyperframes browser ensure` |
| A skill is `stale` in `vstack doctor` | `vstack link` |
