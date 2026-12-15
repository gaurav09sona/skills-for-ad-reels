#!/usr/bin/env python3
"""Langkah 2: potong video mentah sesuai edit.json, lalu siapkan bingkai JPEG + suara untuk mesin.

Pakai:
  python potong.py PROYEK [--rencana]

Membaca  PROYEK/edit.json (bagian format, potong, footage, grafis[jenis=broll]) + info.json + transkrip.json.
Menulis  PROYEK/potongan.json  daftar potongan {s, a, b, keluar, n} dan durasi total
         PROYEK/kata.json      kata yang tersisa, waktunya sudah di garis waktu hasil
         PROYEK/suara.wav      suara utama yang sudah dipotong (48 kHz), panjangnya pas dengan bingkai
         PROYEK/bingkai/utama/000000.jpg ...  satu JPEG per bingkai keluaran
         PROYEK/bingkai/<id grafis>/...      bingkai B-roll
--rencana  hanya hitung dan cetak potongan (tanpa mengekstrak), untuk mengecek hasil potong dulu.

Aturan potong (edit.json "potong"):
  segmen      [{s, dari, sampai, fokus_x?, fokus_y?, tanpa_kata?}]  bagian yang dipakai, berurutan. Kalau tidak
              ada: semua sumber bersuara, dari kata pertama sampai kata terakhir.
  jeda_maks   jeda antar-kata lebih panjang dari ini dipotong (bawaan 0.40 dtk)
  sisa_jeda   jeda yang disisakan di titik potong (bawaan 0.16 dtk)
  buang_kata  kata pengisi yang dibuang kalau berdiri sendiri (bawaan eh, ehm, em, hmm, anu, umm, uh)
  buang       [[s, a, b], ...] rentang waktu sumber yang dibuang (kata salah, ulang take)
"""
import argparse
import re
import shutil
from pathlib import Path

import numpy as np

import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
from umum import FFMPEG, baca, baca_pcm, jalankan, proyek, tulis, tulis_wav

SR = 48000
PENGISI = {"eh", "ehm", "em", "emm", "hmm", "hm", "anu", "umm", "um", "uh", "ah", "eee", "e"}


def bersih(w):
    return re.sub(r"[^\w]", "", w.lower())


def hitung_potongan(edit, info, transkrip):
    fps = edit["format"]["fps"]
    pt = edit.get("potong", {})
    jeda_maks = pt.get("jeda_maks", 0.40)
    sisa = pt.get("sisa_jeda", 0.16)
    pengisi = {bersih(x) for x in pt.get("buang_kata", PENGISI)}
    buang = pt.get("buang", [])
    sumber = {s["id"]: s for s in info["sumber"]}
    kata = transkrip["kata"]

    segmen = pt.get("segmen")
    if not segmen:
        segmen = []
        for sid in sumber:
            kk = [w for w in kata if w["s"] == sid]
            if kk:
                segmen.append({"s": sid, "dari": max(0, kk[0]["a"] - 0.15), "sampai": kk[-1]["b"] + 0.25})
    hasil = []
    for sg in segmen:
        sid, dari, sampai = sg["s"], sg["dari"], min(sg["sampai"], sumber[sg["s"]]["durasi"])
        if sg.get("tanpa_kata"):
            hasil.append({"s": sid, "a": dari, "b": sampai, **{k: sg[k] for k in ("fokus_x", "fokus_y") if k in sg}})
            continue
        kk = [w for w in kata if w["s"] == sid and w["a"] >= dari - 0.05 and w["b"] <= sampai + 0.05]
        kk = [w for w in kk if not any(b[0] == sid and w["a"] < b[2] and w["b"] > b[1] for b in buang)]
        kk = [w for w in kk if not (bersih(w["w"]) in pengisi)]
        if not kk:
            continue
        # kelompokkan kata yang jaraknya <= jeda_maks
        grup = [[kk[0]]]
        for w in kk[1:]:
            if w["a"] - grup[-1][-1]["b"] > jeda_maks:
                grup.append([w])
            else:
                grup[-1].append(w)
        for i, g in enumerate(grup):
            a = g[0]["a"] - sisa / 2
            b = g[-1]["b"] + sisa / 2 + 0.04  # whisper sering memotong akhir kata terlalu cepat
            if i == 0:
                a = max(dari, min(a, g[0]["a"] - 0.08))
            if i == len(grup) - 1:
                b = min(sampai, max(b, g[-1]["b"] + 0.18))
            hasil.append({"s": sid, "a": max(0, a), "b": b, **{k: sg[k] for k in ("fokus_x", "fokus_y") if k in sg}})
    # gabungkan potongan yang tumpang tindih / bersambung dari sumber yang sama
    rapi = []
    for p in hasil:
        # (3 Des 2026) hanya gabung bila potongan baru TIDAK mulai sebelum potongan sebelumnya: segmen yang sengaja diurutkan
        # terbalik (kalimat terkuat dipindah ke depan sebagai hook) dulu ikut tergabung dan hilang dari hasil
        if rapi and rapi[-1]["s"] == p["s"] and rapi[-1]["a"] <= p["a"] <= rapi[-1]["b"] + 0.02 and \
                rapi[-1].get("fokus_x") == p.get("fokus_x"):
            rapi[-1]["b"] = max(rapi[-1]["b"], p["b"])
        else:
            rapi.append(dict(p))
    t = 0
    keluar = []
    for p in rapi:
        n = int(round((p["b"] - p["a"]) * fps))
        if n < 3:
            continue
        p["b"] = p["a"] + n / fps
        p["n"], p["keluar"] = n, round(t, 4)
        t += n / fps
        keluar.append(p)
    # petakan kata ke garis waktu hasil
    kata_baru = []
    for w in kata:
        if bersih(w["w"]) in pengisi or any(b[0] == w["s"] and w["a"] < b[2] and w["b"] > b[1] for b in buang):
            continue
        for p in keluar:
            if p["s"] == w["s"] and w["a"] >= p["a"] - 0.03 and w["a"] < p["b"]:
                a = p["keluar"] + max(0.0, w["a"] - p["a"])
                b = p["keluar"] + min(p["b"] - p["a"], w["b"] - p["a"])
                kata_baru.append({"w": w["w"], "a": round(a, 3), "b": round(max(b, a + 0.05), 3)})
                break
    return keluar, round(t, 4), kata_baru


def ukuran_ekstrak(src, W, H):
    """Ukuran bingkai yang diekstrak: menutupi kanvas, dengan cadangan untuk zoom sampai 1.35x
    selama sumbernya cukup besar (tidak diperbesar melebihi resolusi asli)."""
    s_cover = max(W / src["w"], H / src["h"])
    k = max(1.0, min(1.35, 1 / s_cover))
    return int(round(W * k / 2) * 2), int(round(H * k / 2) * 2)


def ekstrak(src_path, mulai, n, fps, W2, H2, fx, fy, folder, start):
    vf = (f"fps={fps},scale={W2}:{H2}:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop={W2}:{H2}:(iw-{W2})*{fx}:(ih-{H2})*{fy},setsar=1")
    jalankan([FFMPEG, "-v", "error", "-y", "-ss", f"{mulai:.4f}", "-i", str(src_path), "-vf", vf,
              "-frames:v", str(n), "-q:v", "3", "-start_number", str(start), str(folder / "%06d.jpg")])
    # sumber yang habis lebih cepat: ulangi bingkai terakhir
    ada = sorted(folder.glob("*.jpg"))
    akhir = start + n - 1
    terakhir = folder / f"{akhir:06d}.jpg"
    if not terakhir.exists():
        sebelumnya = [p for p in ada if int(p.stem) < akhir]
        for i in range(int(sebelumnya[-1].stem) + 1 if sebelumnya else start, akhir + 1):
            shutil.copyfile(sebelumnya[-1], folder / f"{i:06d}.jpg")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("proyek")
    ap.add_argument("--rencana", action="store_true")
    a = ap.parse_args()
    P = proyek(a.proyek)
    edit = baca(P / "edit.json")
    info = baca(P / "info.json")
    transkrip = baca(P / "transkrip.json", {"kata": [], "kalimat": []})
    fmt = edit["format"]
    W, H, fps = fmt["w"], fmt["h"], fmt["fps"]
    sumber = {s["id"]: s for s in info["sumber"]}
    fut = edit.get("footage", {})

    potongan, durasi, kata = hitung_potongan(edit, info, transkrip)
    asli = sum(s["durasi"] for s in info["sumber"] if s["audio"])
    print(f"{len(potongan)} potongan, durasi hasil {durasi:.2f} dtk (mentah bersuara {asli:.1f} dtk)")
    for p in potongan:
        print(f"  [{p['s']}] {p['a']:7.2f}-{p['b']:7.2f} -> {p['keluar']:6.2f}  ({p['n']} bingkai)")
    if a.rencana:
        return

    tulis(P / "potongan.json", {"fps": fps, "durasi": durasi, "potongan": potongan})
    tulis(P / "kata.json", {"kata": kata})

    utama = P / "bingkai" / "utama"
    if utama.exists():
        shutil.rmtree(utama)
    utama.mkdir(parents=True)
    pcm = []
    idx = 0
    for p in potongan:
        src = sumber[p["s"]]
        W2, H2 = ukuran_ekstrak(src, W, H)
        fx = p.get("fokus_x", fut.get("fokus_x", 0.5))
        fy = p.get("fokus_y", fut.get("fokus_y", 0.5))
        ekstrak(src["file"], p["a"], p["n"], fps, W2, H2, fx, fy, utama, idx)
        idx += p["n"]
        panjang = int(round(p["n"] / fps * SR))
        if src["audio"]:
            x = baca_pcm(src["file"], SR, True, p["a"], p["n"] / fps + 0.05)[:panjang]
        else:
            x = np.zeros(0, np.float32)
        x = np.pad(x, (0, max(0, panjang - len(x))))
        f = min(int(0.012 * SR), len(x) // 4)
        if f > 0:
            x[:f] *= np.linspace(0, 1, f)
            x[-f:] *= np.linspace(1, 0, f)
        pcm.append(x)
    tulis_wav(P / "suara.wav", np.concatenate(pcm) if pcm else np.zeros(1), SR)

    for i, g in enumerate(edit.get("grafis", [])):
        if g.get("jenis") != "broll":
            continue
        gid = g.get("id") or f"g{i}"
        src = sumber[g["klip"]]
        n = int(round((g["sampai"] - g["t"]) * fps)) + 1
        folder = P / "bingkai" / gid
        if folder.exists():
            shutil.rmtree(folder)
        folder.mkdir(parents=True)
        W2, H2 = ukuran_ekstrak(src, W, H)
        ekstrak(src["file"], g.get("dari", 0), n, fps, W2, H2, g.get("fokus_x", 0.5), g.get("fokus_y", 0.5), folder, 0)
        if g.get("suara") and src["audio"]:
            x = baca_pcm(src["file"], SR, True, g.get("dari", 0), n / fps)
            (P / "audio").mkdir(exist_ok=True)
            tulis_wav(P / "audio" / f"broll_{gid}.wav", x, SR)
        print(f"  b-roll {gid}: {n} bingkai dari [{g['klip']}] {g.get('dari', 0):.2f}")
    print(f"bingkai utama: {idx}, suara.wav {durasi:.2f} dtk")


if __name__ == "__main__":
    main()
