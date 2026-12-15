# OTIO Examples

Example timelines used by the OTIO skill. Two purposes:

1. **Reference material** — when working on a tricky case, look at a known-good OTIO file to see what the JSON should look like.
2. **Regression tests** — `test_validator.py` runs the Resolve-safety validator against every file here and confirms each one produces the expected outcome. If you change the validator, run the tests to confirm it still catches every documented failure mode.

## Files

| File | What it demonstrates |
|---|---|
| `good_simple.otio` | Minimal valid timeline: one V track, two clips, a gap. Smallest possible reference. |
| `good_resolve_safe.otio` | Comprehensive valid timeline that exercises every Resolve-safe pattern: multiple tracks, transitions, markers, drop-frame metadata, percent-encoded `file://` URIs. |
| `bad_lowercase_track_kind.otio` | `kind` is `"video"` (lowercase) instead of `"Video"`. Resolve silently mishandles this. |
| `bad_bare_windows_path.otio` | `target_url` is `C:\Footage\A001.mov` (no scheme, backslashes). Has corrupted Resolve projects in the wild. |
| `bad_mixed_rates.otio` | Two clips on the same track at different rates (24fps and 23.976fps). Causes cumulative drift in Resolve. |
| `bad_negative_duration.otio` | A `RationalTime.value` is negative. OTIO accepts this; consumers crash. |
| `bad_zero_rate.otio` | A `RationalTime.rate` is 0. Divide-by-zero downstream. |
| `bad_transition_overrun.otio` | Transition `in_offset` exceeds the previous clip's duration. Spec violation; Resolve crashes. |
| `bad_adjacent_transitions.otio` | Two transitions back-to-back with no Clip or Gap between. Spec violation. |
| `bad_empty_track.otio` | A track with no children. Resolve writes incomplete project records. |
| `bad_invalid_marker_color.otio` | Marker color set to `"#FF0000"` instead of a `MarkerColor` enum value. |

## Files in this folder

```
generate_examples.py    Generator that produces every .otio file
validator.py            Standalone Resolve-safety validator (the canonical copy)
test_validator.py       Runs validator against every .otio and asserts expected outcome
*.otio                  Generated example files
```

## Running

Regenerate the example files (only needed if you edit `generate_examples.py`):

```bash
python3 generate_examples.py
```

Run the validator against every example and confirm each produces the expected outcome:

```bash
python3 test_validator.py
```

A clean run looks like:

```
Running 11 validator checks against examples in /…/examples

  [PASS] good_simple.otio                       (expected: good) — validated cleanly
  [PASS] good_resolve_safe.otio                 (expected: good) — validated cleanly
  [PASS] bad_lowercase_track_kind.otio          (expected: bad)  — correctly rejected (1 problem(s))
  [PASS] bad_bare_windows_path.otio             (expected: bad)  — correctly rejected (1 problem(s))
  [PASS] bad_mixed_rates.otio                   (expected: bad)  — correctly rejected (1 problem(s))
  [PASS] bad_negative_duration.otio             (expected: bad)  — correctly rejected (1 problem(s))
  [PASS] bad_zero_rate.otio                     (expected: bad)  — correctly rejected (2 problem(s))
  [PASS] bad_transition_overrun.otio            (expected: bad)  — correctly rejected (1 problem(s))
  [PASS] bad_adjacent_transitions.otio          (expected: bad)  — correctly rejected (2 problem(s))
  [PASS] bad_empty_track.otio                   (expected: bad)  — correctly rejected (1 problem(s))
  [PASS] bad_invalid_marker_color.otio          (expected: bad)  — correctly rejected (1 problem(s))

All 11 checks passed.
```

## Adding a new failure mode

When you discover a new way OTIO can break Resolve:

1. Add a check to `validator.py` that detects it.
2. Add a `bad_…otio` builder to `generate_examples.py` that produces the failure mode.
3. Add an entry to `EXPECTATIONS` in `test_validator.py`.
4. Run `python3 generate_examples.py && python3 test_validator.py`.
5. Document the failure mode in `../resolve_compatibility.md`.

The validator should always come first — if you don't have a check for it, the example file isn't useful as a regression test.

## Schema versions in these files

These files were generated against OTIO 0.18.x and use the schema versions OTIO emits by default for that release: `Timeline.1`, `Track.1`, `Stack.1`, `Clip.2`, `Gap.1`, `Transition.1`, `ExternalReference.1`, `RationalTime.1`, `TimeRange.1`. If you're running on a different OTIO version and want to regenerate against your local schema, just re-run `generate_examples.py`.

For Resolve-targeted writes, the validator's `export_for_resolve()` function downgrades schemas to the conservative target dict in `validator.py` (`RESOLVE_TARGET_SCHEMAS`). The example files here are generated **without** the downgrade so they show what current-day OTIO produces — that's the input to the validator, not the output.
