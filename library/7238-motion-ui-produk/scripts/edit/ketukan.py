#!/usr/bin/env python3
"""Analisis lagu: tempo (BPM), grid ketukan, bar, dan drop. Hanya numpy + ffmpeg.

Pakai:  python ketukan.py LAGU.mp3 [--keluar ketukan.json] [--bpm 120]
Hasil:  {"bpm", "ketukan": [dtk...], "bar": [dtk...], "drop": dtk, "energi_bar": [...]}
--bpm memaksa tempo kalau tebakan meleset (setengah/dua kali lipat). Grid dikalibrasi ke pukulan kick nyata.
Pakai hasilnya untuk menaruh potongan di downbeat dan drop di momen besar (musik.drop_lagu di edit.json).
"""
import argparse
import json

import numpy as np

import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
from umum import baca_pcm

SR = 22050
HOP = 512


def onset(x):
    win = np.hanning(2048).astype(np.float32)
    n = 1 + (len(x) - 2048) // HOP
    fr = np.lib.stride_tricks.as_strided(x, (n, 2048), (x.strides[0] * HOP, x.strides[0]))
    S = np.log1p(np.abs(np.fft.rfft(fr * win, axis=1)) * 10)
    flux = np.maximum(0, np.diff(S, axis=0)).sum(axis=1)
    low = np.maximum(0, np.diff(S[:, 1:12], axis=0)).sum(axis=1)  # pita rendah: kick
    norm = lambda v: (v - v.mean()) / (v.std() + 1e-9)
    return np.concatenate([[0], norm(flux)]), np.concatenate([[0], norm(low)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lagu")
    ap.add_argument("--keluar")
    ap.add_argument("--bpm", type=float)
    a = ap.parse_args()
    x = baca_pcm(a.lagu, SR)
    env, kick = onset(x)
    fps = SR / HOP
    if a.bpm:
        bpm = a.bpm
    else:
        ac = np.correlate(env, env, mode="full")[len(env) - 1:]
        lag = np.arange(len(ac))
        bpms = 60 * fps / np.maximum(lag, 1)
        ok = (bpms >= 70) & (bpms <= 180)
        bobot = ac * np.exp(-0.5 * (np.log2(np.maximum(bpms, 1) / 118)) ** 2)  # condong ke ~118 BPM
        bpm = float(bpms[ok][np.argmax(bobot[ok])])
    # haluskan tempo dan fase bersama: grid sisir dengan periode pecahan, dibaca lewat interpolasi
    idx = np.arange(len(kick))
    kuat = np.maximum(kick, 0) + 0.5 * np.maximum(env, 0)
    terbaik = (-1e9, bpm, 0.0)
    for b in (np.arange(bpm - 4, bpm + 4.001, 0.05) if not a.bpm else [bpm]):
        per = 60 / b * fps
        for f in np.linspace(0, per, 40, endpoint=False):
            s = np.interp(np.arange(f, len(kick) - 1, per), idx, kuat).mean()
            if s > terbaik[0]:
                terbaik = (s, b, f)
    _, bpm, fase = terbaik
    periode = 60 / bpm * fps
    tengah = 1024 / SR  # bingkai STFT dihitung dari tengah jendela
    ketukan = np.arange(fase, len(env), periode) / fps + tengah
    # bar 4/4: pilih offset 0..3 yang kick-nya paling kuat
    kk = np.round(ketukan * fps).astype(int).clip(0, len(kick) - 1)
    off = int(np.argmax([kick[kk[o::4]].sum() for o in range(4)]))
    bar = ketukan[off::4]
    rms = np.array([np.sqrt(np.mean(x[int(b * SR): int((b + 60 / bpm * 4) * SR)] ** 2) + 1e-12) for b in bar])
    edb = 20 * np.log10(rms + 1e-9)
    loncat = np.diff(edb, prepend=edb[0])
    drop = float(bar[int(np.argmax(loncat[1:]) + 1)]) if len(bar) > 2 else 0.0
    # pertajam ke ketukan: lonjakan energi terbesar antar-ketukan di sekitar bar drop
    sekitar = [t for t in ketukan if drop - 60 / bpm * 3 <= t <= drop + 60 / bpm * 5]
    if len(sekitar) > 2:
        rb = [np.sqrt(np.mean(x[int(t * SR): int((t + 60 / bpm) * SR)] ** 2) + 1e-12) for t in sekitar]
        lb = np.diff(20 * np.log10(np.array(rb) + 1e-9))
        drop = float(sekitar[int(np.argmax(lb)) + 1])
    hasil = {"bpm": round(bpm, 2), "ketukan": [round(float(t), 3) for t in ketukan],
             "bar": [round(float(t), 3) for t in bar], "drop": round(drop, 3),
             "energi_bar": [round(float(e), 1) for e in edb], "durasi": round(len(x) / SR, 2)}
    print(f"BPM {hasil['bpm']}, ketukan pertama {ketukan[0]:.3f} dtk, {len(bar)} bar, drop di {drop:.2f} dtk")
    if a.keluar:
        with open(a.keluar, "w", encoding="utf-8") as f:
            json.dump(hasil, f, indent=1)


if __name__ == "__main__":
    main()
