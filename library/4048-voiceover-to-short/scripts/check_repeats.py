"""Prove no shot is reused - by source range and by what the frames look like.

Two cuts can be disjoint in source time and still be the same shot to a viewer:
the same boss, same arena, same camera, two seconds apart. So this runs two
gates:

1. Range gate: no two cuts may share overlapping source time in the same file.
2. Perceptual gate: sample frames from every cut through the delivered crop,
   hash them, and flag any pair of cuts whose frames are too similar. A pair
   that trips this is a repeat even if the timestamps differ.

Exit code is non-zero if either gate fails.
"""
import json
import subprocess
import sys
from itertools import combinations
from pathlib import Path

import cv2
import numpy as np

from cropgeom import FG_H, FG_W, ROOT, crop_window, load

SAMPLES = 3            # frames sampled per cut (start / middle / end)
HASH_SIZE = 16         # dHash grid; 16x16 -> 256-bit hash
SIMILAR_BITS = 26      # <= this many differing bits means "looks the same"


def dhash(image: np.ndarray) -> np.ndarray:
    grey = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    small = cv2.resize(grey, (HASH_SIZE + 1, HASH_SIZE), interpolation=cv2.INTER_AREA)
    return (small[:, 1:] > small[:, :-1]).flatten()


def frame_at(source, cut, ms) -> np.ndarray:
    cw, ch, cx, cy = crop_window(source, cut)
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", f"{ms / 1000:.3f}",
         "-i", str(ROOT / source["path"]), "-frames:v", "1",
         "-vf", f"crop={cw}:{ch}:{cx}:{cy},scale=320:180",
         "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(180, 320, 3)


def main() -> None:
    sources, cuts = load()
    failures = []

    # --- gate 1: source range overlap -------------------------------------
    for a, b in combinations(cuts, 2):
        if a["sourceId"] != b["sourceId"]:
            continue
        lo = max(a["sourceStartMs"], b["sourceStartMs"])
        hi = min(a["sourceEndMs"], b["sourceEndMs"])
        if lo < hi:
            failures.append(
                f"RANGE {a['id']} and {b['id']} share {(hi - lo) / 1000:.2f}s of "
                f"{a['sourceId']} ({lo}-{hi} ms)")

    # --- gate 2: perceptual similarity ------------------------------------
    hashes = {}
    for cut in cuts:
        source = sources[cut["sourceId"]]
        span = cut["sourceEndMs"] - cut["sourceStartMs"]
        marks = [cut["sourceStartMs"] + round(span * f) for f in (0.08, 0.5, 0.92)]
        hashes[cut["id"]] = [dhash(frame_at(source, cut, m)) for m in marks]
        print(f"{cut['id']} hashed {len(marks)} frames", flush=True)

    print()
    worst = []
    for a, b in combinations(cuts, 2):
        distance = min(
            int(np.count_nonzero(ha != hb))
            for ha in hashes[a["id"]] for hb in hashes[b["id"]]
        )
        worst.append((distance, a["id"], b["id"], a["sourceId"] == b["sourceId"]))
        if distance <= SIMILAR_BITS:
            failures.append(
                f"LOOKALIKE {a['id']} and {b['id']} differ by only {distance} bits "
                f"({a['sourceId']} {a['sourceStartMs']}ms vs "
                f"{b['sourceId']} {b['sourceStartMs']}ms)")

    worst.sort()
    print("closest pairs (higher = more different; threshold "
          f"{SIMILAR_BITS}):")
    for distance, a_id, b_id, same in worst[:10]:
        print(f"  {distance:3d} bits  {a_id} / {b_id}"
              f"{'  [same source]' if same else ''}")

    report = ROOT / "qc" / "repeat-check.json"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps({
        "cuts": len(cuts),
        "similarBitsThreshold": SIMILAR_BITS,
        "closestPairs": [
            {"bits": d, "a": a, "b": b, "sameSource": s} for d, a, b, s in worst[:10]
        ],
        "failures": failures,
        "pass": not failures,
    }, indent=2), encoding="utf-8")

    print()
    if failures:
        print(f"FAIL ({len(failures)})")
        for line in failures:
            print("  " + line)
    else:
        print(f"PASS no repeated source range and no lookalike pair "
              f"(closest {worst[0][0]} bits)")
    print(f"-> {report}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
