# DaVinci Resolve Compatibility

**Read this file before generating any OTIO destined for DaVinci Resolve.** Naive OTIO output can crash Resolve on import or — worse — partially import in a way that corrupts the destination project's `.drp` file, rendering it unopenable. Recovery from project corruption typically requires restoring from autosave, which means lost work.

## The corruption story

When Resolve imports an OTIO file into an open project, it walks the schema and writes records into the project database. If the OTIO contains values Resolve's parser doesn't expect, three things can happen:

1. **Hard rejection** — Resolve shows an error and refuses the import. The project is fine; just retry with corrected OTIO. This is the best case.
2. **Silent partial import** — Resolve imports what it understands and discards the rest, sometimes without warning. The project opens but is wrong.
3. **Crash mid-import** — Resolve crashes while writing partial records. The project state on disk is now inconsistent. The next attempt to open the project may fail with no useful error message. **This is the unopenable-project case.**

The third case is what you're guarding against. The rules in this file exist because each one has caused case-3 failures in the wild.

## Always do this

Before you write a single line of OTIO destined for Resolve:

1. **Identify Resolve's bundled OTIO version.** Resolve ships its own OTIO build. If you write with a newer schema than Resolve understands, you risk case 2 or 3. As of writing, Resolve 18 / 19 / 20 ship with OTIO around the 0.15–0.16 schema range. Confirm by inspecting an OTIO file Resolve itself exports — that's the ground truth for what schema versions it can read back.
2. **Always test-import into a throwaway project first.** Never import a freshly-generated OTIO into a real, important project. Make a new empty project, import there, verify it opens cleanly (close and reopen the project to be sure), then import into the real project.
3. **Always have a backup.** Resolve's project autosave is configurable in Preferences → User → Project Save and Load. Set "Backup Project" to a short interval (5 minutes) and increase the number of backups before doing any OTIO work. If the project becomes unopenable, you can right-click in the Project Manager → "Restore Project Archive" or load from `~/Movies/DaVinci Resolve/Backup` (macOS) / `%USERPROFILE%\Documents\Blackmagic Design\DaVinci Resolve\Support\Backup` (Windows) / similar on Linux.

## The structural rules

Each rule below has caused Resolve import failures or project corruption.

### 1. Schema version downgrade

Write OTIO with schema versions Resolve's bundled library can read.

```python
import opentimelineio as otio

# Conservative target — wide compatibility with Resolve 18 / 19 / 20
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

otio.adapters.write_to_file(
    timeline,
    "for_resolve.otio",
    target_schema_versions=RESOLVE_TARGET_SCHEMAS,
)
```

Adjust the dict if you find Resolve accepts higher versions for specific types. The way to verify: have Resolve export an OTIO from a sample project, then `otiocat that.otio | grep schema_version` to see what versions it produced. Match those.

### 2. Track kind must use the enum

```python
# CORRECT
track = otio.schema.Track(name="V1", kind=otio.schema.TrackKind.Video)

# WRONG — Resolve fails to recognize the track and may import it as the wrong kind
track = otio.schema.Track(name="V1", kind="video")
track = otio.schema.Track(name="V1", kind="VIDEO")
```

Lowercase or otherwise non-enum strings have caused Resolve to silently demote video tracks to audio-only handling, leading to corruption when the project is saved.

### 3. `target_url` must be a proper `file://` URI

```python
import pathlib

# CORRECT
url = pathlib.Path("/Volumes/Footage/A001.mov").as_uri()
# → "file:///Volumes/Footage/A001.mov"

url = pathlib.Path(r"C:\Footage\A001.mov").as_uri()
# → "file:///C:/Footage/A001.mov"

ref = otio.schema.ExternalReference(target_url=url, available_range=...)

# WRONG — bare paths
ref = otio.schema.ExternalReference(target_url="C:\\Footage\\A001.mov")
ref = otio.schema.ExternalReference(target_url="/Volumes/Footage/A001.mov")
```

Bare paths, especially Windows-style with backslashes, have caused Resolve's path resolver to write malformed entries into the project DB. When Resolve tries to read them back, the project fails to open.

URL-encode special characters: spaces become `%20`, etc. `pathlib.Path.as_uri()` does this correctly.

### 4. All clips on a track must share the track's frame rate

A `Track` itself doesn't have a `rate` attribute, but every `RationalTime` within its descendants does. If you put a clip whose `source_range` rate is 23.976 onto a track whose siblings are all at 29.97, OTIO will store it faithfully but Resolve's importer will rescale on the fly with rounding errors that drift the entire track.

```python
# Pick the timeline rate ONCE
TIMELINE_RATE = 24.0

def make_clip(source_url, source_in_frames, length_frames):
    return otio.schema.Clip(
        media_reference=otio.schema.ExternalReference(
            target_url=source_url,
            available_range=otio.opentime.TimeRange(
                start_time=otio.opentime.RationalTime(0, TIMELINE_RATE),
                duration=otio.opentime.RationalTime(10000, TIMELINE_RATE),
            ),
        ),
        source_range=otio.opentime.TimeRange(
            start_time=otio.opentime.RationalTime(source_in_frames, TIMELINE_RATE),
            duration=otio.opentime.RationalTime(length_frames, TIMELINE_RATE),
        ),
    )
```

If a source clip arrives at a different rate from another tool, **rescale it before appending**:

```python
incoming_clip.source_range = otio.opentime.TimeRange(
    start_time=incoming_clip.source_range.start_time.rescaled_to(TIMELINE_RATE),
    duration=incoming_clip.source_range.duration.rescaled_to(TIMELINE_RATE),
)
```

### 5. Drop-frame status must be set explicitly

For 29.97 and 59.94 timelines, set the drop-frame flag in metadata that Resolve will honor on import:

```python
timeline.global_start_time = otio.opentime.RationalTime(
    value=otio.opentime.from_timecode("01:00:00;00", 30000/1001).value,
    rate=30000/1001,
)
timeline.metadata.setdefault("Resolve_OTIO", {})
timeline.metadata["Resolve_OTIO"]["drop_frame"] = True
```

Without an explicit flag, Resolve guesses. The guess can be wrong, and once the wrong guess is committed to the project DB, timecode displays are off across the project. Saving makes it permanent.

### 6. Transitions must respect spec constraints

OTIO does not enforce these. Resolve does, by crashing.

- `transition.in_offset.value` must not exceed the duration of the preceding Composable.
- `transition.out_offset.value` must not exceed the duration of the following Composable.
- Two `Transition` objects cannot be adjacent in a Track. There must be at least a Clip or a Gap between them.
- A Transition at the head or tail of a Track requires a Gap on the empty side (a 0-duration Gap is allowed).
- `transition_type` should be one of `otio.schema.TransitionTypes.SMPTE_Dissolve` or `otio.schema.TransitionTypes.Custom`. Other strings may be tolerated but lose information.

Validate before writing:

```python
def validate_transitions(track):
    children = list(track)
    for i, item in enumerate(children):
        if not isinstance(item, otio.schema.Transition):
            continue
        prev = children[i-1] if i > 0 else None
        nxt = children[i+1] if i+1 < len(children) else None
        if prev is None or isinstance(prev, otio.schema.Transition):
            raise ValueError(f"Transition at index {i} has no valid preceding item")
        if nxt is None or isinstance(nxt, otio.schema.Transition):
            raise ValueError(f"Transition at index {i} has no valid following item")
        if item.in_offset.value > prev.duration().rescaled_to(item.in_offset.rate).value:
            raise ValueError(f"Transition in_offset exceeds previous clip duration at index {i}")
        if item.out_offset.value > nxt.duration().rescaled_to(item.out_offset.rate).value:
            raise ValueError(f"Transition out_offset exceeds next clip duration at index {i}")
```

### 7. Never produce negative durations or zero rates

```python
# These will pass through OTIO and break Resolve
RationalTime(value=-10, rate=24)              # negative
RationalTime(value=10, rate=0)                 # zero rate
TimeRange(start, RationalTime(-1, 24))         # negative duration
```

Validate:

```python
def assert_valid_time(rt):
    assert rt.rate > 0, f"Invalid rate: {rt.rate}"
    return rt

def assert_valid_range(tr):
    assert_valid_time(tr.start_time)
    assert_valid_time(tr.duration)
    assert tr.duration.value >= 0, f"Negative duration: {tr.duration.value}"
    return tr
```

A range with `duration.value == 0` is legal (it represents a zero-length point) but suspicious for clips. For Gaps used as transition anchors, zero-duration is normal.

### 8. Tracks should not be empty

A `Track` with no children has caused Resolve's importer to write incomplete project records. If a track must exist but has no content, append a single Gap covering the timeline duration:

```python
empty_track = otio.schema.Track(name="V2", kind=otio.schema.TrackKind.Video)
empty_track.append(otio.schema.Gap(
    source_range=otio.opentime.TimeRange(
        duration=otio.opentime.RationalTime(timeline_duration_frames, TIMELINE_RATE)
    )
))
```

### 9. Marker colors must be from the enum

```python
# CORRECT
otio.schema.Marker(
    name="hero",
    color=otio.schema.MarkerColor.RED,
    marked_range=otio.opentime.TimeRange(...),
)

# WRONG — silently dropped or causes import failure
otio.schema.Marker(name="hero", color="#FF0000")
otio.schema.Marker(name="hero", color="red")
```

Valid values: `PINK`, `RED`, `ORANGE`, `YELLOW`, `GREEN`, `CYAN`, `BLUE`, `PURPLE`, `MAGENTA`, `BLACK`, `WHITE`.

### 10. Avoid non-ASCII in clip names and paths if possible

Resolve's OTIO path handling has historically had encoding bugs with non-ASCII characters in `target_url` or `clip.name`. If you must use them, ensure the URL is properly percent-encoded and the OTIO file itself is UTF-8 (which it is by default — but be careful if you're hand-editing).

### 11. `.otioz` bundles must be built with the adapter

Don't construct `.otioz` manually with Python's `zipfile`. The bundle requires:
- Forward-slash internal paths (zip standard, but easy to get wrong on Windows)
- A valid `version.json` manifest
- Internal `target_url` rewrites to the bundled `media/` paths

Using the adapter handles all of this:

```python
otio.adapters.write_to_file(
    timeline, "edit.otioz",
    media_policy=otio.adapters.otioz.MediaReferencePolicy.AllMissing,
)
```

### 12. Don't import via the scripting API into an open project you care about

Resolve exposes an OTIO import via its scripting API (`MediaPool.ImportTimelineFromFile`). When invoked while the project is open, a malformed OTIO can crash Resolve mid-import, leaving the open-but-not-yet-saved project state inconsistent — and if Resolve auto-saves before crashing, the bad state is committed.

Safer pattern:
1. Generate OTIO.
2. Validate (see checklist below).
3. Open Resolve, create a NEW empty project.
4. Import via UI or scripting.
5. Close the project. Reopen it. If it opens cleanly, the OTIO is safe.
6. Only then import into your real project.

## The pre-export validation checklist

Run these checks programmatically before writing for Resolve. The full validator is in `recipes.md`.

```
□ All RationalTime objects have rate > 0
□ All TimeRange durations are >= 0
□ All Track.kind values are TrackKind.Video or TrackKind.Audio
□ All target_url values start with "file://" (or another valid scheme)
□ All clips on each track share the same rate as the timeline
□ All transitions have valid in_offset/out_offset relative to neighbors
□ No two transitions are adjacent on any track
□ No track is empty (has at least one Clip or Gap)
□ All marker colors are MarkerColor enum values
□ global_start_time is set if drop-frame matters
□ Schema versions are downgraded to Resolve's target
```

After writing:

```
□ otioview opens the file without error
□ otiostat reports no anomalies
□ Test-import into a fresh empty Resolve project succeeds
□ Closing and reopening that test project succeeds
```

## What to do if a project is already corrupted

If you've already imported a bad OTIO and the project won't open:

1. **Don't open Resolve and try to "save it."** That can overwrite the autosave.
2. Locate the autosave / backup directory:
   - macOS: `~/Movies/DaVinci Resolve/Backup` and `~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Support/Backup`
   - Windows: `%USERPROFILE%\Documents\Blackmagic Design\DaVinci Resolve\Support\Backup`
   - Linux: `~/.local/share/DaVinciResolve/Support/Backup` (varies)
3. Find the most recent `.drb` (Resolve backup) before the bad import.
4. In Resolve's Project Manager, right-click → **Restore Project Archive** → select the `.drb`.
5. If that fails, also check the `.gallery` hidden folder — grades on stills are stored there as `.drx` files and can be reapplied to a rebuilt timeline.

## Diagnostic: which Resolve OTIO version do I have?

To check what schema versions Resolve writes (and therefore can definitely read):

1. In Resolve, open or create a small project with one timeline.
2. Right-click the timeline in Media Pool → Export → choose `.otio`.
3. `otiocat that.otio | grep -E "schema_name|OTIO_SCHEMA"` (or `Select-String` on Windows).
4. The versions you see are the ground truth for `target_schema_versions` in your downgrade dict.

This is a one-time thing per Resolve version. Cache the result.
