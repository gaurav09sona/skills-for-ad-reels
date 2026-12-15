---
name: cartoon-3d-short
description: Make a ~55-70 s vertical 3D animated cartoon story short ("2D characters in a 3D world", rendered locally with three.js in Remotion — no AI video generator). Supports painted toon/ink (rail, bridge, palace), PBR (court), diorama (paper-cutout toy house style), and Minecraft voxel looks. Use when the user asks to make an animated 3D short, cartoon animation, "buat video animasi 3D", "bikin animasi cerita pendek", Formula B (weird choice that was right) or Formula C (how you invented X) stories, or invokes /cartoon-3d-short.
---

# Cartoon 3D story short (three.js + Remotion)

Proven example: **The Bridge That Fell for a Song** — an original 67 s short about the 1831 Broughton bridge and 74 soldiers marching in step (`1080x1920` draft / `1440x2560` 2K final, 30 fps).

The style reference is a channel studied privately. **Never upload, publish or send reference videos.**
**Never copy their scripts, characters or shots.** Story, characters and voice are always OUR OWN.
**Never say a reference channel's name in a voice-over or description.**

## User rules (non-negotiable)
- No captions, labels or title cards burned into the video (captions are a separate green-screen / ProRes alpha clip via the `captions` skill).
- Language comes from the script preamble (`Language:` / `Bahasa:`); default English, or Indonesian when the user asks in Indonesian / specifies `Bahasa: Indonesia`.
- Voice: one steady tone, flowing without pauses.
- Jokes are researched real facts (logged in `sources.md`).
- Standard mix (single standard): music +3 dB, SFX -6 dB, voice unchanged. SFX = free CC0/CC-BY recordings only.
- Review pass threshold: **8.5** per category. One light round for new projects, max 2 for full review.
- Nobody is ever frozen: idle motion at all times, extras included.
- Characters and mobs stay inside the YouTube Shorts safe zone (`top 8 %, right 16 %, bottom 25 %, left 4 %`).
- Final export 2K vertical: `1440x2560`, `--scale 1.3333333333333333`.
- Save after every step. Proceed without pausing once the script + sources are approved.

## Read first (cheap, mandatory, before step 1)
1. `references/lessons-summary.md` — the silent failures and one-line commands that cost a whole render.
2. `gold/LESSONS.md` (≤ 60 lines) and `gold/ref_cards/<style>.json` (e.g. `ink-painted.json`). Start from the gold parameters, never from zero.
`references/lessons.md` (full log, newest at the bottom, wins over this file) is on demand: open it only when the summary does not cover a problem.

## Modular references (read only the file for the task)
| Task | File |
|------|------|
| Index of the bible (style, characters, environment, camera, modes) | `bible/README.md` |
| Director mode, token rules, stages, templates, hard rules | `references/WORKFLOW.md` |
| Story beats, Formula B, Formula C (evolution ladder), script, thumbnails, colour script | `references/STORYTELLING.md` |
| `toon.ts`, `cast.ts`, `cardshade.ts`, poses, acting numbers | `bible/characters.md` |
| Spring rig for leads (`rig.ts`: overlap, planted feet, weight shift, eyes first) | `bible/characters.md` "Rig layer" |
| Default face (v3.3 emote, 33 names), wide head v3, bald by default (hair only when needed) | `bible/characters.md` "Face v3" |
| Framing, camera grammar, `story.ts` data structure, readability traps | `bible/camera.md` |
| Sets, lighting, world, paint, build, measured targets, assets | `bible/environment.md` |
| Composer order, effects, QA gate, render scripts, disk, delivery | `references/RENDERING.md` |
| Voice, SFX, music, mix, sound-off test | `references/AUDIO.md` |
| Review rounds, script gates, final audit, look-match loop | `references/QUALITY_ASSURANCE.md` |
| Director plan: script -> validated animation plan, `preview.md`, gap report | `references/DIRECTOR.md` |
| PBR look (no world ink, HDRI/IBL, bevelled masonry, lit cards), traps, diorama knobs | `bible/modes/pbr.md` |
| Motion presets (expressions, acting, mob, camera) + review rubric | `presets/` (+ `bible/modes/minecraft.md`, "Motion presets") |
| Painted look numbers (ink, lens, bloom, grade) | `bible/modes/painted.md` |
| Minecraft environment mode: voxel sets from local Minecraft assets + `engines/minecraft/` | `bible/modes/minecraft.md` |

## Templates & Quick Project Scaffold
Start a new project in one command using the bundled starter (`templates/starter/` + exact pinned dependencies):
```bash
node <SKILL>/scripts/init_project.mjs <project-dir> --template diorama --slug <slug> --comp <CompName>
cd <project-dir>
npm install
npm ls postprocessing three @react-three/postprocessing
```
Available templates:
- **`rail`** (`templates/rail/`) — default for painted/inked look. Newest base with every acting and look upgrade.
- **`bridge`** (`templates/bridge/`) — river bridge, 1831 Broughton setting.
- **`palace`** (`templates/palace/`) — indoor/outdoor intrigue, night scenes, Javanese setting.
- **`court`** (`templates/court/`) — PBR look: no world ink, HDRI light + shadowing sun, instanced bevelled masonry, dense grass, AO + thin-lens DOF + bloom, lit cards with costume overlays (`bible/modes/pbr.md`).
- **`diorama`** (`templates/diorama/`) — paper-cutout house style built on `court`: white margin, cut edge, cast shadow, macro DOF, high macro camera angles, trampled dirt marks (`bible/modes/pbr.md`).
- **Minecraft mode** — use `engines/minecraft/` in this repo (`bible/modes/minecraft.md`).

## Pipeline (Antigravity tools & stages)
1. **Topic and intake** — use `ask_question` (or a concise prompt) to confirm language (`English` / `Bahasa Indonesia`), real historical story vs fiction, visual look (`diorama`, `rail`, `court`, `minecraft`), and voice source (user recording or ElevenLabs). Verify every factual claim with `search_web` and record rows in `sources.md` (clickable links); get user approval on sources before voice generation (`references/STORYTELLING.md`).
2. **Read first** (above: `lessons-summary.md`, `gold/LESSONS.md`, `gold/ref_cards/<style>.json`).
3. **Script & Storyboard:**
   - Write `SCRIPT.md` + `words.json` (provisional ~3.7 w/s until voice lands, or real timings via `words_from_voice.py` / `eleven_voice.py`).
   - If `src/director/` is present (e.g. full director workspace / Minecraft mode): run `npm run director -- plan stories/<slug>/SCRIPT.md --lean` until exit 0 and read `out/director/<slug>/review.md` (`references/DIRECTOR.md`). In a standalone `templates/starter/` project without `src/director/`, proceed directly from `SCRIPT.md` + `words.json` to `THUMBS.md`.
   - Build the Canvas2D thumbnail storyboard `THUMBS.md` + contact sheet (`python scripts/contact_sheet.py`) and inspect it via `read_file`. Stop for user approval before 3D world-building.
4. **Scaffold & Shot plan** — initialize project via `init_project.mjs` (if not created yet), author `src/videos/<name>/story.ts`, and register `<Composition>` in `src/Root.tsx`.
5. **World** — set density and lighting **from the start**, not as a late pass. Polish one Hero Shot first (target ≥ 6/10). Hero prop (the story's object) = real 3D build with a 6-angle look sheet first (`bible/environment.md`).
6. **Characters** — grow the pose library (`rig.ts` / `toon.ts` / `cast.ts`); key every body change through `hit()` or `rigPose()`, never `smooth()`. Author the acting line per shot (`thought → eyes first → action on stressed word → hold`) and physics timing for falls (`bible/characters.md`).
7. **Post** — composer order (`ink → lens pre → lens main → bloom → NEUTRAL tone map → grade`), effects.
8. **Sound** — lock picture time constants BEFORE making sound. Cues in frames, SFX peak on the contact frame, music resolves on the final frame (`references/AUDIO.md`).
9. **Look checks (Antigravity multimodal review):**
   - Run script gates first (`frame_check.mjs`, `fx_gate.mjs`, `short_qa.py`, `beat_sheet.py`), plus phone test (`360 px` sheet).
   - Inspect contact sheets and beat sheets directly using `read_file`, or preview interactively with `npm run studio` + Antigravity's `browser` subagent (`Model: "flash"`).
   - Launch a fresh review subagent via `invoke_subagent` (`Model: "pro"` or `"inherit"`, read-only) with `presets/REVIEW_RUBRIC.md` for the sound-off test and art review (1 light round on hook + payoff + key scene; max 2 rounds only if full review is requested). Every fix uses `WHERE / PROBLEM / CHANGE / KEEP` in frames; fix the 3 worst, re-render only that range (`render_draft.mjs --range`).
10. **Final render** — **Pre-render FX gate first** (`node scripts/fx_gate.mjs`), then `node scripts/render_final.mjs` only. Never plain `npx remotion render`.
11. **Deliver** — run `ffprobe` check (`1440x2560`, `30/1`, planned duration), name the final MP4 with the upload title (`<Video Title>.mp4`, Windows-safe), run `dump_shots.mjs` + `export_extras.py` (`captions.srt`, `shots.edl`, `stems/`), and deliver clickable `[<Video Title>.mp4](file:///...)` links. Then run the `captions` skill (10 s test to user first via `read_file` check, full length after OK).

Mode branch: `World: minecraft` in the script preamble -> voxel pipeline (`engines/minecraft/`, `npm run mc -- ...`, `bible/modes/minecraft.md`). Otherwise pick a template above.

## Learn from the best videos
- **After SHIP:** save to `gold/videos/<slug>/` (beat sheet, agent scores, key params).
- **7 days after upload:** pull performance. A video is **gold** if it is in the channel's top 20 % OR its average art score is ≥ 9. Write at most 3 new lines to `gold/LESSONS.md` in the form `- [aspect] rule -> proof (slug, frame, metric)`. Keep it ≤ 60 lines. A poor performer gets one line in `gold/ANTI.md`.

## Report to the user at the end of each video
Final scores, number of review rounds, subagents used, clickable links to final `.mp4`, green-screen captions, stems, and new lessons if any.
