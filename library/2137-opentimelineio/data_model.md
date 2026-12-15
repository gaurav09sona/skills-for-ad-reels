# OTIO Data Model

The single most-confused area for LLMs working with OTIO. Read this before constructing or traversing a timeline.

## The hierarchy

```
Timeline                      otio.schema.Timeline
├─ name: str
├─ global_start_time: RationalTime | None
├─ metadata: dict
└─ tracks: Stack              ← this is a Stack object, NOT a list
   └─ children: [Track, ...]
      Track                   otio.schema.Track
      ├─ name: str
      ├─ kind: TrackKind      ← use the enum: TrackKind.Video / TrackKind.Audio
      ├─ source_range: TimeRange | None
      ├─ metadata: dict
      └─ children: [Composable, ...]
         where Composable is one of:
         ├─ Clip              otio.schema.Clip
         ├─ Gap               otio.schema.Gap
         ├─ Transition        otio.schema.Transition
         ├─ Track (nested — uncommon, use Stack instead)
         └─ Stack (nested compositions, e.g. picture-in-picture)
```

Every `Clip`, `Gap`, `Track`, and `Stack` is also an `Item` (has `source_range`, `markers`, `effects`, `metadata`).

`Transition` is a `Composable` but **not** an `Item` — it has no `source_range` of its own; it consumes time from its neighbors via `in_offset` and `out_offset`.

## The `tracks` trap

`timeline.tracks` is a `Stack`. It happens to be iterable (yielding the contained Tracks), and you can call `.append()` on it, which makes it look like a list. It is not.

```python
# CORRECT
timeline = otio.schema.Timeline(name="my_timeline")
v1 = otio.schema.Track(name="V1", kind=otio.schema.TrackKind.Video)
timeline.tracks.append(v1)

# WRONG — wraps the track in an extra Stack, corrupts hierarchy
timeline.tracks = otio.schema.Stack()
timeline.tracks.append(otio.schema.Stack())  # nested stack of nothing useful

# WRONG — assumes tracks is a plain list
timeline.tracks = [v1]   # may work but loses Stack identity and metadata slot
```

If you need to inspect: `for track in timeline.tracks:` works because Stack is iterable. `timeline.tracks[0]` works because Stack supports indexing. `len(timeline.tracks)` works.

## TrackKind

```python
otio.schema.TrackKind.Video    # evaluates to "Video"
otio.schema.TrackKind.Audio    # evaluates to "Audio"
```

These are case-sensitive strings under the hood. Lowercase `"video"` will appear to work in some adapter paths but will fail silently or partially in others (notably Resolve import). Always use the enum.

## Clip and MediaReference

A `Clip` references media via its `media_reference` attribute. The four MediaReference types:

| Type | Use for |
|---|---|
| `ExternalReference` | A single file on disk or accessible URL. The most common case. |
| `ImageSequenceReference` | A numbered image sequence (EXR, DPX, JPG sequences). Has `target_url_base`, `name_prefix`, `name_suffix`, `start_frame`, `frame_step`, `frame_zero_padding`. |
| `GeneratorReference` | A procedurally generated source — color bars, slug, tone, etc. Has a `generator_kind` and a `parameters` dict. |
| `MissingReference` | A placeholder when media is known to exist but not locatable. Valid OTIO; do not treat as an error. Carries a `name` and optional `available_range`. |

```python
# ExternalReference — note the URI scheme
ref = otio.schema.ExternalReference(
    target_url="file:///Volumes/Footage/A001_C001.mov",
    available_range=otio.opentime.TimeRange(
        start_time=otio.opentime.RationalTime(0, 24),
        duration=otio.opentime.RationalTime(240, 24),
    ),
)
clip = otio.schema.Clip(name="A001_C001", media_reference=ref)
clip.source_range = otio.opentime.TimeRange(
    start_time=otio.opentime.RationalTime(48, 24),    # start 2s in
    duration=otio.opentime.RationalTime(120, 24),     # use 5s of it
)
```

### `target_url` URI rules

- Always use a URI scheme. `file://` for local files.
- Three slashes for absolute file paths: `file:///C:/path/to/file.mov` on Windows, `file:///Volumes/Footage/x.mov` on macOS.
- Forward slashes only, even on Windows.
- URL-encode spaces and special characters: `file:///Users/me/My%20Footage/clip.mov`.
- Use `pathlib.Path(p).as_uri()` to do this correctly. Never hand-build the URI from string concatenation.

Bare paths like `C:\footage\clip.mov` will appear in some OTIO files in the wild — they're tolerated by some adapters but cause Resolve to crash on import. See `resolve_compatibility.md`.

## Gap

A Gap is the explicit representation of empty time. OTIO does **not** auto-fill gaps — if you want a clip to start 5 seconds into a track, you append a 5-second Gap, then the clip.

```python
gap = otio.schema.Gap(
    source_range=otio.opentime.TimeRange(
        duration=otio.opentime.RationalTime(120, 24)  # 5s gap at 24fps
    )
)
track.append(gap)
```

A Gap with zero duration is legal and is sometimes used as a transition target (fade-from-black is a transition between a zero-duration Gap and a Clip).

## Transition

```python
transition = otio.schema.Transition(
    transition_type=otio.schema.TransitionTypes.SMPTE_Dissolve,
    in_offset=otio.opentime.RationalTime(12, 24),   # eats 12 frames of prev clip
    out_offset=otio.opentime.RationalTime(12, 24),  # eats 12 frames of next clip
)
```

Critical rules — these are spec, and Resolve enforces them by crashing:

- A Transition is placed **between** two Composables on a Track. It does not stand alone.
- `in_offset` cannot exceed the duration of the preceding Composable.
- `out_offset` cannot exceed the duration of the following Composable.
- Two Transitions cannot be adjacent — there must be a Clip or Gap between them.
- A Transition at the head of a track (fade-in) requires a leading Gap (can be 0-duration). Same at the tail.

`transition_type` must be one of the `TransitionTypes` constants (`SMPTE_Dissolve`, `Custom`). Arbitrary strings are tolerated by some adapters but lose information on round-trip.

## Effect

```python
clip.effects.append(otio.schema.Effect(
    effect_name="Slow Motion",
    metadata={"speed": 0.5},
))
otio.schema.LinearTimeWarp(time_scalar=0.5)   # specific subclass
otio.schema.FreezeFrame()                      # specific subclass
```

Most effects are opaque — OTIO carries the metadata but doesn't interpret it. The two built-in subclasses that have semantics are `LinearTimeWarp` and `FreezeFrame`.

## Marker

```python
clip.markers.append(otio.schema.Marker(
    name="hero shot",
    color=otio.schema.MarkerColor.RED,
    marked_range=otio.opentime.TimeRange(
        start_time=otio.opentime.RationalTime(48, 24),
        duration=otio.opentime.RationalTime(0, 24),
    ),
))
```

Marker `color` must be one of the `MarkerColor` enum values: `PINK`, `RED`, `ORANGE`, `YELLOW`, `GREEN`, `CYAN`, `BLUE`, `PURPLE`, `MAGENTA`, `BLACK`, `WHITE`. Arbitrary hex strings are not supported.

`marked_range` is in the local time space of the Item the marker is attached to — for a Clip, that's the source media's time, not the timeline's time.

## Metadata

Every schema object has a `metadata` dict. Adapters use this to round-trip information that isn't part of the core schema — Resolve stuffs project settings here on export, AAF stuffs Avid metadata here, etc. Convention is `metadata = {"adapter_name": {...}, "your_namespace": {...}}` — namespace your keys.

## Traversal

```python
# Find all clips in a timeline (preferred)
for clip in timeline.find_clips():
    print(clip.name, clip.source_range)

# Find all clips on a specific track
for clip in v1_track.find_clips():
    pass

# Find all children of any type matching a predicate
for item in timeline.find_children(otio.schema.Clip):
    pass

# Walk the Stack manually
for track in timeline.tracks:
    for item in track:
        if isinstance(item, otio.schema.Clip):
            ...
```

`each_clip()` and `each_child()` are deprecated. They still work in current OTIO but emit warnings and may be removed.

## Time-in-parent vs time-in-source

Two completely different time spaces, easily confused:

- `clip.source_range` — the range of the **source media** that this clip uses. Lives in the time space of `clip.media_reference.available_range`.
- `clip.range_in_parent()` — where this clip sits **on the track**. Lives in the track's time space.
- `clip.trimmed_range_in_parent()` — same as above but clipped to the parent's `source_range` if the parent has one.

If you need "what timecode does this clip start at on the timeline," that's `range_in_parent()`. If you need "what part of the source file does this clip use," that's `source_range`. See `time_handling.md` for full coverage.
