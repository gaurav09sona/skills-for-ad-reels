"""Two-stage loudness mastering.

`voice` prepares the narration bed Remotion renders against. `final` measures the
encoded deliverable and applies a gain calculated from that measurement, so the
number is never a copied constant.
"""
import json
import subprocess
import sys
from pathlib import Path


def measure(path: str) -> dict:
    proc = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", path, "-af",
         "loudnorm=I=-14:TP=-1.3:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    tail = proc.stderr[proc.stderr.rfind("{"):]
    return json.loads(tail[: tail.rfind("}") + 1])


def voice(src: str, dst: str) -> None:
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-i", src, "-af",
         "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2",
         "-c:a", "pcm_s16le", "-y", dst],
        check=True,
    )
    print(json.dumps(measure(dst), indent=2))


def final(src: str, dst: str, frames: int) -> None:
    before = measure(src)
    measured_i = float(before["input_i"])
    measured_tp = float(before["input_tp"])
    # Drive to the loudness target and let the limiter hold the ceiling. Gating
    # the gain on the input's true peak instead would let one transient - the
    # entry bass hit - set the level for the whole 68 s programme.
    gain = min(-14.0 - measured_i, 6.0)
    print(f"measured I={measured_i:.2f} LUFS  TP={measured_tp:.2f} dBTP  "
          f"-> gain {gain:+.2f} dB (peaks held by limiter)")
    # Remotion already encodes BT.709 / limited range; only the primaries and
    # transfer tags are missing. Rewriting them in the bitstream keeps the video
    # bit-identical instead of paying a second generation just for metadata.
    subprocess.run(
        ["ffmpeg", "-v", "error", "-stats", "-i", src,
         "-af", f"volume={gain:.2f}dB,"
                f"alimiter=limit=-1.3dB:attack=4:release=60:level=disabled",
         "-frames:v", str(frames),
         "-c:v", "copy",
         "-bsf:v", "h264_metadata=video_full_range_flag=0:colour_primaries=1:"
                   "transfer_characteristics=1:matrix_coefficients=1",
         "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2",
         "-movflags", "+faststart", "-y", dst],
        check=True,
    )
    print(json.dumps(measure(dst), indent=2))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "voice":
        voice(sys.argv[2], sys.argv[3])
    elif mode == "final":
        final(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    else:
        raise SystemExit("usage: master_audio.py voice|final ...")
