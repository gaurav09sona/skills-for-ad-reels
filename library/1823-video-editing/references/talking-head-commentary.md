---
name: talking-head-commentary
description: Edit the creator's talking-head videos in the "word-level B-roll" commentary style he named as his gold standard (reference breakdown in films/_ref-jensen/BREAKDOWN.md). Trigger when he gives a talking-head recording to edit, or asks for "the Jensen style", "word-level b-roll", "commentary edit", "edit my talking video", or "like the human editor reference". Uses remotion/src/kits/CommentaryKit.tsx.
---

# Talking-head commentary edit

Everything below was measured from the reference (2,541 frames, word transcript, cut map, band-split audio). Read `films/_ref-jensen/BREAKDOWN.md` first. Every detail matters to him — do not approximate.

## Picture
- **Cut to the words.** Target ≈ one new picture every 0.4–0.7 s; 1.5 s is long. Only evidence (a headline being read) may hold 2–4 s.
- **What to show for a word** (decide per word, in this order):
  1. *A person or company is named, or the word is about them* ("CEO", "admitted", "their") → that person's/brand's real face or logo, tight, eyes near centre. The claim attaches to a face.
  2. *A number or a claim* → the source itself: headline/tweet/chart screenshot, with `Highlighter` sweeping the exact words as spoken.
  3. *An action verb* → the literal action in close-up ("clicked" = finger on a key).
  4. *An abstract or emotional word* → a metaphor or a recognisable culture moment ("trusted someone" = an embrace), used for the joke.
  5. *A connective at a section start* ("Well", "So this weekend", "Last year", "or") → `BreathCard` (cream frame, tiny dark word).
- **His own face** is rule 1 for a talking-head video: return to him for the hook's first words, every "I/my" line, and the closing line; cover the rest with B-roll.
- **Speed burst**: put the fastest run (cuts every 2–4 frames for ~3 s, some frames inverted/high-contrast) on the driest statistic. One burst per video.
- **Never static**: wrap every shot in `Push`. Apply `Grade` over everything so mixed sources match.

## Captions (`PhraseCaption`)
- 1–4 words, centred on the frame (over the subject), inline on one line.
- Two tiers: filler words tiny thin sans, raised; keywords 2.5–3× bigger, alternating italic serif and bold italic sans between phrases.
- **Animation: each word fades in over ~3 frames at its spoken time. No scale, no bounce, no slide.** The phrase builds left to right and **stays up across picture cuts**; it clears when the next phrase starts.
- Soft white glow on footage; plain dark text on breath cards.
- `buildPhrases(words)` gives a first pass from Whisper word timings; then hand-fix tiers and breaks.

## Sound (measured)
- Music never fully stops except by design. It has **states** that follow the script: intro bed → heavy bass under the burst and the rule-of-three → stripped, lighter bed under the evidence section → a groove with steady hi-hats under the "wider pattern" section → **a near-silent drop-out (~3 s) before the takeaway line** → return → the music carries a 3–4 s tail after the last word.
- No pop or click on caption entrances was found; text appears silently. Sounds on cuts are occasional (about a quarter of cuts), not on every cut. Do not add a whoosh to everything.
- A sound bite from the subject right after the hook, used as a punchline; a quote card later does the same job.
- Voice: fast and dry, 0.3–0.6 s between sentences. For his own recordings: cut silences to that range with ffmpeg, keep breaths.

## Pipeline for a new talking-head video
1. Transcribe (faster-whisper, word timestamps) → `films/<slug>/words.json`. Cut retakes and long silences.
2. Write the **word map**: a table of time · word(s) · rule number above · asset. Show it to him before sourcing.
3. Source assets into `imgs/<slug>/` (his own screenshots first; free-licence stock video/photos; public-domain archives). No copyrighted film/TV clips in anything he will publish; no generated images of real people.
4. Build in Remotion: shots array + `PhraseCaption` + `BreathCard` + `Highlighter` + `Grade`.
5. Score with states (see Sound) from the sampler, or time to a track he supplies.
6. Review: contact sheet at 2 fps with timestamps; check every caption is readable for ≥ 0.25 s, no shot > 1.5 s by accident, faces centred, burst lands on the statistic.
