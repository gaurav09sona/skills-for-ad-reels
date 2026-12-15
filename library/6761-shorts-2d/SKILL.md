---
name: shorts-2d
description: Make a 2-3 minute vertical animated story short (TikTok / Reels / Shorts) in a flat 2D storybook style - pastel layered sets, big-eyed characters with lip sync and blinks, one new image per sentence, word-by-word highlighted captions, a continuous narration and a light, bright sound mix - rendered locally with Remotion (React + SVG). Use when the user asks for an animated short, a cartoon story video, a "video like the ones on kids' storytelling channels", a 2D animated episode, or says "use the shorts-2d skill".
---

# Shorts 2D: vertical animated stories with Remotion

Turns a story into a 1080x1920 animated short. Everything is drawn in code (SVG inside Remotion) and rendered on the user's
machine: no image or video AI. The project template lives next to this file in the repository (`template/`).

Talk to the user in their language. The defaults below are for Portuguese (pt-BR) narration; change the voice for others.

## The pipeline (follow in order, show the result of each step before the next)

1. **Story and facts.** Agree on the episode with the user (use `superpowers:brainstorming` if available). Every
   episode opens with something that sounds impossible (true if it is a fact), builds a mystery, turns on a twist and ends on a hook
   for the next one. If the story teaches facts, write them with a source at the top of the script.
2. **Script** (`references/roteiro.md`): a two-column table, narration | what appears. **One new image per sentence**,
   about every 2 s. 2-3 min = 420-630 words at 3.4-3.6 words/s. Get the script approved before animating.
   Polish the narration so it sounds human (`humanizer:humanizer` if installed).
3. **Voice.** Put the narration in `episode/roteiro.txt`, one row per line of the table (rows become `line` indexes),
   then `python scripts/voice.py`. It writes `episode/voice/{voice.wav, words.json, mouth.json}` with pauses of 0.3 s
   between lines (TTS engines pause ~0.7 s on every full stop, which makes narration sound like a list). Check the
   printed words/s (target 3.4-3.6) and duration.
4. **Cast** (`references/personagens.md`): each character is a `<Character>` with a palette, a hair style and a build in
   `src/short/chars.tsx`. Give each one a distinct silhouette (hair, colour, accessory). Women and girls: long or curly
   hair unless the user says otherwise.
5. **Sets** (`references/cenas.md`): reuse a few places (`Square`, `Room`, `Insert` in `src/short/sets.tsx`, add more
   in the same style): pastel fills, the same outline everywhere, 3-4 parallax layers.
6. **Shots** in `src/short/Episode.tsx`: one entry per sentence in `SHOTS`, anchored to words with `at(line, word)` so
   the picture follows the voice. Per shot: set, camera move (`move`), cast with expression, pose, look and blinks,
   effects on the key word, mood. Lip sync only the character whose quoted line is being spoken (`lips`).
7. **Sound** (`references/som.md`): `episode/cues.json` lists music sections and effects anchored to words, then
   `python audio/mix.py` writes `public/mix.wav` (music ~14 dB under the voice, no low-end mud, bright effects).
8. **Check stills** before rendering: `node scripts/stills.mjs out/stills/s_ 30,90,150 0.5` and a contact sheet
   `python scripts/sheet.py out/stills/sheet.jpg 5 out/stills/s_*.jpg`. Look at every shot: is the subject framed, do
   captions cover a face, does each image show what its sentence says?
9. **Render + QA**: `npx remotion render src/index.ts Episode out/episodio.mp4 --codec h264 --crf 18`, then
   `python scripts/short_qa.py out/episodio.mp4 out/qa` (black / white / frozen frames, loudness, contact sheets).
   Watch the result (or its sheets) before calling it done (`superpowers:verification-before-completion`).

## Style targets (measured on popular storytelling shorts; see `references/estilo.md`)

| What | Target |
|---|---|
| Length | 2-3 min |
| New image | every ~2 s (20-23 shots per minute), each sentence illustrated literally |
| Narration | 3.4-3.6 words/s, pauses ~0.3 s, 25-35 words between breaths |
| Captions | 1-3 words, the spoken word in yellow, lower third (top ~1470 px), rounded bold font |
| Characters | head ~1/3 of the height, big eyes (white, iris, pupil, highlight), thick moving brows, mouth shapes per syllable |
| Acting | the expression changes every sentence; listeners react; blink every 2-4 s; small bob all the time |
| Camera | slow push-in on every hold, fast punch-in + effect on the key word, hard cuts between sentences |
| Effects | sparkles, glow with rays, vignette, mood filters (memory, night, tension), tears and sweat |
| Sound | voice in front, music ~14 dB under it and high-passed, short bright effects on key words, -14 LUFS |

## Rules
- Never copy another channel's stories, characters or shots. Study references only for pacing and style (`scripts/estudar_referencia.py` measures a local video).
- Never put text on screen other than the captions, unless the user asks.
- Kid-safe by default: mystery and mild suspense, nobody gets hurt, nothing dangerous to imitate.
- Keep the user's scripts, voices and episodes private unless they ask to publish them.
- Small complete changes: add a set, a pose or an effect in the style of the existing ones instead of a new system.

## Files
- `references/roteiro.md`: script format, the beat formula, examples of good and bad lines.
- `references/personagens.md`: making characters (palette, hair, build, expressions, poses, lip sync, blinks).
- `references/cenas.md`: sets, parallax layers, camera grammar, effects, moods.
- `references/som.md`: voice, music sections, effect kinds, levels.
- `references/estilo.md`: the measurements behind the style targets.
