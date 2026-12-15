#!/usr/bin/env python3

import argparse
import json
import math
import sys
from pathlib import Path

from PIL import Image


DEFAULT_PLANTED_STATES = ("idle", "waving", "waiting", "running", "review")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Inspect Codex Pet PNG frames for scale, baseline, and alpha consistency."
    )
    parser.add_argument("frames_root", type=Path)
    parser.add_argument("--cell-width", type=int, default=192)
    parser.add_argument("--cell-height", type=int, default=208)
    parser.add_argument("--strong-alpha", type=int, default=128)
    parser.add_argument("--baseline-tolerance", type=int, default=1)
    parser.add_argument(
        "--planted-states",
        default=",".join(DEFAULT_PLANTED_STATES),
        help="Comma-separated state names expected to keep a stable foot baseline.",
    )
    parser.add_argument("--json-out", type=Path)
    return parser.parse_args()


def bbox_for_alpha(pixels, width, height, threshold):
    coordinates = [
        (index % width, index // width)
        for index, pixel in enumerate(pixels)
        if pixel[3] >= threshold
    ]
    if not coordinates:
        return None

    xs, ys = zip(*coordinates)
    left, right = min(xs), max(xs)
    top, bottom = min(ys), max(ys)
    return {
        "left": left,
        "top": top,
        "right": right,
        "bottom": bottom,
        "width": right - left + 1,
        "height": bottom - top + 1,
    }


def inspect_frame(path, strong_alpha):
    with Image.open(path) as source:
        image = source.convert("RGBA")

    pixels = list(image.get_flattened_data())
    width, height = image.size
    visible_bbox = bbox_for_alpha(pixels, width, height, 1)
    strong_bbox = bbox_for_alpha(pixels, width, height, strong_alpha)
    strong_area = sum(pixel[3] >= strong_alpha for pixel in pixels)
    transparent_rgb_residue = sum(
        pixel[3] == 0 and pixel[:3] != (0, 0, 0) for pixel in pixels
    )

    return {
        "path": str(path),
        "width": width,
        "height": height,
        "visible_bbox": visible_bbox,
        "strong_bbox": strong_bbox,
        "strong_alpha_area": strong_area,
        "transparent_rgb_residue": transparent_rgb_residue,
    }


def summarize_state(frames, reference_area):
    visible_bottoms = [
        frame["visible_bbox"]["bottom"]
        for frame in frames
        if frame["visible_bbox"] is not None
    ]
    strong_areas = [frame["strong_alpha_area"] for frame in frames]
    scale_estimates = [
        math.sqrt(area / reference_area)
        for area in strong_areas
        if area > 0 and reference_area > 0
    ]

    return {
        "frame_count": len(frames),
        "baseline": {
            "min": min(visible_bottoms) if visible_bottoms else None,
            "max": max(visible_bottoms) if visible_bottoms else None,
            "delta": max(visible_bottoms) - min(visible_bottoms)
            if visible_bottoms
            else None,
        },
        "strong_alpha_area": {
            "min": min(strong_areas) if strong_areas else 0,
            "max": max(strong_areas) if strong_areas else 0,
        },
        "idle_area_scale_estimate": {
            "min": round(min(scale_estimates), 4) if scale_estimates else None,
            "max": round(max(scale_estimates), 4) if scale_estimates else None,
        },
    }


def collect_frames(root, strong_alpha):
    states = {}
    for state_dir in sorted(path for path in root.iterdir() if path.is_dir()):
        paths = sorted(state_dir.glob("*.png"))
        if paths:
            states[state_dir.name] = [
                inspect_frame(path, strong_alpha) for path in paths
            ]
    return states


def build_report(args):
    if not args.frames_root.is_dir():
        raise ValueError(f"Frames root is not a directory: {args.frames_root}")

    states = collect_frames(args.frames_root, args.strong_alpha)
    if not states:
        raise ValueError(f"No state PNG frames found under: {args.frames_root}")

    reference = states.get("idle", [None])[0]
    if reference is None:
        first_state = next(iter(states.values()))
        reference = first_state[0]

    reference_area = reference["strong_alpha_area"]
    planted_states = {
        name.strip() for name in args.planted_states.split(",") if name.strip()
    }
    errors = []
    warnings = []
    summaries = {}

    for state, frames in states.items():
        summaries[state] = summarize_state(frames, reference_area)
        for frame in frames:
            if (frame["width"], frame["height"]) != (
                args.cell_width,
                args.cell_height,
            ):
                errors.append(
                    f"{frame['path']}: expected "
                    f"{args.cell_width}x{args.cell_height}, got "
                    f"{frame['width']}x{frame['height']}"
                )
            if frame["visible_bbox"] is None:
                errors.append(f"{frame['path']}: frame is fully transparent")
            if frame["transparent_rgb_residue"] > 0:
                warnings.append(
                    f"{frame['path']}: "
                    f"{frame['transparent_rgb_residue']} transparent pixels retain RGB"
                )

        baseline_delta = summaries[state]["baseline"]["delta"]
        if (
            state in planted_states
            and baseline_delta is not None
            and baseline_delta > args.baseline_tolerance
        ):
            warnings.append(
                f"{state}: planted baseline varies by {baseline_delta}px "
                f"(tolerance {args.baseline_tolerance}px)"
            )

    return {
        "ok": not errors,
        "frames_root": str(args.frames_root),
        "expected_cell": {
            "width": args.cell_width,
            "height": args.cell_height,
        },
        "strong_alpha_threshold": args.strong_alpha,
        "reference_frame": reference["path"],
        "states": states,
        "summaries": summaries,
        "errors": errors,
        "warnings": warnings,
        "interpretation": (
            "Strong-alpha area gives only an approximate scale signal. "
            "Confirm head, torso, outline, expression, and motion visually."
        ),
    }


def main():
    args = parse_args()
    try:
        report = build_report(args)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    serialized = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(serialized + "\n", encoding="utf-8")

    print(
        f"Inspected {sum(len(frames) for frames in report['states'].values())} "
        f"frames across {len(report['states'])} states."
    )
    print(f"Errors: {len(report['errors'])}; warnings: {len(report['warnings'])}")
    for message in report["errors"]:
        print(f"ERROR: {message}")
    for message in report["warnings"]:
        print(f"WARNING: {message}")

    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
