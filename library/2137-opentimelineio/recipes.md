# OTIO Recipes

Working code patterns for common tasks. Copy and adapt.

## Read and inspect

```python
import opentimelineio as otio

tl = otio.adapters.read_from_file("edit.otio")

print(f"Timeline: {tl.name}")
print(f"Duration: {tl.duration().to_timecode()}")
print(f"Global start: {tl.global_start_time}")
print(f"Tracks: {len(tl.tracks)}")

for track in tl.tracks:
    print(f"  {track.kind} '{track.name}' — {len(list(track))} items")
    for item in track:
        if isinstance(item, otio.schema.Clip):
            print(f"    Clip '{item.name}' at {item.range_in_parent()}")
        elif isinstance(item, otio.schema.Gap):
            print(f"    Gap {item.duration()}")
        elif isinstance(item, otio.schema.Transition):
            print(f"    Transition {item.transition_type} "
                  f"in={item.in_offset} out={item.out_offset}")

# All clips, regardless of nesting
for clip in tl.find_clips():
    print(clip.name, clip.media_reference.target_url if hasattr(clip.media_reference, 'target_url') else '<no url>')
```

## Build a timeline from scratch

```python
import pathlib
import opentimelineio as otio
from opentimelineio.opentime import RationalTime, TimeRange

RATE = 24.0

def make_clip(name, source_path, source_in_frames, length_frames, source_total_frames):
    return otio.schema.Clip(
        name=name,
        media_reference=otio.schema.ExternalReference(
            target_url=pathlib.Path(source_path).as_uri(),
            available_range=TimeRange(
                start_time=RationalTime(0, RATE),
                duration=RationalTime(source_total_frames, RATE),
            ),
        ),
        source_range=TimeRange(
            start_time=RationalTime(source_in_frames, RATE),
            duration=RationalTime(length_frames, RATE),
        ),
    )

tl = otio.schema.Timeline(name="Demo Edit")
tl.global_start_time = RationalTime(86400, RATE)  # 01:00:00:00 at 24fps

v1 = otio.schema.Track(name="V1", kind=otio.schema.TrackKind.Video)
tl.tracks.append(v1)

v1.append(make_clip("A001", "/Volumes/Footage/A001.mov", 48, 120, 240))
v1.append(otio.schema.Gap(source_range=TimeRange(duration=RationalTime(24, RATE))))
v1.append(make_clip("A002", "/Volumes/Footage/A002.mov", 0, 96, 200))

a1 = otio.schema.Track(name="A1", kind=otio.schema.TrackKind.Audio)
tl.tracks.append(a1)
a1.append(make_clip("A001_audio", "/Volumes/Footage/A001.mov", 48, 120, 240))
a1.append(otio.schema.Gap(source_range=TimeRange(duration=RationalTime(24, RATE))))
a1.append(make_clip("A002_audio", "/Volumes/Footage/A002.mov", 0, 96, 200))

otio.adapters.write_to_file(tl, "demo.otio")
```

## Add a transition between two clips

```python
# Assumes track has [clipA, clipB] adjacent
transition = otio.schema.Transition(
    name="Cross Dissolve",
    transition_type=otio.schema.TransitionTypes.SMPTE_Dissolve,
    in_offset=RationalTime(12, RATE),    # eats 12 frames of clipA
    out_offset=RationalTime(12, RATE),   # eats 12 frames of clipB
)

# Validate before inserting
clipA, clipB = track[0], track[1]
assert transition.in_offset.value <= clipA.duration().rescaled_to(RATE).value
assert transition.out_offset.value <= clipB.duration().rescaled_to(RATE).value

# Insert between them: [A, T, B]
track.insert(1, transition)
```

## Format conversion

```python
# EDL → OTIO
tl = otio.adapters.read_from_file("in.edl", rate=24)
otio.adapters.write_to_file(tl, "out.otio")

# FCPX XML → OTIO
tl = otio.adapters.read_from_file("in.fcpxml")
otio.adapters.write_to_file(tl, "out.otio")

# OTIO → FCPX XML
otio.adapters.write_to_file(tl, "out.fcpxml")

# OTIO → bundle with media
otio.adapters.write_to_file(
    tl, "out.otioz",
    media_policy=otio.adapters.otioz.MediaReferencePolicy.AllMissing,
)
```

CLI equivalents:

```bash
otioconvert -i in.edl -o out.otio --input-args "rate=24"
otioconvert -i in.fcpxml -o out.otio
otioconvert -i in.otio -o out.fcpxml
```

## Extract markers

```python
def extract_markers(timeline):
    """Yield (track_name, item_name, marker) for every marker in the timeline."""
    # Markers on the timeline itself
    for marker in timeline.tracks.markers:
        yield ("<timeline>", "<timeline>", marker)
    # Markers on tracks and items
    for track in timeline.tracks:
        for marker in track.markers:
            yield (track.name, "<track>", marker)
        for item in track.find_children():
            if hasattr(item, 'markers'):
                for marker in item.markers:
                    yield (track.name, item.name, marker)

for track_name, item_name, m in extract_markers(tl):
    print(f"{track_name}/{item_name}: {m.color.name} '{m.name}' @ {m.marked_range}")
```

## Conform check (do all referenced files exist?)

```python
import urllib.parse
import pathlib

def url_to_local_path(url):
    """Convert file:// URL to local path. Returns None for non-file URLs."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "file":
        return None
    return pathlib.Path(urllib.parse.unquote(parsed.path))

def conform_check(timeline):
    missing = []
    for clip in timeline.find_clips():
        ref = clip.media_reference
        if isinstance(ref, otio.schema.MissingReference):
            missing.append((clip.name, "<missing reference>"))
            continue
        if not isinstance(ref, otio.schema.ExternalReference):
            continue
        path = url_to_local_path(ref.target_url)
        if path is None:
            continue  # remote URL — don't check
        if not path.exists():
            missing.append((clip.name, str(path)))
    return missing

for name, path in conform_check(tl):
    print(f"MISSING: {name} → {path}")
```

## Pre-export validator (Resolve-safe)

This is the validator referenced by `resolve_compatibility.md`. Run before writing OTIO destined for Resolve.

```python
import opentimelineio as otio

def validate_for_resolve(timeline, expected_rate):
    """
    Raise ValueError on any condition known to crash Resolve or corrupt projects.
    expected_rate: the timeline rate (e.g. 24.0, 30000/1001, etc.)
    """
    errors = []

    # Track kinds
    for track in timeline.tracks:
        if track.kind not in (otio.schema.TrackKind.Video, otio.schema.TrackKind.Audio):
            errors.append(f"Track '{track.name}' has invalid kind: {track.kind!r}")

        # No empty tracks
        if len(list(track)) == 0:
            errors.append(f"Track '{track.name}' is empty")

    # Time validity
    for item in timeline.find_children():
        for attr_name in ("source_range",):
            tr = getattr(item, attr_name, None)
            if tr is None:
                continue
            if tr.duration.value < 0:
                errors.append(f"{item.name}: negative duration {tr.duration.value}")
            if tr.start_time.rate <= 0:
                errors.append(f"{item.name}: invalid start_time rate {tr.start_time.rate}")
            if tr.duration.rate <= 0:
                errors.append(f"{item.name}: invalid duration rate {tr.duration.rate}")

    # Rate consistency
    for track in timeline.tracks:
        for item in track:
            if isinstance(item, otio.schema.Transition):
                continue
            if item.source_range is None:
                continue
            r = item.source_range.start_time.rate
            if abs(r - expected_rate) > 1e-9:
                errors.append(f"{item.name}: rate {r} != timeline rate {expected_rate}")

    # MediaReference URLs
    for clip in timeline.find_clips():
        ref = clip.media_reference
        if isinstance(ref, otio.schema.ExternalReference):
            url = ref.target_url
            if not url.startswith(("file://", "http://", "https://", "s3://")):
                errors.append(f"{clip.name}: target_url is not a URI: {url!r}")
            # Bare Windows path detection
            if len(url) > 2 and url[1] == ":" and "\\" in url:
                errors.append(f"{clip.name}: target_url looks like a bare Windows path: {url!r}")

    # Transition rules
    for track in timeline.tracks:
        children = list(track)
        for i, item in enumerate(children):
            if not isinstance(item, otio.schema.Transition):
                continue
            prev = children[i-1] if i > 0 else None
            nxt = children[i+1] if i+1 < len(children) else None

            if prev is None or isinstance(prev, otio.schema.Transition):
                errors.append(f"Track '{track.name}' index {i}: transition without valid preceding item")
                continue
            if nxt is None or isinstance(nxt, otio.schema.Transition):
                errors.append(f"Track '{track.name}' index {i}: transition without valid following item")
                continue

            prev_dur = prev.duration().rescaled_to(item.in_offset.rate).value
            nxt_dur = nxt.duration().rescaled_to(item.out_offset.rate).value
            if item.in_offset.value > prev_dur:
                errors.append(
                    f"Track '{track.name}' index {i}: in_offset {item.in_offset.value} "
                    f"exceeds previous duration {prev_dur}"
                )
            if item.out_offset.value > nxt_dur:
                errors.append(
                    f"Track '{track.name}' index {i}: out_offset {item.out_offset.value} "
                    f"exceeds following duration {nxt_dur}"
                )

    # Markers
    valid_colors = set(otio.schema.MarkerColor.__members__.values())
    for item in timeline.find_children():
        if not hasattr(item, "markers"):
            continue
        for m in item.markers:
            if m.color not in valid_colors:
                errors.append(f"{item.name}: invalid marker color {m.color!r}")

    if errors:
        raise ValueError(
            "OTIO not safe for Resolve import:\n  " + "\n  ".join(errors)
        )
```

## Safe Resolve export

End-to-end pattern. Use this whenever the OTIO is going to Resolve.

```python
import opentimelineio as otio

RESOLVE_TARGET_SCHEMAS = {
    "Clip": 2,
    "Timeline": 1,
    "Track": 1,
    "Stack": 1,
    "Gap": 1,
    "Transition": 1,
    "ExternalReference": 1,
    "ImageSequenceReference": 1,
    "MissingReference": 1,
    "Marker": 2,
    "Effect": 1,
    "LinearTimeWarp": 1,
    "FreezeFrame": 1,
    "SerializableCollection": 1,
}

def export_for_resolve(timeline, output_path, expected_rate, drop_frame=False):
    # 1. Validate
    validate_for_resolve(timeline, expected_rate)

    # 2. Set drop-frame flag explicitly
    timeline.metadata.setdefault("Resolve_OTIO", {})
    timeline.metadata["Resolve_OTIO"]["drop_frame"] = drop_frame

    # 3. Write with schema downgrade
    otio.adapters.write_to_file(
        timeline, output_path,
        target_schema_versions=RESOLVE_TARGET_SCHEMAS,
    )

    # 4. Sanity-check we can read it back
    rt = otio.adapters.read_from_file(output_path)
    assert len(list(rt.tracks)) == len(list(timeline.tracks)), \
        "Round-trip lost tracks"

    print(f"Wrote {output_path} — verify by:")
    print(f"  otioview {output_path}")
    print(f"  otiostat {output_path}")
    print(f"Then test-import into a fresh empty Resolve project,")
    print(f"close and reopen that project to confirm it stays openable.")
```

## Build an OTIOZ bundle

```python
otio.adapters.write_to_file(
    timeline, "deliverable.otioz",
    media_policy=otio.adapters.otioz.MediaReferencePolicy.AllMissing,
)
```

Media policy options:
- `AllMissing` — copy any media that's accessible; missing media is preserved as MissingReference.
- `ErrorIfNotFile` — fail if any reference can't be resolved to a file.
- `DoNotCopy` — produce a bundle with rewritten URLs but no media.

## Compute timeline duration manually

`timeline.duration()` exists, but if you need to verify it the long way:

```python
def timeline_duration(timeline):
    """Return the duration of the longest track."""
    longest = otio.opentime.RationalTime(0, 24)
    for track in timeline.tracks:
        d = track.duration()
        if d.to_seconds() > longest.to_seconds():
            longest = d
    return longest
```

## Walk a Stack of Stacks (nested compositions)

```python
def walk_all_clips(item):
    if isinstance(item, otio.schema.Clip):
        yield item
    elif hasattr(item, '__iter__'):
        for child in item:
            yield from walk_all_clips(child)

for clip in walk_all_clips(timeline.tracks):
    ...
```

In practice `timeline.find_clips()` does this already, but the recursive pattern is useful when you need to also visit non-Clip items.
