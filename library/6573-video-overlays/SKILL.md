---
name: video-overlays
description: Use when the user has an already-edited or recorded video (talking-head, vlog, reel, promo) and wants motion-graphic elements added that match what's being said — "add a globe when I say world", word-synced stickers, location chips, logo pops, store badges, text stamps — or asks to make an existing video punchier/more viral with animated overlays while keeping the footage untouched.
---

# Video Overlays (word-synced motion elements)

## Overview

Layer word-synced animated graphics over an existing video without changing the
footage: transcribe → map what's already on screen → design overlay moments on
exact word timestamps → build a HyperFrames composition using the ONE
architecture that actually renders → verify pixels in the rendered MP4.

**Core principle: snapshots and previews lie; only frames extracted from the
rendered MP4 prove the overlays exist.** The obvious root-timeline composition
pattern renders opacity but SILENTLY DROPS all transform tweens (x / scale /
rotation) on hyperframes ≥0.8.x. Overlays that pop, slide, or spin will look
perfect in `snapshot` and vanish in `render` unless you use the
sub-composition architecture below.

## Prerequisites

- Node ≥ 22 on PATH (`node -v` first; hyperframes refuses older)
- `ffmpeg` / `ffprobe`
- HyperFrames CLI (used via `npx hyperframes@latest`; transcription downloads
  a whisper model on first run)
- GSAP: `npm i gsap` then copy `node_modules/gsap/dist/gsap.min.js` into the
  project's `public/vendor/`

## When to Use

- "Add elements that match what I'm saying" / "add a globe when I say world"
- "Make this video I edited more viral / dynamic / animated"
- Sticker chips, brand lockups, store badges, kinetic stamps over real footage
- NOT plain subtitles, NOT building a video from scratch, NOT cutting or
  retiming footage

## Workflow

1. **Watch the video first.** Use a video-understanding tool if one is
   available; otherwise probe with `ffmpeg -ss <t> -frames:v 1` at 1s steps
   and LOOK at the frames. Map with timestamps: burned-in caption zone,
   existing panels/inserts, transitions (whip-pans), end cards, where the
   speaker's face and hands travel. Overlays must dodge all of it; never
   cover an existing end card.
2. **Transcribe word-level.** In a fresh work dir:
   `ffprobe` metadata → `ffmpeg -vn` audio.mp3 →
   `npx hyperframes transcribe audio.mp3 -d . --json --model small.en`
   → flat word array with start/end. Clamp everything to media duration.
   Distrust evenly-spaced word times spanning a silent stretch — whisper
   interpolates across silence; check burned-in captions or frames instead.
3. **Design 4–7 overlay moments** keyed to exact word starts. One dominant
   element at a time. Pull palette/typography from the video's own end card
   or the brand so overlays feel native (sample real pixels:
   `ffmpeg -i endcard.png -vf crop=1:1:X:Y -f rawvideo -pix_fmt rgb24 - | xxd -p`).
   Apple emoji (🔥 🧊 ✈️ 😭) render fine in headless renders on macOS — use
   them over hand-drawn SVG. Never put unverifiable claims (user counts,
   stats) on screen. Nice-to-haves: quick punch-in zooms (scale on the video
   wrapper) on the brand name and CTA words; re-bump an element when the
   speaker repeats the line.
4. **Build with the sub-composition architecture** — read `templates.md` in
   this skill directory and copy its two skeletons exactly:
   - `public/index.html`: video wrapper + separate `<audio>` (same src, keeps
     voice), an EMPTY root timeline keyed to the stage's composition id, and a
     scene mount `data-composition-src="compositions/overlays.html"`.
   - `public/compositions/overlays.html`: ONE `<template>` containing style
     (with base64 @font-face), `#root` with `data-composition-id` +
     `data-width`/`data-height`, the timed `.clip` card hosts, **and BOTH
     `<script>` tags (gsap loader + timeline) INSIDE the `<template>`** —
     scripts after `</template>` are never executed (silent total failure).
   - Re-encode the source with dense keyframes
     (`-g <fps> -keyint_min <fps>`, scale to canvas) or seeks freeze.
   - Keep the timeline in a small template file + regen script so revisions
     are edits, not rebuilds (base64 fonts make the generated file unwieldy).
5. **Verify — every gate, in order:**
   1. `npx hyperframes check public` → 0 errors (fix `gsap_exit_missing_hard_kill`
      by adding `tl.set(..., {opacity:0}, t)` after exits).
   2. `npx hyperframes keyframes public --runtime gsap --json` → zero
      `__unresolved__` targets. Any unresolved = a helper function, loop, or
      concatenated selector; unroll to literal calls.
   3. `npx hyperframes snapshot public --at <t1,t2,...> --no-end` at every
      overlay moment; READ the contact sheet.
   4. Short test render first (sed every `data-duration` down to ~5s),
      extract frames with ffmpeg, LOOK. Then full render.
   5. From the final MP4: extract a frame per overlay moment + the end card,
      LOOK at all of them, and `ffprobe` the audio stream exists.
6. **Deliver** the MP4; keep the work dir for revisions.

## Trap Table (each one cost real debugging time)

| Trap | Symptom | Fix |
|---|---|---|
| Timeline in root index.html | snapshot fine; render shows opacity fades but no pops/slides/spins | All animation lives in a sub-composition |
| `<script>` outside `</template>` in sub-comp | Nothing animates anywhere, even snapshots | Scripts go INSIDE the template |
| Helper fns / loops / string-built selectors in timeline | `keyframes --json` shows `__unresolved__`; render ignores those tweens | Fully literal `tl.to('#id', {...}, 1.2333)` calls only |
| `getTotalLength()` for draw-path | Unresolvable at static-analysis time | Precompute path length (numeric bezier sampling) and hardcode `strokeDasharray` |
| CSS `transform:` on a GSAP-animated element | Offset clobbered on first tween | Position with left/top; transforms belong to GSAP (`gsap.set` for static rotation) |
| Sub-comp missing own `@font-face` | `font_family_without_font_face` lint error | Base64-embed the woff2 in the template's style |
| Sub-comp .html at public root | `multiple_root_compositions` error | Put it in `compositions/` |
| id starting with a digit | SyntaxError silently kills timeline | Letter-prefixed ids |
| `._*` AppleDouble files (external/exFAT volumes) | Broken builds/renders | `find . -name '._*' -delete` before check/render |
| Whisper word times spread evenly across silence | Overlays land seconds off | Key those beats to burned-in captions / frames instead |
| Trusting snapshots as final proof | Shipped MP4 missing overlays | Extract and view frames from the rendered MP4 |

## Red Flags — STOP

- "Check passed, so it rendered correctly" → check doesn't see dropped tweens. Extract MP4 frames.
- "Snapshot showed it, skip the test render" → snapshot uses the live page; render uses static analysis. Test render.
- "I'll write the timeline with a loop to save tokens" → that's the `__unresolved__` trap.
