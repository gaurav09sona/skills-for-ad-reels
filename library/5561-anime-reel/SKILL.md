---
name: anime-reel
description: >-
  Build a Zero Se Freelance-style anime episode: original characters drawn in
  code, lip-synced to voice lines, anime tricks (speed lines, impact frames,
  screen shake, chibi reactions), captions in speaker colours, and sound effects
  on hits. Rendered 9:16 for reels plus a 16:9 copy for YouTube.
---

# /anime-reel

An anime-style episode with original characters drawn in code and lip-synced to
your voice lines, like the Zero Se Freelance series.

## When to use

Run this when you have a script and one voice MP3 per line, and you want a
fully animated anime episode in reel format (9:16) plus a YouTube copy (16:9).

## Steps

1. **Read the script and split it into shots** — identify who speaks, where it
   happens, and the camera move for every shot.
2. **Draw each character in anime style** — big eyes, thick clean outlines, flat
   colours with one shade. Save a character sheet so they look identical in
   every shot.
3. **Force-align every voice line** with torchaudio MMS_FA, then open and close
   each mouth with the loudness of that character's voice. Add blinks and small
   idle motion.
4. **Add anime tricks on key lines** — speed lines, impact frames, screen shake
   and chibi reactions.
5. **Add 2–3 word captions** with the spoken word in the speaker's colour, plus
   sound effects on the hits. No background music unless asked.
6. **Render** 9:16 for reels and a 16:9 copy for YouTube.

## Render settings

- Output: MP4, AAC audio
- Primary: 1080×1920 (9:16) at 30 fps
- Secondary: 1920×1080 (16:9) at 30 fps
- WhatsApp copy: 720p, under 20 MB

## Every time it runs

- Draw everything in code (an HTML canvas rendered frame by frame in headless
  Chrome, encoded with ffmpeg). No stock footage or image generators.
- Time every word with forced alignment (torchaudio MMS_FA). Never guess
  timings.
- Show a contact sheet of stills before the full render, and ask before
  overwriting files.
- Render the MP4 with the original audio, plus a 720p copy under 20 MB for
  WhatsApp.

## The gate

Nothing here publishes. This skill writes and you publish. Every output ends in
a block the user copies, and the last line of every run is the question:
**ship it, or change it?**