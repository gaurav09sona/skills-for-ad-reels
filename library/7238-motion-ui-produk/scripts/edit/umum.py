"""Pembantu bersama skrip jalur edit video mentah (motion-ui-produk/edit): jalankan ffmpeg, baca info video tanpa ffprobe, baca/tulis JSON."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]   # akar skill motion-ui-produk (scripts/edit/ -> 2 tingkat)
ASSETS = SKILL / "assets" / "edit"   # dulu edit/assets
FFMPEG = shutil.which("ffmpeg") or "ffmpeg"


def jalankan(cmd, diam=True):
    """Jalankan perintah; berhenti dengan pesan jelas kalau gagal."""
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        sys.stderr.write("\n".join(r.stderr.splitlines()[-25:]) + "\n")
        raise SystemExit(f"perintah gagal: {' '.join(map(str, cmd[:6]))} ...")
    if not diam:
        print(r.stdout)
    return r


def info_video(path):
    """Durasi, ukuran, fps, rotasi, ada audio; dibaca dari `ffmpeg -i` (ffprobe tidak selalu ada)."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    t = r.stderr
    d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", t)
    durasi = int(d.group(1)) * 3600 + int(d.group(2)) * 60 + float(d.group(3)) if d else 0.0
    v = re.search(r"Stream #\S+.*?Video: .*?(\d{2,5})x(\d{2,5})", t)
    fps = re.search(r"([\d.]+) fps", t) or re.search(r"([\d.]+) tbr", t)
    rot = re.search(r"rotate\s*:\s*(-?\d+)", t) or re.search(r"rotation of (-?[\d.]+)", t)
    w, h = (int(v.group(1)), int(v.group(2))) if v else (0, 0)
    sudut = int(float(rot.group(1))) % 360 if rot else 0
    if sudut in (90, 270):
        w, h = h, w
    return {
        "file": str(path), "durasi": round(durasi, 3), "w": w, "h": h,
        "fps": float(fps.group(1)) if fps else 30.0, "rotasi": sudut,
        "audio": bool(re.search(r"Stream #\S+.*?Audio:", t)), "video": bool(v),
    }


def baca(path, bawaan=None):
    p = Path(path)
    if not p.exists():
        if bawaan is not None:
            return bawaan
        raise SystemExit(f"tidak ada: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def tulis(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def proyek(arg):
    """Terima path folder proyek atau path edit.json."""
    p = Path(arg).resolve()
    return p.parent if p.is_file() else p


def baca_pcm(path, sr=44100, mono=True, mulai=None, durasi=None):
    """Dekode audio apa pun ke numpy float32 lewat ffmpeg."""
    import numpy as np
    cmd = [FFMPEG, "-v", "error"]
    if mulai is not None:
        cmd += ["-ss", f"{mulai:.3f}"]
    if durasi is not None:
        cmd += ["-t", f"{durasi:.3f}"]
    cmd += ["-i", str(path), "-vn", "-ac", "1" if mono else "2", "-ar", str(sr), "-f", "f32le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"gagal membaca audio {path}: {r.stderr.decode(errors='replace')[-300:]}")
    x = np.frombuffer(r.stdout, dtype=np.float32)
    return x if mono else x.reshape(-1, 2)


def tulis_wav(path, x, sr=44100):
    import numpy as np
    import wave
    x = np.asarray(x, dtype=np.float32)
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
