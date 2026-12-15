#!/usr/bin/env python3
"""
fit_size.py - re-encode a video to fit a size limit (Discord 20 MB free / 50 MB Nitro Basic / 500 MB Nitro, etc.)
with two-pass libx264 (or one-pass NVENC with --gpu), choosing resolution and fps for the bitrate available.

  video_kbps = (target_MB * 8000 * (1 - margin)) / duration_s - audio_kbps
  target_MB uses 10^6 bytes (what Discord counts) and a 4 % margin for the container.

Usage:
  python fit_size.py in.mp4 out.mp4 --mb 20
  python fit_size.py in.mp4 out.mp4 --mb 10 --audio-kbps 96 --max-height 720
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path], capture_output=True, text=True)
    return json.loads(r.stdout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--mb", type=float, default=20.0, help="limit in MB (10^6 bytes); Discord free = 20 (Aug 2026)")
    ap.add_argument("--audio-kbps", type=int, default=128)
    ap.add_argument("--margin", type=float, default=0.04)
    ap.add_argument("--max-height", type=int, default=0, help="force a max height (else chosen from the bitrate)")
    ap.add_argument("--gpu", action="store_true", help="h264_nvenc one pass (faster, less exact)")
    a = ap.parse_args()

    info = probe(a.src)
    dur = float(info["format"]["duration"])
    vs = next(s for s in info["streams"] if s["codec_type"] == "video")
    has_audio = any(s["codec_type"] == "audio" for s in info["streams"])
    w, h = int(vs["width"]), int(vs["height"])
    num, den = vs.get("avg_frame_rate", "30/1").split("/")
    fps = float(num) / float(den or 1)
    total_kbps = a.mb * 8000 * (1 - a.margin) / dur
    akbps = a.audio_kbps if has_audio else 0
    vkbps = int(total_kbps - akbps)
    if vkbps < 150:
        sys.exit("only %d kbps left for video (%.1f s into %.1f MB): shorten, cut audio to 64 kbps or raise the limit" % (vkbps, dur, a.mb))
    # pick a size: rough minimum kbps per height at 30 fps for acceptable H.264 quality
    short = min(w, h)
    ladder = [(1080, 4500), (720, 2200), (540, 1300), (480, 900), (360, 500)]
    target = a.max_height or next((s for s, need in ladder if vkbps >= need * (fps / 30) ** 0.5 and s <= short), 360)
    target = min(target, short)
    out_fps = fps if vkbps >= 1500 or fps <= 30 else 30
    if h <= w:
        scale = "scale=-2:%d" % target
    else:
        scale = "scale=%d:-2" % target
    vf = "%s:flags=lanczos,fps=%s,format=yuv420p" % (scale, out_fps) if (target < short or out_fps != fps) else "format=yuv420p"
    print("duration %.2f s -> video %d kbps + audio %d kbps, %dp @ %.3g fps" % (dur, vkbps, akbps, target, out_fps))
    common = ["-vf", vf, "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
    audio = ["-c:a", "aac", "-b:a", "%dk" % akbps, "-ar", "48000"] if has_audio else ["-an"]
    if a.gpu:
        cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-stats", "-y", "-i", a.src] + common + [
            "-c:v", "h264_nvenc", "-preset", "p7", "-tune", "hq", "-rc", "vbr", "-multipass", "fullres",
            "-b:v", "%dk" % vkbps, "-maxrate", "%dk" % int(vkbps * 1.3), "-bufsize", "%dk" % (vkbps * 2)] + audio + ["-movflags", "+faststart", a.dst]
        subprocess.run(cmd, check=True)
    else:
        tmp = tempfile.mkdtemp(prefix="fitsize-")
        log = os.path.join(tmp, "pass")
        base = ["ffmpeg", "-hide_banner", "-v", "error", "-stats", "-y", "-i", a.src] + common + [
            "-c:v", "libx264", "-preset", "slow", "-b:v", "%dk" % vkbps, "-maxrate", "%dk" % int(vkbps * 1.5),
            "-bufsize", "%dk" % (vkbps * 2), "-passlogfile", log]
        subprocess.run(base + ["-pass", "1", "-an", "-f", "mp4", os.devnull], check=True)
        subprocess.run(base + ["-pass", "2"] + audio + ["-movflags", "+faststart", a.dst], check=True)
        for f in os.listdir(tmp):  # only the pass logs this run created in its own temp dir
            os.remove(os.path.join(tmp, f))
        os.rmdir(tmp)
    size = os.path.getsize(a.dst) / 1e6
    print("%s: %.2f MB (limit %.1f) %s" % (a.dst, size, a.mb, "OK" if size <= a.mb else "TOO BIG - lower --margin or bitrate"))
    sys.exit(0 if size <= a.mb else 1)


if __name__ == "__main__":
    main()
