---
name: davinci-resolve
description: Drive DaVinci Resolve on this Mac through the `davinci-resolve` MCP server (resolve-pilot). Use for any request to edit in Resolve - open or create projects, import media, build or change timelines, cut by transcript or scenes, add markers, subtitles or titles, apply LUTs or CDL grades, reframe to 9:16, queue renders, or look at what is on a Resolve timeline. Also use when a cut built elsewhere (FCPXML, EDL, OTIO) must land in Resolve. Not for downloading, transcribing or burning captions outside Resolve - that is video-stack (`vstack`).
---

# davinci-resolve

One MCP server, `davinci-resolve`, gives every agent on this Mac live control of Resolve. Code does the mechanics (frames, paths, Lua). You decide what to cut, keep and grade.

## Facts about this machine (checked 2026-11-29)

| Fact | Value |
|---|---|
| Resolve | 21.2.0 **Free**, Apple Silicon, `/Applications/DaVinci Resolve/` |
| Studio API (external Python) | **Not available.** Blackmagic limits it to Studio; `scriptapp('Resolve')` returns None |
| Live channel | `console`: the server types Lua into Workspace > Console and reads the answer, Resolve stays in the background |
| Server | `resolve-pilot` 0.3.2, `~/.local/bin/resolve-pilot`, from github.com/emircbngl/davinci-resolve-mcp-free @ `0e3f4e5` |
| Transcription | `mlx-whisper` inside the server (Apple GPU). `vstack transcribe` (whisper.cpp, Metal) outside it. No WhisperX: on Apple Silicon it runs only on CPU |
| Registered in | Claude Code, Claude Desktop, Codex CLI, Gemini CLI, opencode, pi, Kimi Code, Cursor + cursor-agent, Antigravity, Qoder, DeepSeek Harness (web and headless profiles), mcporter |
| Proven live (2026-11-29) | pi + qwen3.8-27b, opencode + gemma-4-26b-a4b, DeepSeek Harness + qwen3.8-flash-next (local aibox models), Claude Code |

## Any agent, any model

The model does not matter; the harness does. Any harness with MCP sees the `davinci-resolve` tools (some show them as `davinci-resolve_<tool>` or `mcp__davinci-resolve__<tool>`). A harness or script **without MCP** uses the `resolve` shell command, which prints the same JSON:

```bash
resolve                                   # list tools and their arguments
resolve get_resolve_state
resolve edit_markers action=list
resolve add_markers --args '{"markers":[{"seconds":2,"color":"Blue","name":"cut here"}]}'
```

`resolve` is `~/.local/bin/resolve`, a wrapper over `mcporter call davinci-resolve.<tool>`.

## Contract

1. First call in a session: `resolve_pilot_status`. Read `channel` and `next_steps`.
2. Then `get_resolve_state`: project, page, timelines, current timeline, fps.
3. Resolve must be running **with a project open**. The Console exists only inside a project. No project: ask the user to open one, or create one with `manage_projects`.
4. While tools run, the user must not type into Resolve's Console. Tell them once.
5. One agent drives Resolve at a time. The console channel takes a lock; a second caller gets `busy`.
6. Every tool returns JSON with `ok` and `channel`. On failure read the error; it names the fix.

## Pick the tool

| Job | Tool |
|---|---|
| What is open now | `get_resolve_state`, `manage_projects` (list/create/open), `manage_timelines` |
| Bring media in | `scan_folder`, `probe_media`, then `import_media` (paths, optional `bin`) |
| Build a timeline from source ranges | `append_clips` with `new_timeline` and `clips: [{source, in_seconds, out_seconds, track}]` |
| Cut by speech | `transcribe_audio` or `scan_speech`, then `plan_from_transcript`, `edit_plan`, `export_fcpxml`, `import_timeline` |
| Cut by picture | `detect_scenes`, `plan_from_scenes`, or `detect_beats` for music |
| Remove, color, retime clips | `remove_clips` (ripple), `set_clip_color`, `set_clip_properties` (zoom, pan, opacity, flip) |
| Markers | `add_markers`, `add_quality_markers`, `edit_markers` |
| Text | `add_subtitles` (from a plan or SRT), `add_title`, `export_srt` |
| Grade | `apply_lut`, `grade_clips` (CDL, copy, reset) |
| Vertical copy | `make_format_version` (9:16 from 16:9) |
| Render | `queue_render`, then `render_status` |
| Interchange out | `export_timeline` (FCPXML, EDL, OTIO, DRT, AAF, CSV) |
| Anything else in the API | `run_lua` (Lua 5.1, the `resolve` object is in scope) |
| Pages and AI tools in the UI | `open_page`, `menu_pick`, `open_ai_feature`, `send_keystroke` |
| Look at the result | `timeline_frames` (stills at timeline positions), `screenshot_resolve`, `grab_frames` |

Step-by-step guides ship with the server: `get_workflow_guide` with no name lists them (rough cut, subtitles, color grade, music video, phone HDR, batch markers, one-prompt edit, live control). Read the guide before a multi-step job. `resolve://traps` lists measured API traps; read it before `run_lua`.

## Rules

1. **Checkpoint before you change a project the user cares about**: `checkpoint` with `action: "save"` first. `restore` undoes. Scratch projects need none.
2. **Never delete a user's project, bin or timeline** unless the user asked in this conversation. Make new timelines with new names instead of editing the only copy.
3. **Look before you report.** After an edit, call `timeline_frames` or `screenshot_resolve` and open the image. A tool that returned `ok` is not a timeline that is right.
4. **Frame rates**: say the fps when you build a timeline (`new_timeline_fps`). Read `timeline.fps` back. 23.976 and 29.97 DF markers are not supported yet.
5. **Paths**: absolute paths only. Resolve links media, it does not copy it. Keep sources where they will stay, not in a temp folder.
6. **Studio-only calls** (Smart Reframe, Magic Mask via API, `SetTranscription`, IntelliSearch) return False on Free. Say so instead of retrying.
7. Whisper invents text over silence and music. Read the transcript before you cut on it.

## Upscale footage first (ComfyUI)

Low-resolution or grainy clips: upscale them **before** `import_media` with `relayvsr clip.mp4 --scale 2|4` (RelayVSR in the user's ComfyUI on aibox; read the `comfyui` skill for which scale fits which footage). Resolve Free timelines stop at UHD 3840x2160, so shrink an 8K result first.

## With video-stack

`vstack` and this server split the work:

- `vstack fetch` downloads, `vstack probe` inspects, `vstack transcribe` writes `.srt` and `.words.json`, `vstack captions` burns styled captions with Remotion.
- This server puts things into Resolve and edits there.
- Typical chain: `vstack fetch` -> `import_media` -> `transcribe_audio` -> plan -> `import_timeline` -> `add_subtitles` -> `queue_render` -> `vstack frames OUT --sheet` to check.

## When it fails

| Symptom | Fix |
|---|---|
| `Console window could not be opened` | No project is open. Open or create one. With Resolve in another language, open Workspace > Console by hand once |
| Console `usable: false`, permission error | macOS Accessibility is missing for the app that runs the server. `resolve_pilot_status` names that app (under Claude Desktop it is the Python interpreter, under a terminal agent it is the terminal). The user grants it in System Settings > Privacy & Security > Accessibility |
| `busy` | Another agent holds Resolve. Wait, or stop the other session |
| Resolve not running | `setup_bridge` with `action: "start"` opens it, or `open -a "DaVinci Resolve"` |
| A dialog is open in Resolve | The server brings Resolve forward. Ask the user to close the dialog |

## Upgrade path

With **Resolve Studio** (one-time licence), set Preferences > System > General > External scripting to **Local**. This server then uses the `studio` channel by itself: faster, no Console, no Accessibility. For the full API (about 390 tools), also add github.com/samuelgursky/davinci-resolve-mcp; its `install.py` registers every client.

## Update or remove

```bash
uv tool upgrade davinci-resolve-mcp-free   # stays on the pinned commit; reinstall with a new @sha to move
uv tool uninstall davinci-resolve-mcp-free
```

Client entries, each with a `.bak-<timestamp>` copy from before the change where the file existed:

| Harness | Config |
|---|---|
| Claude Code | `~/.claude.json` (via `claude mcp`) |
| Claude Desktop | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Codex CLI | `~/.codex/config.toml` |
| Gemini CLI | `~/.gemini/settings.json`. Servers load only in trusted folders. Google ended the free individual tier for Gemini CLI (2026-11, `IneligibleTierError`); it now needs a Gemini API key or Vertex. Use Antigravity for Gemini models without a key |
| opencode | `~/.config/opencode/opencode.jsonc` |
| pi | `~/.pi/agent/mcp.json` (via `pi mcp add`) |
| Kimi Code | `~/.kimi-code/mcp.json` |
| Cursor, cursor-agent | `~/.cursor/mcp.json` |
| Antigravity | `~/.gemini/antigravity/mcp_config.json`. Loads at app start; after a change, refresh MCP servers in the Agent panel or restart the app |
| Qoder | `~/.qoder/mcp.json` |
| DeepSeek Harness | `~/.dsh/profiles/{web,headless}/cordis.patch.yml`, entry `mcp-davinci-resolve` |
| mcporter / `resolve` CLI | `~/.mcporter/mcporter.json` |
| ZCode | not wired: add in ZCode's MCP settings with command `/Users/king/.local/bin/resolve-pilot` |

The skill itself lives in `~/.agents/skills/davinci-resolve/`. pi, Kimi Code, DeepSeek Harness, Codex, opencode and Gemini CLI read `~/.agents/skills` directly, so do not link it into their own skill folders: Gemini warns "Skill conflict detected" on a duplicate. Only Claude Code (`~/.claude/skills`) and ZCode (`~/.zcode/skills`) get a symlink.
