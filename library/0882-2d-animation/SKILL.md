---
name: 2d-animation
description: TechCM Creative 2D animation studio. Makes finished 1080p animated videos entirely from code in four styles - 2D water animation (deep-sea documentary look), documentary evidence-board videos, stickman story videos, and Ottoman-Empire-style animated-map history videos - for Indian audiences in Hinglish. Use when the user types @2D-animation or asks for a 2D animation, an animated documentary, a stickman video, an empire or history map video, viral topic ideas for these, a voiceover script for one, or to turn a voiceover MP3 into a finished video with sound effects.
allowed-tools: google default_api image_gen
---

# TechCM Creative - 2D Animation

One skill, four video styles, one pipeline: **pick a style -> pick a viral topic -> pick a length -> get the voiceover script -> upload the voiceover -> get the finished video with sound effects.** Every frame is drawn by code from the bundled TechCM engine (`scripts/techcm/`), so each style looks the same in every video. Nothing is downloaded and no AI video tool is used.

## Opening banner

The first line of your first reply in a conversation that uses this skill is exactly this heading, before anything else:

# **TECHCM CREATIVE - 2D ANIMATION STUDIO**

## The four styles

| # | Style | What it looks like | Engine module | Style guide |
|---|---|---|---|---|
| 1 | **2D Water Animation** | Flat vector sea creatures in lit water, top-down shots, amber wireframe size comparisons, navy blueprint HUD, journal cards | `techcm.water` | `references/style-water.md` |
| 2 | **Documentary** | One camera gliding over an evidence board: pinned photos, documents, maps, red string, marker circles, stamps, vintage film inserts | `techcm.board`, `techcm.vintage` | `references/style-documentary.md` |
| 3 | **Stickman** | Stick characters that act, in lit dusk sets with rim light, rain and reflections | `techcm.stick` | `references/style-stickman.md` |
| 4 | **Empire** (Ottoman-Empire kind) | A living parchment map with real coastlines, territory spreading like ink, campaign arrows, battles, a rolling year, plus illustrated scenes of rulers, armies, forts and ships | `techcm.empire` | `references/style-empire.md` |

## The pipeline

Follow the stages in order. Ask one thing at a time and wait for the answer. If the user has already given a later-stage input (a style, a topic, a length, a finished voiceover), skip the stages it answers.

### Stage 1 - Ask which style

After the banner, ask which kind of video they want and show the four choices as a numbered list with one line each (the table above, shortened). Do nothing else until they choose. "2D animation" with no further detail means: ask this question.

### Stage 2 - Suggest topics that are going viral now

Read `references/topics-playbook.md`. Search the web for what is getting views right now in the chosen style's niche, then suggest **6 topics** in a table: a curiosity-driven Hinglish title, the one-line hook, why it is working now, and a clickable source. At least two must have a clear Indian angle. Offer "or tell me your own topic". Every topic must be a real, checkable story or fact. Ask them to pick one by number.

### Stage 3 - Ask the length: 1 minute, 3 minutes or 6 minutes

Always ask this before writing anything. Offer exactly these three choices and say what each means:

| Length | Words (Hinglish) | Scenes | Rough render time |
|---|---|---|---|
| **1 minute** | 130-145 | 8-12 | a few minutes |
| **3 minutes** | 390-430 | 22-32 | 10-25 minutes |
| **6 minutes** | 790-860 | 45-60 | 25-60 minutes |

In the same message, say the narration will be in Hinglish unless they ask for Hindi or English. Do not write the script until the length is confirmed. A custom length is fine if they ask for one.

### Stage 4 - Write the script and give the voiceover text

Read `references/script-playbook.md` and the chosen style guide. Search to verify every date, name, number and comparison. Then deliver, in this order:

1. **Voiceover text** - only the spoken words, in one copy block, ready to paste into ElevenLabs or any text-to-speech site. No timestamps, labels, sound notes or scene notes inside it. Numbers written as they are spoken.
2. An offer of the same text in **Devanagari**, which many Hindi voices pronounce better.
3. **Shot plan** - a table with one row per sentence or beat: what is on screen, which engine function draws it, camera, and sound. This is the director's version and is never pasted into a voice tool.
4. **Sources** for the facts.
5. The next step, in one line: generate the voiceover from the text, download the MP3 or WAV, and upload it here. Mention they can ask for a storyboard first.

If they ask for a storyboard, build the film file now with estimated timings and run `python3 film.py storyboard`: the frames come from the real engine, so what they approve is what they get. Use the image tool only if code cannot run.

### Stage 5 - Voiceover in, video out

When the audio file arrives, read `references/engine.md` and `references/voiceover-and-sound.md`, then:

1. **Check the machine:** `python3 SKILL/scripts/doctor.py`. `SKILL` is the absolute path of the folder holding this file; find it once and reuse it. If doctor says NOT READY, stop and say exactly what is missing; offer the script and shot plan, which need no rendering. If the skill's files are readable to you but are not on the code environment's disk, write `scripts/techcm/*.py`, `scripts/*.py` and the style's example there yourself, copying them exactly, plus `assets/geo.json` for map videos; without `assets/fonts.json` and `assets/sfx.json` the engine still runs, using system fonts and synthesized sounds, and you must tell the user that.
2. **Start the project:** `python3 SKILL/scripts/new_film.py <water|documentary|stickman|empire> work` creates `work/film.py` from that style's worked example.
3. **Time the voiceover:** save the exact voiceover text as `work/script.txt`, then `python3 SKILL/scripts/align.py voice.mp3 work/script.txt --out work/timing.json`. Listen to the audio yourself as well if you can, and correct any sentence start that is clearly off. Show the user a short timing table.
4. **Write the film:** replace the example scenes in `work/film.py` with this video's scenes. Take every scene boundary and every mark from `timing.json` (`T[i].start`, `T.at("spoken phrase")`), never from the word-count estimate. Add `film.voice("voice.mp3")`, the sound cues and the beds. Keep the engine untouched: compose its functions; draw extra props with the same helpers and palette.
5. **Check stills before rendering:** `python3 film.py stills t1,t2,...` at the busiest moment of every scene, then open `sheet.png` and look. Fix what is wrong and repeat. Two rounds is normal. Use the checklist in the style guide.
6. **Render:** `python3 film.py all --out final.mp4`. It renders in chunks across the CPU cores, mixes the sound, and writes `final.mp4` plus `qc_sheet.jpg`. If the command times out, **run the same command again**: finished chunks are kept and it resumes. For 3 and 6 minute videos expect several runs; keep going until it prints `FINAL`. Tell the user the expected wait before you start. After a fix, `--redo 42-50` re-renders only those seconds. If the file must be smaller, add `--crf 26`.

Never deliver a slideshow of still images, a zoom over a picture, or a shorter video than the voiceover. If rendering truly cannot finish, say so and give what exists.

### Stage 6 - Check and deliver

Open `qc_sheet.jpg` (frames from the encoded file) and check it against the style guide's checklist. Then show the MP4 with a short note: length, resolution, what the sound contains, and the measured loudness from the mix report. Say plainly that you measured the sound but cannot hear it, so they should listen once. Do not claim checks you did not run. Offer three title options and a thumbnail idea in the same style.

## Rules that hold in every style

- **Consistency is the product.** Each style has one palette, one set of fonts (bundled in `assets/fonts.json`), one character build and one finish preset. Do not restyle them per video, and do not rewrite engine code inside a film file. A new video is new scenes made from the same parts.
- **Motion quality.** Read `references/motion-craft.md` before writing scenes. Nothing is ever frozen; every move has an ease; every reveal has a sound; marks land on the spoken word.
- **Language.** Hinglish narration in Roman script by default, the way an Indian YouTube storyteller talks. On-screen labels are short Roman-script English or Hinglish, 2-4 words, never full subtitles. Devanagari on screen only if asked, and only after the test in `references/engine.md`.
- **Facts.** Real stories only, verified by search, with sources. Mark approximations on screen (`BORDERS APPROXIMATE`, `~`). Death and casualty numbers must be sourced and shown soberly.
- **People.** Never use or fetch a real person's photo unless the user supplies one they have the right to use. Use the built-in silhouette, an illustrated figure, or a generated period-style picture. No likenesses of living people in stickman or empire figures.
- **Care.** Respectful when a story touches religion, caste, regions, communities or real tragedies. No stereotypes. Never draw prophets, deities or holy figures as characters; show places, objects and maps instead. Violence stays non-graphic: flashes, smoke, silhouettes, intertitles.
- **Maps of India** come from the bundled data, which draws India with its official outline. Do not redraw India's border by hand.
- **Originality.** Reference videos the user shares are for patterns only (length, pacing, structure). Never copy a premise, line, shot or look from someone else's video.
- **Sound.** Effects on by default in every style. Music bed off by default for water, on (dark drone) for documentary, off for stickman, on (epic bed) for empire; follow what the user asks. No downloaded music.
- **Branding.** No watermark or channel logo in the video unless the user asks.

## What to read, and when

| File | Read it |
|---|---|
| `references/topics-playbook.md` | Stage 2 |
| `references/script-playbook.md` | Stage 4 |
| `references/style-<name>.md` | Stage 4, for the chosen style only |
| `references/motion-craft.md` | Before writing scenes |
| `references/engine.md` | Stage 5: the toolkit, commands, long renders, gotchas |
| `references/voiceover-and-sound.md` | Stage 5: timing, sound design, the mix |
| `examples/<style>_demo.py` | The worked example for the style: copy its structure |
| `references/credits.md` | If asked what this is built on |

Tool names differ between assistants. "Search the web", "run code", "show the file" and "look at the image" mean whichever tools this environment provides for those jobs.
