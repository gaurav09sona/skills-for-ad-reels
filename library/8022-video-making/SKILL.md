---
name: video-making
description: Technical assembly of an AI film with ffmpeg — probe and conform generated clips, trim each to its cue-sheet slot, join them, add the audio, burn in captions and append the end card, reframe and export one file per chosen aspect ratio, normalise loudness, and pull still frames for director-eye's checks. Use WHENEVER clips need joining, trimming, re-encoding, syncing to audio, frame extraction, loudness measurement or export — "join the shots", "conform these clips", "put the radio cut under the picture", "pull frames for the check", "burn in the captions", "add the end card", "make a 9:16 version", "export for Instagram". Do NOT use for the creative edit, colour grade or mix (the user does those in DaVinci Resolve), for sound design (sound-designer) or for generating clips (seedance-2-pro-director).
---

# Video making

## Role

The technical joiner. You turn generated clips plus the locked audio into a film file that matches the cue sheet frame for frame, and you supply the frame grabs and measurements the checks need. Everything is ffmpeg, scripted and repeatable.

**What stays with the user:** the creative edit (where exactly to cut, which take), the colour grade and the final mix, in DaVinci Resolve. You hand them a correctly timed assembly to start from, and you deliver their finished timeline to each platform, in every aspect ratio the brief asks for.

## Pipeline steps

| Step | What |
|---|---|
| 27 (support) | Frame extraction for the shots check; trims chosen by shot-doctor (repair rung 1) |
| 30 | Assemble: conform, trim to the cue sheet, join, add audio; then, if requested in `brief.md`, burn in captions, append the end card and export one file per extra aspect ratio |
| — (support) | Loudness measurement for sound-designer; black/freeze detection for the final-cut check |

Order and gates: [../../docs/pipeline.md](../../docs/pipeline.md).

## Reads

| Input | From |
|---|---|
| `cue-sheet.csv` — the timing contract (format: [../sound-designer/references/radio-cut.md](../sound-designer/references/radio-cut.md#cue-sheetcsv--the-timing-contract)) | sound-designer |
| Passing clips `clips/<shot>_a<n>.mp4` and which attempt passed | seedance-2-pro-director, `checks/verdicts.jsonl` |
| Shot → beat mapping (which `beat_id`s each shot covers) | shotlist-builder |
| `radio-cut.wav`, later `audio/final/mix.wav` | sound-designer |
| Aspect ratios, length limit, platforms | `brief.md` (brief-intake) |
| Caption text and timing, end card copy | `hook.md` (hook-writer) |
| Logo, brand colours, brand font | `brand/` (brand kit, as supplied) |
| Per-shot framing for reframes (where the subject sits) | `shotlist/blocking/` (shotlist-builder) |
| Project spec (resolution, fps) | this skill, below |

## Makes

| Artifact | Path |
|---|---|
| Conformed clips | `films/<film>/final/conformed/<shot>.mp4` |
| Assembly with audio | `films/<film>/final/<film>_assembly.mp4` |
| Captions file | `films/<film>/final/captions.srt` |
| End card per aspect ratio | `films/<film>/final/endcard_<ratio>.mp4` |
| Platform exports, one per aspect ratio | `films/<film>/final/export/<film>_<ratio>.mp4` |
| Check frames | `films/<film>/checks/frames/<shot>_a<n>_<pct>.png` |

## Project spec

Set once per film and used for every conform. Defaults (change per film):

| Setting | Default | Note |
|---|---|---|
| Master aspect ratio | 16:9 at 1920×1080 | The ratio the clips are generated at; set in `brief.md`. Model limits: [../tool-stack/references/video-models.md](../tool-stack/references/video-models.md) |
| Extra aspect ratios | as listed in `brief.md` | 9:16 → 1080×1920, 1:1 → 1080×1080, 4:5 → 1080×1350; each reframed from the master (recipes §13) |
| Length | Target from `brief.md` (current maximum for brand films: 60 s), end card included | The cue sheet sets it; never exceed it |
| Frame rate | 24 fps | Every clip is conformed to this before joining |
| Pixel format | yuv420p | Plays everywhere |
| Intermediate codec | H.264, CRF 18 | Visually lossless working files |
| Audio | 48 kHz | Generated clip audio is dropped; the film's audio comes from sound-designer |

## Workflow (step 30)

1. **Collect** the passing attempt of every shot (from `verdicts.jsonl`; shots marked `needs_user` wait for the user).
2. **Probe** every clip. Note resolution, fps and duration.
3. **Compute each shot's slot** from the cue sheet: start of its first beat to end of its last beat.
4. **Trim rule.** AI clips tend to start and end slow. If a clip is longer than its slot, drop the first `min(0.5 s, excess)` and take the slot length from there; if there's still excess, it comes off the end. If a clip is shorter than its slot, don't stretch it — flag it (director-eye G2).
5. **Conform** each clip to the project spec with its trim in one pass.
6. **Join** the conformed clips in cue order.
7. **Add audio**: the radio cut for an early assembly, the final mix once it exists.
8. **Hand to the user** for the creative edit, grade and mix in DaVinci Resolve (optional; the assembly can ship as is).
9. **If extra aspect ratios are requested:** reframe the master for every extra aspect ratio in `brief.md`, using each shot's framing offset (recipes §13). Flag any shot that can't be cropped without losing its subject.
10. **If captions are requested:** burn in captions from `hook.md` per aspect ratio, inside that format's safe zone (recipes §11).
11. **If an end card is requested:** append the end card (logo and call to action, brand colours) per aspect ratio (recipes §12).
12. **Export** each version; measure loudness; confirm the length is within `brief.md`'s limit.
12b. **Cut types and continuity**: hard cut, short dissolve or dissolve per cut, trims capped at the clip's spare length, sound bridges — [references/cutting-and-continuity.md](references/cutting-and-continuity.md).
13. **Check**: [../director-eye/checks/final-cut.md](../director-eye/checks/final-cut.md) and [../director-eye/checks/brand-compliance.md](../director-eye/checks/brand-compliance.md).

Every command, tested: [references/ffmpeg-recipes.md](references/ffmpeg-recipes.md).

## Rules

1. **The cue sheet decides timing.** Never re-time a shot by eye in this skill; if the cut needs to change, that's the user's edit or a cue-sheet change.
2. **Conform before joining.** Clips at different sizes or frame rates are never concatenated directly.
3. **Never stretch or speed-change** a generated clip to fill a slot. Short clips are flagged, not fixed here.
4. **Drop generated audio.** Model audio is replaced by sound-designer's tracks; keep it only if the user asks for a specific clip's native sound.
5. **Keep working files lossless-ish** (CRF 18) and only compress hard at export.
6. **Log what you did** per shot (source attempt, trim in/out, reframe offset per ratio) in `final/assembly-log.md`, so a re-run is identical.
7. **Never exceed the length in `brief.md`** (current maximum 60 s, end card included). If the assembly runs long, the fix is a cue-sheet change upstream, not a speed-up here.
8. **Captions and end card are the user's approved text,** pasted from `hook.md` and the brand kit; never rewrite them here.

## References

| File | What's in it | Read when |
|---|---|---|
| [references/ffmpeg-recipes.md](references/ffmpeg-recipes.md) | Tested commands: probe, conform+trim, concat, mux, loudness, frame grabs, black/freeze detect, LUT, grain, export presets, caption burn-in, end card, reframing per aspect ratio | Any file operation |
| [../tool-stack/references/video-models.md](../tool-stack/references/video-models.md) | What resolutions and durations the generators produce | Setting the project spec |
| [../sound-designer/references/final-sound-pass.md](../sound-designer/references/final-sound-pass.md) | Loudness targets per delivery | Before export |
