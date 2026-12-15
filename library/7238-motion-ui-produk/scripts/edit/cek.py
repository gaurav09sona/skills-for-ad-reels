#!/usr/bin/env python3
"""Cek hasil render sebelum diserahkan: durasi, loudness, lonjakan satu-bingkai, dan lembar kontak dari MP4 yang
sudah didekode (bukan tangkapan browser).

Pakai:  python cek.py PROYEK [VIDEO.mp4]    (bawaan: video pertama di PROYEK/final/)
Hasil:  PROYEK/cek/kontak.jpg (12 bingkai), laporan di layar, kode keluar 1 kalau ada masalah serius.

Lonjakan = beda antar-bingkai > 3x rata-rata tetangganya. Lonjakan di titik potong, transisi, awal/akhir B-roll,
kartu, atau penutup itu wajar; selain itu dilaporkan sebagai "pop" yang harus dicek.
"""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
from umum import FFMPEG, baca, info_video, jalankan, proyek


def main():
    P = proyek(sys.argv[1])
    vid = Path(sys.argv[2]) if len(sys.argv) > 2 else next(iter(sorted((P / "final").glob("*.mp4"))), None)
    if not vid or not vid.exists():
        raise SystemExit("video final tidak ditemukan")
    edit = baca(P / "edit.json")
    pot = baca(P / "potongan.json", {"potongan": []})
    sfx = baca(P / "sfx.json", {"durasi": 0})
    inf = info_video(vid)
    masalah = []
    print(f"{vid.name}: {inf['durasi']:.2f} dtk, {inf['w']}x{inf['h']}, {inf['fps']} fps, audio={inf['audio']}")
    if sfx.get("durasi") and abs(inf["durasi"] - sfx["durasi"]) > 0.15:
        masalah.append(f"durasi {inf['durasi']:.2f} beda dari rencana {sfx['durasi']:.2f}")
    if (inf["w"], inf["h"]) != (edit["format"]["w"], edit["format"]["h"]):
        masalah.append("ukuran video tidak sesuai format")

    if inf["audio"]:
        r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(vid), "-af", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
        tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
        if I:
            print(f"loudness {float(I[-1]):.1f} LUFS, true peak {float(tp[-1]) if tp else float('nan'):.1f} dBTP")
            if abs(float(I[-1]) + 14) > 1.5:
                masalah.append(f"loudness {I[-1]} LUFS (target -14)")
            if tp and float(tp[-1]) > -0.5:
                masalah.append(f"true peak {tp[-1]} dBTP terlalu tinggi")

    # lonjakan satu-bingkai
    w, h = 96, int(96 * inf["h"] / max(1, inf["w"]))
    r = subprocess.run([FFMPEG, "-v", "error", "-i", str(vid), "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                       capture_output=True)
    fr = np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w).astype(np.float32)
    d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    fps = inf["fps"]
    # rentang yang memang berubah besar: titik potong, masuk/keluar grafis, flood kartu/penutup, transisi
    wajar = [(p["keluar"] - 0.12, p["keluar"] + 0.12) for p in pot.get("potongan", [])]
    for g in edit.get("grafis", []):
        t, s = g.get("t", 0), g.get("sampai", g.get("t", 0))
        wajar += [(t - 0.12, t + 0.5), (s - 0.45, s + 0.12)]
    wajar += [(x["t"] - 0.3, x["t"] + 0.3) for x in edit.get("transisi", [])]
    pop = []
    for i in range(2, len(d) - 2):
        tetangga = (d[i - 2] + d[i - 1] + d[i + 1] + d[i + 2]) / 4
        if d[i] > 3 * tetangga + 2 and d[i] > 6:
            t = (i + 1) / fps
            if not any(a <= t <= b for a, b in wajar):
                pop.append(round(t, 2))
    print(f"lonjakan tak terduga: {pop if pop else 'tidak ada'}")
    if pop:
        masalah.append(f"cek bingkai di detik {pop[:8]}")

    out = P / "cek"
    out.mkdir(exist_ok=True)
    langkah = inf["durasi"] / 12
    lebar = 300 if inf["h"] > inf["w"] else 420
    jalankan([FFMPEG, "-v", "error", "-y", "-i", str(vid), "-vf",
              f"fps=1/{langkah:.3f},scale={lebar}:-2,tile=6x2:padding=6:color=0x222222", "-frames:v", "1",
              str(out / "kontak.jpg")])
    print(f"kontak: {out / 'kontak.jpg'}")
    if masalah:
        print("MASALAH:\n- " + "\n- ".join(masalah))
        sys.exit(1)
    print("BERES")


if __name__ == "__main__":
    main()
