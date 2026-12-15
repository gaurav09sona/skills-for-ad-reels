"""Technical QC gates for the delivered MP4."""
import argparse
import json
import re
import subprocess
from pathlib import Path


def probe(path: str) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format",
         "-count_frames", "-of", "json", path],
        capture_output=True, text=True, check=True,
    ).stdout
    return json.loads(out)


def loudness(path: str) -> dict:
    proc = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", path, "-af",
         "loudnorm=I=-14:TP=-1.0:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    tail = proc.stderr[proc.stderr.rfind("{"):]
    data = json.loads(tail[: tail.rfind("}") + 1])
    return {"integratedLufs": float(data["input_i"]),
            "truePeakDbtp": float(data["input_tp"]),
            "lra": float(data["input_lra"])}


def black_scan(path: str) -> list:
    proc = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", path, "-vf",
         "blackdetect=d=0.12:pic_th=0.98:pix_th=0.06", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    return [
        {"startS": float(m.group(1)), "endS": float(m.group(2))}
        for m in re.finditer(
            r"black_start:([\d.]+) black_end:([\d.]+)", proc.stderr
        )
    ]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--expected-frames", type=int, required=True)
    ap.add_argument("--expected-duration-ms", type=int, required=True)
    ap.add_argument("--report", required=True)
    args = ap.parse_args()

    info = probe(args.video)
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    audio = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    frames = int(video["nb_read_frames"])
    duration_ms = round(float(info["format"]["duration"]) * 1000)
    loud = loudness(args.video)
    blacks = black_scan(args.video)

    gates = {
        "resolution 1080x1920": (video["width"], video["height"]) == (1080, 1920),
        "square pixels": video.get("sample_aspect_ratio", "1:1") in ("1:1", "N/A"),
        "constant 60 fps": video["r_frame_rate"] == "60/1"
        and video["avg_frame_rate"] == "60/1",
        "progressive": video.get("field_order", "progressive") == "progressive",
        "codec h264 yuv420p": video["codec_name"] == "h264"
        and video["pix_fmt"] == "yuv420p",
        "bt709 tagged": video.get("color_primaries") == "bt709"
        and video.get("color_transfer") == "bt709"
        and video.get("color_space") == "bt709",
        "audio aac 48k stereo": bool(audio)
        and audio["codec_name"] == "aac"
        and audio["sample_rate"] == "48000"
        and audio["channels"] == 2,
        "frame count exact": abs(frames - args.expected_frames) <= 1,
        "duration within 40ms": abs(duration_ms - args.expected_duration_ms) <= 40,
        "loudness -15..-13 LUFS": -15.0 <= loud["integratedLufs"] <= -13.0,
        "true peak <= -1.0 dBTP": loud["truePeakDbtp"] <= -1.0,
        "no black gap": len(blacks) == 0,
    }

    report = {
        "video": str(Path(args.video).resolve()),
        "measured": {
            "width": video["width"], "height": video["height"],
            "rFrameRate": video["r_frame_rate"],
            "avgFrameRate": video["avg_frame_rate"],
            "frames": frames, "durationMs": duration_ms,
            "pixFmt": video["pix_fmt"],
            "colorPrimaries": video.get("color_primaries"),
            "colorTransfer": video.get("color_transfer"),
            "colorSpace": video.get("color_space"),
            "colorRange": video.get("color_range"),
            "audioCodec": audio and audio["codec_name"],
            "audioSampleRate": audio and audio["sample_rate"],
            "audioChannels": audio and audio["channels"],
            **loud,
            "blackSegments": blacks,
        },
        "gates": gates,
        "verdict": "PASS" if all(gates.values()) else "FAIL",
    }
    Path(args.report).parent.mkdir(parents=True, exist_ok=True)
    Path(args.report).write_text(json.dumps(report, indent=2), encoding="utf-8")

    for name, ok in gates.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(f"\n{report['verdict']}  ->  {args.report}")
    print(f"  {frames} frames / {duration_ms} ms / "
          f"{loud['integratedLufs']:.2f} LUFS / {loud['truePeakDbtp']:.2f} dBTP")


if __name__ == "__main__":
    main()
