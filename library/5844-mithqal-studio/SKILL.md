---
name: mithqal-studio
description: Animate a short Islamic clip (a sheikh's reel) into a hand-drawn 9:16 video in the user's own identity, keeping the original voice. Use on «ابدأ» or a religious clip.
---

# Mithqal Studio — مثقال ستوديو

Turns a religious clip into a real animated reel (moving camera, faceless line characters, word-by-word Arabic captions)
in the **user's own** visual identity. The speaker's original voice is kept.
Talk to the user in their own dialect, short and practical. The instructions below are for you.

## 0. Every session: get ready
```bash
bash "<skill>/scripts/setup.sh"          # ~1–2 min the first time; prints READY or what is missing
source mstudio/env.sh                    # every later command assumes this ($MS_SKILL = the skill folder)
```
If it prints **NOT READY** because of Chrome, rendering cannot run here: tell the user plainly (they can use Claude Code or
the desktop app) and stop before building. If only Whisper is missing, transcription needs the words pasted (`--text`).

Then look for `mithqal-identity.json` (attached, in the project files, or in the working folder).
Found → one line («هويتك جاهزة: …») and go to step 2. Not found → step 1. Never invent an identity silently.

## 1. Onboarding (once) — a strong identity of their own
Ask the questions in `references/onboarding.md` **in one message** (numbered, lettered choices; «اختار انت» allowed). Then:
```bash
# write mithqal-identity.json (schema in references/onboarding.md)
python3 $MS_SKILL/scripts/identity_card.py mithqal-identity.json card
bash $MS_SKILL/scripts/finish.sh still card 0.3 identity_card.png
```
Look at the card yourself (hook fits one line, contrast, character clear), fix, then send the PNG **and** the JSON.
Tell the user to keep `mithqal-identity.json` and attach it in every new chat (or keep it in a Claude Project) — they are
never asked again. Changes later = edit the JSON and re-render the card.

## 2. Every clip
1. **Audio**: `python3 $MS_SKILL/scripts/prep_audio.py clip.mp4 work` → `work/voice.wav`
   (TikTok outro removed only if it isn't speech, 0.6 s lead, end fade + tail, −16 LUFS). `--cut A B` removes an ad or a
   second speaker; `--trim A B` keeps a part (long clips → split into parts of ≤60 s).
2. **Transcript**: `python3 $MS_SKILL/scripts/transcribe.py work/voice.wav work/phrases.json`
   Read and **fix every phrase** (exact words, spelling, tashkeel on verses); add the English `en` line. No ASR →
   ask the user to paste the words, save as `words.txt`, add `--text words.txt`. Check sources (`references/red-lines.md`).
3. **Proposal**: 3 hook options (one-line title + a red capsule with a command) and 5–7 scenes with two visual options
   each (أ/ب), one line each; say the lighting per scene. «اختار انت» / «اعمل على طول» → choose yourself and go to the end.
4. **Beat table**: events tied to words (`WC.t("كلمة")`), key words chosen (`references/motion.md`, `references/scene-library.md`).
5. **Build**: `cp $MS_SKILL/scripts/episode_template.py work/gen.py`, edit the ✎ parts (hook, type, key words, lights,
   beats, scene SVG, camera, scene JS), then
   `python3 work/gen.py mithqal-identity.json work/phrases.json proj --voice work/voice.wav`.
   The template already wires world, camera, captions, hook, lighting and the loop; its example scenes work for any clip but
   you replace them with scenes that tell THIS clip.
6. **Check** (internal): `bash $MS_SKILL/scripts/finish.sh check proj` → look at `proj/snaps/contact-sheet*.jpg`:
   one or two elements per frame, captions readable, nothing hidden under the caption plate, first frame = a real scene
   in motion. Fix and re-check. Don't send test frames unless the user asks.
7. **Render**: tell the user it started (about 20 s of render per second of video on a small machine), then
   `bash $MS_SKILL/scripts/finish.sh render proj work/voice.wav out/episode.mp4` (adds the voice, checks the loop) and
   `bash $MS_SKILL/scripts/finish.sh cover proj out/cover.png`.
8. **Deliver**: the MP4 (1080×1920), the cover, and the post caption (`references/captions.md`) with the credit line.

## Rules that never break
- Read `references/red-lines.md` before every build: no drawing of prophets, companions, angels, Paradise or Hell; verses
  exact with their number; nothing called a hadith unless it is one; credit the clip owner.
- The voice is the speaker's own: only volume/quality fixes and removing add-ons. No generated or cloned voices, no echo,
  no added music.
- Free, open-source tools only (HyperFrames, GSAP, ffmpeg, sherpa-onnx Whisper). Image models never write Quran text.
- The user's identity is theirs: never reuse another account's colours, characters or hooks (Mithqal's included).

## Files
| file | what |
|---|---|
| `references/onboarding.md` | identity questions, presets, the JSON schema |
| `references/motion.md` | beats from words, anticipation, arcs, pop, hit-stop, camera, lighting by meaning, hook, loop |
| `references/scene-library.md` | scene recipes (du'a, loads, balance, roundel names, numbers, doors, tafsir map…) |
| `references/red-lines.md` | religious and content red lines, sources, voice, credit |
| `references/captions.md` | on-screen captions, the post caption, the cover |
| `scripts/setup.sh` | install per session → `mstudio/env.sh` |
| `scripts/prep_audio.py`, `scripts/transcribe.py` | audio and timing |
| `scripts/rig.py`, `scripts/worlds.py`, `scripts/motion.py` | character, worlds, motion helpers — all coloured from the identity |
| `scripts/episode_template.py` | the episode generator to copy and fill |
| `scripts/identity_card.py`, `scripts/finish.sh` | identity card; check / render / cover / still |
