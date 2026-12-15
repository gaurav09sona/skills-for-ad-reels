---
name: subtitles
description: Place, time, break, and render subtitles so they survive the platform — anchoring and growth direction, safe-zone-aware bands, line breaking (including scripts without word spaces), reading speed, and script-correct rendering. Use whenever adding captions or subtitles to video, fixing captions that fall off screen or sit in the wrong place, converting a transcript into cues, or burning text into a clip.
---

# Subtitles

Captions are the part of an edit most often produced correctly and positioned wrongly.
This skill is about the positioning, because that is where the failures are.

Read `platform-safe-zones` for the UI bands this skill places captions inside.

## The four failures, and their real causes

Almost every broken subtitle is one of these. Diagnose before you adjust.

### 1. Text runs off the bottom of the screen

**Cause: the block is anchored at its top and grows downward.** A one-line cue at
`y = 1000` looks fine. The next cue wraps to two lines, grows *down* to 1130, and on a
platform whose UI starts at 1108 the second line is gone.

**Fix: anchor at the bottom and grow upward.** Fix the *baseline* of the last line, not
the top of the first. A two-line cue then extends into space you already reserved above,
which is empty scene, instead of into the UI band below, which is not.

```
WRONG                          RIGHT
y=1000 ┌──────────┐            y= 940 ┌──────────┐   ← grows up
       │ line 1   │                   │ line 1   │
       │ line 2   │  ← lost           │ line 2   │
y=1130 └──────────┘            y=1080 └──────────┘   ← anchor fixed here
       ▓▓ UI ▓▓▓▓▓                    ▓▓ UI ▓▓▓▓▓
```

### 2. Text is cut off at the sides

**Cause: `x` is being treated as a left edge while the text is centred, or the width
budget was never checked.** A centred cue at `x = 540` with an 800 px line runs 140→940 —
and on TikTok the right icon rail starts at x=840, so the tail of every long line sits
behind the share button.

**Fix: declare the band as a rectangle, not a point,** and wrap to the band's width. See
*The band*, below.

### 3. Subtitles sit somewhere that technically fits but reads badly

**Cause: placing them at the bottom of the *frame* instead of the bottom of the *safe
box*.** Frame-bottom is where the platform paints its caption, its music row, and its CTA.
Even when nothing covers them, captions pinned to the very bottom edge sit below where the
viewer is looking and force a long eye movement on every cue.

**Fix: bottom of the safe box.** On 9:16 that is y≈1080 — just below the centre of the
screen, where the eyes already are.

### 4. Captions jump position between cues

**Cause: the band is re-derived per cue from that cue's own height.** A one-line cue and a
two-line cue end up with different baselines, and the text hops.

**Fix: one fixed anchor for the whole video.** Reserve the band for the entire runtime,
including shots with no caption, so nothing else drifts into it.

## The band

Never think of a caption position as a point. It is a **rectangle** — `[x1, y1, x2, y2]` —
with the text bottom-anchored inside it and centred horizontally.

| Canvas | Band | Max lines | Notes |
|---|---|---|---|
| 1080 x 1920 (9:16 ad / rail-safe) | **x 240 → 840, y 900 → 1080** | 2 | centred on x=540, ~600 px usable |
| 1080 x 1920 (9:16 organic) | x 180 → 900, y 900 → 1080 | 2 | ~720 px usable |
| 1080 x 1350 (4:5) | x 100 → 980, y 1000 → 1150 | 2 | |
| 1080 x 1080 (1:1) | x 100 → 980, y 880 → 1010 | 2 | |
| 1920 x 1080 (16:9) | x 240 → 1680, y 880 → 1000 | 2 | clear of the player bar |

The band's **height must fit the maximum line count**, not the typical one:

```
band_height >= max_lines * font_size * line_height + 2 * padding
```

At 48 px, line-height 1.35, 10 px padding, 2 lines: `2 * 48 * 1.35 + 20 = 150 px`. A
180 px band (900→1080) holds it with room; a 100 px band does not, and the overflow goes
somewhere you did not choose.

**Reserve the band for the whole clip.** Move scene content up — on 9:16, to y 300 → 860 —
and keep the band free even on shots with no caption.

**When the band is not available**: on a TikTok ad with a 3–4 line caption the platform's
bottom band climbs to y=974 or y=906 and swallows it. Move subtitles to **y 620 → 800**
rather than shrinking them. Confirm the caption length before you fix the band.

## Type

| Property | Value at 1080 wide | Why |
|---|---|---|
| Font size | 48 px (44 minimum) | scale proportionally: `canvas_width / 22.5` |
| Weight | 600–700 | 400 disappears over footage |
| Line height | 1.35 | 1.0–1.2 collides on scripts with stacked marks |
| Lines | 2 maximum | a third line is a second cue |
| Colour | `#ffffff` | one accent colour for the word that carries the point, never a whole line |
| Backing | plate, `rgba(0,0,0,0.75)`, radius 16, padding 10px 24px | |

**A plate, not just a shadow.** Outline and drop-shadow alone fail over bright or busy
footage — white text over a white shirt is invisible whatever the shadow. A plate per
line (not one plate around the whole block) keeps ragged lines from looking boxed.

Font size scales with **canvas width**, not height. The same 48 px is right on 1080x1920
and 1080x1080, and becomes ~85 px on a 1920-wide canvas.

## Timing

### Get cue boundaries from the audio, not from a clock

```bash
ffmpeg -v info -i src.mp4 -af silencedetect=noise=-32dB:d=0.35 -f null - 2>&1 | grep silence_
```

Every cue starts and ends **in a pause**. A cue boundary mid-phrase makes the viewer
re-read.

### Limits

| Rule | Value |
|---|---|
| Minimum duration | 1.2 s (below this it reads as a flicker) |
| Maximum duration | ~7 s (longer should be split) |
| Reading speed | ≤ 20 characters/second for Latin; ≤ 12 for Thai, Chinese, Japanese |
| Gap between cues | ≥ 0.08 s, so consecutive cues visibly change |
| Lead/lag | start within ±0.15 s of the first syllable |

Reading speed is the check people skip. A 2-second cue with 60 Latin characters is
30 cps — nobody reads that. Split it or shorten the wording.

## Line breaking

Break on **meaning**, never on width alone. In order of preference: after a clause, after
a phrase, before a preposition or conjunction. Never split a proper noun, a number and its
unit, or an article from its noun.

```
GOOD                          BAD
This breaks for one reason.   This breaks for one reason. And it is
And it is not the one         not the one you think.
you think.
```

**Prefer bottom-heavy or roughly balanced lines** — a long first line over a two-word
second line looks broken.

### Scripts without word spaces

Thai, Lao, Khmer, Burmese, Chinese, and Japanese do not delimit words with spaces. A
width-based wrap will split a word in half, and character counting is not a substitute for
knowing where words end.

- Break at **phrase boundaries you can identify**, not at a character count.
- For Thai, `pythainlp`'s `word_tokenize` gives real word boundaries; ICU line-break rules
  work more broadly. Absent either, break where the speaker paused — the audio already
  told you.
- Character-per-line budgets are lower: **28–34 Thai characters** per line at 48 px in a
  600 px band, versus ~40 Latin.
- CJK: ~18–22 characters per line; never leave a closing bracket or a punctuation mark
  alone at the start of a line.

## Rendering

| Method | Use when | Do not use when |
|---|---|---|
| **PNG overlay per cue** | always safe; required for scripts with stacked marks; needed for plates, rounded corners, per-word colour | — |
| **Burned `.ass` via libass** | Latin-only, plain styling, many cues | any script with combining marks |
| **`drawtext`** | a single static Latin label | subtitles, ever |
| **Soft `.srt` / `.vtt` sidecar** | YouTube, players you control | TikTok/Reels/Shorts — most viewers never enable them |

**`drawtext` and libass misplace stacked marks.** Thai tone marks and vowels stack above
and below the consonant, Arabic and Devanagari reshape by context — only a real shaping
engine places them correctly. Rendering each cue as a transparent PNG through a browser
gets you correct shaping, real webfonts, plates, and rounded corners, and gives you an
image you can look at before encoding.

```bash
# one overlay per cue, chained
ffmpeg -y -v error -i base.mp4 \
 -loop 1 -framerate 30 -i cue_001.png \
 -loop 1 -framerate 30 -i cue_002.png \
 -filter_complex \
 "[0:v][1:v]overlay=0:0:enable='between(t,0.20,3.60)'[t1];\
  [t1][2:v]overlay=0:0:enable='between(t,3.90,7.40)'[v]" \
 -map "[v]" -map 0:a -c:v libx264 -crf 20 -c:a copy out.mp4
```

Render each cue PNG **at full canvas size** with the text already positioned inside the
band. Then `overlay=0:0` and the position is correct by construction — no coordinate maths
at composite time, which is where off-by-a-band errors are introduced.

`-loop 1 -framerate 30` on every still input is not optional: without it `overlay` buffers
the whole video waiting for frames that never arrive, and the process is killed.

## Burning in versus a sidecar file

Short-form vertical is watched muted, and viewers do not turn captions on. **Burn in for
TikTok, Reels, and Shorts.** For YouTube long-form, upload a corrected `.srt` as well —
soft captions are searchable, translatable, and accessible in a way burned pixels are not.
Delivering both is normal.

## Never burn an unchecked transcript

ASR reliably mangles product names, drops syllables, and invents plausible words. A wrong
word frozen into a video cannot be fixed without a re-render, and it is the kind of error
viewers screenshot.

1. Generate cues.
2. Write them out as `.srt`.
3. Mark anything you could not hear as `[unclear]` — **never guess**.
4. Have a human read it against the audio.
5. Only then burn in.

This is a hard sequence, not a recommendation. It is also why the plan format keeps cues
in a reviewable file rather than pushing them straight to a timeline.

## Verify

```bash
# rules: duration, reading speed, line count, overlap, gaps
python3 skills/subtitles/scripts/subtitle_check.py cues.srt --script thai

# layout: does the rendered block fit the platform's safe zone?
python3 skills/subtitles/scripts/subtitle_check.py cues.srt \
  --platform tiktok-ad --band 240,900,840,1080 --font-size 48

# then look at a real frame with a caption up
python3 skills/platform-safe-zones/scripts/safezone.py \
  overlay --platform tiktok-ad --input out.mp4 --at 5 --output check.png
```

**Check a frame that has a caption up, and check the longest cue.** A layout verified on a
one-line cue tells you nothing about the two-line one that breaks it.

## References

- `references/formats.md` — SRT, VTT, and ASS syntax and their traps
- `references/troubleshooting.md` — symptom → cause → fix
