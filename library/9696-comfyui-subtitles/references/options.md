# Options and tuning

## Whisper sizing vs. speed

| `--model` | Speed | Accuracy | Use when |
|---|---|---|---|
| `tiny` | fastest | ok on clean narration | rough timing drafts |
| `base` | fast | fine on clear speech | quick caption drafts |
| `small` (default) | medium | good across accents/music | standard delivery |
| `medium` | slow | best | noisy audio, heavy accents |

`--compute_type int8` is the default (CPU-friendly). With an NVIDIA GPU you may
pass `--compute_type float16` for more accurate word boundaries.

## Caption shape

- `--max-words 3` / `--max-chars 15` (defaults) keep captions to one readable
  line. Raise for a calmer pace: `--max-words 5 --max-chars 30`.
- `--max-gap 0.6` bridges a short silence inside a phrase so a caption is not
  split mid-thought.

## Looks

**`clean`** (burn_caps_clean.sh) — slim white ALL-CAPS, thin black outline +
soft shadow, bottom ~12% of frame, no box. Parameters: `--fontsize 13`,
`--marginv 34`, `--outline 2`, `--shadow 1` (fractions of a 384x288 subtitle
grid; do not set `--marginv` ≥ 90 or captions park mid-frame).

**`bold`** (subtitle_paper_burn.py) — ALL-CAPS white with a thick black stroke,
no plate, ONE fitted font size for the whole video, max 2 balanced lines,
bottom-anchored inside platform safe zones (portrait: bottom 16.7% H, sides 11%
W; landscape: bottom 17% H, sides 7.5%). Flags: `--stroke`, `--bottom-frac`.
Long captions auto-wrap into two balanced lines and the font shrinks rather
than spilling past the safe width.

**`paper`** (subtitle_paper_burn.py) — torn cream paper scrap with deckled
edges, fiber grain, soft shadow, dark handwritten text. Falls back to a system
handwriting-ish face when the bundled font is absent and warns once.

Both Pillow looks accept `--font /path/to/font.ttf` and `--fontsize` when the
default fit is not what the user wants.

## Checking the result

- The subbed file is on disk; inspect it directly with a media player command
  or extract frames with `ffmpeg -ss <t> -i clip_subbed.mp4 -frames:v 1
  frame.png` and view the PNG.
- Verify the first and last caption timestamps against the audio before
  delivery; state the total caption count and the look used.
