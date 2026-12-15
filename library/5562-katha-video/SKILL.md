---
name: katha-video
description: >-
  A pravachan clip turned into an animated story: characters act out the kahani,
  the speaker talks from a lip-synced corner badge, and Hindi captions follow
  every word. Rendered 9:16 with the speaker below the story.
---

# /katha-video

A pravachan clip turned into an animated story: the characters act out the
kahani, the speaker talks from a lip-synced corner badge, and Hindi captions
follow every word.

## When to use

Run this when you have a 60–90 second pravachan MP3 and want an animated
storytelling video in 9:16.

## Steps

1. **Separate vocals from background noise** with demucs if music or noise sits
   behind the voice.
2. **Transcribe in Devanagari** with whisper (large-v3), then stop and show the
   text so wrong words can be corrected.
3. **Force-align** the corrected text and make a mouth-open curve from the voice
   loudness.
4. **Plan 20–26 shots in 6–8 chapters** with Hindi titles, and show the shot
   list before writing any code.
5. **Draw the speaker with respect** (never comic) on a golden seat with a
   starry backdrop, plus the story's cast, in a flat Indian cartoon style.
6. **Add captions** — 3–5 word Hindi chunks with the spoken word in a marigold
   pill, a chapter chip top-left, and a 9:16 version with the speaker below the
   story.

## Render settings

- Output: MP4, AAC audio
- Resolution: 1080×1920 (9:16) at 30 fps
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