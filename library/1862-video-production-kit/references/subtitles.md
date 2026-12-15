# Subtitles workflow

How to source, translate, and burn subtitles into a clip. Covers the case where archive footage is in a different language from the documentary's narration — the viewer needs to know what the original narrator is saying, but no human-made captions exist for the source video.

## When subtitles apply

`script.md`'s **Subtitle** sub-bullet (see [cue-format.md](cue-format.md#captions-and-subtitles)) covers single on-screen lines burned into one sub-clip. Use the per-cue inline form for short subtitles — a quote, a piece of dialogue, a source credit — that don't need timeline-level orchestration.

This doc covers the **multi-cue case**: when you've got many subtitle lines spanning several sub-clips, want bilingual rendering (e.g., English original + Chinese translation stacked), or are translating from an external source like YouTube auto-captions. The artifact is an SRT file; the recipe is `srt_burn.sh`.

## Sourcing the original narration text

For archive footage on YouTube, prefer YouTube's auto-captions over manually transcribing yourself — they're already aligned to the audio, free, and accurate for clear narration. Pull them with `yt_caption_fetch.sh`:

```sh
yt_caption_fetch.sh "https://www.youtube.com/watch?v=ID" \
  assets/subtitles/_source/youtube_VIDEOID_en-orig.srt
```

The default language code `en-orig` requests YouTube's "original audio language" auto-track. List what's available for a video with `yt-dlp --list-subs URL`.

**Always keep the upstream file under `assets/subtitles/_source/`** with the video ID in the filename. The translation step is lossy; preserving the source means a year from now you can re-verify what the translation was based on.

## Per-segment vs master SRT

The kit's convention is to pair an SRT 1:1 with the video segment it overlays:

```
assets/video/clip02_PH_seg1_0016-0104.mp4
assets/subtitles/clip02_PH_seg1_0016-0104.srt   ← timestamps relative to the segment's t=0
```

Per-segment SRTs:

- Are independently playable in any media player against their matching segment
- Have timestamps that start at `00:00:00,000` (i.e., relative to the segment, not the compiled clip)
- Make translation review easier — you read alongside the actual segment

For burning into a multi-segment compiled video, build a **master SRT** in the compiled timeline by offsetting each per-segment SRT by that segment's start in the compiled video. A short Python step covers it:

```python
SEGMENTS = [
  ("seg1.srt", 0),         # seg1 starts at t=0 in compiled
  ("seg2.srt", 48014),     # seg2 starts at t=48.014s (= seg1's duration)
  ("seg3.srt", 67033),
]
# parse each, add offset to start/end, write a master SRT
```

The master SRT is a build artifact — don't commit it. The per-segment SRTs are the source of truth.

## Bilingual SRT format

SRT natively supports multi-line cues. To render English original + Chinese translation stacked, just put both on separate lines under one cue:

```srt
4
00:00:19,000 --> 00:00:23,500
on Pearl Harbor — America's mid-Pacific Naval bastion.
目标是珍珠港——美国在太平洋中部的海军要塞
```

`srt_burn.sh` wraps each line independently and stacks them. No special syntax needed — the lines are simply separated by `\n` inside the cue text.

For translation work the per-segment SRTs above are bilingual by default (English on line 1, Chinese on line 2) — the upstream `_source/` file stays English-only.

## Burning into a clip

Two recipes:

- **`subtitle_burn.sh INPUT OUTPUT START END TEXT [POSITION] [FONT_SIZE]`** — one cue per invocation. Use for one-off subtitle inserts mentioned inline in `script.md` (e.g. "Subtitle (bottom, last 6s, font 36): 「…」"). Each invocation re-encodes; chaining N calls is reliable but slow.
- **`srt_burn.sh INPUT_VIDEO INPUT_SRT OUTPUT [POSITION] [FONT_SIZE]`** — burns every cue from an SRT in a single re-encode. Pre-renders one PNG plate per cue via Pillow, composites them all with per-cue fade-in/fade-out for smooth edges. Much faster (≈ 10× for 14 cues at 1080p).

Pick `srt_burn.sh` whenever there's an SRT file to burn. Pick `subtitle_burn.sh` only when the lines come from `script.md` directly.

Both default to `Songti.ttc` (macOS) for the font; override with `SUBTITLE_FONT=/path/to/font.ttc`.

## Why not the `subtitles=` filter

ffmpeg's `subtitles` filter (and the related `ass` filter) calls into libass and fontconfig. Two problems on macOS:

- Homebrew's default ffmpeg ships **without** the `subtitles` filter. `ffmpeg -filters | grep subtitles` returns nothing.
- Even with a libass build, fontconfig on macOS doesn't auto-resolve CJK font names like "Songti SC" — you'd have to point libass at a fonts directory.

The kit's PIL → PNG → overlay path avoids both. The cost is a single re-encode (which `srt_burn.sh` minimizes), and you get exact control over the text plate (background opacity, padding, wrapping).

## Workflow summary

```
1) yt_caption_fetch.sh URL assets/subtitles/_source/upstream.srt
2) translate each cue: write assets/subtitles/<segment-name>.srt with
   English on line 1, target language on line 2, timestamps relative to segment
3) [if compiled video] build a master SRT by offsetting each per-segment
   SRT into the compiled timeline (small Python step in build_clip.sh)
4) srt_burn.sh compiled.mp4 master.srt with_subs.mp4
```

## Style conventions

- **Font size 40** is the sweet spot for bilingual cues at 1080p — slightly smaller than the single-line subtitle default (48) because two stacked lines need more headroom.
- **Position `bottom`** is the convention for narration translation. Use `top` only if the bottom is occupied by a footnote caption.
- **Keep each language line under ~70 chars** — anything longer wraps to 3+ visual lines and overpowers the frame.
- **Avoid period-inappropriate language**. Newsreel English may use slurs ("Japs", "Nips") that you'd soften in a modern narration; the subtitle keeps the original word so the historical record is honest. Document the choice in the source SRT's header comment.
