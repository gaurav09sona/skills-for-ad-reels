#!/usr/bin/env python3
"""Rakit suara akhir: suara utama (dibersihkan), musik dengan ducking, bunyi efek di puncak terukurnya,
suara B-roll, lalu loudnorm dua lintasan ke -14 LUFS, true peak -1.5 dBTP.

Dipanggil otomatis oleh render.py. Bisa juga sendiri:  python mix.py PROYEK  -> PROYEK/_audio.wav

edit.json:
  "suara":  {"bersihkan": true, "volume_db": 0}        highpass 80 Hz + kurangi desis + kompresi ringan
  "musik":  {"file": "musik/lagu.mp3", "mulai": 0, "volume_db": 0, "duck_db": -10, "drop_lagu": 42.1, "drop_di": 6.0,
             "masuk": 0.4, "keluar": 1.5}
            mulai = detik lagu yang diputar di detik 0 video; drop_lagu + drop_di = taruh drop lagu tepat di detik video.
  "sfx_volume_db": 0                                   geser semua bunyi efek
  sfx.json (dibuat mesin): [{t, jenis: pop|klik|tik|whoosh|swish|hit|ding|riser, gain} | {t, file, gain}]
"""
import json
import subprocess
from pathlib import Path

import numpy as np

import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
from umum import FFMPEG, baca, baca_pcm, jalankan, proyek, tulis_wav

SR = 48000


def db(x):
    return 10 ** (x / 20)


def _noise(n, seed):
    return np.random.default_rng(seed).standard_normal(n).astype(np.float32)


def _lowpass(x, fc):
    """one-pole lowpass; fc boleh array (berubah terhadap waktu)."""
    fc = np.broadcast_to(np.asarray(fc, dtype=np.float32), x.shape)
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


def sintesis(jenis, seed=1):
    t = lambda d: np.arange(int(d * SR)) / SR
    if jenis == "pop":
        tt = t(0.09)
        f = 500 + 1300 * (1 - np.exp(-tt * 60))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 45)
        x[:240] += _noise(240, seed) * np.linspace(0.6, 0, 240)
        return x * 0.55
    if jenis == "klik":
        tt = t(0.035)
        x = np.sin(2 * np.pi * 2600 * tt) * np.exp(-tt * 220) + np.diff(_noise(len(tt) + 1, seed)) * np.exp(-tt * 400) * 0.3
        return x * 0.5
    if jenis == "tik":
        tt = t(0.02)
        return (np.sin(2 * np.pi * 4200 * tt) * np.exp(-tt * 500)) * 0.35
    if jenis in ("whoosh", "swish", "riser"):
        d = {"whoosh": 0.5, "swish": 0.22, "riser": 1.2}[jenis]
        tt = t(d)
        k = tt / d
        puncak = 0.72 if jenis != "riser" else 0.97
        env = np.where(k < puncak, (k / puncak) ** 2.2, np.exp(-(k - puncak) / (1 - puncak) * 4))
        fc = 300 + 5200 * env
        x = _lowpass(_noise(len(tt), seed), fc) * 2.2
        x = x - _lowpass(x, 120)
        return (x * env * (0.5 if jenis == "swish" else 0.65)).astype(np.float32)
    if jenis == "hit":
        tt = t(0.8)
        f = 42 + 50 * np.exp(-tt * 18)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5)
        x[:900] += _lowpass(_noise(900, seed), 2500) * np.linspace(2, 0, 900)
        return np.tanh(x * 1.6) * 0.7
    if jenis == "ding":
        tt = t(1.0)
        x = (np.sin(2 * np.pi * 1318.5 * tt) + 0.6 * np.sin(2 * np.pi * 1975.5 * tt) + 0.25 * np.sin(2 * np.pi * 2637 * tt))
        return x * np.exp(-tt * 5) * np.minimum(1, tt * 400) * 0.28
    raise ValueError(f"jenis bunyi tidak dikenal: {jenis}")


def puncak(x):
    """indeks puncak terukur (selubung 5 ms), bukan awal file."""
    w = max(1, int(0.005 * SR))
    env = np.convolve(np.abs(x), np.ones(w) / w, mode="same")
    return int(np.argmax(env))


def taruh(buf, x, t, gain=1.0, jangkar_puncak=True):
    mulai = int(round(t * SR)) - (puncak(x) if jangkar_puncak else 0)
    if mulai < 0:
        x = x[-mulai:]
        mulai = 0
    akhir = min(len(buf), mulai + len(x))
    if akhir > mulai:
        buf[mulai:akhir] += x[: akhir - mulai] * gain


def selubung(x, serang=0.03, lepas=0.4):
    w = int(0.02 * SR)
    rms = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, mode="same") + 1e-12)
    a1, a2 = np.exp(-1 / (serang * SR / w)), np.exp(-1 / (lepas * SR / w))
    kecil = rms[::w]
    out = np.empty_like(kecil)
    acc = 0.0
    for i, v in enumerate(kecil):
        acc = a1 * acc + (1 - a1) * v if v > acc else a2 * acc + (1 - a2) * v
        out[i] = acc
    return np.interp(np.arange(len(x)), np.arange(len(kecil)) * w, out)


def loudnorm(masuk, keluar, I=-14.0, TP=-2.0):
    # TP -2 karena encode AAC menaikkan true peak ±0,5 dB; cek.py mengukur ulang dari MP4
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(masuk), "-af", f"loudnorm=I={I}:TP={TP}:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    teks = r.stderr
    m = json.loads(teks[teks.rfind("{"): teks.rfind("}") + 1])
    jalankan([FFMPEG, "-v", "error", "-y", "-i", str(masuk), "-af",
              f"loudnorm=I={I}:TP={TP}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
              f"aresample={SR}", "-ar", str(SR), str(keluar)])
    return float(m["input_i"])


def rakit_audio(P, durasi, t0=0.0, t1=None):
    P = Path(P)
    edit = baca(P / "edit.json")
    n = int(round(durasi * SR)) + SR // 10
    buf = np.zeros((n, 2), np.float32)

    # suara utama
    sv = edit.get("suara", {})
    suara = np.zeros(n, np.float32)
    if (P / "suara.wav").exists():
        src = P / "suara.wav"
        if sv.get("bersihkan", True):
            bersih = P / "_suara_bersih.wav"
            jalankan([FFMPEG, "-v", "error", "-y", "-i", str(src), "-af",
                      "highpass=f=80,afftdn=nf=-28,acompressor=threshold=-22dB:ratio=3:attack=6:release=90:makeup=2",
                      str(bersih)])
            src = bersih
        x = baca_pcm(src, SR) * db(sv.get("volume_db", 0))
        suara[: min(n, len(x))] = x[:n]
    buf += suara[:, None]

    # musik + ducking
    mu = edit.get("musik")
    if mu and mu.get("file"):
        f = P / mu["file"]
        mulai = mu.get("mulai", 0.0)
        if "drop_lagu" in mu and "drop_di" in mu:
            mulai = mu["drop_lagu"] - mu["drop_di"]
        lagu = baca_pcm(f, SR, mono=False, mulai=max(0.0, mulai))
        geser = int(round(max(0.0, -mulai) * SR))
        m = np.zeros((n, 2), np.float32)
        k = min(n - geser, len(lagu))
        if k > 0:
            m[geser: geser + k] = lagu[:k]
        rms = np.sqrt(np.mean(m[np.abs(m).max(axis=1) > 1e-4] ** 2) + 1e-12) if np.any(m) else 1
        m *= db(-21) / rms * db(mu.get("volume_db", 0))
        masuk, keluar = int(mu.get("masuk", 0.4) * SR), int(mu.get("keluar", 1.5) * SR)
        if masuk:
            m[geser: geser + masuk] *= np.linspace(0, 1, min(masuk, n - geser))[:, None]
        akhir = int(durasi * SR)
        if keluar:
            a = max(0, akhir - keluar)
            m[a:akhir] *= (np.linspace(1, 0, akhir - a) ** 2)[:, None]
            m[akhir:] = 0
        if mu.get("duck", True) and np.any(suara):
            env = selubung(suara)
            ada = np.clip((20 * np.log10(env + 1e-9) + 45) / 15, 0, 1)  # 0 = sunyi (< -45 dB), 1 = bicara (> -30 dB)
            m *= (1 - ada * (1 - db(mu.get("duck_db", -10))))[:, None]
        buf += m

    # bunyi efek
    sfx = baca(P / "sfx.json", {"kejadian": []})["kejadian"]
    gsfx = db(-6 + edit.get("sfx_volume_db", 0))
    cache = {}
    for i, e in enumerate(sfx):
        if e.get("file"):
            x = baca_pcm(P / e["file"], SR)
        else:
            if e["jenis"] not in cache:
                # opsional: "sfx_file": {"whoosh": "sfx/whoosh.wav", ...} mengganti bunyi sintetis per jenis
                ganti = (edit.get("sfx_file") or {}).get(e["jenis"])
                if ganti and (P / ganti).exists():
                    y = baca_pcm(P / ganti, SR)
                    cache[e["jenis"]] = (y / max(1e-6, float(np.max(np.abs(y)))) * 0.7).astype(np.float32)
                else:
                    cache[e["jenis"]] = sintesis(e["jenis"], seed=7)
            x = cache[e["jenis"]]
            # variasi kecil supaya bunyi berulang tidak terdengar identik
            x = x * (0.92 + 0.16 * ((i * 0.6180339) % 1))
        taruh(buf[:, 0], x, e["t"], gsfx * e.get("gain", 1))
        taruh(buf[:, 1], x, e["t"], gsfx * e.get("gain", 1))

    # suara b-roll
    for i, g in enumerate(edit.get("grafis", [])):
        if g.get("jenis") == "broll" and g.get("suara"):
            gid = g.get("id") or f"g{i}"
            f = P / "audio" / f"broll_{gid}.wav"
            if f.exists():
                x = baca_pcm(f, SR) * db(g.get("suara_db", -4))
                taruh(buf[:, 0], x, g["t"], 1, False)
                taruh(buf[:, 1], x, g["t"], 1, False)

    a = int(round(t0 * SR))
    b = int(round((t1 if t1 is not None else durasi) * SR))
    mentah = P / "_audio_mentah.wav"
    tulis_wav(mentah, buf[a:b] * 0.7, SR)
    hasil = P / "_audio.wav"
    i_awal = loudnorm(mentah, hasil)
    print(f"audio: {len(sfx)} bunyi, musik={'ya' if mu and mu.get('file') else 'tidak'}, loudness awal {i_awal:.1f} LUFS -> -14")
    return hasil


if __name__ == "__main__":
    import sys
    P = proyek(sys.argv[1])
    d = baca(P / "sfx.json")["durasi"]
    print(rakit_audio(P, d))
