# ffmpeg text rendering — `drawtext` vs PIL + `overlay`

This kit renders captions by drawing text into a transparent PNG with Pillow, then compositing it onto the video with ffmpeg's `overlay` filter. This note explains why — and when the decision should be revisited.

## The `drawtext` dependency stack

ffmpeg's `drawtext` filter is a shell over three external libraries. If your ffmpeg was built without any of them, behavior degrades silently or the filter doesn't compile in at all.

| Library | Job | Missing means |
|---|---|---|
| **libfreetype** | Rasterizes glyph outlines from `.ttf`/`.otf`/`.ttc` into bitmaps. | `drawtext` is unavailable. |
| **libharfbuzz** | Text shaping — picks the correct glyph for each character given script/language; handles ligatures, kerning, contextual forms. | Latin mostly works. CJK / Arabic / Indic break: wrong glyph variants, no ligatures, poor kerning. |
| **libfontconfig** | Font discovery by name (`font='PingFang SC'` instead of `fontfile=/abs/path.ttc`). | You hardcode absolute font paths everywhere. |

A separate filter — `subtitles` — pulls in **libass** for `.srt`/`.ass` subtitle-file rendering. libass adds its own state machine on top of freetype + harfbuzz + fontconfig.

## Detect what your ffmpeg has

```sh
ffmpeg -hide_banner -filters | grep -E 'drawtext|subtitles|^ ass'
```

Empty output for a filter = not built in. Homebrew's default ffmpeg bottle usually ships all three of freetype/harfbuzz/fontconfig (and libass); older or pinned builds may not.

## What `drawtext` would buy you

A single ffmpeg command per shot instead of PIL + overlay:

```sh
ffmpeg -y -loop 1 -framerate 30 -i photo.jpg -filter_complex \
  "scale=8000:-2:flags=lanczos,crop=8000:4500:0:0,
   zoompan=z='1+0.15*on/150':x=0:y=0:d=150:s=1920x1080:fps=30,
   drawtext=fontfile='/System/Library/Fonts/Supplemental/Songti.ttc':
     text='1920 · 法国 · 勤工俭学留法学生':
     fontsize=56:fontcolor=white:
     x=(w-text_w)/2:y=h-text_h-106:
     box=1:boxcolor=black@0.55:boxborderw=24:
     alpha='if(lt(t,0.3),0,if(lt(t,0.8),(t-0.3)/0.5,1))'" \
  -c:v libx264 -pix_fmt yuv420p -crf 18 -t 5 out.mp4
```

The `alpha='if(...)'` gives the fade-in inline — no Python, no temp PNG, one command.

## Why this kit uses PIL + `overlay` anyway

Pillow renders via FreeType internally — the same engine `drawtext` would use. For a single-line lower-third in Songti, the visual output is **indistinguishable** from a properly built `drawtext`+harfbuzz pipeline. And PIL gives us things `drawtext` cannot:

- multi-line wrap with proper line breaks
- mixed-script layout (CJK + Latin + emoji) with font fallback
- plates with logos, rules, or background images — not just rectangles
- PNG caching — render once, overlay across N clips
- trivial extension to two-line captions, signatures, attributions

Dependency profile:

- `pip install Pillow` ships its own FreeType + HarfBuzz inside the wheel — no system-library assumptions
- works identically on macOS / Linux / Windows
- the kit doesn't depend on which ffmpeg variant is installed

`drawtext`'s real advantages — single command, per-frame `alpha=` expressions, no Python — don't translate to value for our use case. Our captions are static lower-thirds, not animated motion graphics.

## When to revisit

If a future recipe needs **timed subtitles** — captions that change over time across one longer video, e.g. burned-in narration — the right answer is *not* to stretch `drawtext`. It is:

1. `brew reinstall ffmpeg` (picks up freetype + harfbuzz + libass on the standard bottle).
2. A new recipe — likely `subtitle_burn.sh` — that takes an `.srt` or `.ass` file and runs through ffmpeg's `subtitles` filter (libass).

At that point libass earns its keep. Chaining per-time-range `drawtext` filters in a single filtergraph becomes unreadable past ~3 caption changes.

## Quick reference

| Need | Tool |
|---|---|
| Static caption on one clip | `caption_overlay.sh` (PIL + overlay) ← this kit |
| Multi-line caption, mixed scripts, logo plate | extend `caption_overlay.sh` — PIL handles it |
| Per-frame text animation (typewriter, stagger, motion titles) | not in this kit — use Remotion or a motion-graphics tool |
| Timed subtitle track over a long video | rebuild ffmpeg, add `subtitle_burn.sh` (planned) |
