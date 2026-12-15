#!/usr/bin/env python3
"""
Inspect one or more videos before QR masking:
- Checks if any process (e.g. Photos) is still writing to the file via lsof
- Probes exact resolution, codec, pixel format, HDR/P3/SDR colorimetry, VFR fps, audio, metadata
- Generates a fast keyframe 4x4 contact sheet for visual QR & reflection inspection
- Optionally generates coordinate-gridded full-width crops at specific timestamps (--grid-times)
- Tests OpenCV QRCodeDetector on sampled frames to see if auto-bootstrapping works directly
"""
import argparse
import json
import os
import subprocess
import sys
import cv2
from PIL import Image


def check_open_writers(path):
    try:
        out = subprocess.check_output(["lsof", path], stderr=subprocess.DEVNULL).decode(errors="ignore")
        lines = [ln for ln in out.strip().splitlines()[1:] if ln.strip()]
        return lines
    except Exception:
        return []


def probe(path):
    cmd = [
        "ffprobe", "-v", "error",
        "-show_streams", "-show_format",
        "-of", "json", path,
    ]
    data = json.loads(subprocess.check_output(cmd).decode())
    v_streams = [s for s in data.get("streams", []) if s.get("codec_type") == "video"]
    a_streams = [s for s in data.get("streams", []) if s.get("codec_type") == "audio"]
    vs = v_streams[0] if v_streams else {}
    fmt = data.get("format", {})
    return {
        "path": path,
        "size_mb": round(int(fmt.get("size", 0)) / 1e6, 2),
        "duration_s": round(float(fmt.get("duration", vs.get("duration", 0))), 3),
        "width": int(vs.get("width", 0)),
        "height": int(vs.get("height", 0)),
        "codec": vs.get("codec_name"),
        "profile": vs.get("profile"),
        "pix_fmt": vs.get("pix_fmt"),
        "color_primaries": vs.get("color_primaries"),
        "color_transfer": vs.get("color_transfer"),
        "color_space": vs.get("color_space"),
        "r_frame_rate": vs.get("r_frame_rate"),
        "avg_frame_rate": vs.get("avg_frame_rate"),
        "nb_frames": int(vs.get("nb_frames", 0) or 0),
        "audio_streams": [
            {"codec": a.get("codec_name"), "tag": a.get("codec_tag_string"), "ch": a.get("channels"), "sr": a.get("sample_rate")}
            for a in a_streams
        ],
        "creationdate": fmt.get("tags", {}).get("com.apple.quicktime.creationdate"),
        "model": fmt.get("tags", {}).get("com.apple.quicktime.model"),
    }


def make_contact_sheet(video, dur, out_path, cols=4, rows=4, tile_w=540):
    n = cols * rows
    imgs = []
    qr_det = cv2.QRCodeDetector()
    qr_hits = 0
    for i in range(n):
        t = (i + 0.5) * dur / float(n)
        tmp = f"/tmp/inspect_frame_{os.getpid()}_{i}.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf", f"scale={tile_w}:-1", "-q:v", "3", tmp],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        if os.path.exists(tmp):
            cv_im = cv2.imread(tmp)
            if cv_im is not None:
                ok, _, _ = qr_det.detectAndDecode(cv_im)
                if ok:
                    qr_hits += 1
            imgs.append(Image.open(tmp).convert("RGB"))
            os.remove(tmp)
    if not imgs:
        return None, 0
    w, h = imgs[0].size
    sheet = Image.new("RGB", (w * cols, h * rows))
    for idx, im in enumerate(imgs):
        sheet.paste(im, ((idx % cols) * w, (idx // cols) * h))
    sheet.save(out_path, quality=88)
    return out_path, qr_hits


def make_grid_crop(video, t_sec, out_path, norm_w=1080, crop_top_ratio=0.55):
    tmp = f"/tmp/inspect_grid_{os.getpid()}_{int(t_sec*100)}.png"
    vf = f"scale={norm_w}:-2"
    if 0.05 < crop_top_ratio < 0.99:
        vf = f"crop=iw:ih*{crop_top_ratio:.3f}:0:0,scale={norm_w}:-2"
    subprocess.run(
        ["ffmpeg", "-y", "-ss", f"{t_sec:.2f}", "-i", video, "-frames:v", "1", "-vf", vf, tmp],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    if not os.path.exists(tmp):
        return None
    im = cv2.imread(tmp)
    os.remove(tmp)
    if im is None:
        return None
    h, w = im.shape[:2]
    for x in range(0, w, 100):
        cv2.line(im, (x, 0), (x, h), (0, 255, 255), 1)
        cv2.putText(im, str(x), (x + 3, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    for y in range(0, h, 100):
        cv2.line(im, (0, y), (w, y), (0, 255, 255), 1)
        cv2.putText(im, str(y), (5, y + 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    cv2.imwrite(out_path, im, [cv2.IMWRITE_JPEG_QUALITY, 92])
    return out_path


def main():
    ap = argparse.ArgumentParser(description="Inspect video specs, export lock status, and visual QR contact sheets.")
    ap.add_argument("--video", action="append", required=True, help="Video path (repeatable)")
    ap.add_argument("--out-dir", required=True, help="Directory for sheets and grid crops")
    ap.add_argument("--grid-times", default="", help="Comma-separated timestamps (seconds) to render 1080w coordinate grids")
    ap.add_argument("--crop-top-ratio", type=float, default=0.55, help="Top crop fraction for coordinate grids (1.0 = full frame)")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    grid_ts = [float(x.strip()) for x in args.grid_times.split(",") if x.strip()]

    for vpath in args.video:
        base = os.path.splitext(os.path.basename(vpath))[0]
        locks = check_open_writers(vpath)
        print(f"=== {os.path.basename(vpath)} ===")
        if locks:
            print("  WARNING: file currently open by active process(es) — export may still be running!")
            for ln in locks[:5]:
                print("   ", ln)
            continue
        info = probe(vpath)
        print(json.dumps(info, indent=2, ensure_ascii=False))
        sheet_path = os.path.join(args.out_dir, f"{base}_sheet.jpg")
        out_s, qr_hits = make_contact_sheet(vpath, info["duration_s"], sheet_path)
        print(f"  Contact sheet: {out_s} (OpenCV QRCodeDetector hits: {qr_hits}/16)")
        for t in grid_ts:
            gp = os.path.join(args.out_dir, f"{base}_grid_{int(t)}s.jpg")
            if make_grid_crop(vpath, t, gp, crop_top_ratio=args.crop_top_ratio):
                print(f"  Coordinate grid (1080w): {gp}")


if __name__ == "__main__":
    main()
