#!/usr/bin/env python3
"""
matte_subject.py — Step 6a. Background-removal MATTING of the talking-head source.

Pre-rotates the NINJAU source to upright 1080x1920 (matching Resolve's in-app -90 rotation + 1.78
zoom, which net-equals "rotate 90 + scale 0.5 -> fill 1080x1920"), RESAMPLES it to the TIMELINE fps
(24), runs RobustVideoMatting (RVM — temporally stable, ideal for talking heads), and writes a
TRANSPARENT ProRes 4444 .mov at the timeline fps. place_subject_tracks.py then mirrors each V1
jump-cut clip onto it by mapping V1's source frames through the matte/source frame-count ratio.
Rendering at the timeline fps (not the 29.97 source) makes each placed clip's duration frame-exact
on the 24 fps timeline, so there are no 29.97->24 rounding gaps between clips.

  <whisperx-venv>/bin/python matte_subject.py TAKE_DIR [OUT.mov]

Needs torch + torchvision (whisperx-venv) and ffmpeg. RVM is fetched via torch.hub on first run
(needs network once). Uses MPS (Apple GPU) with a CPU fallback. Idempotent: skips if the output
exists AT THE TIMELINE FPS; an older matte at a different fps is auto-re-rendered. SUBJECT_FORCE=1
forces a redo. Tunables: SUBJECT_DOWNSAMPLE (default 0.25, RVM's 1080p+ setting), SUBJECT_ENGINE=
inspyrenet to use transparent-background (per-frame) instead of RVM.
"""
import sys, os, glob, subprocess
import numpy as np

W, H = 1080, 1920
TFPS = 2997 / 100                                    # render the matte at the PROJECT fps (29.97). We use
                                                     # 2997/100 (not 30000/1001) to match the project profile
                                                     # — see kdenlive_xml.py for why (Kdenlive fps-check bug).
TFPS_STR = "2997/100"                                # exact fraction for ffmpeg fps/framerate
ROT_VF = f"transpose=1,scale=1080:1920,fps={TFPS_STR}"   # clockwise=upright (verified) + resample to project fps
DOWNSAMPLE = float(os.environ.get("SUBJECT_DOWNSAMPLE", "0.25"))


def ninja_path(take):
    c = [f for f in glob.glob(os.path.join(take, "NINJAU_*.MOV")) if "/._" not in f]
    if not c:
        sys.exit(f"no NINJAU_*.MOV in {take}")
    return c[0]


def src_fps(path):
    out = subprocess.run(["ffprobe", "-v", "0", "-select_streams", "v:0", "-show_entries",
                          "stream=r_frame_rate", "-of", "default=nk=1:nw=1", path],
                         capture_output=True, text=True).stdout.strip()
    n, d = out.split("/") if "/" in out else (out, "1")
    return out, float(n) / float(d)


def open_decode(ninja):
    """ffmpeg: decode NINJAU -> upright 1080x1920 rgb24 raw frames at the TIMELINE fps. ROT_VF's fps
    filter resamples 29.97 -> 24 to a constant rate, so RVM sees (and emits) timeline-rate frames."""
    return subprocess.Popen(
        ["ffmpeg", "-v", "error", "-i", ninja, "-vf", ROT_VF,
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)


def open_encode(out, fps_str=None):
    """ffmpeg: rgba raw frames on stdin -> transparent ProRes 4444 at the TIMELINE fps (TFPS).
    fps_str is ignored (kept for call-site compatibility) — the matte is always written at TFPS."""
    return subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
         "-s", f"{W}x{H}", "-framerate", TFPS_STR, "-i", "-",
         "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", out],
        stdin=subprocess.PIPE)


def run_rvm(ninja, out, fps_str):
    import torch
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    print(f"loading RVM (mobilenetv3) on {dev}...")
    model = torch.hub.load("PeterL1n/RobustVideoMatting", "mobilenetv3", trust_repo=True).to(dev).eval()
    # self-test the device; fall back to CPU if MPS chokes on an op
    try:
        with torch.no_grad():
            model(torch.zeros(1, 3, H, W, device=dev), downsample_ratio=DOWNSAMPLE)
    except Exception as e:
        print(f"  {dev} forward failed ({type(e).__name__}) -> CPU"); dev = "cpu"; model = model.to(dev)

    dec, enc = open_decode(ninja), open_encode(out, fps_str)
    fbytes = W * H * 3
    rec = [None] * 4
    n = 0
    try:
        with torch.no_grad():
            while True:
                buf = dec.stdout.read(fbytes)
                if len(buf) < fbytes:
                    break
                fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
                t = torch.from_numpy(fr).to(dev).permute(2, 0, 1).unsqueeze(0).float() / 255.0
                fgr, pha, *rec = model(t, *rec, downsample_ratio=DOWNSAMPLE)
                rgb = (fgr[0].clamp(0, 1).permute(1, 2, 0) * 255).to("cpu", torch.uint8).numpy()
                a = (pha[0, 0].clamp(0, 1) * 255).to("cpu", torch.uint8).numpy()
                enc.stdin.write(np.dstack([rgb, a]).tobytes())
                n += 1
                if n % 200 == 0:
                    print(f"  {n} frames...")
    finally:
        try: enc.stdin.close()
        except Exception: pass
        dec.stdout.close(); enc.wait(); dec.wait()
    return n


def run_inspyrenet(ninja, out, fps_str):
    from transparent_background import Remover
    remover = Remover()                              # auto-uses MPS/GPU if available
    dec, enc = open_decode(ninja), open_encode(out, fps_str)
    fbytes = W * H * 3
    n = 0
    try:
        while True:
            buf = dec.stdout.read(fbytes)
            if len(buf) < fbytes:
                break
            fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
            rgba = remover.process(fr, type="rgba")  # HxWx4 uint8
            enc.stdin.write(np.asarray(rgba, np.uint8).tobytes())
            n += 1
            if n % 200 == 0:
                print(f"  {n} frames...")
    finally:
        try: enc.stdin.close()
        except Exception: pass
        dec.stdout.close(); enc.wait(); dec.wait()
    return n


def main():
    take = sys.argv[1].rstrip("/")
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(take, "matte", "subject_matte.mov")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.isfile(out) and not os.environ.get("SUBJECT_FORCE"):
        try: ofps = src_fps(out)[1]
        except Exception: ofps = None
        if ofps is not None and abs(ofps - TFPS) < 0.5:
            print(f"matte cached -> {out}  (SUBJECT_FORCE=1 to redo)"); return
        # auto-migrate an older matte rendered at the source fps -> re-render at the timeline fps
        print(f"existing matte is {ofps} fps != timeline {TFPS} fps — re-rendering at {TFPS} fps...")
    ninja = ninja_path(take)
    fps_str, fps = src_fps(ninja)
    print(f"source {os.path.basename(ninja)} | src fps {fps_str} ({fps:.3f}) -> matte @ {TFPS} fps -> {out}")

    engine = os.environ.get("SUBJECT_ENGINE", "rvm").lower()
    n = run_inspyrenet(ninja, out, fps_str) if engine == "inspyrenet" else run_rvm(ninja, out, fps_str)
    print(f"matted {n} frames ({engine}) @ {TFPS} fps -> {out}")


if __name__ == "__main__":
    main()
