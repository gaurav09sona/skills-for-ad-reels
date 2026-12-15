#!/usr/bin/env python3
"""Lihat garis waktu hasil potong (kata.json) supaya grafis dipasang tepat di kata yang diucapkan.

Pakai:
  python waktu.py PROYEK                 semua kalimat hasil potong dengan cap waktu (detik video hasil)
  python waktu.py PROYEK "tiga aturan"   cari frasa -> waktu mulai/selesai di video hasil
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from umum import baca, proyek


def norm(w):
    return re.sub(r"[^\w%]", "", w.lower())


def main():
    P = proyek(sys.argv[1])
    kata = baca(P / "kata.json")["kata"]
    pot = baca(P / "potongan.json")
    if len(sys.argv) > 2:
        cari = [norm(x) for x in sys.argv[2].split() if norm(x)]
        n = len(cari)
        ada = False
        for i in range(len(kata) - n + 1):
            if [norm(k["w"]) for k in kata[i:i + n]] == cari:
                print(f"{kata[i]['a']:7.2f} - {kata[i + n - 1]['b']:7.2f}  {' '.join(k['w'] for k in kata[i:i + n])}")
                ada = True
        if not ada:
            print("tidak ditemukan (cek ejaan di transkrip; angka bisa ditulis sebagai digit)")
        return
    batas = [p["keluar"] for p in pot["potongan"]]
    baris, mulai = [], None
    for i, k in enumerate(kata):
        if mulai is None:
            mulai = k["a"]
        baris.append(k["w"])
        akhir = i == len(kata) - 1 or re.search(r"[.!?]$", k["w"]) or kata[i + 1]["a"] - k["b"] > 0.35
        if akhir:
            print(f"{mulai:7.2f} - {k['b']:7.2f}  {' '.join(baris)}")
            baris, mulai = [], None
    print(f"\ndurasi {pot['durasi']:.2f} dtk, titik potong: {', '.join(f'{b:.2f}' for b in batas[1:])}")


if __name__ == "__main__":
    main()
