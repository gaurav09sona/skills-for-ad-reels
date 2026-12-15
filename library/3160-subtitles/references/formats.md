# Subtitle Formats

## SRT

```
1
00:00:00,200 --> 00:00:03,600
This breaks for one reason.

2
00:00:03,900 --> 00:00:07,400
And it is not the one
you think.
```

- Index starts at 1 and increments. Some parsers tolerate gaps; do not rely on it.
- Timecode is `HH:MM:SS,mmm` — **a comma**, not a period. A period is the most common
  reason a file silently fails to load.
- Blank line between blocks; no blank line inside one.
- Line break inside a cue is a literal newline.
- No styling. Bold/italic via `<b>`/`<i>` is a widely-supported extension, not the spec.
- Encode as **UTF-8 without a BOM**. A BOM breaks the first cue's index in several
  parsers.
- Cues must be in chronological order and must not overlap.

## WebVTT

```
WEBVTT

00:00:00.200 --> 00:00:03.600 line:85% align:center
This breaks for one reason.
```

- `WEBVTT` header is required, followed by a blank line.
- Timecode uses **a period**, not a comma — the opposite of SRT. Hours are optional.
- Cue settings after the timecode: `line:` (vertical position, % or line number),
  `position:` (horizontal), `align:`, `size:`.
- `line:85%` is the usual way to lift captions off the bottom edge in a player you do not
  otherwise control — but it is a *player* hint. It does nothing for burned-in text and
  nothing on platforms that re-render captions their own way.
- Supports styling via `::cue` CSS and `<c.classname>` spans.

## ASS / SSA

Used by libass for burned-in styling. Powerful, and the wrong tool for any script with
combining marks.

```
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,BackColour,Bold,Alignment,MarginL,MarginR,MarginV
Style: Def,Noto Sans,48,&H00FFFFFF,&H80000000,1,2,240,240,120

[Events]
Format: Layer,Start,End,Style,Text
Dialogue: 0,0:00:00.20,0:00:03.60,Def,,This breaks for one reason.
```

- `Alignment` uses numpad positions: **2 = bottom centre**, 5 = middle centre, 8 = top
  centre.
- `MarginV` is the distance from the bottom edge for bottom alignments — this is the
  knob that lifts captions out of the platform UI band.
- Colours are `&HAABBGGRR` — **BGR order with alpha first**, and alpha is inverted
  (`00` = opaque). Getting this backwards is the classic ASS bug.
- Timecodes are `H:MM:SS.cc` — centiseconds, one digit for hours.
- `ScriptInfo` must declare `PlayResX`/`PlayResY` matching your canvas, or every margin
  and font size is scaled by an amount you did not intend.

## Which to use

| Destination | Format |
|---|---|
| Burned into TikTok / Reels / Shorts | PNG overlays (not a subtitle format at all) |
| YouTube long-form upload | SRT sidecar, plus burned-in if the video is also cut for vertical |
| A web player you control | WebVTT |
| Burned-in, Latin-only, plain styling | ASS via libass |

## Converting

```bash
# SRT -> ASS (then edit the style block; check PlayResX/Y and MarginV)
ffmpeg -i cues.srt cues.ass

# Burn an ASS in - Latin only, and set the canvas so margins mean what you think
ffmpeg -i in.mp4 -vf "ass=cues.ass" -c:a copy out.mp4

# Attach a soft SRT track (not burned; viewers must enable it)
ffmpeg -i in.mp4 -i cues.srt -c copy -c:s mov_text out.mp4
```

## Shifting and re-timing

Cue times from one cut never transfer to another. To offset a whole file:

```bash
ffmpeg -itsoffset 2.5 -i cues.srt -c copy shifted.srt
```

For a re-cut, re-derive the cues from the new timeline's pauses. Offsets compound after
the first trim, and a file that is 0.3 s out at the start is 3 s out by the end.
