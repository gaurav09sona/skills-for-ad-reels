#!/usr/bin/env python3
"""Langkah 1: buat folder proyek dari video mentah, baca infonya, transkrip per kata, dan lembar kontak.

Pakai:
  python mulai.py VIDEO [VIDEO ...] --nama judul-singkat [--bahasa id] [--model small] [--akar "D:/automation/Skill-Video-Editing-Rizky/Hasil Video/motion-ui-produk"]

Hasil di <akar>/<tanggal> <nama>/ (dulu EDIT-<nama>):
  info.json       daftar sumber (id a, b, c, ...), durasi, ukuran, fps, ada audio
  transkrip.json  kata per kata {s: sumber, w: kata, a: mulai, b: selesai, p: keyakinan} + kalimat
  transkrip.txt   transkrip terbaca dengan cap waktu per kalimat dan jeda panjang (untuk menyusun potongan)
  kontak_<id>.jpg lembar kontak 4x3 bingkai per sumber (untuk melihat isi gambar)
Video mentah tidak disalin (cukup dirujuk), kecuali --salin.
"""
import argparse
import datetime as _dt
import re
import shutil
from pathlib import Path

import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
from umum import FFMPEG, baca_pcm, info_video, jalankan, tulis

# sejak 3 Des 2026 proyek edit video tersimpan bersama hasil skill lain: Hasil Video/<nama skill>/<tanggal> <nama>/
AKAR = Path("D:/automation/Skill-Video-Editing-Rizky/Hasil Video/motion-ui-produk")


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "video"


def transkrip(path, sid, bahasa, model_nama):
    from faster_whisper import WhisperModel
    model = WhisperModel(model_nama, device="cpu", compute_type="int8")
    # dekode sendiri lewat ffmpeg (PyAV bawaan faster-whisper bisa tidak cocok versinya)
    audio = baca_pcm(path, 16000)
    segs, info = model.transcribe(audio, language=bahasa or None, word_timestamps=True,
                                  vad_filter=True, vad_parameters={"min_silence_duration_ms": 300},
                                  condition_on_previous_text=False)
    kata, kalimat = [], []
    for s in segs:
        k0 = len(kata)
        for w in s.words or []:
            teks = w.word.strip()
            if teks:
                kata.append({"s": sid, "w": teks, "a": round(w.start, 3), "b": round(w.end, 3),
                             "p": round(w.probability, 2)})
        if len(kata) > k0:
            kalimat.append({"s": sid, "a": kata[k0]["a"], "b": kata[-1]["b"], "teks": s.text.strip(),
                            "kata": [k0, len(kata)]})
    return kata, kalimat, info.language


def kontak(path, sid, durasi, folder):
    n = 12
    langkah = max(durasi / n, 0.1)
    jalankan([FFMPEG, "-v", "error", "-y", "-i", str(path), "-vf",
              f"fps=1/{langkah:.3f},scale=480:-2,tile=4x3:padding=6:color=black",
              "-frames:v", "1", str(folder / f"kontak_{sid}.jpg")])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", nargs="+")
    ap.add_argument("--nama", required=True)
    ap.add_argument("--bahasa", default="id")
    ap.add_argument("--model", default="small")
    ap.add_argument("--akar", default=str(AKAR))
    ap.add_argument("--salin", action="store_true")
    ap.add_argument("--tanpa-transkrip", action="store_true")
    a = ap.parse_args()

    folder = Path(a.akar) / f"{_dt.date.today():%Y-%m-%d} {slug(a.nama)}"
    folder.mkdir(parents=True, exist_ok=True)
    sumber, semua_kata, semua_kalimat = [], [], []
    for i, v in enumerate(a.video):
        p = Path(v).resolve()
        if not p.exists():
            raise SystemExit(f"video tidak ada: {p}")
        sid = chr(ord("a") + i)
        if a.salin:
            (folder / "mentah").mkdir(exist_ok=True)
            tujuan = folder / "mentah" / p.name
            if not tujuan.exists():
                shutil.copy2(p, tujuan)
            p = tujuan
        inf = info_video(p)
        inf["id"] = sid
        sumber.append(inf)
        print(f"[{sid}] {p.name}: {inf['durasi']:.1f} dtk, {inf['w']}x{inf['h']}, {inf['fps']:.2f} fps, "
              f"audio={'ya' if inf['audio'] else 'tidak'}")
        if inf["video"]:
            kontak(p, sid, inf["durasi"], folder)
        if inf["audio"] and not a.tanpa_transkrip:
            kata, kalimat, lang = transkrip(p, sid, a.bahasa, a.model)
            inf["bahasa"] = lang
            semua_kata += kata
            semua_kalimat += kalimat
            print(f"    transkrip: {len(kata)} kata, {len(kalimat)} kalimat")

    tulis(folder / "info.json", {"nama": a.nama, "sumber": sumber})
    tulis(folder / "transkrip.json", {"kata": semua_kata, "kalimat": semua_kalimat})
    baris = []
    for k in semua_kalimat:
        i0, i1 = k["kata"]
        kk = semua_kata[i0:i1]
        teks = []
        for j, w in enumerate(kk):
            if j and w["a"] - kk[j - 1]["b"] > 0.5:
                teks.append(f"[jeda {w['a'] - kk[j - 1]['b']:.1f}]")
            teks.append(w["w"] if w["p"] >= 0.5 else f"{w['w']}(?)")
        baris.append(f"[{k['s']} {k['a']:7.2f}-{k['b']:7.2f}] {' '.join(teks)}")
    (folder / "transkrip.txt").write_text("\n".join(baris) + "\n", encoding="utf-8")
    print(f"\nproyek: {folder}")


if __name__ == "__main__":
    main()
