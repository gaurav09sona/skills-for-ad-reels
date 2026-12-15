"""Fail on any black stretch, before paying for a render.

The delivered QC runs blackdetect on the finished MP4, which is the right place
to catch it but the most expensive place to learn about it: one cut whose source
ran into an uploader's outro fade cost a full re-render. This runs the same
detector on the precomposed background so the same mistake costs one cut rebuild
instead.

usage: check_black.py <video> [--report qc/black.json]
"""
import argparse
import json
import re
import subprocess
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--duration", type=float, default=0.12,
                    help="shortest black run that counts, in seconds")
    ap.add_argument("--report", default=None)
    args = ap.parse_args()

    proc = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", args.video, "-vf",
         f"blackdetect=d={args.duration}:pic_th=0.98:pix_th=0.06",
         "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    segments = [
        {"startS": float(m.group(1)), "endS": float(m.group(2))}
        for m in re.finditer(r"black_start:([\d.]+) black_end:([\d.]+)", proc.stderr)
    ]

    print(f"{args.video}")
    if segments:
        print(f"FAIL {len(segments)} black stretch(es) of at least "
              f"{args.duration}s:")
        for seg in segments:
            print(f"  {seg['startS']:8.3f} -> {seg['endS']:8.3f}s "
                  f"({seg['endS'] - seg['startS']:.3f}s)")
        print("\nFind the cut covering that timeline range in "
              "work/semantic_visual_map.json and check its source in-point - the "
              "usual cause is running into an uploader's outro fade or a scene "
              "transition to black.")
    else:
        print("PASS no black stretch")

    if args.report:
        Path(args.report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report).write_text(json.dumps({
            "video": args.video,
            "minDurationS": args.duration,
            "blackSegments": segments,
            "pass": not segments,
        }, indent=2), encoding="utf-8")
        print(f"-> {args.report}")

    raise SystemExit(1 if segments else 0)


if __name__ == "__main__":
    main()
