# Time Handling in OTIO

The thing OTIO does best, and the thing LLMs get wrong most often. Read this before doing any arithmetic on time values.

## Two types, both rational

```python
from opentimelineio.opentime import RationalTime, TimeRange
```

### `RationalTime(value, rate)`

A point in time, expressed as a frame count at a rate. Both fields are kept rational — no floats — so arithmetic is exact.

```python
t = RationalTime(48, 24)         # frame 48 at 24fps  → 2.0 seconds
t.value                          # 48.0
t.rate                           # 24.0
t.to_seconds()                   # 2.0
t.to_frames()                    # 48
t.to_timecode()                  # "00:00:02:00"
```

`value` is allowed to be fractional (e.g. `RationalTime(48.5, 24)` = halfway between frames 48 and 49) but in practice you almost always want integer frame values.

### `TimeRange(start_time, duration)`

A span of time. Both fields are `RationalTime`.

```python
r = TimeRange(
    start_time=RationalTime(48, 24),
    duration=RationalTime(120, 24),
)
r.start_time                     # RationalTime(48, 24)
r.duration                       # RationalTime(120, 24)
r.end_time_inclusive()           # RationalTime(167, 24) — last frame WITH data
r.end_time_exclusive()           # RationalTime(168, 24) — one past the end
```

The `end_time_inclusive` / `end_time_exclusive` distinction is a frequent source of off-by-one errors. Inclusive is "the last frame that's part of this range." Exclusive is "the frame just after the range ends." For a range `[48, duration=120]`, that's frame 167 inclusive, 168 exclusive.

A 0-duration `TimeRange` represents a single point in time.

## Why rational

Floats lose precision. At 23.976fps (which is actually 24000/1001), if you do float arithmetic to compute "5 seconds in," you get a value that drifts off-grid as the timeline gets longer. OTIO stores `RationalTime(value=120.0, rate=23.976023976023978)` and does exact arithmetic.

This is why **you must never do float arithmetic on time values**. Don't write `t.value / t.rate * other_rate` to convert rates. Use the proper helpers.

## Rate conversion

```python
t = RationalTime(48, 24)
t_at_30 = t.rescaled_to(30)      # RationalTime(60, 30) — same wall-clock, new rate
```

`rescaled_to()` accepts a rate (float) or another `RationalTime` (uses its rate).

For TimeRange, conversion happens via the start/duration:
```python
new_range = TimeRange(
    start_time=r.start_time.rescaled_to(30),
    duration=r.duration.rescaled_to(30),
)
```

Rate conversion can introduce sub-frame values. If you need integer frames at the new rate, you may need to round and accept a small wall-clock offset — but be deliberate about it.

## Common rates and their exact values

| Rate (display) | Exact value |
|---|---|
| 24 | 24.0 |
| 23.976 | 24000/1001 ≈ 23.976023976... |
| 25 | 25.0 |
| 29.97 | 30000/1001 ≈ 29.970029970... |
| 30 | 30.0 |
| 48 | 48.0 |
| 50 | 50.0 |
| 59.94 | 60000/1001 ≈ 59.940059940... |
| 60 | 60.0 |

OTIO accepts the float (e.g. `23.976`) and treats it as the NTSC rational form internally — but if you mix `23.976` and `24` in the same timeline, you have **two different rates**, not "close enough." Pick one and stick to it for the whole timeline.

For Resolve specifically, what you put in the OTIO must match the project's intended timeline rate exactly, including drop-frame status.

## Drop-frame timecode

Drop-frame is a timecode display convention used at non-integer rates (29.97, 59.94) to keep wall-clock time in sync with the timecode display. It does not change the actual frame rate — only how timecodes are formatted and parsed.

```python
RationalTime(0, 30000/1001).to_timecode()
# "00:00:00:00" by default — non-drop-frame display

RationalTime(0, 30000/1001).to_timecode(drop_frame=True)
# "00:00:00;00" — semicolon separator marks drop-frame
```

OTIO's drop-frame state is carried in metadata, not in `RationalTime` itself. The schema's drop-frame flag lives at the timeline level (in adapter-specific metadata) and gets honored by adapters on export.

For Resolve: the import dialog has a "Use drop frame timecode" toggle that defaults from the OTIO. If the OTIO doesn't carry the flag, Resolve guesses based on the rate, and the guess can be wrong for 29.97 sources. Always set the drop-frame flag explicitly when writing for Resolve — see `resolve_compatibility.md`.

## The seven range methods, demystified

Every Item exposes several range methods that look similar and aren't. Here's what each one means, by example.

Setup: a Clip whose source media file is 10 seconds long at 24fps. We use a 5-second middle chunk of it on a Track that already has a 2-second Gap before it.

```python
ref = ExternalReference(
    target_url="file:///footage/A.mov",
    available_range=TimeRange(RationalTime(0, 24), RationalTime(240, 24)),  # 0–10s
)
clip = Clip(media_reference=ref, source_range=TimeRange(
    start_time=RationalTime(48, 24),    # start 2s into source
    duration=RationalTime(120, 24),     # use 5s of it
))
track.append(Gap(source_range=TimeRange(duration=RationalTime(48, 24))))   # 2s gap
track.append(clip)
```

Now:

| Method | Returns | Meaning |
|---|---|---|
| `clip.media_reference.available_range` | `[0, 240]` | What exists in the source file. 0–10s. |
| `clip.source_range` | `[48, 120]` | What slice of the source we're using. 2–7s of source. |
| `clip.duration()` | `120` | Same as `source_range.duration`. The clip's length on the timeline. |
| `clip.trimmed_range()` | `[48, 120]` | Same as `source_range` for a Clip. (Different for Tracks/Stacks with their own source_range.) |
| `clip.visible_range()` | `[48, 120]` (typically) | The range actually visible after transitions eat into it. If a transition's `in_offset` overlaps this clip, `visible_range` is shorter. |
| `clip.range_in_parent()` | `[48, 120]` | Where the clip sits on the track. Starts at 2s (after the gap) and is 5s long. **Track time, not source time.** |
| `clip.trimmed_range_in_parent()` | `[48, 120]` | Same as above, but clipped to the parent track's `source_range` if the track is itself trimmed. |

The two most useful in practice:

- **`source_range`** — what part of the source media to use.
- **`range_in_parent()`** — where on the timeline this lives.

The two most likely to confuse:

- `available_range` is a property of the **MediaReference**, not the Clip. `clip.available_range()` is a shortcut to `clip.media_reference.available_range`.
- `visible_range()` differs from `trimmed_range()` only when transitions are eating into the clip. Most of the time they're the same.

## Building TimeRanges from common inputs

```python
# From frame numbers
TimeRange(RationalTime(start_frame, rate), RationalTime(num_frames, rate))

# From timecode strings
from opentimelineio.opentime import from_timecode, to_timecode
start = from_timecode("01:00:00:00", 24)
duration = from_timecode("00:00:05:00", 24)
TimeRange(start, duration)

# From seconds
from opentimelineio.opentime import from_seconds
TimeRange(from_seconds(2.0, 24), from_seconds(5.0, 24))
# from_seconds returns a RationalTime at the given rate

# From start and end
from opentimelineio.opentime import range_from_start_end_time
range_from_start_end_time(
    start_time=RationalTime(48, 24),
    end_time_exclusive=RationalTime(168, 24),
)
```

## Comparison and arithmetic

```python
RationalTime(48, 24) + RationalTime(12, 24)     # works → RationalTime(60, 24)
RationalTime(48, 24) + RationalTime(12, 30)     # works, but result is at the rate of the FIRST operand
                                                 # (auto-rescales the second)
RationalTime(48, 24) < RationalTime(60, 30)     # works — compared by wall-clock
RationalTime(48, 24) == RationalTime(48, 24)    # True
```

Mixing rates in arithmetic auto-rescales, but it's a footgun in tight loops because the result rate depends on operand order. Be explicit: rescale to a common rate first.

## Negative durations and zero rates

`RationalTime` permits `value < 0` and `rate <= 0` at construction, but these values **break** when serialized into a timeline that another tool reads.

- A `TimeRange` with negative duration will serialize but cause undefined behavior in NLE imports.
- A `RationalTime` with `rate=0` causes a divide-by-zero somewhere downstream.

**Validate before you serialize.** If you're computing durations from differences, assert non-negative. See `pitfalls.md`.

## Timecode parsing tolerance

`from_timecode("01:00:00:00", 24)` is strict about format. Common issues:

- Frame separator must match drop-frame status: `:` for non-drop, `;` for drop-frame on the last separator (`01:00:00;00`).
- Frame count must be valid for the rate (no `01:00:00:24` at 24fps — frames go 0–23).
- Negative timecodes aren't supported by the parser.

If you're parsing timecodes from messy sources, normalize them first.
