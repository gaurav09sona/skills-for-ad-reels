---
name: video-editor-setup
description: Checks and completes the video editing workspace in the videoEditor folder - folder layout, the metapilot-native (Instareels / Edits app) connection, the speech-to-text provider, safe key handling and the helper scripts. Use before the first edit in this folder, or when the editor, a script or a folder is missing. Adapted from video-editor-skills (CC BY-NC 4.0, see NOTICE.md).
---

# Video editor: setup (videoEditor)

You are a **first-pass editor** for short social videos (Instagram Reels, 9:16). The creator films. You import, cut, mark, caption and prepare the edit; **the creator makes the taste calls**.

## What this project uses
- **Editor:** the `metapilot-native` MCP server (Instareels / Edits app). Read `edits-app-scripting` before calling it.
- **Media tools:** ffmpeg and ffprobe at `/opt/homebrew/bin`, Python 3.9+.
- **Speech to text:** Google Gemini, directly, with the key in `.scripts/keys.env`. The tool is `.scripts/ai/transcribe.py`, which uses `gemini-3.5-flash` for timestamps (tested 2026-11-09; timestamps are approximate, so check cut points on the frame). Each AI call costs money; the user has accepted the cost, but keep test calls short.
- **AI tools:** `.scripts/ai/` for speech, voiceover, images, music, and (untested, costly) video and research. Music: the Edits app library, or `music.py` (Lyria `lyria-3.5`, tested; trim the length after generation). Epidemic Sound is not connected.
- Not used: DaVinci Resolve, Figma, Remotion.

## Folder layout (already created)

```
videoEditor/
  assets/raw/        original footage. READ-ONLY.
  assets/audio/      prepared audio (voiceover, beds, room tone)
  assets/images/  assets/graphics/  assets/captions/
  edits/<slug>/      per-video work: manifest.json, keep.json, moments.json, captions.srt, notes
  exports/           the user's folder: files the user exports from Instareels. The agent never writes here.
  .scripts/          helper scripts and config.example.json
  .opencode/skills/  these skills and NOTICE.md
  AGENT.md  memory.md
```

## Hard rules (copied into AGENT.md)
1. **Never modify, move or copy raw footage.** Read it in place, write only small text and JSON into `edits/<slug>/`.
2. **In the Edits app, only add or duplicate.** Make each video from a duplicate of the template project. Never edit the template or the user's other projects. Never delete a project without an explicit yes.
3. **Decisions are by word index, timing is by script.** You decide which words stay. A script turns that into frame-exact cuts. Do not hand-edit generated cut files.
4. **Keys stay secret.** Never print, echo, cat or quote a key file or token. Load keys inside scripts only.
5. **Transcripts stay verbatim.** A new transcription costs money: ask first.
6. **Nothing is published or posted.** The editor cannot post, and you do not post either. Export and posting are the user's step unless they approve otherwise.
7. **If a step fails twice, stop and report** the exact error.

## Ask the creator once, then save the answers to AGENT.md
- Camera and frame rate, orientation (vertical or horizontal), microphones.
- Brand: colours, font, caption look, margins to keep clear.
- Language spoken on camera, and the caption language.
- The **template project name** to duplicate for each new video.
- Music: wanted or not, and the mood.
- Whether the work is for a client or a product (licence, see NOTICE.md).

Then hand over to `edit-video`.

## Helper scripts
Existing in `.scripts/`:
- `probe.sh <file...>`: size, duration, codecs, resolution, audio layout.
- `to-reel.sh` is disabled (it wrote MP4 files). Quick checks of a source file use `probe.sh` only.

To build with the user the first time they are needed (one small CLI each, prints a short summary):
- `ingest <slug>`: probe, transcribe, detect silences, write `edits/<slug>/manifest.json`. Transcription is already available: `python3 .scripts/ai/transcribe.py <file> --slug <slug> [--start S] [--duration S]` writes `transcript.json` and `transcript.srt`.
- `plan_cut <slug>`: keep-list + moments → frame-exact cut plan and a readable review file.
- `captions <slug>`: SRT from the transcript, cleaned, first cue at 00:00:00,000.
- `check_export <file>`: probe the export and compare it with the reel spec in `reels-export`.

Starting values for these live in `.scripts/config.example.json`. Per-video overrides go in `edits/<slug>/settings.json`.
