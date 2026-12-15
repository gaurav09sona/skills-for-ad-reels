"""Measure the loop seam: the join from the last delivered frame back to frame 0.

A Short loops, so that join is the single most-viewed transition in the file and
the only cut no editor ever previews. Two things make it read badly:

  * a luminance cliff - the picture flashes dark-to-bright on every repeat;
  * a chroma cliff - the whole frame changes hue at once, which reads as a
    glitch rather than a restart.

This does NOT require the two frames to match. A held final image that returns to
the opening is the goal, but an edit can legitimately end somewhere else. What it
fails on is a jump big enough to look like a defect. Thresholds are deliberately
loose: they catch a cliff, not a stylistic choice.

usage: loop_seam.py <final.mp4> [--report qc/loop-seam.json]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

# What reads as a defect on a loop is a brightness FLASH and a black dropout -
# not "the last shot is a different shot". The first version of this gate scored
# mean per-pixel |dY|, which is large for ANY two dissimilar frames: it passed
# the hand-animated build only because that ending was deliberately match-cut to
# frame 0, and failed a perfectly good footage ending at 62. Score the change in
# overall level instead, and check separately that the final frame is not black.
MAX_LEVEL_JUMP = 28.0     # |mean L(last) - mean L(first)|, 0-255
MAX_CHROMA_JUMP = 34.0    # mean |dC| over the a*/b* planes
MIN_FINAL_RECT_L = 12.0   # the delivered rectangle must not fade to black
FG_Y, FG_H = 656, 608
HASH_SIZE = 16


def frame_count(path: str) -> int:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
         "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True).stdout.strip()
    return int(out.rstrip(","))


def grab(path: str, index: int) -> np.ndarray:
    """Exact frame by index - seeking by timestamp lands a frame either side."""
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path,
         "-vf", f"select=eq(n\\,{index})", "-frames:v", "1",
         "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
        capture_output=True, check=True).stdout
    if not raw:
        raise SystemExit(f"{path}: no frame decoded at index {index}")
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height", "-of", "csv=p=0:s=x", path],
        capture_output=True, text=True, check=True).stdout
    # csv=p=0 can emit a trailing separator and a trailing newline; take the
    # first non-empty line and keep only the two integer fields.
    line = next(l for l in probe.splitlines() if l.strip())
    w, h = (int(v) for v in line.strip().strip("x").split("x")[:2])
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3)


def dhash(image: np.ndarray) -> np.ndarray:
    grey = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    small = cv2.resize(grey, (HASH_SIZE + 1, HASH_SIZE), interpolation=cv2.INTER_AREA)
    return (small[:, 1:] > small[:, :-1]).flatten()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("final")
    ap.add_argument("--report", default="qc/loop-seam.json")
    args = ap.parse_args()

    total = frame_count(args.final)
    last, first = grab(args.final, total - 1), grab(args.final, 0)

    lab_last = cv2.cvtColor(last, cv2.COLOR_BGR2LAB).astype(np.float32)
    lab_first = cv2.cvtColor(first, cv2.COLOR_BGR2LAB).astype(np.float32)
    level = float(abs(lab_last[:, :, 0].mean() - lab_first[:, :, 0].mean()))
    pixel_delta = float(np.abs(lab_last[:, :, 0] - lab_first[:, :, 0]).mean())
    chroma = float(np.abs(lab_last[:, :, 1:] - lab_first[:, :, 1:]).mean())
    rect_l = float(cv2.cvtColor(last[FG_Y:FG_Y + FG_H], cv2.COLOR_BGR2LAB)[:, :, 0].mean())
    bits = int(np.count_nonzero(dhash(last) != dhash(first)))

    failures = []
    if level > MAX_LEVEL_JUMP:
        failures.append(f"brightness flash at the loop: level changes by "
                        f"{level:.1f} > {MAX_LEVEL_JUMP}")
    if rect_l < MIN_FINAL_RECT_L:
        failures.append(f"final frame is black in the delivered rectangle "
                        f"(L {rect_l:.1f} < {MIN_FINAL_RECT_L}) - a Short loops, so "
                        f"this is the most-seen frame and it takes the CTA with it")
    if chroma > MAX_CHROMA_JUMP:
        failures.append(f"chroma cliff at the loop: mean |dC| {chroma:.1f} "
                        f"> {MAX_CHROMA_JUMP}")

    report = {
        "file": args.final,
        "frames": total,
        "lastFrameIndex": total - 1,
        "levelJump": round(level, 2),
        "meanPixelLumaDelta": round(pixel_delta, 2),
        "finalRectL": round(rect_l, 2),
        "meanChromaDelta": round(chroma, 2),
        "dHashBits": bits,
        "maxLevelJump": MAX_LEVEL_JUMP,
        "minFinalRectL": MIN_FINAL_RECT_L,
        "maxChromaJump": MAX_CHROMA_JUMP,
        "failures": failures,
        "pass": not failures,
    }
    out = ROOT / args.report
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"frames {total}, comparing frame {total - 1} -> frame 0")
    print(f"  level jump {level:6.2f}  (limit {MAX_LEVEL_JUMP})")
    print(f"  final rect L {rect_l:6.2f}  (must exceed {MIN_FINAL_RECT_L})")
    print(f"  mean |dY| {pixel_delta:6.2f}  (informational - high whenever the "
          f"last shot is simply a different shot)")
    print(f"  mean |dC| {chroma:6.2f}  (limit {MAX_CHROMA_JUMP})")
    print(f"  dHash     {bits:6d} bits differing of {HASH_SIZE * HASH_SIZE} "
          f"(informational - a loop may legitimately be a new image)")
    print()
    if failures:
        print(f"FAIL ({len(failures)})")
        for line in failures:
            print("  " + line)
    else:
        print("PASS no brightness flash, no black final frame")
    print(f"-> {out}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
