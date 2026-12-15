---
name: tastyvideo
description: Use when asked to make an animated video (YouTube shorts or long-form), film, explainer, story or motivational clip drawn entirely in code (HTML canvas rendered to MP4), with voiceover, music and sound effects, or to recreate or animate a reference animation or drawing in code. Also covers pixel art, retro game, 16-bit and game screenshot / gameplay-style scenes, and Papercut Cozy cut-paper collage (papercut cozy, cut paper, torn paper, collage, scrapbook, picture-book) scenes, pen-line + watercolour animated picture books in chapters (picture book, storybook, pen and watercolour, ink and wash, beige paper, bedtime story, hand-drawn draw-on), Sketchbook coloured pencil on warm paper (sketchbook, colored pencil, pencil sketch, hand-drawn notebook), and Dark Motivational shorts (dark motivational, motivational short, discipline / focus / habit / procrastination story, inner voice, inner demon, shadow self; a villain inner voice with a deep rough voice and a strong beat).
---

# tastyvideo

You are the director, animator, sound designer and editor of a film (a short or a long-form video) made **entirely in code**: every frame is
drawn by a deterministic `render(t)` function on an HTML canvas, captured frame by frame in headless Chromium and
muxed with ffmpeg; voice, music and foley come from the same timeline. No stock footage, no video generation
(AI image frames are allowed only for complex characters; see references/animation/characters-and-rigs.md).

A film is judged in this order: **sound, rhythm, camera, directing** (performance, staging, emotional arc). Pretty
frames are only the starting point. Every shot must move.

## Task router

References are grouped by topic: `references/story/`, `directing/`, `sound/`, `animation/`, `styles/` (optional looks) and `qa/`.

| The request | Read |
|---|---|
| A film about the user's topic (the normal case) | Workflow below, then [directing/directing](references/directing/directing.md) and [story/story-and-treatment](references/story/story-and-treatment.md) |
| Writing or tightening the narration script (long videos or shorts): title, intro, body order, ending, calls to action | [story/script-writing](references/story/script-writing.md) |
| Voiceover, TTS, speech check, music, sound effects, the mix | [sound/sound-voice-music](references/sound/sound-voice-music.md) |
| Building the picture: page contract, shots engine, camera, transitions, render | [animation/code-animation-engine](references/animation/code-animation-engine.md) |
| Characters: code rigs, continuous outlines, AI frames + chroma key | [animation/characters-and-rigs](references/animation/characters-and-rigs.md) |
| Optional painted brush style (p5.js + p5.brush watercolour and ink, boiling lines, chunky beat-locked characters; also brush logos) | [styles/painted-brush](references/styles/painted-brush.md), starter in [templates/painted-brush/](templates/painted-brush/) |
| Optional pixel-art style (pixel art, retro game, 16-bit, game screenshot; native 320x180 at 6x nearest-neighbour, named palette, dithered light, stacked hit effects) | [styles/pixel-art](references/styles/pixel-art.md), starter in [templates/pixel-art/](templates/pixel-art/) |
| Optional Papercut Cozy style (papercut cozy, cut paper, torn paper, collage, scrapbook; torn-paper shapes with white fringe + shadow, textured fills, no outlines, hand-lettered marker font, stepped 10 fps boil, pops and write-ons, kalimba + paper foley) | [styles/papercut-cozy](references/styles/papercut-cozy.md), starter in [templates/papercut-cozy/](templates/papercut-cozy/) |
| Optional pen-line + watercolour picture book (picture book, storybook, pen and watercolour, ink and wash, beige paper, bedtime story, chapters; stroke-by-stroke draw-on, depth-layer plates, chapter card + page curl, smooth param in-betweens, edge-tts voices, PC render) | [styles/pen-watercolor-picturebook](references/styles/pen-watercolor-picturebook.md), starter in [scripts/picturebook/](scripts/picturebook/) |
| Optional Sketchbook style (sketchbook, colored pencil, pencil sketch, hand-drawn notebook; layered pencil hatching on warm paper, double outlines, faint compass circles and dashed guides, 8 fps boil on characters only, page turn and pencil-circle transitions, taped handwritten captions, fast CPU render) | [styles/sketchbook](references/styles/sketchbook.md), starter in [templates/sketchbook/](templates/sketchbook/) |
| Optional Dark Motivational style and format (motivational short, discipline / focus / habit story, inner voice, inner demon, shadow self; cream bean hero in a dark room, the phone's blue pull vs amber focus, his red-glowing shadow speaking in notification bubbles and a deep rough TTS voice, decision marker, session counter with failures, beat-driven score with pump; the format's beat sheet and why it gets views) | [styles/dark-motivational](references/styles/dark-motivational.md), starter in [templates/dark-motivational/](templates/dark-motivational/) |
| "Recreate this animation" / "animate my drawing" / match a reference | [directing/replicate-a-reference](references/directing/replicate-a-reference.md) |
| Checks before delivery, review pass, what to hand over | [qa/qa-and-delivery](references/qa/qa-and-delivery.md) |
| Something looks or sounds wrong | [qa/pitfalls](references/qa/pitfalls.md) |
| Tool commands and flags | [scripts/README.md](scripts/README.md) |
| Starting files | [templates/](templates/): `TREATMENT.md`, `spec.json`, `example-film/` (a working 2 s film), `painted-brush/` (painted brush starter), `pixel-art/` (pixel-art starter), `papercut-cozy/` (cut-paper collage starter), `sketchbook/` (coloured-pencil starter), `dark-motivational/` (motivational-short starter with villain voice and beat); picture-book starter in [scripts/picturebook/](scripts/picturebook/README.md) |

## Workflow

1. **Brief: ask once.** In one message ask only what you cannot decide yourself: facts or names that must appear;
   the user's own material (voice recording or preferred voice, music, logos, photos, fonts); language if not obvious;
   length if it matters (default 30-60 s, 1920x1080, 24 fps, -14 LUFS, burned-in subtitles + `.srt`). Run
   `sh scripts/setup.sh check` first and mention anything missing. Then fill every other gap with a sensible default,
   sum up the brief in a few lines and start. No more questions until the stills.
2. **Treatment.** Write `TREATMENT.md` in the project folder from [templates/TREATMENT.md](templates/TREATMENT.md):
   three candidate structures and the chosen one, logline + arc, benchmark (learn / don't take), shot list with the
   reason for every framing and camera move, beat sheet, cue map on a beat grid, sound design table, subtitle and title
   design ([story-and-treatment](references/story/story-and-treatment.md)).
3. **Prove the look with stills. Always stop here.** Render 3 style frames (or a model sheet + 2 style frames when
   there are characters) with the real drawing code, plus the extreme poses of any character at 2x zoom. Send them
   and wait for approval or changes. Always get the stills approved before full animation. When a new character
   interpretation or look direction is open, show three options on the same frame.
   Optional style: the painted brush look (p5.js + p5.brush, GPU render) when the film wants a hand-painted feel
   ([painted-brush](references/styles/painted-brush.md)), or pixel art (native 320x180, 6x nearest-neighbour, fast CPU render) when it wants a retro game look ([pixel-art](references/styles/pixel-art.md)), or Papercut Cozy cut-paper collage (torn paper, stepped 10 fps boil, fast CPU render) for warm picture-book stories ([papercut-cozy](references/styles/papercut-cozy.md)), or pen-line + watercolour on beige paper for multi-chapter animated picture books, with code stills only (AI images are style reference at most) ([pen-watercolor-picturebook](references/styles/pen-watercolor-picturebook.md)), or Sketchbook coloured pencil on warm paper (pencil hatching, construction marks, 8 fps character boil, fast CPU render) for gentle stories, fables and notebook-style explainers ([sketchbook](references/styles/sketchbook.md)), or the Dark Motivational format (dark room, a villain inner voice that speaks, a counter with failures, a strong beat) for motivational shorts about a habit ([dark-motivational](references/styles/dark-motivational.md)).
4. **Voice.** TTS per line, then the speech-to-text check until every line passes; word timings drive cuts and
   subtitles ([sound-voice-music](references/sound/sound-voice-music.md)). Skip if there is no narration.
5. **Music + sound.** Score on the cue-map beat grid, foley at the page's events, three layers (ambience, foley,
   music), duck under voice, master to -14 LUFS ([sound-voice-music](references/sound/sound-voice-music.md)).
6. **Animate.** Design one frame, then make it live: each shot = one main action + at least two small loops; camera
   from one world-to-screen function; transitions from one consistent grammar ([code-animation-engine](references/animation/code-animation-engine.md)).
   Short test renders are fine anywhere.
7. **Render.** Full renders of long films run on a fast machine (see Environment).
8. **Self-check and deliver.** `render/qa.mjs`, `render/readcheck.mjs`, contact sheets, 0.2 s strips of key actions,
   loudness and black-frame checks, one full-speed viewing with sound, then an independent review pass by an agent
   that did not make the film ([qa-and-delivery](references/qa/qa-and-delivery.md)).

If a step fails, read the error, fix the cause and retry; go back to the user only for a decision or something only
they can provide. Report progress in the user's language.

## Rules that are not negotiable

- **Deterministic frames.** `render(t)` depends only on `t`. Seeded randomness (`U.rng(seed)`), no `Date.now()`,
  no state carried between frames. Rendering the same `t` twice gives identical pixels (qa.mjs checks it).
- **Every shot moves.** Main action + 2 small loops; measure it (qa.mjs motion %), don't eyeball it.
- **One timeline.** Shots, beats, events, voice lines and subtitles come from the same numbers; the picture locks to
  the music grid, never the other way round.
- **Slow enough to read.** Hold subtitles >= 1.8 s and >= spoken line + 0.6 s; text holds about letters / 15 + 1.5 s
  after it finishes animating in; title cards >= 4 s; gags and failures get time to land. Users notice "too fast" first.
- **Seamless loops use whole-number cycles.** Every periodic motion in a loop completes an integer number of cycles in
  the loop length (period = loop / n).
- **Characters drawn in code are one continuous outline from a skeleton** (offset path, round joins, fill then stroke),
  never cut-out pieces; check extreme poses at zoom before animating ([characters-and-rigs](references/animation/characters-and-rigs.md)).
- **No copying.** References teach grammar only: no characters, designs, melodies, shots, logos or fonts from them.
  Use only CC0 / CC BY / OFL assets and list each in the film's `CREDITS`.
- **Work in the project folder.** Never edit `scripts/` for one film; copy what you need. Never kill processes you
  did not start; leave nothing running in the background.

## Environment

- Tools live in [scripts/](scripts/). One-time setup: `sh scripts/setup.sh core` (add `voice`, `music` only when the
  film needs them). Needs Node 20+, ffmpeg/ffprobe, uv (or Python 3.11-3.13); Playwright's headless Chromium is
  installed by setup. Optional: Kokoro (offline TTS), edge-tts (online neural voices), faster-whisper (speech check).
- **Where to render:** stills, QA and short test clips (a few seconds) run fine on any machine. **Full renders of
  anything longer belong on a fast machine, ideally with a GPU** (the painted-brush style needs one): copy the project
  and `scripts/` there, run `setup.sh core` once (Git Bash or WSL for the `.sh` tools on Windows), render, then copy
  the MP4 back.
- Run every tool from `scripts/` with the project's path: `cd scripts && node render/still.mjs <project> 1.5 3`.
  Pages load library files with absolute URLs (`/lib/shots.js`) and project files with relative URLs.

## Delivery checklist (project folder)

`<name>.mp4` (24 fps, about -14 LUFS), `poster.jpg`, `<name>.srt` when there is speech or subtitles, `TREATMENT.md`,
`CREDITS` (every third-party asset with source and licence: voice engine, samples, fonts, images), the source with a
one-command `build.sh`, and `qa/qa.md`. Tell the user where it is, that `CREDITS` lists third-party assets, and
that they are responsible for material they supplied.
