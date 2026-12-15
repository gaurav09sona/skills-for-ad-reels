"""Prove nothing is drawn inside the locked gameplay rectangle.

The format forbids any overlay over x=0 y=656 w=1080 h=608. Rather than eyeball
it, compare that rectangle in the delivered file against the same rectangle in
the precomposed background: Remotion only draws the header, captions and rail on
top, so if the strip is untouched the two must agree to within re-encode noise.

Any caption, rail or flash that leaked into the rectangle shows up as a large
localised difference, which the row profile then points at.

usage: check_gameplay_rect.py <final.mp4> <background.mp4> [--frames 24]
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

RECT_X, RECT_Y, RECT_W, RECT_H = 0, 656, 1080, 608
CANVAS_W, CANVAS_H = 1080, 1920
# A second H.264 generation moves a few LSBs across the whole strip; a drawn
# element instead puts a large deviation on a contiguous block of rows. So the
# verdict rests on those two shapes, not on the whole-strip mean, which drifts
# with how much fine detail a shot happens to contain.
MAX_HOT_PIXEL_FRACTION = 0.01    # share of pixels allowed to differ by >24/255
MAX_ROW_MEAN_DIFF = 20.0         # worst single rectangle row, in 0-255 levels
SEARCH = 2                       # +/- frames searched when matching the pair


def frame_count(path: str) -> int:
    """Decoded frame count. Never guess this: the default used to be a constant
    left over from a previous run, which sampled past the end of a shorter file
    and died in numpy with an unreadable IndexError."""
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
         "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return int(out.rstrip(","))  # csv=p=0 still emits a trailing separator


def strips(path: str, frame: int, count: int = 1) -> np.ndarray:
    """Decode `count` consecutive rectangle crops starting at `frame`."""
    start = max(0, frame)
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-accurate_seek", "-ss", f"{start / 60:.4f}",
         "-i", path, "-frames:v", str(count),
         "-vf", f"crop={RECT_W}:{RECT_H}:{RECT_X}:{RECT_Y}",
         "-f", "rawvideo", "-pix_fmt", "gray", "-"],
        capture_output=True, check=True,
    ).stdout
    got = len(raw) // (RECT_W * RECT_H)
    if got == 0:
        raise SystemExit(
            f"{path}: no frame decoded at frame {frame}. The sample window is "
            f"past the end of the file - check --total-frames."
        )
    return (np.frombuffer(raw, dtype=np.uint8)[: got * RECT_W * RECT_H]
            .reshape(got, RECT_H, RECT_W).astype(np.int16))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("final")
    ap.add_argument("background")
    ap.add_argument("--frames", type=int, default=24)
    ap.add_argument("--total-frames", type=int, default=None,
                    help="defaults to the delivered file's own decoded frame "
                         "count. Do not hardcode a per-run constant here.")
    ap.add_argument("--skip-before", type=int, default=0,
                    help="first frame to sample. The music master applies the "
                         "requested entry punch (canvas scale + exposure) over "
                         "frames 0-13; that is a whole-canvas transform, not an "
                         "overlay, so it is excluded explicitly rather than "
                         "silently absorbed into the thresholds.")
    ap.add_argument("--report", default=None)
    args = ap.parse_args()

    total = args.total_frames or frame_count(args.final)
    first = max(SEARCH + 1, args.skip_before)
    samples = np.linspace(first, total - SEARCH - 2, args.frames).astype(int)
    print(f"sampling {args.frames} frames from {first} to {total - SEARCH - 2} "
          f"(file has {total})")
    rows = []
    worst = None
    for frame in samples:
        delivered = strips(args.final, int(frame))[0]
        # Seeking two encodes to the same timestamp can land a frame apart, and
        # in fast motion that alone dwarfs any overlay. Match against a small
        # window and keep the best fit: a drawn element survives every offset.
        window = strips(args.background, int(frame) - SEARCH, 2 * SEARCH + 1)
        candidates = [np.abs(delivered - source) for source in window]
        diff = min(candidates, key=lambda d: d.mean())
        offset = int(np.argmin([d.mean() for d in candidates])) - SEARCH
        mean = float(diff.mean())
        hot = float((diff > 24).mean())
        row_peak = float(diff.mean(axis=1).max())
        rows.append({"frame": int(frame), "meanDiff": round(mean, 3),
                     "hotFraction": round(hot, 5),
                     "worstRowMeanDiff": round(row_peak, 3),
                     "bestOffsetFrames": offset})
        print(f"frame {frame:5d}  mean {mean:6.3f}  hot {hot * 100:6.3f}%  "
              f"worst row {row_peak:5.1f}  offset {offset:+d}")
        if worst is None or mean > worst[1]:
            worst = (int(frame), mean, hot, diff)

    means = [r["meanDiff"] for r in rows]
    hots = [r["hotFraction"] for r in rows]
    row_peaks = [r["worstRowMeanDiff"] for r in rows]
    ok = max(hots) <= MAX_HOT_PIXEL_FRACTION and max(row_peaks) <= MAX_ROW_MEAN_DIFF

    print()
    print(f"rectangle x={RECT_X} y={RECT_Y} w={RECT_W} h={RECT_H} "
          f"(bottom edge y={RECT_Y + RECT_H})")
    if args.skip_before:
        print(f"sampled from frame {first} (entry punch window excluded)")
    print(f"worst frame {worst[0]}: whole-strip mean {worst[1]:.3f} "
          f"(context only)")
    print(f"max hot pixels   {max(hots) * 100:.3f}%  "
          f"(limit {MAX_HOT_PIXEL_FRACTION * 100}%)")
    print(f"max row deviation {max(row_peaks):.1f} levels  "
          f"(limit {MAX_ROW_MEAN_DIFF})")
    worst_row_frame = rows[int(np.argmax(row_peaks))]
    profile = np.abs(worst[3]).mean(axis=1)
    peak = int(np.argmax(profile))
    print(f"  worst row sits at rectangle row {peak} (canvas y={RECT_Y + peak}) "
          f"on frame {worst_row_frame['frame']}")
    print()
    print("PASS the gameplay rectangle carries only the precomposed footage"
          if ok else
          "FAIL something is drawn inside the gameplay rectangle")

    if args.report:
        Path(args.report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report).write_text(json.dumps({
            "rect": {"x": RECT_X, "y": RECT_Y, "w": RECT_W, "h": RECT_H,
                     "canvas": [CANVAS_W, CANVAS_H]},
            "sampledFromFrame": int(first),
            "samples": rows,
            "maxMeanDiff": round(max(means), 3),
            "maxHotFraction": round(max(hots), 5),
            "maxRowMeanDiff": round(max(row_peaks), 3),
            "limits": {"hotFraction": MAX_HOT_PIXEL_FRACTION,
                       "rowMeanDiff": MAX_ROW_MEAN_DIFF},
            "pass": bool(ok),
        }, indent=2), encoding="utf-8")
        print(f"-> {args.report}")

    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
