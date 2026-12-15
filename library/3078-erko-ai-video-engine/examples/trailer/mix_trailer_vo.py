#!/usr/bin/env python3
# ============================================================================
# mix_trailer_vo.py — trailer müziğinin üstüne seslendirme bindirir.
#
# Kullanım:
#   python mix_trailer_vo.py --vo-dir vo --bed trailer_audio_mix.wav \
#                            --out trailer_vo_mix.wav
#
# vo/ klasörü sahne başına bir dosya içerir (seg1..seg5; mp3/wav/m4a vb. —
# FFmpeg'in okuyabildiği her format). Sesin girdiği aralıklarda müzik
# otomatik kısılır (ducking). Segment hedef pencereden uzunsa en fazla
# x1.12 hızlandırılarak pencereye sığdırılır.
#
# Zamanlama haritasını trailer_vo_*.txt dosyalarıyla senkron tut.
# Metni/sesi değiştirmek isteyen herkes: txt'yi düzenle -> ElevenLabs'te
# yeniden oku -> vo/ içine koy -> bu scripti çalıştır.
# ============================================================================
import argparse
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np

SR = 48000
SEG_TIMES = [0.60, 7.80, 16.70, 22.95, 27.35]        # sahne başlangıçları (sn)
SEG_WINDOW_END = [7.80, 16.70, 22.95, 27.35, 32.00]  # pencere sınırları (sn)
DUCK_GAIN = 0.45      # sesin altında müzik seviyesi (1.0 = kısmadan)
DUCK_EXTRA = 0.30     # ses bittikten sonra ducking devam süresi (sn)
DUCK_RAMP = 0.10      # yumuşatma (sn)
MAX_TEMPO = 1.12      # konuşmayı bozmadan izin verilen en hızlı tempo


def decode(path):
    """Herhangi bir ses dosyasını 48 kHz stereo float32 array'e çevirir."""
    tmp = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
    tmp.close()
    try:
        subprocess.run(
            ['ffmpeg', '-y', '-v', 'error', '-i', path,
             '-ac', '2', '-ar', str(SR), '-c:a', 'pcm_s16le', tmp.name],
            check=True)
        with wave.open(tmp.name, 'rb') as w:
            raw = w.readframes(w.getnframes())
        return np.frombuffer(raw, dtype='<i2').reshape(-1, 2).astype(np.float32) / 32768.0
    finally:
        os.unlink(tmp.name)


def atempo(data, factor):
    """Basit lineer resample ile hızlandırma (konuşma için yeterli)."""
    idx = np.arange(0, len(data) - 1, factor)
    i0 = idx.astype(np.int64)
    frac = (idx - i0).astype(np.float32)[:, None]
    return data[i0] * (1 - frac) + data[i0 + 1] * frac


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--vo-dir', required=True)
    ap.add_argument('--bed', default='trailer_audio_mix.wav')
    ap.add_argument('--out', default='trailer_vo_mix.wav')
    args = ap.parse_args()

    seg_paths = {}
    for fn in os.listdir(args.vo_dir):
        base = os.path.splitext(fn)[0].lower()
        if base in {f'seg{k}' for k in range(1, 6)}:
            seg_paths[int(base[3:])] = os.path.join(args.vo_dir, fn)
    missing = [k for k in range(1, 6) if k not in seg_paths]
    if missing:
        sys.exit(f'HATA: eksik segment dosyalari: {missing} '
                 f'(vo klasorunde seg1..seg5 bekleniyor)')

    bed = decode(args.bed)
    n = len(bed)
    print(f'bed: {n / SR:.2f} sn')

    vo_sum = np.zeros((n, 2), np.float32)
    duck_raw = np.ones(n, np.float32)

    for k in range(1, 6):
        vo = decode(seg_paths[k])
        start = SEG_TIMES[k - 1]
        avail = SEG_WINDOW_END[k - 1] - start - 0.15
        dur = len(vo) / SR
        if dur > avail:
            f = min(MAX_TEMPO, dur / avail)
            vo = atempo(vo, f)
            dur = len(vo) / SR
            print(f'  seg{k}: {dur:.2f} sn  (x{f:.3f} hizlandirildi, hedef {avail:.2f})')
        else:
            print(f'  seg{k}: {dur:.2f} sn  (pencere {SEG_WINDOW_END[k - 1] - start:.2f})')

        s = int(start * SR)
        if s >= n:
            print(f'  seg{k}: UYARI — baslangic videonun disinda, atlandi')
            continue
        e = min(n, s + len(vo))
        vo_sum[s:e] += vo[:e - s]

        d0 = max(0, s - int(0.05 * SR))
        d1 = min(n, e + int(DUCK_EXTRA * SR))
        duck_raw[d0:d1] = np.minimum(duck_raw[d0:d1], DUCK_GAIN)

    ramp = max(1, int(DUCK_RAMP * SR))
    duck = np.convolve(duck_raw, np.ones(ramp, np.float32) / ramp, mode='same')

    mix = bed * duck[:, None] + vo_sum * 1.5
    peak = float(np.max(np.abs(mix))) if len(mix) else 0.0
    if peak > 0.97:
        mix *= 0.97 / peak
        print(f'peak {peak:.3f} -> 0.970 normalize edildi')
    if peak < 0.01:
        sys.exit('HATA: karisim neredeyse sessiz, girdileri kontrol et')

    out = (np.clip(mix, -1.0, 1.0) * 32767.0).astype('<i2')
    with wave.open(args.out, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(out.tobytes())
    print(f'OK -> {args.out}  ({len(mix) / SR:.2f} sn)')


if __name__ == '__main__':
    main()
