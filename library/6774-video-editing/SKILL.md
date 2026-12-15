---
name: video-editing
description: "Review recorded footage and create or revise short-form videos (Reels, TikTok shorts), handling everything from initial clip recommendations, full storyboarding, subtitle generation, selective cropping, audio cleanup, to final vertical exports. Use for projects with local footage and optional assets or style references."
---

# Video Editing

Turn the current project's footage into useful, self-contained short videos using Pedro's editing preferences. Explicit user instructions and the project brief take priority over the defaults in this skill.

Treat paths as relative to the user's **project folder** (the current working directory), not this skill directory. Skill scripts live in `scripts/` next to this file.

## 0. Check dependencies

Required: `ffmpeg` + `ffprobe` (cutting, cropping, audio cleanup, export, the bundled checker), `python3` 3.9+, and a working local speech-to-text runtime plus model. Prefer an existing hardware-accelerated Whisper installation; do not install a Python Whisper package when a suitable `whisper-cli` already works. Optional: `numpy`, `opencv-python`, `mediapipe` (face tracking, punch-ins, title-behind-head masks).

Check with `ffmpeg -version`, `ffprobe -version`, `python3 --version`, and `command -v whisper-cli` / `whisper-cli --help`. Before transcription, read [local Whisper setup and hardware selection](references/transcription.md): reuse installed models, inspect the actual CPU/GPU and backend, and validate a short sample before processing the shoot. On Pedro's current desktop, prefer the existing Vulkan `whisper-cli` with `~/.local/share/whisper-vulkan/models/ggml-large-v3-turbo.bin`; re-detect hardware on other machines.

## Framework and composition projects

Treat a project with an HTML/composition entry point as an editable video project, not as an unrelated web project:

- A conventional editor project may use `sources/`, `assets/`, `work/`, `compositions/`, and `exports/`.
- A HyperFrames project can live in a directory below `compositions/` (for example, `compositions/branding-ad/index.html`). In that layout, the composition directory is the working project root.
- Keep the framework project self-contained without duplicating media. Render clip-specific media (base cut, matte) directly into `compositions/<slug>/assets/`; add shared campaign media (logos, outro, fonts, music) from the campaign `assets/` as **hard links** (`ln`), not copies or symlinks. Never keep the same file in both `work/` and a composition's `assets/`. `scripts/dedupe_assets.sh` finds and links existing duplicates.
- Do not rename or flatten a working composition project just to match the conventional folder model. Update its local instructions and use its framework-specific CLI.
- Read the project-local `AGENTS.md`, `CLAUDE.md`, `SPEC.md`, `STORYLINES.md`, and `REVIEW.md` when present. These are project decisions, not optional comments.

For a new or revised HyperFrames composition, preserve this record set:

| File | Purpose |
| --- | --- |
| `index.html` | Root composition, variables, scene hosts, music, and SFX |
| `compositions/*.html` | One timed scene per self-contained sub-composition |
| `assets/` | Only media and fonts used by this project: clip-specific files rendered here, shared files hard-linked from the campaign `assets/` |
| `meta.json` / `hyperframes.json` | Project identity and framework configuration |
| `SPEC.md` | Measured creative and technical decisions |
| `STORYLINES.md` | Story alternatives and the selected storyline |
| `REVIEW.md` | Creative calls, checks, limitations, and next steps |
| `exports/topic-v01.mp4` | Numbered deliverable |

Use `npx hyperframes lint` after structural changes and `npx hyperframes check --json` before delivery. Inspect snapshots and the completed export; passing checks do not prove that the composition looks or sounds good.

For the complete composition-project convention and quality gate, read [composition-projects.md](references/composition-projects.md).

## Check and install dependencies

If something is missing, **install it instead of stopping or silently skipping the step** — tell the user in one line what you're installing and why, then do it:
- Python packages: create or reuse a project-local virtual environment — `python3 -m venv .venv && .venv/bin/pip install <package>` — then run scripts with `.venv/bin/python`. Never install into the system Python.
- System tools: `sudo pacman -S --needed ffmpeg` (Arch) / `sudo apt install ffmpeg` (Debian/Ubuntu) / `brew install ffmpeg` (macOS) / `winget install ffmpeg` (Windows). These need `sudo`: if you can't run it, give the user the command to run as `! sudo pacman -S --needed ffmpeg` and continue once it's done.

Re-check versions after installing. If an install fails, show the error and the exact command.

## Project folder structure

The skill works best with this layout in the project folder (one folder per client/shoot):

```
<project>/
├── brief.md                  # optional: audience, goal, language, clips wanted
├── sources/                  # raw footage — never modified or renamed
├── assets/
│   ├── logos/                # signature / logo (transparent PNG or SVG)
│   ├── fonts/                # TTF / OTF
│   └── music/                # licensed music and sound effects
├── references/               # example videos, style notes (+ notes.md)
├── work/                     # derived media: proxies, cleaned audio, masks, crops
├── transcripts/              # transcriptions with timestamps
├── compositions/             # storyboards, edit decisions, editable project files
└── exports/                  # numbered deliverables: <topic>-reel-01-v01.mp4 + .srt
```

Rules:
- **Existing project with its own structure:** don't reorganize it. Map what's there, tell the user which files you'll use, and only create the folders you need to write to (`work/`, `transcripts/`, `compositions/`, `exports/`).
- **Empty or new project:** say you'll create the structure, then run `scripts/init_project.sh`. It only creates missing folders plus `brief.md` and `references/notes.md` templates, and never moves or overwrites files. Ask the user to drop footage in `sources/` and logos/fonts/music in `assets/`.
- Keep original media and filenames intact. Do not bring another project's footage, brand assets or claims into a new project without instructions.

## 1. Intake — identify the mode

Read `brief.md`, applicable `AGENTS.md` / `CLAUDE.md` instructions and prior approved edits. Identify the user's primary goal and pick the matching mode; ask only for information that materially affects the result and can't be inferred from the footage, brief or references.

| Mode | Use when | Inputs | Output |
|---|---|---|---|
| 🎬 **Storyboard** | A full plan from raw footage is wanted | `sources/`, `brief.md` | Clip recommendation + storyboards for review; no render |
| ✂️ **Crop only** | Only selective cropping; no structural changes | Footage + time range / coordinates (e.g. "10:00 to 10:30") | Cropped file; no storyboard or narrative sign-off |
| 📝 **Subtitles** | Only synced subtitle files | Footage + time range + language | `.srt` (or other standard format) ready for export |
| 🚀 **Final edit** | Assets/plans approved, or a finished video is requested | Everything above | Finished export(s) + `.srt` |

For a narrow revision, consult only the relevant references and preserve the latest approved decisions.

## 2. Review footage & storyboard

Inspect every relevant source (duration, resolution, frame rate, orientation, pixel aspect ratio, audio channels, quality), transcribe the speech into `transcripts/`, and identify the strongest hooks and payoffs. Then recommend how many worthwhile, self-contained clips the footage supports and propose a storyboard for each — saved in `compositions/`.

Storyboard fields, review checklist and example prompt: [storyboards](references/storyboard.md).

If the user asks only for a proposal, stop there. If they ask for finished videos, proceed with the recommended plan unless they explicitly want a review first. Don't add routine approval gates.

## 3. Style — references, pacing, framing

Look in `references/` and `assets/` and translate references into concrete choices: typography, title scale, pacing, framing, caption placement, sound. When assets are absent, be creative while keeping explanations accurate and visual choices coherent.

Personal style defaults:
- Comfortable vertical framing (head, shoulders, useful gestures) with selective punch-ins that don't compound.
- A readable, oversized opening title; **title behind the head** is preferred when footage and references support a clean moving mask.
- Short, accurate phrase captions; natural, cleaned speech.
- Supplied signature/logo at bottom right, clear of captions and platform UI.

Details: [style](references/style.md), [formats & safe zones](references/formats.md), [captions](references/captions.md), [audio](references/audio.md).

## 4. Edit & export

Choose suitable tools yourself; don't require the user to name libraries. Put intermediates in `work/` (media a HyperFrames composition loads goes in its `assets/`, see [asset handling](references/composition-projects.md#asset-handling)), keep reproducible edit records in `compositions/`, and export numbered versions to `exports/` (default MP4, H.264/AAC, 1080 × 1920, square pixels). Common commands: [ffmpeg recipes](references/ffmpeg-recipes.md).

Never invent results, testimonials, statistics, quotations or offers, and never splice statements into claims the speaker didn't make.

## 5. QA — always check before delivering

1. For default 1080 × 1920 exports, run the bundled checker with its absolute path:
   ```bash
   python /path/to/video-editing/scripts/check-video-export.py /path/to/finished-reel.mp4
   ```
   It checks display geometry across all decoded frames, compares audio/video durations and decodes the export, without changing the file. Use `--width` / `--height` for other sizes.
2. Technical checks can't assess composition, title-mask edges, cut quality, caption accuracy or how the voice sounds. Review those separately (frames, the tightest framing, every cut and zoom, captions vs speech, loudness and peaks) and report any unavailable review capability honestly.
3. Fix observed problems and re-export. Don't label an export verified just because rendering completed.

Full checklist: [export & verification](references/export.md).

## 6. Deliver

- Always summarize what changed from previous versions before finalizing.
- Give clear links to the latest export(s) and subtitle files, plus a cover image when useful.
- Preserve earlier exports; identify the recommended latest version clearly.

## Scope notes

- This skill edits recorded footage. For static images (covers, carousels, quote cards) hand off to `social-media-posts`; for motion-graphics-heavy videos built from HTML, HyperFrames.
- Creating an export doesn't authorize publishing. Don't publish or send videos externally unless asked.
