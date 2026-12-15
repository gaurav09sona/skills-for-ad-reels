#!/usr/bin/env python3
"""Read exact colours from a frame of a reference video instead of guessing them.

  tools/sample_colors.sh ref.mp4 --at 1.0 900,1065 1075,915 1080,1090

Prints each point (in video pixels) and its hex colour. For a lit or glowing state, sample
that moment too, then blend between the two colours in code (never swap one for the other).
Python standard library only.

Run it through tools/sample_colors.sh, which checks the arguments, decodes one frame with
ffmpeg and pipes it as RGB24 to this script on stdin. This script runs no commands.
"""
import argparse
import re
import sys


def size(value):
    """WxH in whole pixels."""
    m = re.fullmatch(r"(\d+)x(\d+)", value)
    if not m or 0 in (int(m[1]), int(m[2])):
        raise argparse.ArgumentTypeError(f"expected WxH in whole pixels: {value!r}")
    return int(m[1]), int(m[2])


def point(value):
    """x,y in whole pixels."""
    if not re.fullmatch(r"\d+,\d+", value):
        raise argparse.ArgumentTypeError(f"point must be x,y in whole pixels: {value!r}")
    return tuple(map(int, value.split(",")))


def main():
    ap = argparse.ArgumentParser(description="Sample hex colours at points of one RGB24 frame read from stdin.")
    ap.add_argument("--size", type=size, required=True, help="frame size, WxH")
    ap.add_argument("points", type=point, nargs="+", help="x,y in video pixels")
    a = ap.parse_args()

    w, h = a.size
    raw = sys.stdin.buffer.read()
    if len(raw) < w * h * 3:
        sys.exit(f"expected one {w}x{h} RGB24 frame on stdin, got {len(raw)} bytes")
    for x, y in a.points:
        if not (0 <= x < w and 0 <= y < h):
            print(f"{x},{y}  outside the {w}x{h} frame")
            continue
        i = (y * w + x) * 3
        print(f"{x},{y}  #{raw[i]:02X}{raw[i + 1]:02X}{raw[i + 2]:02X}")


if __name__ == "__main__":
    main()
