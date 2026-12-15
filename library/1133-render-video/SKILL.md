---
name: render-video
description: Render a generated animation project to an actual video file (.mp4) and optionally add a local-model voiceover. Use after the video-gen skill has scaffolded/built an animation, or whenever the user wants to "render the video", "export an mp4/webm", "record the animation", "add narration/voiceover", or "make a narrated video". Works for all video-gen tools — Motion, GSAP, Three.js, p5.js (headless capture), Remotion, Manim, and Motion Canvas — and synthesizes voiceover offline with Piper (falling back to the OS TTS).
user-invocable: true
---

# render-video — Project → MP4 (+ optional local voiceover)

Turn an animation project produced by **video-gen** into a real **video file**,
and optionally generate a **voiceover with a local model** and mux it in. This is
the step *after* generating: build/scaffold with `/video-gen`, then render here.

It works for every tool video-gen can scaffold:

| Tool | How it renders to a file |
|---|---|
| Motion, GSAP, Three.js, p5.js | Headless Chromium (Playwright) capture → ffmpeg → mp4 |
| Remotion | `remotion render` (native mp4/webm) |
| Manim | `manim -qh` (native mp4) |
| Motion Canvas | programmatic `renderVideo` (best-effort) → mp4 |

## Step 0 — Locate the shared scripts

Rendering + voiceover scripts ship next to the **video-gen** skill. Resolve the
base once and reuse it:

```bash
VG="$(find ~/.copilot -type d -path '*/skills/video-gen' 2>/dev/null | head -1)"
[ -z "$VG" ] && VG="$(find . -type d -path '*/skills/video-gen' 2>/dev/null | head -1)"
echo "scripts dir: $VG/scripts"
```

Read the references for details before running:
`"$VG/references/render.md"` and `"$VG/references/voiceover.md"`.

## Decide: plain render, or render with voiceover?

- **Just a video file** → skip to **Render** below.
- **A narrated video** → do the **Voiceover workflow** first; the narration is
  planned *before* the animation so the visuals can be timed to it, then muxed in
  at render time.

---

## Voiceover workflow (local model)

> Order matters: **plan the script → build the visuals to it → synthesize →
> render with `--audio`.** Plan narration *before* finishing the animation so beats
> line up with the spoken track.

### 1. Plan the narration script
Write a `script.json` next to the project. Start from a template, then edit each
segment's `text` to match the prompt (one segment per visual beat):
```bash
node "$VG/scripts/narrate.mjs" template "<PROMPT>" --segments 4 --out script.json
```
Format: `{ "voice": "en_US-amy-medium", "segments": [ {"id":"intro","text":"…"}, … ] }`.
Keep segment `id`s meaningful — they become the timeline cue names.

### 2. Synthesize the voiceover locally
```bash
"$VG/scripts/voiceover.sh" script.json --out voiceover
```
- Default engine **Piper** (offline neural). The binary + voice auto-download to
  `~/.cache/video-gen/piper` on first run; if that's not possible it **falls back
  to macOS `say` / `espeak-ng`** automatically. Override with `--engine` / `--voice`.
- Outputs `voiceover/voiceover.wav` (full track) and `voiceover/voiceover.json`
  (a timing manifest: per-segment `start` / `duration` / `end`).

### 3. Time the animation to the narration
Convert the manifest into per-tool sync hints, then edit the animation so each
beat starts at its segment time:
```bash
node "$VG/scripts/narrate.mjs" frames voiceover/voiceover.json --fps 30
```
This prints, per segment, `startFrame`/`durationFrames` plus snippets:
- **Remotion** → wrap each beat in `<Sequence from={…} durationInFrames={…}>` and
  add `<Audio src={staticFile('voiceover.wav')} />`.
- **Motion Canvas** → set `audio: './voiceover/voiceover.wav'` in `project.ts` and
  gate beats with `yield* waitUntil('<segment-id>')`.
- **Manim** → `self.add_sound('voiceover/voiceover.wav')` then pace with the printed
  `self.wait(…)` per segment.
- **Web (Motion/GSAP/Three.js/p5)** → time the animation to the segment seconds; the
  audio is muxed at render (the capture length defaults to the voiceover length).

### 4. Render with the voiceover muxed in
```bash
"$VG/scripts/render.sh" <project-dir> --audio voiceover/voiceover.wav --out out/video.mp4
```

---

## Render

```bash
"$VG/scripts/render.sh" <project-dir> [options]
#   --out <file>        default <project>/out/video.mp4
#   --audio <file>      mux a voiceover/music track
#   --fps <n>           web capture/assembly fps (default 30)
#   --duration <sec>    web capture length (default: audio length, else 10)
#   --resolution WxH    web capture size (default 1920x1080)
#   --composition <id>  Remotion composition (default: auto-detected)
#   --scene <Class>     Manim scene class (default: auto-detected)
#   --quality l|m|h|k   Manim quality (default h = 1080p)
#   --props '<json>'    Remotion render props
#   --no-install        don't auto-install heavy deps; print the command instead
#   --dry-run           print the detected tool + pipeline, then exit
#   --open              open the result when done
```
The tool is **auto-detected** from the project. Use `--dry-run` first to confirm
the detected tool and pipeline before a long render.

## Verify & report
- Confirm the output exists and inspect it: `ffprobe out/video.mp4` (duration +
  video/audio streams). For a quick visual check you may open it with `--open`.
- Tell the user the **output path**, the **detected tool**, whether a **voiceover**
  was added (engine + duration), and the resolution/length.

## Dependencies (installed on demand)
- **ffmpeg** — required for web capture and audio muxing (`brew install ffmpeg`).
- **Playwright + Chromium** — auto-installed into `~/.cache/video-gen/playwright`
  for web capture.
- **Piper** — auto-downloaded for voiceover; otherwise OS TTS is used.
- **Remotion/Motion Canvas** need `npm install`; **Manim** needs its venv + ffmpeg
  (and LaTeX for equations). `render.sh` runs/install-prompts these as needed.

## Platform support
`render.sh` and `voiceover.sh` are bash scripts built on cross-platform tools.
- **macOS** (Apple Silicon + Intel) — native; voiceover uses Piper → `say`.
- **Linux / *nix** (x86_64 + arm64) — native; voiceover uses Piper → `espeak-ng`.
- **Windows** — use **WSL2** (recommended, behaves like Linux) or Git Bash / MSYS2
  so bash + ffmpeg are available. Piper auto-download targets macOS/Linux, so for
  voiceover on native Windows use WSL2 or install Piper/point `--model` at a local
  `.onnx`. Native PowerShell-only shells can't run the `.sh` scripts.

## Guidance
- **Always `--dry-run` first** on Remotion/Manim/Motion Canvas — those renders can
  be slow; confirm the composition/scene name is right.
- **Keep web animations deterministic** (seed randomness) so captures are
  repeatable; set `--duration` to the real animation length.
- **One project per render.** Point `render.sh` at the folder video-gen produced.
- If Motion Canvas can't render headlessly on the installed version, fall back to
  its editor's **Render** tab (the script prints the exact command).
