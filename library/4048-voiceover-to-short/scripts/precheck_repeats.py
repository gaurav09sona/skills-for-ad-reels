"""Run the perceptual half of the repeat gate straight off the scene functions.

`check_repeats.py` samples the *encoded* stage, which means every iteration on a
lookalike pair costs a full 4201-frame generation - about 50 minutes here. This
reproduces the same measurement (same 0.08/0.5/0.92 sample points, same 320x180
grayscale dHash, same 26-bit threshold) by calling render_stage directly, so a
composition fix can be checked in seconds.

It is a pre-check, not a replacement: encoding shifts a few pixels, so the real
gate still has to run on the delivered file. Treat a margin under ~4 bits here as
too close to call.

usage: precheck_repeats.py
"""
import importlib.util
import sys
from itertools import combinations
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
_spec = importlib.util.spec_from_file_location(
    "gvv", ROOT / "scripts" / "generate_viral_visuals.py")
gvv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gvv)

HASH_SIZE = 16
SIMILAR_BITS = 26
TOO_CLOSE = SIMILAR_BITS + 4


def dhash(image: np.ndarray) -> np.ndarray:
    small = cv2.resize(image, (320, 180), interpolation=cv2.INTER_AREA)
    grey = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    tiny = cv2.resize(grey, (HASH_SIZE + 1, HASH_SIZE), interpolation=cv2.INTER_AREA)
    return (tiny[:, 1:] > tiny[:, :-1]).flatten()


def main() -> None:
    hashes = {}
    for cut_id, from_ms, to_ms, _fn in gvv.CUTS:
        span = to_ms - from_ms
        marks = [from_ms + round(span * f) for f in (0.08, 0.5, 0.92)]
        hashes[cut_id] = [dhash(gvv.render_stage(round(m * gvv.FPS / 1000)))
                          for m in marks]
        print(f"  hashed {cut_id}", flush=True)

    worst = []
    for a, b in combinations([c[0] for c in gvv.CUTS], 2):
        distance = min(int(np.count_nonzero(ha != hb))
                       for ha in hashes[a] for hb in hashes[b])
        worst.append((distance, a, b))
    worst.sort()

    print(f"\nclosest pairs (threshold {SIMILAR_BITS}, "
          f"want >= {TOO_CLOSE} for margin):")
    for distance, a, b in worst[:12]:
        flag = "FAIL" if distance <= SIMILAR_BITS else (
            "tight" if distance < TOO_CLOSE else "ok")
        print(f"  {distance:3d} bits  {flag:5s}  {a} / {b}")

    failures = [w for w in worst if w[0] <= SIMILAR_BITS]
    tight = [w for w in worst if SIMILAR_BITS < w[0] < TOO_CLOSE]
    print()
    if failures:
        print(f"WOULD FAIL: {len(failures)} pair(s) at or under {SIMILAR_BITS} bits")
    elif tight:
        print(f"no failures, but {len(tight)} pair(s) within {TOO_CLOSE} bits - "
              f"encoding could push these over")
    else:
        print(f"clear: closest pair {worst[0][0]} bits")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
