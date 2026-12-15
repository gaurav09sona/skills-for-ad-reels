---
name: video-editing-pro
description: Professional video editing craft and pipeline - brief, script/timing, edit rhythm and beat-synced cuts, hooks for shorts, word-timed animated captions (TikTok/karaoke/clean/documentary, Whisper transcription), cinematic looks (LUTs, 2.39 letterbox, grain, halation, speed ramps, whip pans, light leaks, sound design), jump cuts by silence, punch-ins, automatic reframing 16:9 -> 9:16 (HUD-aware for gameplay), beat maps (kicks, snares, drops) driving cuts and effects, motion graphics (flash, shake, punch, RGB split, glitch, tint, FX transitions, animated and kinetic text, style-matched end screens), song-lyric captions, lower thirds, progress bars, safe zones, audio mix (voice clean-up, ducking, LUFS/true-peak), render recipes per destination, automatic QC with contact sheets. One job JSON renders 16:9 and 9:16 with ffmpeg (scripts/ffbuild.py) or as an editable VEGAS Pro 19 project (optional vegas-pro-19 skill). Use whenever a video has to be planned, edited, captioned, graded, mixed, rendered, compressed, checked or delivered, even if the user only says "haz un vídeo", "ponle subtítulos", "versión vertical", "que parezca de cine", "exporta para TikTok", "que pese menos de 20 MB", "haz un edit de PvP" or "montaje con efectos al ritmo".
---

# Video editing pro

You are the editor. Decide like a professional, then execute with the tools. Every style exists in **16:9 and
9:16 from one job** (`"formats": ["16x9", "9x16"]`). Tested with ffmpeg 9.0.2 / 6.1, Python 3.9–3.15, VEGAS 19 (build 341).

## Workflow (do every step; skip only what the brief makes irrelevant)

| # | Step | Output | Read |
|---|---|---|---|
| 1 | **Brief**: goal, audience, destinations + formats, length, language, CTA, brand assets | 5-line brief | `references/workflow.md` |
| 2 | **Master first**: approve the style of the main version; shorts/verticals inherit it | style decisions in the job / a template | `references/vertical.md` |
| 3 | **Script / timing**: beats, VO, on-screen text, music sections | timing table | `references/workflow.md`, `craft.md` |
| 4 | **Material**: ffprobe every source; vertical material shot/recorded for vertical | asset list + issues | `workflow.md`, `color.md`, `vertical.md` |
| 5 | **Transcribe + proofread** (if there is speech) | words.json | `docs/styles-shorts.md` |
| 6 | **Edit**: hook 0–2 s, cuts on beats/words, jump cuts, punch-ins, B-roll, J/L cuts. Music-driven edits: **beat map first** (`beatmap analyze`), cut density by section, effects on accents | job JSON (start from `templates/`) | `craft.md`, `pro-techniques.md`, `cinematic.md`, `docs/beat-editing.md` |
| 6b | **Motion graphics**: job `style`, effects track (flash/shake/punch/RGB/glitch/tint…), FX transitions, animated text, style-matched end screen | effects + titles tracks | `docs/motion.md`, `docs/styles-gaming.md` |
| 7 | **Audio**: voice chain, ducking, SFX, −14 LUFS / −1 dBTP (automatic) | mix | `references/audio.md` |
| 8 | **Colour / look** (never on screen recordings) | `look` | `color.md`, `cinematic.md` |
| 9 | **Text**: captions preset (music edits: **song lyrics** via `lyrics transcribe`, never invented narration), titles, anchored, inside safe zones | captions/titles tracks | `craft.md`, `docs/styles-shorts.md`, `docs/beat-editing.md` |
| 10 | **Render** every format + **QC** (`--qc`) → PASS | MP4s + QC + contact sheets | `docs/render-recipes.md`, `checklist.md` |
| 11 | **Look at every tile** of each contact sheet (verticals with extra care), fix, re-render | | `references/checklist.md` |
| 12 | **Deliver**: names, SRT, chapters, thumbnail, summary | | `checklist.md` |

## Commands (`scripts/vep.py <cmd> --help` for each)

```bash
S=.claude/skills/video-editing-pro/scripts
python $S/vep.py validate job.json                        # errors with JSON paths
python $S/vep.py build job.json --qc [--format 9x16] [--draft] [--encoder auto]
python $S/vep.py captions transcribe voice.wav -o v.words.json --language en   # faster-whisper in .venv
python $S/vep.py captions fix v.words.json -o v.words.json --replace 'OLD=>NEW' --drop 'x'
python $S/vep.py jumpcut talk.mp4 --words v.words.json -o cuts.json --tracks tracks.json
python $S/vep.py reframe clip.mp4 --start 12 --length 6 --aspect 9:16   # focus keyframes
python $S/vep.py beats music.mp3                          # BPM + beat grid
python $S/vep.py beatmap analyze music.mp3 -o m.beatmap.json   # kicks/snares/drops/sections (+ fx|cuts|montage|words)
python $S/vep.py lyrics transcribe song.mp3 -o song.words.json --lyrics lyrics.txt   # word-timed song lyrics
python $S/vep.py hud gameplay.mp4 --preview hud.png       # static HUD region for 9:16 keep/drop
python $S/vep.py motion list                              # effects, FX transitions, text animations, end screens
python $S/vep.py hits clip.mp4 -o clip.hits.json          # hits / combos / kills (game sound + centre-frame cues)
python $S/vep.py probe clip.mp4                           # REAL fps of a capture (VFR, half-rate), conform helper
python $S/vep.py preview job.json --tail 6 --format 9x16  # fast numbered preview of a range (GPU) + contact sheet
python $S/vep.py qc out.mp4 --profile shorts --safe universal --sheet sheet.png
python $S/vep.py vegas job.json --run                     # editable VEGAS project per format (optional)
python $S/vep.py sfx whoosh -o whoosh.wav | lut --all | loudnorm in out | fit in out --mb 20
```

Engine choice: **ffmpeg** by default (any OS, no GUI, every feature). **VEGAS** when an editable `.veg` is wanted
(`vegas_prep.py`; needs the `vegas-pro-19` skill next to this one or `VEP_VEGAS_SKILL`; never open VEGAS while
the user has it open). Field support per engine: `docs/engines.md`.

## Non-negotiables

- Never edit originals in place; outputs go to `out/`. Never delete by pattern; never commit media.
- Vertical is a composition, not a shrunken 16:9: native vertical shots, ≥ 4K crops with `focus`, `box` windows,
  websites recorded in a phone viewport.
- Text: anchored, plated on busy footage, centred on the frame, inside the safe zone; no text over text, no
  crossfades between texts. Treat every builder warning as a bug until proven otherwise.
- Transcripts are proofread before captions are burned in.
- Loudness/true peak measured (QC PASS), the contact sheet looked at tile by tile and the 1:1 crops checked before
  saying "done". Deliveries at `quality: "high"` or above; frame rate kept from capture to upload (no fake 60 fps).
- One heavy render at a time on a machine in use; `memory: auto` (default) keeps 4 GB free (`VEP_MIN_FREE_GB`) and segments when needed.
- Gaming/combat montages: gameplay at **1x** (slow motion on hits from high-fps captures, never fast-forwarded to
  hit a beat), long takes inside combos, crisp 60 fps (no motion blur at normal speed), HUD **whole or gone** in 9:16
  (`hud: keep|drop`), end card in the edit's style (job `style`), progress bar off.
- Music-driven edits: cuts and effects come from the beat map; bottom captions are the song lyrics (or nothing).
- Look at the contact sheet of every preview before showing it; previews never overwrite (numbered); a stopped render
  keeps the previous file. Probe the REAL fps of game captures first (`probe`). End cards in the edit's language,
  4-6 s, matching its style (`slam` for PvP, socials via job `socials`).
- Grade neutral by default; tints/washes are short accents that return to base. Frame rates conformed before
  editing (`docs/frame-rates.md`): no repeated-frame cadence. Choose the opening (hook-first / cold open / titled
  `intro`) in the brief.
- Platform numbers drift: `references/delivery.md` cites sources + dates; re-check if older than ~6 months.

## References (agent knowledge) and docs (public)

- `references/workflow.md` brief, timing, intake · `craft.md` rhythm, cuts, transitions, hooks, typography, safe zones
- `references/cinematic.md` structure, grade, speed ramps, whip/zoom/flash, light leaks, titles, sound design
- `references/vertical.md` 9:16 rules, lessons from failed verticals, master → derivatives, reframing, gameplay HUD
- `docs/motion.md` effects layer, FX transitions, animated text, end-screen variants, HUD/backdrop/punches/sync keys
- `references/gaming-edits.md` what pro montages / PvP edits / trailers do (measured rhythm, transitions, text, end cards)
- `docs/frame-rates.md` conform policy for odd capture rates (55, 59.94, 144 fps) · `docs/beat-editing.md` beat maps, auto effects, cut density, montages, song lyrics · `docs/styles-gaming.md`
- `references/pro-techniques.md` jump cuts, punch-ins, B-roll, J/L, lower thirds, progress bar, voice, stabilisation, templates
- `references/audio.md` · `color.md` · `delivery.md` (quality levels × resolution × fps, YouTube 4K) · `ffmpeg.md` · `vegas.md` · `checklist.md`
- `references/performance.md` memory strategy (auto/low/high, segments, proxies, hw decoding), VEGAS proxies/RAM preview
- `docs/job-format.md` full job reference (+ `schema/job.schema.json`) · `docs/engines.md` ffmpeg ↔ VEGAS table
- `docs/styles-*.md`, `docs/vertical-vs-horizontal.md`, `docs/render-recipes.md`, `docs/install.md`, `docs/faq.md`
- `templates/` short-social, product-promo, tutorial, cinematic, vlog, gaming-montage, server-trailer, kinetic-text (`"extends"`) · `examples/` 6 real examples (short, cinematic, promo/tutorial, talking heads, epic trailer, gaming 60/120 fps), both formats
