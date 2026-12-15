# Locked Short Format

Use this document as the rendering contract. It records the format approved from the final Four Heavenly Kings video. Voiceover topic, footage, chapter labels, colors, and shot timing may change; geometry does not change unless the user explicitly asks for a new format.

## Composition contract

- Canvas: `1080x1920`, portrait `9:16`, constant `60 fps`.
- Deliverable: progressive H.264 video with AAC audio. Follow the color and codec requirements in `qc-gates.md`.
- The voiceover is the master clock. Do not time-stretch, rewrite, reorder, or semantically alter it.
- Use two independent timelines:
  - **Visual cut map:** exact source clip, in/out, focus, zoom, and spoken requirement for every shot.
  - **Formatting map:** header title, topic tag, context tag, chapter index, and other UI changes.
- A formatting boundary must never create an accidental footage cut.

## Pixel-locked geometry

### Main gameplay screen

- Exact rectangle: `x=0`, `y=656`, `width=1080`, `height=608`; its bottom edge is `y=1264`.
- The foreground clip covers this rectangle edge-to-edge. No bars, gaps, rounded mask, floating frame, or side margin.
- Put **nothing over this rectangle**: no captions, labels, logos, progress bars, particles, flashes, borders, or decorative elements. The footage must remain completely unobstructed.
- Crop with a uniform scale, then position from the shot's `focusX` and `focusY`. Do not stretch footage.
- Review the first and last frame of every cut. A subject, named weapon, transformation, or impact cannot be cropped out merely to improve composition.

### Header

- Header content box: `left=82`, `top=294`, `width=770`, `height=92`.
- Brand row contains the channel wordmark (`BRAND` in the template), the current topic label, and the chapter index.
- Chapter title sits within the same header system. Use Impact or Arial Black (or a metrically verified equivalent), normally `35–41 px`, and reduce only enough to prevent wrapping or clipping.
- Keep the header concise. Never let it enter the main gameplay screen.

### Captions

- Caption container uses `AbsoluteFill`, `display:flex`, `justify-content:flex-end`, and padding `0 56px 300px`. The bottom inset was raised from `176` to `300` so the plate clears the Shorts action rail and title chrome on a real phone; `CaptionTrack.tsx` exports it as `CAPTION_BOTTOM` and the progress rail follows at `CAPTION_BOTTOM - 62`.
- Caption block maximum width: `930 px`.
- The context tag is **off** for this channel - the approved layout is the clean one. Do not reintroduce it.
- Caption plate: minimum height `112 px`, padding `18px 20px 20px`, border radius `10 px`.
- Base caption size: `58 px`; shrink to `51 px` and then `46 px` only for longer chunks. Never squeeze, horizontally scale, or overflow text.
- Caption page window: approximately `1050 ms`, normally `5–7 words` maximum. Break on meaning and breath, not a fixed word count.
- Inactive words are off-white. The currently spoken word uses a gold/yellow box with black text and a restrained scale/pop. A single important inactive power word may be gold; do not turn every word into emphasis.
- Captions remain below the gameplay screen. Never move them onto the footage to solve a line-break problem.

### Progress rail

- Rides directly under the caption plate at `bottom = CAPTION_BOTTOM - 62`,
  `left=75`, `right=75`, `height=5`. It is deliberately not on the canvas floor:
  down there the Shorts/Reels chrome covers it completely.
- Keep it subtle and beneath captions. It may show elapsed duration but must not compete with the spoken content.

## Layer and image treatment

Use the currently active shot twice:

1. A full-canvas blurred, graded background.
2. A sharp foreground crop inside the fixed gameplay rectangle.

The accepted precomposition treatment is:

- Background working crop: cover a `270x480` frame using the shot focus, apply `boxblur` radius `18` / power `2`, then grade approximately `brightness=-0.42`, `contrast=1.08`, `saturation=1.20`, and scale to `1080x1920`.
- Add a black overlay at approximately `38%` opacity from `y=0` through `y=656`.
- Add a black overlay at approximately `52%` opacity from `y=1264` through `y=1920`.
- Foreground: uniformly scale and focus-crop to `1080x608`, then grade approximately `contrast=1.10`, `brightness=0.015`, `saturation=1.10`.
- Precompose the visual background/foreground timeline with a full FFmpeg build before the final Remotion render. Cache it with a hash of source fingerprints, visual-map values, focus, zoom, and treatment settings.

These grade values are the approved baseline, not permission to crush detail. If a source is already extremely dark or saturated, make the smallest per-source correction needed and record it in the visual map.

## Zoom and watermark rules

- Default to the smallest zoom that clears the source's own overlays, measured
  per source class rather than guessed globally. Clean cutscene captures land near
  `1.16`; HUD-heavy gameplay from some uploaders needs up to `1.50`. The approved
  working range for this channel is `1.15-1.55`.
- Measure first: pull a full-resolution frame per source class, mark 80/84/88 %
  gridlines, and record where the health bar, skill icons, in-game subtitles and
  uploader OSD actually sit. Then choose the minimum zoom that puts all of them
  outside the window while keeping the required action.
- Beyond `1.55`, find a cleaner authorized source instead. Do not hide an
  ownership mark to disguise unlicensed reuse.
- Cropping a watermark does not create usage rights. Source authorization and visual cleanliness are separate gates.
- Verify zoom on evidence frames; never apply a global zoom blindly.

## Delivery order

Two masters ship from every run, in this order:

1. `out/final.mp4` - voiceover only. Handed to the user as soon as it passes QC.
2. `out/final_v2_music.mp4` - same picture, plus the frame-0 bass hit with its
   synced canvas punch (`1.07 -> 1.0` over 13 frames, exposure `1.55 -> 1.0`),
   the trimmed SFX opener, and the score bed at `22 %` with a `0.8 s` fade-in and
   a `2 s` fade-out.

The punch is drawn only when a bass path is configured, so the voice-only master
never shows an unexplained flash. Neither file is ever overwritten on a rerun.

## Audio treatment

- Voiceover remains dominant and semantically unchanged.
- Do not add arbitrary whooshes, hits, risers, or UI sounds.
- An optional user-provided or otherwise authorized bass hit may be used only on a verified clash, reveal, transformation, or impact. Align it to the visible event and duck it below speech.
- Music is optional and must be authorized, unobtrusive, and mixed beneath the voice. A clean voiceover-only mix is preferable to an unlicensed or distracting score.

## Platform overlays

The pixel positions above are locked because they passed the approved format review. Platform UI overlays are nevertheless dynamic: they vary by app, device, account, and release.

Use current official guidance as the starting point: [YouTube Shorts visual guides](https://support.google.com/youtube/answer/16215842), [YouTube Shorts upload tips](https://support.google.com/youtube/answer/12921536), and [Meta Reels ad creative guidance](https://www.facebook.com/business/ads/facebook-instagram-reels-ads). Verify the actual organic preview/editor UI as well; an advertising safe-zone diagram is not a universal organic-Shorts rectangle.

- Do not invent or hardcode a guessed “universal safe-zone rectangle.”
- Before delivery, compare first, middle, payoff, and final frames against the current YouTube Shorts and Instagram Reels editing/preview guides; include TikTok when it is a requested target.
- Check that header, context tag, captions, progress rail, named subject, weapon, and payoff remain readable with current controls visible.
- If a current platform control creates a collision, document it and make the smallest template-level adjustment. Do not shift individual shots inconsistently.

## Prohibited regressions

- No overlay inside the gameplay rectangle.
- No top-centered or mid-screen captions.
- No text-only opening frame.
- No per-shot format drift.
- No substitution of a similar character, weapon, transformation, or attack for the one being spoken.
- No footage decisions inherited from another agent or competing edit unless the user explicitly requests comparison or reuse.
