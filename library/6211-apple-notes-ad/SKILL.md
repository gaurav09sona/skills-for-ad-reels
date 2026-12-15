---
name: apple-notes-ad
description: Generate phone-UI typing-animation video ads styled as an Apple Notes note — pure self-contained HTML, no video-generation model needed, reliable and cheap. Use this whenever the user wants a video ad, HTML ad, typing animation, "notes app" mockup, product-launch teaser, app promo, social ad, TikTok/Reels/Shorts-style hook video, "note to self" style content, or any scroll-stopping vertical video built from typed text. Also trigger on requests like "make me an ad for my app/product", "create a typing video", "Apple Notes style video", "phone screen recording ad", "iOS mockup video", or "record this as an mp4". Produces a template.html the user copies per-campaign and edits only a CONFIG object, plus an optional Playwright-based MP4 recorder.
---

# Apple Notes Ad

Generate believable "typing into Apple Notes" video ads as a single self-contained HTML file. No video-generation model is involved — the whole ad is a deterministic, time-driven HTML/CSS/JS animation, which makes it free to iterate on and trivial to re-render pixel-identically.

The engine compiles a config (title, body lines, pacing) into a seeded, time-sorted event timeline, then renders any millisecond of it as a pure function of time — every keystroke, keyboard slide, and caret blink is computed from `t`, not from wall-clock CSS animation. That's what makes the output frame-perfect when exported to MP4.

## Workflow

1. **Read the CONFIG doc-comment** in `assets/template.html`. It is heavily commented and is the entire interface — everything else in the file is engine internals you should not need to touch.
2. **Copy the template** to a new campaign-named file (e.g. `campaigns/lunaria-launch.html`). Never edit `assets/template.html` in place — it's the ship-with-a-working-demo reference every future campaign is copied from.
3. **Edit only the `CONFIG` object** in the copy: `title`, `bodyLines`, `dateText`, `paceMultiplier`, `endHold`, `outro`, etc., using the user's actual ad copy. Leave everything below the `END CONFIG` marker alone.
4. **Estimate and report the duration** before showing the result:
   `total_chars × ~0.15s ÷ paceMultiplier + ~5.5s intro/outro overhead + punctuation/newline pauses`.
   State this estimate to the user in seconds — it's the fastest way for them to sanity-check pacing without watching the whole thing. (The exact figure is also available at runtime as `window.__duration` in milliseconds, if you need ground truth.)
5. **Offer next steps**: open the file directly in a browser to preview it (it autoplays), or run the recorder to export an `.mp4`:
   `node scripts/record.mjs --in <your-file>.html --out <name>.mp4`
   (requires `npm install`, `npx playwright install chromium`, and `ffmpeg` on PATH — mention this if the user hasn't set it up yet).

## paceMultiplier guidance

| Value | Feel | When to use |
|---|---|---|
| `0.75` | Relaxed, deliberate | Longer or emotionally-weighted copy |
| `1` | Realistic human typing | Default — most ads |
| `1.5` | Snappy | Product-launch teasers, feed ads |
| `2.5` | Fast-cut | Sub-15s social hooks |

## Ad copywriting tips to offer the user

- **Hook first.** `title` is the first thing on screen — it should be a scroll-stopper, not a label ("notes to self, 3:14am" beats "Product Update").
- **Short lines.** This reads like a text message, not a brochure. One idea per `bodyLines` entry; use `""` for a deliberate breath/blank line.
- **Aim for 15–30 seconds total.** Long enough to land the pitch, short enough to survive a feed scroll. Use the duration estimate from step 4 to trim.

## Why the constraints exist

- **Copy the template, never edit it in place** — so the shipped demo always stays a working reference, and multiple campaigns can be developed side by side without clobbering each other or diffing against unrelated edits.
- **Edit only `CONFIG`** — the renderer below it is a from-scratch timeline compiler + pure `render(t)` function; touching it risks breaking the frame-perfect determinism the MP4 recorder depends on (it works by pausing playback and calling `window.__seek(ms)` for every frame, not by recording real-time playback).
- **Report a duration estimate before rendering** — typing-animation length is easy to misjudge from copy alone (punctuation pauses, thinking pauses, and newlines all add real seconds), and a 45-second "quick ad" is a common, avoidable surprise.

## Files in this skill

- `assets/template.html` — the engine + a working example. Copy this per campaign.
- `examples/demo.html` — a second worked example (different product, punctuation-heavy copy) for reference.
- `scripts/record.mjs` — Playwright + ffmpeg MP4 recorder, CLI documented in `README.md`.
- `README.md` — full CONFIG reference table and setup instructions for recording.
