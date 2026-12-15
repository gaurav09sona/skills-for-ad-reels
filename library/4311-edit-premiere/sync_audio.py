#!/usr/bin/env python3
"""
sync_audio.py — NLE-agnostic audio sync (GCC-PHAT), lifted verbatim from the DaVinci
edit-reels build_reel.py so the Kdenlive build needs no NLE to do the sync.

Camera convention (ALWAYS, per Jake's rig): the **DJI** is the talking-head / good-mic
source — its audio becomes the reel's audio (dji_synced.wav). The **NINJAU** external
recorder is the main VIDEO/framing that lands on V1. This is fixed, not a per-take choice.

Per take: measure the offset between the on-camera NINJAU audio and the good DJI mic
(GCC-PHAT, robust across the two different mics), bake the trim into a synced wav, and
record everything build_reel.py needs in .sync/sync.json.

  python3 sync_audio.py TAKE_DIR [--seconds 180]

Writes:
  TAKE_DIR/.sync/dji_synced.wav     trimmed DJI audio aligned to NINJAU (pcm_s24le)
  TAKE_DIR/.sync/sync.json          { ninja, dji, synced_wav, ninja_fps, trim_dji_s,
                                      confidence, ninja_skip_frames }

ninja_skip_frames > 0 means NINJAU rolled BEFORE the DJI: the synced wav is the full DJI
audio and the video must start that many frames in (the Kdenlive build sets the clip in-point).

Only needs numpy + ffmpeg/ffprobe on PATH.
"""
import os, sys, glob, json, wave, subprocess
import numpy as np


def find(folder, *pats):
    out = []
    for p in pats:
        out += glob.glob(os.path.join(folder, p))
    return sorted(f for f in out if not os.path.basename(f).startswith("._"))


def probe_fps(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "0", "-select_streams", "v:0", "-show_entries",
         "stream=r_frame_rate", "-of", "default=nw=1:nk=1", path]).decode().strip()
    n, d = out.split("/") if "/" in out else (out, "1")
    return float(n) / float(d)


def extract_mono8k(path, dst, seconds=180):
    subprocess.run(["ffmpeg", "-y", "-i", path, "-vn", "-t", str(seconds),
                    "-ac", "1", "-ar", "8000", "-c:a", "pcm_s16le", dst],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def gcc_phat_trim_dji(ninja_path, dji_path, seconds=180):
    """Returns (seconds_to_trim_off_DJI_front, confidence). Negative => NINJAU rolled
    first (skip its head instead). Uses GCC-PHAT (robust across the two different mics)."""
    extract_mono8k(ninja_path, "/tmp/_na.wav", seconds)
    extract_mono8k(dji_path, "/tmp/_da.wav", seconds)

    def rd(f):
        w = wave.open(f, "rb")
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float), w.getframerate()
    a, sr = rd("/tmp/_na.wav"); b, _ = rd("/tmp/_da.wav")
    a -= a.mean(); b -= b.mean()
    N = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    R = np.fft.rfft(a, N) * np.conj(np.fft.rfft(b, N))
    cc = np.fft.irfft(R / (np.abs(R) + 1e-12), N)
    m = int(10 * sr)
    cc = np.concatenate((cc[-m:], cc[:m + 1]))
    k = int(np.argmax(cc)); ratio = cc[k] / cc.std()
    y0, y1, y2 = cc[k - 1], cc[k], cc[k + 1]
    lag = (k - m) + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)
    return -lag / sr, ratio


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seconds = 180
    if "--seconds" in sys.argv:
        seconds = int(sys.argv[sys.argv.index("--seconds") + 1])
    folder = args[0].rstrip("/")

    ninja = find(folder, "NINJAU_*.MOV", "NINJAU_*.mov")
    dji = find(folder, "DJI_*_D.MP4", "DJI_*_D.mp4")
    if not ninja or not dji:
        sys.exit(f"Need one NINJAU + one DJI in {folder}. NINJAU={ninja} DJI={dji}")
    ninja_path, dji_path = ninja[0], dji[0]
    print(f"NINJAU={os.path.basename(ninja_path)}  DJI={os.path.basename(dji_path)}")

    trim_dji, conf = gcc_phat_trim_dji(ninja_path, dji_path, seconds)
    print(f"GCC-PHAT: trim {trim_dji * 1000:.1f} ms off DJI front (confidence {conf:.0f}, >10 good)")

    work = os.path.join(folder, ".sync"); os.makedirs(work, exist_ok=True)
    synced = os.path.join(work, "dji_synced.wav")
    ninja_fps = probe_fps(ninja_path)
    ninja_skip_frames = 0
    if trim_dji >= 0:
        subprocess.run(["ffmpeg", "-y", "-i", dji_path, "-ss", f"{trim_dji:.4f}", "-vn", "-ac", "2",
                        "-c:a", "pcm_s24le", synced], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:                                                    # NINJAU rolled first -> skip its head in the NLE
        subprocess.run(["ffmpeg", "-y", "-i", dji_path, "-vn", "-ac", "2", "-c:a", "pcm_s24le", synced],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ninja_skip_frames = int(round(-trim_dji * ninja_fps))

    meta = {"ninja": ninja_path, "dji": dji_path, "synced_wav": synced,
            "ninja_fps": ninja_fps, "trim_dji_s": trim_dji, "confidence": conf,
            "ninja_skip_frames": ninja_skip_frames}
    json.dump(meta, open(os.path.join(work, "sync.json"), "w"), indent=2)
    print(f"wrote {synced}")
    print(f"wrote {os.path.join(work, 'sync.json')}  (ninja_fps={ninja_fps:.3f}, "
          f"ninja_skip_frames={ninja_skip_frames})")


if __name__ == "__main__":
    main()
