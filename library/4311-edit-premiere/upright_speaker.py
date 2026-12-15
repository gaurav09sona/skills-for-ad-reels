#!/usr/bin/env python3
"""
upright_speaker.py — render the NINJAU take ROTATED UPRIGHT to an opaque 1080x1920 H.264, ONCE.

The style bands (place_styles.py) cover-crop the speaker into panels/insets/backgrounds. Cropping the
RAW sideways 4K footage and then rotating it via filters is fiddly and rotation-direction-fragile, so
instead we bake one upright source here (exactly the matte's rotation: transpose=1,scale=1080x1920,
resample to the project fps) and do ALL style crops in clean 1080x1920 upright space. It doubles as a
small playback proxy (1080x1920 H.264, no separate proxy needed). Cached at
<take>/styles/speaker_upright.mov; idempotent (SPEAKER_FORCE=1 / force=True to redo).

  python3 upright_speaker.py TAKE_DIR        # pre-render (make_reel calls this)
  from upright_speaker import ensure_upright  # returns the cached path, rendering if missing
"""
import os, sys, glob, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kdenlive_xml as K

FPS_STR = f"{K.FPS_NUM}/{K.FPS_DEN}"
VF = f"transpose=1,scale={K.WIDTH}:{K.HEIGHT},fps={FPS_STR}"   # clockwise=upright (matches the matte) + resample


def ninja_path(take):
    c = [f for f in glob.glob(os.path.join(take, "NINJAU_*.MOV")) if "/._" not in f]
    if not c:
        raise SystemExit(f"no NINJAU_*.MOV in {take}")
    return c[0]


def ensure_upright(take, force=False):
    out = os.path.join(take, "styles", "speaker_upright.mov")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.isfile(out) and os.path.getsize(out) > 0 and not force \
            and not os.environ.get("SPEAKER_FORCE"):
        return out
    ninja = ninja_path(take)
    print(f"rendering upright speaker: {os.path.basename(ninja)} -> {out}")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", ninja, "-vf", VF,
                    "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
                    "-pix_fmt", "yuv420p", "-an", out], check=True)
    return out


if __name__ == "__main__":
    take = sys.argv[1].rstrip("/")
    p = ensure_upright(take, force=bool(os.environ.get("SPEAKER_FORCE")))
    print(f"upright speaker -> {p}")
