#!/usr/bin/env python3
"""Register pet frame rows to a common lower-body anchor.

Use after hatch-pet extraction when a state changes horizontal placement because
a prop or wide gesture changed its extraction viewport.  One state-level
translation is applied to every frame, so deliberate within-row motion remains.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image


def parse_hex_color(value: str) -> tuple[int, int, int]:
    value = value.strip()
    if len(value) != 7 or not value.startswith("#"):
        raise argparse.ArgumentTypeError("expected chroma key as #RRGGBB")
    try:
        return tuple(int(value[index : index + 2], 16) for index in (1, 3, 5))
    except ValueError as error:
        raise argparse.ArgumentTypeError("expected chroma key as #RRGGBB") from error


def frame_paths(state_dir: Path) -> list[Path]:
    return sorted(path for path in state_dir.glob("*.png") if path.is_file())


def lower_body_anchor(image: Image.Image, alpha_threshold: int) -> tuple[float, int] | None:
    alpha = image.convert("RGBA").getchannel("A")
    bbox = alpha.getbbox()
    if bbox is None:
        return None
    height = bbox[3] - bbox[1]
    lower_band = max(bbox[1], bbox[3] - max(8, round(height * 0.22)))
    feet = [
        x
        for y in range(lower_band, bbox[3])
        for x in range(bbox[0], bbox[2])
        if alpha.getpixel((x, y)) > alpha_threshold
    ]
    if not feet:
        return None
    return ((min(feet) + max(feet) + 1) / 2, bbox[3])


def color_distance(pixel: tuple[int, int, int], key: tuple[int, int, int]) -> float:
    return math.sqrt(sum((channel - target) ** 2 for channel, target in zip(pixel, key)))


def harden_alpha(
    image: Image.Image,
    alpha_threshold: int,
    chroma_key: tuple[int, int, int],
    chroma_threshold: float,
) -> Image.Image:
    rgba = image.convert("RGBA")
    data = bytearray(rgba.tobytes())
    for index in range(0, len(data), 4):
        red, green, blue, alpha = data[index : index + 4]
        if alpha > alpha_threshold and color_distance((red, green, blue), chroma_key) > chroma_threshold:
            data[index + 3] = 255
        else:
            data[index : index + 4] = b"\x00\x00\x00\x00"
    return Image.frombytes("RGBA", rgba.size, bytes(data))


def translate(image: Image.Image, dx: int, dy: int) -> Image.Image:
    result = Image.new("RGBA", image.size, (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (dx, dy))
    return result


def choose_states(root: Path, requested: str) -> list[str]:
    available = sorted(path.name for path in root.iterdir() if path.is_dir())
    if requested == "all":
        return available
    states = [item.strip() for item in requested.split(",") if item.strip()]
    missing = [state for state in states if state not in available]
    if missing:
        raise SystemExit(f"missing state directories: {', '.join(missing)}")
    return states


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frames-root", required=True, type=Path)
    parser.add_argument("--reference-state", default="idle")
    parser.add_argument("--states", default="all", help="Comma-separated names or all.")
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--hard-alpha", action="store_true")
    parser.add_argument("--alpha-threshold", type=int, default=8)
    parser.add_argument("--chroma-key", type=parse_hex_color, default="#FF00FF")
    parser.add_argument("--chroma-threshold", type=float, default=96.0)
    args = parser.parse_args()

    root = args.frames_root.expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f"frames root does not exist: {root}")
    states = choose_states(root, args.states)
    reference_frames = frame_paths(root / args.reference_state)
    if not reference_frames:
        raise SystemExit(f"reference state has no frames: {args.reference_state}")
    reference = lower_body_anchor(Image.open(reference_frames[0]), args.alpha_threshold)
    if reference is None:
        raise SystemExit("could not determine lower-body anchor for reference frame")

    adjustments: dict[str, dict[str, object]] = {}
    failures: list[str] = []
    for state in states:
        paths = frame_paths(root / state)
        if not paths:
            failures.append(f"{state}: no frames")
            continue
        state_anchor = lower_body_anchor(Image.open(paths[0]), args.alpha_threshold)
        if state_anchor is None:
            failures.append(f"{state}: no lower-body anchor")
            continue
        dx = round(reference[0] - state_anchor[0])
        dy = round(reference[1] - state_anchor[1])
        adjustments[state] = {
            "source_anchor": {"x": state_anchor[0], "baseline": state_anchor[1]},
            "dx": dx,
            "dy": dy,
            "frames": [path.name for path in paths],
        }
        if not args.check_only:
            for path in paths:
                image = translate(Image.open(path), dx, dy)
                if args.hard_alpha:
                    image = harden_alpha(
                        image,
                        args.alpha_threshold,
                        args.chroma_key,
                        args.chroma_threshold,
                    )
                image.save(path)

    result = {
        "ok": not failures,
        "frames_root": str(root),
        "reference_state": args.reference_state,
        "reference_anchor": {"x": reference[0], "baseline": reference[1]},
        "check_only": args.check_only,
        "hard_alpha": args.hard_alpha,
        "adjustments": adjustments,
        "failures": failures,
    }
    target = args.manifest.expanduser().resolve() if args.manifest else None
    if target:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
