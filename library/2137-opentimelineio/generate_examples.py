"""
Generate the example OTIO files used by test_validator.py and the SKILL.

Produces:
    good_simple.otio              - Minimal valid timeline
    good_resolve_safe.otio        - Comprehensive valid timeline that exercises
                                    every Resolve-safe pattern
    bad_lowercase_track_kind.otio - kind="video" instead of "Video"
    bad_bare_windows_path.otio    - target_url with backslashes
    bad_mixed_rates.otio          - clip at 23.976 in a 24fps timeline
    bad_negative_duration.otio    - duration with value < 0
    bad_zero_rate.otio            - RationalTime with rate=0
    bad_transition_overrun.otio   - transition in_offset > prev clip duration
    bad_adjacent_transitions.otio - two transitions back-to-back
    bad_empty_track.otio          - track with no children
    bad_invalid_marker_color.otio - marker color set to a hex string

Re-run this script if the OTIO library updates and you need to regenerate
schema versions, or if you change what each example demonstrates.

The "good" files are constructed via the OTIO API. The "bad" files start
from a good file and have specific JSON values surgically replaced — this
is the only reliable way to inject some bugs that the OTIO API would refuse
to construct in Python (e.g. invalid MarkerColor values).
"""
from __future__ import annotations
import json
import pathlib
import sys

import opentimelineio as otio
from opentimelineio.opentime import RationalTime, TimeRange


HERE = pathlib.Path(__file__).parent
RATE = 24.0


# --------------------------------------------------------------------------
# Builders
# --------------------------------------------------------------------------

def make_clip(
    name: str,
    source_path: str,
    source_in_frames: int,
    length_frames: int,
    source_total_frames: int = 1000,
    rate: float = RATE,
) -> otio.schema.Clip:
    return otio.schema.Clip(
        name=name,
        media_reference=otio.schema.ExternalReference(
            target_url=pathlib.Path(source_path).as_uri(),
            available_range=TimeRange(
                start_time=RationalTime(0, rate),
                duration=RationalTime(source_total_frames, rate),
            ),
        ),
        source_range=TimeRange(
            start_time=RationalTime(source_in_frames, rate),
            duration=RationalTime(length_frames, rate),
        ),
    )


def make_gap(length_frames: int, rate: float = RATE) -> otio.schema.Gap:
    return otio.schema.Gap(
        source_range=TimeRange(duration=RationalTime(length_frames, rate))
    )


def make_dissolve(in_frames: int, out_frames: int, rate: float = RATE) -> otio.schema.Transition:
    return otio.schema.Transition(
        name="Cross Dissolve",
        transition_type=otio.schema.TransitionTypes.SMPTE_Dissolve,
        in_offset=RationalTime(in_frames, rate),
        out_offset=RationalTime(out_frames, rate),
    )


def make_good_simple() -> otio.schema.Timeline:
    """Minimal valid timeline: one V track, two clips, a gap between."""
    tl = otio.schema.Timeline(name="Good Simple")
    v1 = otio.schema.Track(name="V1", kind=otio.schema.TrackKind.Video)
    tl.tracks.append(v1)

    v1.append(make_clip("A001", "/footage/A001.mov", 48, 120))
    v1.append(make_gap(24))
    v1.append(make_clip("A002", "/footage/A002.mov", 0, 96))

    return tl


def make_good_resolve_safe() -> otio.schema.Timeline:
    """
    Comprehensive valid timeline. Exercises:
      - multiple video and audio tracks
      - a transition between two clips
      - markers with valid enum colors
      - global_start_time set
      - drop-frame-aware metadata (here we use 24fps so it's False)
      - file:// URI target_urls including a path with a space
    """
    tl = otio.schema.Timeline(name="Good Resolve Safe")
    tl.global_start_time = RationalTime(86400, RATE)  # 01:00:00:00 at 24fps
    tl.metadata.setdefault("Resolve_OTIO", {})
    tl.metadata["Resolve_OTIO"]["drop_frame"] = False

    v1 = otio.schema.Track(name="V1", kind=otio.schema.TrackKind.Video)
    v2 = otio.schema.Track(name="V2", kind=otio.schema.TrackKind.Video)
    a1 = otio.schema.Track(name="A1", kind=otio.schema.TrackKind.Audio)
    tl.tracks.extend([v1, v2, a1])

    # V1: clip, transition, clip
    a = make_clip("A001", "/Volumes/My Footage/A001.mov", 48, 120)
    b = make_clip("A002", "/Volumes/My Footage/A002.mov", 0, 96)
    a.markers.append(otio.schema.Marker(
        name="hero shot",
        color=otio.schema.MarkerColor.RED,
        marked_range=TimeRange(
            start_time=RationalTime(60, RATE),
            duration=RationalTime(0, RATE),
        ),
    ))
    v1.append(a)
    v1.append(make_dissolve(12, 12))
    v1.append(b)

    # V2: gap, clip (overlay)
    v2.append(make_gap(60))
    v2.append(make_clip("OVERLAY", "/Volumes/My Footage/overlay.mov", 0, 48))
    # Pad V2 so it's not shorter than V1
    v2.append(make_gap(120))

    # A1: matches V1 timing
    a1.append(make_clip("A001_audio", "/Volumes/My Footage/A001.mov", 48, 120))
    a1.append(make_clip("A002_audio", "/Volumes/My Footage/A002.mov", 0, 96))

    return tl


# --------------------------------------------------------------------------
# JSON-level surgery for bad files
# --------------------------------------------------------------------------

def write_otio(timeline: otio.schema.Timeline, path: pathlib.Path) -> None:
    otio.adapters.write_to_file(timeline, str(path))


def write_json(data: dict, path: pathlib.Path) -> None:
    path.write_text(json.dumps(data, indent=4))


def load_json(path: pathlib.Path) -> dict:
    return json.loads(path.read_text())


def make_bad_files() -> None:
    """Generate each bad file by mutating a fresh good_simple base."""

    # --- bad_lowercase_track_kind.otio ---
    base = load_json(HERE / "good_simple.otio")
    base["tracks"]["children"][0]["kind"] = "video"  # lowercase
    base["name"] = "Bad: lowercase track kind"
    write_json(base, HERE / "bad_lowercase_track_kind.otio")

    # --- bad_bare_windows_path.otio ---
    # Schema uses media_references[active_key] dict; mutate the active one.
    base = load_json(HERE / "good_simple.otio")
    clip0 = base["tracks"]["children"][0]["children"][0]
    active = clip0["active_media_reference_key"]
    clip0["media_references"][active]["target_url"] = "C:\\Footage\\A001.mov"
    base["name"] = "Bad: bare Windows path in target_url"
    write_json(base, HERE / "bad_bare_windows_path.otio")

    # --- bad_mixed_rates.otio ---
    # Build a fresh one mixing rates: track at 24, clip at 23.976
    tl = otio.schema.Timeline(name="Bad: mixed rates")
    v1 = otio.schema.Track(name="V1", kind=otio.schema.TrackKind.Video)
    tl.tracks.append(v1)
    v1.append(make_clip("A001_24", "/footage/A001.mov", 48, 120, rate=24.0))
    # This second clip is at 23.976 — rate mismatch with the first
    v1.append(make_clip(
        "A002_23976", "/footage/A002.mov", 0, 96,
        rate=24000.0 / 1001.0,
    ))
    write_otio(tl, HERE / "bad_mixed_rates.otio")

    # --- bad_negative_duration.otio ---
    base = load_json(HERE / "good_simple.otio")
    clip0 = base["tracks"]["children"][0]["children"][0]
    clip0["source_range"]["duration"]["value"] = -10
    base["name"] = "Bad: negative duration"
    write_json(base, HERE / "bad_negative_duration.otio")

    # --- bad_zero_rate.otio ---
    base = load_json(HERE / "good_simple.otio")
    clip0 = base["tracks"]["children"][0]["children"][0]
    clip0["source_range"]["start_time"]["rate"] = 0
    base["name"] = "Bad: zero rate"
    write_json(base, HERE / "bad_zero_rate.otio")

    # --- bad_transition_overrun.otio ---
    # Build with a transition whose in_offset exceeds the previous clip's duration.
    tl = otio.schema.Timeline(name="Bad: transition overrun")
    v1 = otio.schema.Track(name="V1", kind=otio.schema.TrackKind.Video)
    tl.tracks.append(v1)
    short_clip = make_clip("SHORT", "/footage/short.mov", 0, 10)  # 10 frames
    v1.append(short_clip)
    # in_offset of 30 frames eats into a 10-frame previous clip — illegal
    v1.append(make_dissolve(30, 12))
    v1.append(make_clip("A002", "/footage/A002.mov", 0, 96))
    write_otio(tl, HERE / "bad_transition_overrun.otio")

    # --- bad_adjacent_transitions.otio ---
    # Two transitions back-to-back
    tl = otio.schema.Timeline(name="Bad: adjacent transitions")
    v1 = otio.schema.Track(name="V1", kind=otio.schema.TrackKind.Video)
    tl.tracks.append(v1)
    v1.append(make_clip("A001", "/footage/A001.mov", 0, 60))
    v1.append(make_dissolve(12, 12))
    v1.append(make_dissolve(12, 12))  # adjacent — illegal
    v1.append(make_clip("A002", "/footage/A002.mov", 0, 60))
    write_otio(tl, HERE / "bad_adjacent_transitions.otio")

    # --- bad_empty_track.otio ---
    tl = otio.schema.Timeline(name="Bad: empty track")
    v1 = otio.schema.Track(name="V1", kind=otio.schema.TrackKind.Video)
    v2 = otio.schema.Track(name="V2", kind=otio.schema.TrackKind.Video)  # empty
    tl.tracks.extend([v1, v2])
    v1.append(make_clip("A001", "/footage/A001.mov", 0, 60))
    write_otio(tl, HERE / "bad_empty_track.otio")

    # --- bad_invalid_marker_color.otio ---
    # OTIO's Python API is permissive with marker colors (it's a string field),
    # so we can construct one with a bogus value directly.
    tl = otio.schema.Timeline(name="Bad: invalid marker color")
    v1 = otio.schema.Track(name="V1", kind=otio.schema.TrackKind.Video)
    tl.tracks.append(v1)
    clip = make_clip("A001", "/footage/A001.mov", 0, 60)
    bad_marker = otio.schema.Marker(
        name="hex color marker",
        color="#FF0000",  # not a MarkerColor enum value
        marked_range=TimeRange(
            start_time=RationalTime(10, RATE),
            duration=RationalTime(0, RATE),
        ),
    )
    clip.markers.append(bad_marker)
    v1.append(clip)
    write_otio(tl, HERE / "bad_invalid_marker_color.otio")


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main() -> int:
    print("Generating good files...")
    write_otio(make_good_simple(), HERE / "good_simple.otio")
    write_otio(make_good_resolve_safe(), HERE / "good_resolve_safe.otio")

    print("Generating bad files...")
    make_bad_files()

    print("\nFiles written to:", HERE)
    for p in sorted(HERE.glob("*.otio")):
        print(f"  {p.name} ({p.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
