#!/usr/bin/env python3
"""
Normalize a new BGM file to the project's standard loudness (-30 LUFS).

Usage:
    python scripts/normalize_bgm.py --input path/to/source.mp3 --output public/bgm/default-tutorial-bgm.mp3

The default behavior matches the project standard. If the BGM file is already
close to the target, this script will still re-encode it for consistency.
"""
import argparse
import subprocess
from pathlib import Path

DEFAULT_LUFS = -30
DEFAULT_TP = -1
DEFAULT_LRA = 11


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--lufs", type=float, default=DEFAULT_LUFS)
    ap.add_argument("--true-peak", type=float, default=DEFAULT_TP)
    ap.add_argument("--lra", type=int, default=DEFAULT_LRA)
    args = ap.parse_args()

    inp = Path(args.input)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(out.suffix + ".tmp")

    filter_ = f"loudnorm=I={args.lufs}:TP={args.true_peak}:LRA={args.lra}"
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", str(inp),
           "-af", filter_, "-ar", "44100", "-ac", "2",
           "-codec:a", "libmp3lame", "-b:a", "192k", "-y", str(tmp)]
    print("$", " ".join(cmd))
    subprocess.run(cmd, check=True)

    out.unlink(missing_ok=True)
    tmp.rename(out)
    print(f"wrote {out} (loudnorm I={args.lufs} LUFS)")

    # verify
    res = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(out),
                          "-af", "volumedetect", "-vn", "-f", "null", "-"],
                         capture_output=True, text=True, check=True)
    for line in res.stderr.splitlines():
        if "mean_volume" in line or "max_volume" in line:
            print(line.strip())


if __name__ == "__main__":
    main()