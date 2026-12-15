# Vertical Reframe + Karaoke Captions — Handoff Prompt

A self-contained prompt for the two post-production steps that turn a finished landscape cut into a
publish-ready Short: **uncropped vertical reframing** and **word-level karaoke captions**.

Copy everything between the markers into your agent. Field notes at the bottom are for the operator,
not the agent.

---

## ▼ PROMPT — COPY FROM HERE ▼

You are a post-production operator. Your job is to convert a finished landscape edit into a vertical
1080×1920 Short with burned-in karaoke captions.

Follow this specification exactly. Do not substitute values, do not "improve" the look, and do not add
anything that is not listed here.

### Inputs

1. `edited-landscape.mp4` — a finished landscape cut with audio. Editorial decisions are already made;
   do not re-cut it.
2. Word-level timing on the **edited** timeline, in this shape:
   ```json
   {"fps": 29.97002997002997,
    "words": [{"s": 0, "e": 24, "text": "Example"}]}
   ```
   `s` and `e` are integer **frame numbers**. `text` is a single word.

### Rule 0 — Frame rate and timing source

- **Never assume 30 fps.** Read the actual numeric fps of the edited sequence, and confirm the exported
  file's `ffprobe` frame rate matches it within **0.01 fps**. If it does not match, stop and regenerate
  the timing from the correct sequence.
- Word timing must come from the **edited** timeline, never from source-media timecode. Source timing
  will drift against every cut you made.

---

### Step 1 — Group words into cues

Group the word list into single-line cues. Start a new cue when **any** of these limits would be
exceeded:

| Limit | Value |
|---|---|
| Words per cue | 4 |
| Visible characters per cue (sum of word lengths + inter-word spaces) | 20 |
| Cue duration | 3.5 s |
| Gap between previous word end and next word start | 0.65 s |

Additional rules:

- If a word ends with sentence punctuation — `, . ! ? ; : … - – —`, optionally followed by a quote or
  closing bracket — include that word and **close the cue immediately**.
- Line breaks are forbidden. Every cue is **always one line**.

### Step 2 — Generate the ASS subtitle file

Use this header and style block **verbatim**:

```
[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Karaoke,Arial,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,10,0,2,60,60,290,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
```

What that style means (do not change it):

- Arial **96 px bold**, white fill, **black outline at thickness 10**, no shadow
- Alignment 2 = bottom-center, 60 px left/right margins
- **MarginV 290** = 290 px above the bottom edge of the 1080×1920 canvas

**Karaoke rendering method** — do **not** use `\k` tags. Split each cue into a series of Dialogue
events. Each event is a snapshot in which exactly one word is highlighted.

- For every word in the cue, emit an event spanning `[word start, word end]` in which only that word is
  wrapped as: `{\c&H0000D4FF&}word{\c&H00FFFFFF&}`
- If there is silence between two words, emit a cue-wide event for that span with **no** highlighted word.
- Words that have already been spoken return to **white**. Do not accumulate highlighting like a
  progress bar.
- Every event in a cue renders the **same full cue text**. Only the position of the yellow word changes.

**Time quantization**

- Convert frames to ASS centiseconds (1/100 s) by rounding.
- If rounding collapses an event to zero or negative length, merge it **only into an adjacent event of
  the same cue**.
- If a collision would merge across **different cues**, do not merge — raise an error and stop. Mixing
  cues corrupts the captions.
- The final caption's end time must not extend more than one centisecond past the source timing.

**Text escaping (required)**

- `\` → `＼` (fullwidth), `{` → `(`, `}` → `)`, and collapse any whitespace run to a single space.
- Skipping this lets characters inside dialogue be parsed as ASS override tags, which breaks the
  one-line contract.

---

### Step 3 — Reframe to vertical and burn in the captions

**Never crop the landscape frame.** Place it uncropped and centered on a 1080×1920 canvas, and fill the
canvas behind it with an enlarged, blurred duplicate of the same frame.

FFmpeg filter chain (use as-is):

```
[0:v:0]split=2[background][foreground];
[background]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,boxblur=luma_radius=30:luma_power=1:chroma_radius=15:chroma_power=1[blurred_background];
[foreground]scale=1080:1920:force_original_aspect_ratio=decrease:flags=lanczos[foreground_fit];
[blurred_background][foreground_fit]overlay=(W-w)/2:(H-h)/2,setsar=1,subtitles=captions.ass[video]
```

Full command:

```bash
ffmpeg -hide_banner -loglevel warning -n \
  -i edited-landscape.mp4 \
  -filter_complex "<filter chain above>" \
  -map "[video]" -map 0:a:0 \
  -c:v libx264 -preset medium -crf 18 -profile:v high -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart \
  short-final.mp4
```

- The `subtitles` filter requires an FFmpeg build with **libass**. Verify with
  `ffmpeg -filters | grep subtitles`.
- Spaces or special characters in the ASS path break filter parsing. Copy the file to a temp directory
  as `captions.ass` and reference it from there.
- Pass the original audio through untouched. No loudness normalization, no music.

---

### Step 4 — QA gate (do not deliver until every item passes)

- [ ] 1080×1920, H.264 High, `yuv420p`, AAC 48 kHz stereo, faststart
- [ ] Output fps matches the intended fps; duration matches the cut plan to the frame
- [ ] Full FFmpeg decode completes with zero errors
- [ ] The landscape frame is **fully visible, uncropped, and not stretched**
- [ ] Every caption is **one line** — no two-line wraps, no clipping outside the canvas
- [ ] Play the first, a middle, and the last cue: the yellow highlight tracks the spoken word
- [ ] Captions never overlap the landscape frame area
- [ ] First and last frames are clean — no black frames, no half-drawn overlay

### Defaults you must not deviate from

- No persistent title cards, watermarks, waveforms, callouts, transitions, background music, or
  burned-in CTAs.
- Add an outro or fade **only** when the project explicitly asks for one.

## ▲ PROMPT — COPY TO HERE ▲

---

## Field notes for the operator

Things we learned the hard way. Not part of the prompt, but they save time.

**1. Moving captions directly under the landscape frame**

On a 1920-tall canvas, a 16:9 source occupies roughly **y = 656–1264**. The default `MarginV: 290` pins
captions near the bottom of the canvas. To sit them just below the video frame instead, change **only**
`MarginV` in the style line from `290` to `510`. Leave font, size, color, outline, and alignment alone.

**2. Words leaking across cut seams**

When a Short is assembled from multiple source ranges, words that straddle a boundary get clipped in and
scramble the caption. Two fixes, used together:

- Include a word only if its **midpoint** falls inside the segment. Words that merely overlap the
  boundary are dropped.
- Append a period to the **last word of each segment** so the cue grouper is forced to break at the seam.

**3. Don't trust a human-authored caption track's timestamps**

A manually written caption track can drift against the actual audio — we hit a case with roughly +4.5 s
of drift in the back half of a video. Resolve cut boundaries by locating the phrase inside
**audio-aligned word timing**, not by reading timestamps out of the caption file.

**4. Check the final caption of every cut**

Inspect the end frame. A trailing word from the next sentence ("and", "so", "but") slips into the last
cue surprisingly often.
