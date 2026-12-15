# Conform and delivery rules

## Frame arithmetic

Use integer frames and half-open intervals. Convert a boundary `F` to seconds only as `F × fps.den / fps.num`.
Keep source trim separate from the timeline interval and retain exact rational calculations.

For shot `i`, let `D_i` be visible duration and `O_i` its incoming overlap:

```text
S_0 = 0; O_0 = 0
E_i = S_i + D_i
S_i = E_(i-1) - O_i, for i > 0
total_frames = E_last = sum(D_i) - sum(O_i)
```

Example at 24 fps:

| Shot | Duration | Incoming overlap | Start | Exclusive end |
|---|---:|---:|---:|---:|
| SQ001_SC001_SH001 | 120 | 0 | 0 | 120 |
| SQ001_SC001_SH002 | 144 | 24 | 96 | 240 |
| SQ001_SC001_SH003 | 96 | 12 | 228 | 324 |

The complete timeline lasts 324 frames, or 13.5 seconds. Transition starts are frame 96 and frame 228.
Do not subtract the overlap from a selected clip's source range a second time.
If the second shot uses `source_in_frame = 12`, its visible source interval is `[12,156)`.
With 12-frame handles at both ends, that take requires at least 168 source frames.

For pairwise transitions, require each overlap to be smaller than both adjacent shot durations.
Require a middle shot's incoming and outgoing overlaps to sum to no more than its duration.
Model deliberate three-way composites separately, with explicit layers and ranges.

## Adapters

Check availability and version before selecting an adapter. Save the discovered tool identity with the edit.
Use the current project format and official API for an installed NLE or Blender; do not assume interchange support or scripting methods.
Create a tiny representative conform only when it resolves uncertainty about the chosen adapter's behavior.
Do not launch large renders to test a basic import or transition assumption.

For FFmpeg, inspect installed `-h` output for required filters and encoders. After frame trims, reset timestamps for timeline assembly. The `xfade` filter requires matching constant frame rate, size, pixel format, and timebase for both inputs. Supply each transition's duration and cumulative timeline offset from the frame plan. Use explicit audio placement and mixing; picture transitions do not define the sound edit.

For ffprobe, request structured stream/format data and use `-count_frames` when an actual decoded frame count is needed. Compare observed streams and counts with the delivery profile; distinguish metadata estimates from measured counts.

Primary references, consulted 9 December 2026:

- [FFmpeg trim](https://ffmpeg.org/ffmpeg-filters.html#trim)
- [FFmpeg xfade](https://ffmpeg.org/ffmpeg-filters.html#xfade)
- [ffprobe documentation](https://ffmpeg.org/ffprobe.html)

Use installed-version behavior if it differs from online documentation.

## Media evidence

Keep probe output, decode result, visual review coverage, listening review coverage, and caption proofing distinct.
A codec or frame count cannot establish character continuity, natural motion, correct words, or a compelling edit.
Check those properties by reviewing the actual export through available playback or inspection tools.
If only frame sampling is possible, record sampled times and do not call it a full motion review.
If audio cannot be heard, retain listening review as pending even if a waveform or transcript looks correct.

## Delivery profile

Fill every required output field before export. Resolve codecs and containers from the intended player or destination.
Use the destination's current primary specification for technical requirements; record its URL and date.
If no destination is specified, choose a documented practical review profile and identify it as provisional.
Keep audio target values in the sound director's mix profile and reference that profile from the delivery variant.
Do not claim platform certification, broadcast compliance, or cinema mastering without the required evidence.

## Long-film recovery

Cache selected sequence intermediates with source fingerprints and edit revisions.
Invalidate only intermediates affected by a changed shot, timing, composite, title, or audio dependency.
Do not reuse an intermediate solely because its filename matches; compare its recorded dependencies.
After assembly, check boundaries for repeated or dropped frames and duplicated or missing sound.
Retain the source media and project instructions required to reopen the edit.
