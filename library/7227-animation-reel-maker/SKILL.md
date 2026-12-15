---
name: animation-reel-maker
description: Turns one Reel transcript into a 9:16 (1080x1920) animated Instagram Reel with clear AI voiceover, word-synced captions, and scene animation in a locked reference style. Use when the user runs /animation-reel-maker, pastes a Reel transcript or script, says "make this reel", "next reel", "animate this script", or asks for a voiceover + animated video for short-form content. One transcript per turn, same look across the series.
---

# Animation Reel Maker

Pipeline: transcript → `scenes.json` → voiceover (per-scene audio + word timings) → animated frames + captions → `reel.mp4`.
Skill dir: `~/.claude/skills/animation-reel-maker`. Output per reel: `~/reels/<slug>/` (`transcript.txt`, `scenes.json`, `audio/`, `reel.mp4`, `build.log`).

## Step 0 — Style gate (every run)
1. Read `references/style.json`. If `"locked": false`, STOP: ask the user to describe/paste notes from their reference Reels (palette, motion, pacing, caption look, font, voice). Save the answers into `style.json` and `references/style-notes.md`, set `"locked": true`. Never render with unlocked defaults unless the user says "use defaults".
2. Read `references/voice.json` (TTS engine, voice, rate). Default engine: `edge-tts` (free, no key). If the user names another TTS (ElevenLabs, OpenAI, etc.), add an engine branch in `scripts/make_voice.py` and record it in `voice.json`.
3. Check tools: `ffmpeg`, `python` with `edge_tts` and `Pillow` (`pip install edge-tts pillow`).

## Step 0b — Reference reel (optional)
If the user gives a reference Reel they have as a video file (screen recording via Win+Alt+R lands in `~/Videos/Captures`, or a saved .mp4): run `python scripts/analyze_reference.py <video> ~/reels/<slug>/ref [lang]` → `transcript.txt`, `segments.json`, `contact_sheet.png` (view it), `palette.json` (colors, words/sec, cut count). Use these to fill `style.json` and write a NEW script on the same theme; never copy the original wording. Do not scrape Instagram, read browser cookies, or use downloader sites; if only a link is given, ask for the video file or pasted text.

## Step 1 — Parse the transcript
- Save the pasted text verbatim to `~/reels/<slug>/transcript.txt` (slug = short kebab of the hook).
- Run `python scripts/parse_transcript.py <dir>` (or hand-write `scenes.json` with `headline`, `sub` meaning line, `visual` = canvas/glow/crowd/stage/pulse/dawn, `theme` = warm/cool/dawn, `trans` = flash/wipe/iris/zoom, `gold` keyword list). It writes `scenes.json`: ordered scenes with `role` (hook / beat / conclusion / cta), `text` (original wording, untouched), `voice` (same words with punctuation/pacing cues only), `headline` (1–5 word on-screen key phrase), `visual` (animation preset).
- Review `scenes.json` with the user's meaning in mind: do NOT rewrite, drop, or reorder their claims. Only edit `headline`, `visual`, scene splits, and punctuation in `voice`. Show a compact scene table before rendering if the script is ambiguous; otherwise proceed.

## Step 2 — Voiceover rules
- Short sentences, commas for micro-pauses, `...` or a blank line for a beat, no abbreviations the TTS misreads (spell out "AI" → keep, "vs." → "versus", digits → words if misread).
- Hook scene reads slightly faster/punchier; conclusion/CTA slower. Rates set in `voice.json`.
- Run `python scripts/make_voice.py <dir>`: synthesizes each scene, records word timestamps into `scenes.json` (`words`, `duration`), concatenates `audio/voice.wav`. Scene length = speech length + `style.pacing.scene_pad`.
- Listen-check by reading durations in the log: flag any scene > 9 s or < 1.2 s and re-split/merge.

## Step 3 — Render
- Run `python scripts/make_music.py <dir>` (piano pad under voice), then `python scripts/render_reel.py <dir>` (6 parallel scene segments; ~1 s/frame/process; text via headless Chrome for Devanagari) (or `python scripts/build_reel.py <dir>` for steps 1–3 in one go).
- Renderer draws 1080x1920 @ 30 fps: background + palette-driven animated shapes per `visual` preset, animated headline (pop/slide per `style.motion`), word-highlighted captions inside the safe zone, scene transitions, then muxes `voice.wav` into `reel.mp4` (H.264, AAC, yuv420p, +faststart).
- Caption safe zone: keep text inside `style.safe_zone` (default: 150 px top, 420 px bottom, 90 px sides) so Instagram UI never covers it.

## Real-footage mode (preferred over cartoon art)
- Keys live in `~/.claude/skills/animation-reel-maker/.env` (`PEXELS_API_KEY=`, `ELEVENLABS_API_KEY=`); never print or commit them. Voice: ElevenLabs when key exists (word timings from `with-timestamps`), else tuned sentence-by-sentence edge-tts.
- Add a `q` stock-search query per scene in `scenes.json` (real, emotional, relatable: person alone, mother and child, candle, night sky). Run `python scripts/fetch_stock.py <dir>` (portrait Pexels clips + `clips/credits.txt` + `clips/sheet.png`; view the sheet and re-run with `--pick N` for alternates).
- Render with `python scripts/render_real.py <dir>`: slow-motion stretch, cinematic grade, slow push-in, bloom, grain, vignette; headline + meaning line fade out after ~2.6 s; word-synced gold captions over a bottom shade. Scenes without a `clip` fall back to procedural art.

## Step 4 — Output checks (all must pass before reporting)
- `ffprobe`: 1080x1920, h264, yuv420p, aac, duration ≈ audio duration (±0.1 s), ≤ 90 s.
- Extract frames at hook, mid, last scene (`ffmpeg -ss T -i reel.mp4 -frames:v 1 f.png`) and view them: text inside safe zone, no overflow/clipping, contrast readable.
- Captions match spoken words; no scene shows text the voice never says (headline excepted).
- Report: path to `reel.mp4`, duration, scene count, and anything adjusted. Ask for tweaks (style changes go into `style.json` so the whole series stays consistent).

## Series consistency
- Never change `style.json`/`voice.json` for one reel only; update them globally when the user changes the look.
- Keep each reel in its own folder; reuse scripts untouched.
