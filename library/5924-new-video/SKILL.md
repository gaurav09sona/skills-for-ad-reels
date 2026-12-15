---
name: new-video
description: Orchestrates a new video end to end through the 5-stage pipeline (script, voiceover, storyboard, animatic + contact QA, animate + render) with approval stops after stages 1, 3 and 4. Use when the user runs /new-video <name> <topic or script>, or asks to make/start a new video in this project.
argument-hint: <name> <topic, brief or pasted script>
---

# /new-video <name> <topic or script>

Always run from the project root. Use the `script-writing` and `video-style` skills where named.

**Shorts = follow `.claude/skills/cartoon-3d-short/references/PLAYBOOK.md` step by step** (the proven Why Lab workflow: original script + fact check → ElevenLabs voice → storyboard + scene sheet (with STYLE_LOCK reference matches) → build from `src/videos/three-husbands/` → look stills → sound → render + QA → thumbnail → upload kit).

**Style routing:** `shorts` (the default for vertical videos) → after Stage 2, follow the **`cartoon-3d-short`** skill for Stages 3-5 (read `references/STYLE_LOCK.md` first; copy `src/videos/three-husbands/`; shot plan in `story.ts`; look stills; synthesized sound; 2K render + frame QA). The stops below still apply: STOP after the shot plan (Stage 3) and after the look stills + rough cut (Stage 4). The Stage 3-5 steps below are for `longform`, and for the older 3D-character kit (`src/three/`) when a short needs real 3D bodies, IK contact or baked physics. Work only inside `src/videos/<name>/` and `public/videos/<name>/` unless adding a shared piece (then follow video-style §E).

## Stage 1 — Script → STOP
1. Create `src/videos/<name>/`.
2. If the user pasted a script: script-writing **B** (review, don't rewrite). Else script-writing **A**.
3. Save `script.md`. Show: chosen hook + 2 alternates, framework, word count, est. duration, fact-check flags, checklist results.
4. **STOP** for approval/edits.

## Stage 2 — Voiceover
Pick the first that applies:
1. User dropped `public/videos/<name>/vo.mp3` (or `.wav`) → use it.
2. `.env` has `ELEVENLABS_API_KEY` → `node scripts/elevenlabs_vo.mjs <script-text.txt> <name> [voiceId]` (voice id: CLAUDE.md / `.env ELEVENLABS_VOICE_ID`). Writes vo.mp3 + vo-timing.json.
3. Otherwise a **placeholder** voice: `powershell -File scripts/tts_placeholder.ps1 <script-text.txt> <name>` — tell the user it is robotic and for timing only.
Then (if no timings yet): `node scripts/transcribe.mjs public/videos/<name>/vo.<ext> src/videos/<name>/vo-timing base.en`. Check the transcript matches the script; tell the user the duration.

## Stage 3 — Storyboard → STOP
1. Split the script into scenes of ~2–4 s (shorts) / ~4 s shots (longform) in `storyboard.json`:
   `{ id, anchor (first words of the scene's VO line, used for timing), vo, visual, set, component, camera, transition_in, onscreen_text, physics (what is baked, or null), contacts: [{name, offset, point}], new_component_needed }`.
2. Every scene maps to existing components or is flagged `new_component_needed: true`. Plan the **set** per video-style §B (a set for this story; no set in >60% of scenes).
3. Write `storyboard.md` (table: scene, time, VO, visual, set, component, camera).
   **Always also render a scene sheet** (user rule): one image with a drawn 9:16 panel per shot (channel-style cartoon characters, set, key props) + shot no., timing, VO line, what we see, camera. Pattern: `src/videos/ai-bubble-short/sheet/SceneSheet.tsx` (Remotion still) → `src/videos/<name>/scene-sheet.png`. Show it at the STOP.
4. **STOP**: show the table; ask the user to decide on flagged new components.

## Stage 4 — Animatic + contact QA → STOP
1. Build each scene as a **static layout** with the real components (sets, characters with final poses and IK targets, props, `checks`), no motion yet. Register the composition in `src/Root.tsx`; scene timing from `sceneStarts(vo-timing, anchors)` (`src/videos/phraseTiming.ts`), dissolves via `TransitionSeries` with `lengths[i] = gap + dissolve`.
2. Bake physics now if any scene needs it (`scripts/bake_physics.mjs`, `scripts/bake_cloth.mjs`) and place the baked objects at their key frames.
3. Render one still per scene (scene midpoint) into `animatic/stills/sNN.png`; `python scripts/animatic_sheet.py src/videos/<name>` → `animatic/contact-sheet.png` (VO line under each frame).
4. Contact QA: `node scripts/contact_stills.mjs src/videos/<name> <compositionId>` → `animatic/contacts/` + `animatic/contacts-sheet-NN.jpg`. All must read CONTACTS OK; fix and re-run until they do.
5. Rough cut: `npx remotion render <compositionId> out/<name>-roughcut.mp4 --scale=0.5` (static scenes over the VO).
6. **STOP**: show the contact sheet, the contacts sheet, and the rough cut path.

## Stage 5 — Animate + render
1. Add motion with `src/style/motion.ts` presets: camera moves, expression snaps on the right words (`snapAt` + `phraseStartMs`), gestures with IK targets that move, baked physics playback (`BakedBody`/`BakedCloth` with `startFrame`).
2. Sync key beats to vo-timing.json (impact on the word, reveal on "You see,").
3. Self-check: stills at 5 key frames vs the style guide; re-run contact QA (moving contacts: add `contacts` entries at several offsets).
4. Render `npx remotion render <compositionId> out/<name>.mp4`. Verify with ffprobe: resolution, fps, duration, audio present.
5. List anything new built for this video that should become shared (component, set, prop, physics spec) and **ask before moving it**.

## Reporting
At every STOP, list known issues honestly (placeholder voice, unverified facts, visual mismatches). Never call a stage done while a check failed.
