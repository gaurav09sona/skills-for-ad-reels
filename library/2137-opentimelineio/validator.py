"""
Standalone Resolve-safety validator for OTIO timelines.

This is the canonical implementation. The version in ../recipes.md is a copy;
keep them in sync if either changes.

Usage:
    from validator import validate_for_resolve, ValidationError
    timeline = otio.adapters.read_from_file("edit.otio")
    try:
        validate_for_resolve(timeline, expected_rate=24.0)
    except ValidationError as e:
        for problem in e.problems:
            print(problem)
"""
from __future__ import annotations
from typing import List
import opentimelineio as otio


class ValidationError(Exception):
    """Raised when a timeline contains issues known to break Resolve import."""

    def __init__(self, problems: List[str]):
        self.problems = problems
        super().__init__(
            f"OTIO not safe for Resolve import ({len(problems)} problem(s)):\n  "
            + "\n  ".join(problems)
        )


def validate_for_resolve(timeline: otio.schema.Timeline, expected_rate: float) -> None:
    """
    Walk a Timeline and raise ValidationError on any condition known to crash
    Resolve or corrupt destination project files.

    Args:
        timeline: The OTIO Timeline to validate.
        expected_rate: The intended timeline rate (e.g. 24.0, 30000/1001).
                       All clip rates must match this.

    Raises:
        ValidationError: with .problems listing every issue found.
    """
    problems: List[str] = []

    # --- Track-level checks ---
    valid_kinds = (otio.schema.TrackKind.Video, otio.schema.TrackKind.Audio)
    for track in timeline.tracks:
        if track.kind not in valid_kinds:
            problems.append(
                f"Track '{track.name}': invalid kind {track.kind!r} "
                f"(must be TrackKind.Video or TrackKind.Audio)"
            )
        if len(list(track)) == 0:
            problems.append(f"Track '{track.name}': empty (has no children)")

    # --- Time validity (rates > 0, durations >= 0) ---
    for item in timeline.find_children():
        tr = getattr(item, "source_range", None)
        if tr is None:
            continue
        if tr.start_time.rate <= 0:
            problems.append(
                f"Item '{item.name}': source_range.start_time.rate "
                f"is {tr.start_time.rate} (must be > 0)"
            )
        if tr.duration.rate <= 0:
            problems.append(
                f"Item '{item.name}': source_range.duration.rate "
                f"is {tr.duration.rate} (must be > 0)"
            )
        if tr.duration.value < 0:
            problems.append(
                f"Item '{item.name}': negative duration "
                f"{tr.duration.value} (must be >= 0)"
            )

    # --- Rate consistency: clip rate matches timeline rate ---
    for track in timeline.tracks:
        for item in track:
            if isinstance(item, otio.schema.Transition):
                continue
            if not hasattr(item, "source_range") or item.source_range is None:
                continue
            r = item.source_range.start_time.rate
            if abs(r - expected_rate) > 1e-9:
                problems.append(
                    f"Item '{item.name}' on track '{track.name}': rate {r} "
                    f"does not match timeline rate {expected_rate}"
                )

    # --- target_url URI format ---
    for clip in timeline.find_clips():
        ref = clip.media_reference
        if not isinstance(ref, otio.schema.ExternalReference):
            continue
        url = ref.target_url
        # Must have a URI scheme
        if "://" not in url:
            # Bare path: detect both Windows and POSIX styles
            if len(url) > 1 and (url[1] == ":" or url.startswith("/") or url.startswith("\\")):
                problems.append(
                    f"Clip '{clip.name}': target_url is a bare path "
                    f"({url!r}) — use file:// URI form"
                )
            else:
                problems.append(
                    f"Clip '{clip.name}': target_url has no scheme ({url!r})"
                )
            continue
        # Detect Windows backslashes inside what claims to be a URI
        if "\\" in url:
            problems.append(
                f"Clip '{clip.name}': target_url contains backslashes "
                f"({url!r}) — URIs must use forward slashes"
            )

    # --- Transition rules ---
    for track in timeline.tracks:
        children = list(track)
        for i, item in enumerate(children):
            if not isinstance(item, otio.schema.Transition):
                continue

            prev = children[i - 1] if i > 0 else None
            nxt = children[i + 1] if i + 1 < len(children) else None

            # No leading neighbor or leading neighbor is also a transition
            if prev is None:
                problems.append(
                    f"Track '{track.name}' index {i}: transition has no "
                    f"preceding item (head transitions need a leading Gap)"
                )
                continue
            if isinstance(prev, otio.schema.Transition):
                problems.append(
                    f"Track '{track.name}' index {i}: transition is adjacent "
                    f"to another transition (need Clip or Gap between them)"
                )
                continue

            # Same for trailing neighbor
            if nxt is None:
                problems.append(
                    f"Track '{track.name}' index {i}: transition has no "
                    f"following item (tail transitions need a trailing Gap)"
                )
                continue
            if isinstance(nxt, otio.schema.Transition):
                problems.append(
                    f"Track '{track.name}' index {i}: transition is adjacent "
                    f"to another transition (need Clip or Gap between them)"
                )
                continue

            # in_offset / out_offset must not exceed neighbor durations
            try:
                prev_dur = prev.duration().rescaled_to(item.in_offset.rate).value
                if item.in_offset.value > prev_dur:
                    problems.append(
                        f"Track '{track.name}' index {i}: in_offset "
                        f"{item.in_offset.value} exceeds previous item duration "
                        f"{prev_dur}"
                    )
            except Exception as e:
                problems.append(
                    f"Track '{track.name}' index {i}: could not compute "
                    f"previous duration ({e})"
                )

            try:
                nxt_dur = nxt.duration().rescaled_to(item.out_offset.rate).value
                if item.out_offset.value > nxt_dur:
                    problems.append(
                        f"Track '{track.name}' index {i}: out_offset "
                        f"{item.out_offset.value} exceeds following item "
                        f"duration {nxt_dur}"
                    )
            except Exception as e:
                problems.append(
                    f"Track '{track.name}' index {i}: could not compute "
                    f"following duration ({e})"
                )

    # --- Marker colors must be MarkerColor enum values ---
    # MarkerColor is a pybind11 class whose values are uppercase string
    # constants exposed as class attributes (PINK, RED, ...).
    valid_colors = {
        getattr(otio.schema.MarkerColor, name)
        for name in dir(otio.schema.MarkerColor)
        if name.isupper() and not name.startswith("_")
    }
    for item in timeline.find_children():
        if not hasattr(item, "markers"):
            continue
        for m in item.markers:
            if m.color not in valid_colors:
                problems.append(
                    f"Item '{item.name}': marker '{m.name}' has invalid "
                    f"color {m.color!r} (must be a MarkerColor enum value)"
                )

    if problems:
        raise ValidationError(problems)


# Schema target dict for Resolve compatibility — used by export_for_resolve.
# These versions are conservative and known to round-trip cleanly with
# Resolve 18 / 19 / 20. Update by inspecting an OTIO file Resolve itself
# exports (see resolve_compatibility.md "Diagnostic" section).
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


def export_for_resolve(
    timeline: otio.schema.Timeline,
    output_path: str,
    expected_rate: float,
    drop_frame: bool = False,
) -> None:
    """
    End-to-end safe export pipeline for Resolve targets.

    1. Validates the timeline.
    2. Sets explicit drop-frame metadata.
    3. Writes with schema downgrade.
    4. Reads back to confirm round-trip integrity.
    """
    validate_for_resolve(timeline, expected_rate)

    timeline.metadata.setdefault("Resolve_OTIO", {})
    timeline.metadata["Resolve_OTIO"]["drop_frame"] = drop_frame

    otio.adapters.write_to_file(
        timeline, output_path, target_schema_versions=RESOLVE_TARGET_SCHEMAS
    )

    # Round-trip sanity check
    rt = otio.adapters.read_from_file(output_path)
    if len(list(rt.tracks)) != len(list(timeline.tracks)):
        raise RuntimeError(
            f"Round-trip lost tracks: wrote {len(list(timeline.tracks))}, "
            f"read back {len(list(rt.tracks))}"
        )
