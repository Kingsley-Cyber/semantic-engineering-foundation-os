# Video Playbook Skill (`v10.0` — 100% Pure Markdown)

Context-driven creative direction and semantic representation-authoring skill for AI video generation—distilled from 48 studied research papers (`54` bundled + `90` sakuga distortion concept cards) and empirical Seedance/Veo/Kling/Wan render logs. **Contains zero runtime Python scripts—100% pure Markdown (`SKILL.md`, `PROFILES.md`, `cards/*.md`, `examples/*`).**

## Design Philosophy

1. **100% Pure-Markdown LLM Ownership (Fast 1-Pass, Zero CLI Loops):** The LLM owns 100% of creative staging, active-voice biomechanics, and representation syntax in a single ~15–20s pass (`read matching cards in parallel -> output prompt directly in chat`). Zero scratch files, zero Python linters at prompt time.
2. **Conditional Judgment + Empirical CPCS Surface (`Consider when / Skip when`):** Nothing is mandatory or auto-backfilled. Domain cards open cleanly into context (`1–2` scene cards + matching overlays), biomechanics weave directly into active-voice sentences (never nested `{a, b, mode}` contact sub-dicts), continuous fights hold one top-level medium-wide `camera` with `2.0–2.5s` striking windows + the CPCS Kinetic Trio (`facial_acting`, `movement_quality`, `sakuga_fx`), and length scales naturally to high-signal complexity (`~2,000–2,900` chars on flat Seedance/Dreamina YAML; `~2,500–4,500+` chars on multi-shot prose/API sequences).
3. **Unified Capability Profiles (`PROFILES.md`):** Delivery-route constraints (`fal` vs. `dreamina-web` 4,000-char entry box vs. `byteplus-modelark` / `volcengine-ark`) and model mechanics (`Seedance 2.0 / Fast / Mini / 2.5 / 2.5 Flash`, `Veo`, `Kling`, `Wan`) live together in `PROFILES.md`.
4. **Works Everywhere Out of the Box:** Pure Markdown works identically in Claude Code, Antigravity, Cursor, Gemini CLI, Codex, Claude Web, and ChatGPT across macOS, Windows, and Linux.
