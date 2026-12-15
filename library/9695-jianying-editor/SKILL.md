---
name: jianying-editor
description: Automate JianYing Pro (CapCut Chinese edition) video editing drafts, timelines, subtitles, audio tracks, keyframes, and exports using Python wrapper scripts (JyWrapper). Use when automating JianYing draft generation or video timeline assembly; use youtube-transcript-mining for extracting YouTube captions.
---

# JianYing Editor Automation

Automate JianYing Pro draft creation, media track assembly, subtitle/TTS synchronization, effects, and headless exports using project-local Python scripts backed by `JyWrapper`.

## Inspect First

Before writing editing automation scripts, inspect:

- Available `jy_wrapper` / `JyProject` skill/package installation path in the environment (e.g., `JY_SKILL_ROOT` or project-configured wrapper module)
- Target aspect ratio and resolution (default landscape `1920x1080` vs vertical `1080x1920` for Shorts/Reels)
- Input media assets (video clips, audio/BGM, SRT/transcript files), existing JianYing draft directory, and export requirements

## Core Principles & Workflow

1. **Keep Business Editing Scripts Outside Skill Directories:** Write project-specific `.py` editing scripts in the user's project workspace (`scripts/` or project root), keeping installed skill/library directories clean and upgradeable.
2. **Clone Templates Before Mutating:** When working from an existing JianYing draft template, clone the draft first before replacing media or text slots so the original template is never corrupted.
3. **Initialize & Validate Environment Explicitly:** Resolve `jy_wrapper` dynamically via environment variable or standard project paths, verify asset file existence before adding clips, and validate draft JSON/timeline integrity after edits.
4. **Synchronize Audio, Subtitles & Keyframes Cleanly:** Align voiceover/TTS duration with B-roll segments, avoid overlapping clips on the same video/audio track unless intended as compound clips, and duck BGM volume under speech tracks.
5. **Save & Export Reliably:** Call `project.save()` cleanly after mutations; use headless export or SRT export utilities where supported by the installed JianYing version.

## Verification Checklist

- [ ] Editing scripts reside in the project workspace rather than inside the skill installation folder
- [ ] Original template drafts cloned before modification
- [ ] Timeline resolution, track alignments, audio levels, and subtitle timings verified after `project.save()`
- [ ] Exported MP4/SRT output inspected for audio sync and framing

## Reference

Adapted for this repository's standards with reference to `luoluoluo22/jianying-editor-skill`.
