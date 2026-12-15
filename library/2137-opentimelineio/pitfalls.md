# OTIO Pitfalls

The mistakes that get made over and over. Skim this before writing OTIO code.

## Time math

### Float arithmetic on time values
```python
# WRONG
new_time = (clip.source_range.start_time.value / 24.0) * 30.0

# RIGHT
new_time = clip.source_range.start_time.rescaled_to(30.0)
```
At any non-integer rate (23.976, 29.97, 59.94), float arithmetic accumulates rounding errors that drift the timeline.

### Mixing rates accidentally
```python
# Subtle WRONG — auto-rescales but result rate depends on operand order
delta = end - start    # what rate is delta?

# RIGHT — be explicit
COMMON_RATE = 24.0
delta = end.rescaled_to(COMMON_RATE) - start.rescaled_to(COMMON_RATE)
```

### `end_time_inclusive` vs `end_time_exclusive`
For a `TimeRange` starting at frame 48 with duration 120:
- `end_time_inclusive()` → frame 167 (last frame WITH data)
- `end_time_exclusive()` → frame 168 (one past the end)

If you're computing "the next clip starts where this one ends," you want `end_time_exclusive`. If you're computing "the last visible frame," you want `end_time_inclusive`.

### Treating `RationalTime` as a duration when it's a point
`RationalTime` is a point in time. `TimeRange` has a duration. A `RationalTime` returned from `start_time` is not "the start time, in seconds" — it's a frame value at a rate.

## Schema confusion

### Treating `timeline.tracks` as a list
It's a `Stack`. See `data_model.md`. Iteration and indexing work, but `timeline.tracks = [t1, t2]` may compile but loses Stack semantics.

### Confusing `source_range` with `available_range`
- `available_range` is a property of the **MediaReference** (or shortcut `clip.available_range()`). It's what exists in the source file.
- `source_range` is a property of the **Clip** (or any Item). It's the slice of the source we're using.

If you want "where on the timeline does this sit" that's `range_in_parent()`, not either of the above.

### Forgetting that `tracks` is a Stack with its own time space
A Stack has its own `source_range` (usually `None`). When set, it trims what's visible from the contained tracks. This is how nested compositions get re-clipped.

### `each_clip()` and `each_child()` are deprecated
Use `find_clips()` and `find_children()`. The deprecated names still work but emit `DeprecationWarning` and may be removed.

### Track kind is case-sensitive
`"Video"` works. `"video"` may fail silently in some adapters. Always use `otio.schema.TrackKind.Video`.

### Implicit gaps
OTIO does not auto-pad with gaps. If you append a Clip starting at frame 100 to an empty Track, the Clip's `range_in_parent()` is `[0, duration]` — not `[100, duration]`. To put a clip 100 frames into a track, append a 100-frame Gap first.

### Two transitions adjacent
Spec violation. There must be a Clip or Gap between any two Transitions on a Track. Resolve crashes on this.

### Transition at the head/tail of a Track
Needs a Gap on the empty side. A 0-duration Gap is allowed.

### Transitions extending past clip durations
`in_offset` cannot exceed the previous clip's duration. `out_offset` cannot exceed the next clip's duration. OTIO allows it; importing tools crash.

## MediaReference

### Bare paths in `target_url`
Always use `file://` URI form. `pathlib.Path(p).as_uri()` is the safe constructor. Bare Windows paths with backslashes corrupt Resolve project files. See `resolve_compatibility.md`.

### Treating `MissingReference` as an error
It's a valid placeholder. Some pipelines deliberately use it for clips with known-but-not-yet-located media. Don't crash on it — handle it.

### Forgetting `available_range` on `ExternalReference`
Optional in the schema, required in practice. Without it, downstream tools can't reason about whether your `source_range` is in-bounds.

## Adapter selection

### Assuming AAF is built in
It isn't. `pip install otio-aaf-adapter` separately. Without it, `otio.adapters.read_from_file("x.aaf")` fails with an unhelpful error.

### Reading EDL without specifying rate
EDLs don't carry their rate. The default is 24. If your EDL is at 25 or 29.97 and you don't pass `rate=`, every timecode is wrong.

### Round-tripping through EDL
EDL is single-track and lossy. Don't use it as an intermediate format. OTIO → EDL → OTIO loses everything except cuts on V1.

### Building `.otioz` manually
Use the adapter. Manual zipping produces bundles that might pass `otioview` but fail in Resolve.

## Resolve-specific

These are the corruption-causing ones. Each is detailed in `resolve_compatibility.md`.

- Skipping schema downgrade.
- Lowercase track kind.
- Bare paths in `target_url`.
- Mixing rates within a track.
- Unset drop-frame for 29.97 / 59.94.
- Negative durations or zero rates anywhere.
- Empty tracks.
- Importing into the real project before validating in a throwaway.

## Validation hygiene

### Not running `otioview` and `otiostat`
These are free. `otioview` is the fastest way to know if the structure is even walkable. `otiostat` surfaces zero-duration clips, missing references, and other anomalies.

### Not test-importing into a throwaway project
Always do this before importing into anything you care about. The first few seconds of an OTIO import are when corruption is most likely.

### Skipping the close/reopen test
A project can appear to import fine and then fail to open the next time. Always close the test project, reopen it, then check.

## Versioning

### Writing latest schema for an older consumer
If your library is OTIO 0.17 and the consumer (Resolve) is on 0.15, the file may carry `schema_version` numbers the consumer can't upgrade. Use `target_schema_versions` to downgrade on write.

### Not pinning OTIO version in production
A `pip install opentimelineio` without a version pin can pull a newer schema between deploys. Pin the version (`opentimelineio==0.17.0`) for any production pipeline that interchanges with NLEs.

## Performance

### Calling `find_clips()` in a hot loop
It walks the whole tree each time. Build a list once and reuse it.

### Re-reading a file in a loop
Read once, work on the in-memory `Timeline`. Serialization is not free.

### Iterating with `each_clip()` in newer OTIO
It still works but is slower than `find_clips()` and warns. Update.

## Encoding

### Non-ASCII in `target_url`
URL-encode it. `pathlib.Path.as_uri()` does this. Hand-built URIs with raw Unicode characters can break Resolve's path parser.

### Non-ASCII in clip names
Generally safe in OTIO, but if you're round-tripping through EDL or some AAF paths, names get truncated or mangled. Sanitize for those targets.

### Mixing line endings in JSON files
Shouldn't matter — adapters parse JSON, not lines — but if you're hand-editing `.otio` files on Windows, watch for tools that introduce BOMs or CRLF where downstream tools expect LF.
