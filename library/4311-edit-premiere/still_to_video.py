#!/usr/bin/env python3
"""
still_to_video.py — NLE-agnostic ffmpeg helper (extracted from edit-reels place_broll.py).

Bake a still PNG into a frame-exact 1080x1920 ProRes 4444 clip, preserving the WHOLE image
(no destructive crop). Used by place_broll.py so every b-roll still becomes a normal video
clip the timeline can trim to an exact length — and transparent areas composite cleanly.

  full  = fit the entire image within the frame on a TRANSPARENT canvas (reframe in Kdenlive)
  logo  = fit smaller + centered on transparent

importable:  from still_to_video import still_to_video
CLI:         python3 still_to_video.py SRC.png DST.mov LENGTH FPS [full|logo]
"""
import sys, subprocess

TL_W, TL_H = 1080, 1920
LOGO_W, LOGO_H = 486, 864            # logo fit box (~45% of frame), centered on transparent


def still_to_video(src, length, fps, mode, dst):
    """ffmpeg a still PNG into a 1080x1920 ProRes 4444 clip of length+1 frames, preserving the WHOLE
    image. full = fit entire image within the frame on a transparent canvas; logo = fit smaller +
    centered on transparent. Frame count is forced with -frames:v (NOT -t, which ms-rounds a frame
    short). One guard frame is added so a timeline entry trimmed to `length` (out=in+length-1) always
    has enough source; the clip then abuts its neighbour with zero gap."""
    nframes = max(1, int(length)) + 1                     # +1 guard frame
    box = f"{LOGO_W}:{LOGO_H}" if mode == "logo" else f"{TL_W}:{TL_H}"
    vf = (f"format=rgba,scale={box}:force_original_aspect_ratio=decrease,"
          f"pad={TL_W}:{TL_H}:(ow-iw)/2:(oh-ih)/2:color=0x00000000")
    subprocess.run(["ffmpeg", "-y", "-loop", "1", "-framerate", f"{fps}", "-i", src,
                    "-frames:v", f"{nframes}", "-vf", vf, "-c:v", "prores_ks", "-profile:v", "4444",
                    "-pix_fmt", "yuva444p10le", dst],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return dst


if __name__ == "__main__":
    src, dst, length, fps = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4])
    mode = sys.argv[5] if len(sys.argv) > 5 else "full"
    still_to_video(src, length, fps, mode, dst)
    print(f"wrote {dst}")
