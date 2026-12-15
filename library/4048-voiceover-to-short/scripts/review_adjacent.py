"""Put every back-to-back pair that came from one take in front of your eyes.

This is a review aid, not a pass/fail gate, and the difference matters.

The problem it exists for: two cuts that play one after another can be sourced
0.8 s apart in a single camera move. On screen that is not a cut, it is a jump -
same character, same costume, same location, same shot size, the frame just
lurches. The perceptual repeat gate cannot see it. Measured on a real case, the
pair a viewer rejected was 94 differing dHash bits apart, while seven pairs in
the same video that the viewer was happy with measured 79 to 116 bits. Pixel
distance does not separate them. Neither does the gap in the source: the rejected
pair was 0.8 s apart and an accepted one was 0.36 s apart.

What separates them is whether the image actually changed - subject, shot size,
or location - and only a human eye settles that. So this finds the candidates and
renders them side by side. Look at the sheet. At every cut, something has to
change; if the answer is "the camera moved a bit", move one of them.

usage: review_adjacent.py [--gap-seconds 5] [--out work/index/adjacent.jpg]
"""
import argparse
import subprocess
from pathlib import Path

import cv2
import numpy as np

from cropgeom import FG_H, FG_W, ROOT, crop_window, load

TILE_W, TILE_H = 520, 293


def frame(source, cut, ms) -> np.ndarray:
    cw, ch, cx, cy = crop_window(source, cut)
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", f"{ms / 1000:.3f}",
         "-i", str(ROOT / source["path"]), "-frames:v", "1",
         "-vf", f"crop={cw}:{ch}:{cx}:{cy},scale={TILE_W}:{TILE_H}",
         "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(raw, np.uint8).reshape(TILE_H, TILE_W, 3).copy()


def label(img, text):
    cv2.rectangle(img, (0, 0), (TILE_W, 26), (0, 0, 0), -1)
    cv2.putText(img, text, (6, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 235, 255), 1)
    return img


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gap-seconds", type=float, default=5.0)
    ap.add_argument("--out", default="work/index/adjacent.jpg")
    args = ap.parse_args()

    sources, cuts = load()
    gap_ms = args.gap_seconds * 1000
    rows = []

    for earlier, later in zip(cuts[:-1], cuts[1:]):
        if earlier["sourceId"] != later["sourceId"]:
            continue
        if later["sourceStartMs"] >= earlier["sourceEndMs"]:
            distance = later["sourceStartMs"] - earlier["sourceEndMs"]
        elif earlier["sourceStartMs"] >= later["sourceEndMs"]:
            distance = earlier["sourceStartMs"] - later["sourceEndMs"]
        else:
            distance = 0
        if distance >= gap_ms:
            continue

        source = sources[earlier["sourceId"]]
        # The two frames that actually meet at the cut.
        out_frame = frame(source, earlier, earlier["sourceEndMs"] - 60)
        in_frame = frame(source, later, later["sourceStartMs"] + 60)
        label(out_frame, f"{earlier['id']} last  src {earlier['sourceEndMs']/1000:.1f}s")
        label(in_frame, f"{later['id']} first  src {later['sourceStartMs']/1000:.1f}s")
        divider = np.full((TILE_H, 6, 3), (0, 200, 255), np.uint8)
        rows.append(np.hstack([out_frame, divider, in_frame]))
        print(f"{earlier['id']} -> {later['id']}  source gap "
              f"{distance / 1000:.2f}s   ({earlier['spokenBeat'][:34]!r} then "
              f"{later['spokenBeat'][:34]!r})")

    if not rows:
        print("no back-to-back pair is sourced within "
              f"{args.gap_seconds:.1f}s of another - nothing to review")
        return

    sheet = np.vstack(rows)
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), sheet, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print()
    print(f"{len(rows)} pair(s) -> {out}")
    print("Look at each row. Across the divider, ask what changed: the subject, "
          "the shot size, or the location. If the only answer is 'the camera "
          "drifted', that is a jump, not a cut - move one of them.")


if __name__ == "__main__":
    main()
