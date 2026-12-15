#!/usr/bin/env python3
"""
Stage 1 of ndik-video:
Fetches Google Translate TTS narration segments, trims silences, aligns them on a master WAV track,
and synthesizes procedural WAV sound effects for either 'space' (10s) or 'horror' (12s) themes.
"""
import argparse
import math
import os
import random
import struct
import subprocess
import urllib.parse
import urllib.request
import wave

PRESETS = {
    "space": {
        "duration": 10.0,
        "segments": [
            ("s1", 100,  "Jika kamu menyiram toilet di pesawat luar angkasa,"),
            ("s2", 3200, "airnya tidak jatuh ke pipa, tapi langsung menyembur ke ruang hampa"),
            ("s3", 7400, "dan membeku jadi ribuan bintang palsu!"),
        ],
    },
    "horror": {
        "duration": 12.0,
        "segments": [
            ("h1", 100,  "Saat jaga malam sendirian, jangan pernah mengetuk balik jika pintu lorong diketuk tiga kali."),
            ("h2", 5900, "Karena saat kamu mengintip dari kaca,"),
            ("h3", 8500, "sosok di luar sana sedang memakai wajahmu sendiri!"),
        ],
    },
}

def build_tts(theme: str, out_dir: str) -> str:
    cfg = PRESETS[theme]
    wav_files = []
    for name, delay_ms, text in cfg["segments"]:
        raw_mp3 = os.path.join(out_dir, f"{name}_raw.mp3")
        seg_wav = os.path.join(out_dir, f"{name}.wav")
        url = "https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl=id&q=" + urllib.parse.quote(text)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with open(raw_mp3, "wb") as f:
            f.write(urllib.request.urlopen(req).read())
        subprocess.run([
            "ffmpeg", "-y", "-i", raw_mp3,
            "-af", "atempo=1.18,silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB,areverse",
            seg_wav, "-loglevel", "error"
        ], check=True)
        wav_files.append((seg_wav, delay_ms))

    narration_wav = os.path.join(out_dir, "narration.wav")
    inputs = []
    filter_parts = []
    mix_labels = []
    for idx, (wpath, delay_ms) in enumerate(wav_files):
        inputs.extend(["-i", wpath])
        filter_parts.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms}[a{idx}]")
        mix_labels.append(f"[a{idx}]")
    filter_str = ";".join(filter_parts) + f";{''.join(mix_labels)}amix=inputs={len(wav_files)}:duration=longest:normalize=0,apad=whole_dur={cfg['duration']}"
    subprocess.run(["ffmpeg", "-y", *inputs, "-filter_complex", filter_str, narration_wav, "-loglevel", "error"], check=True)
    return narration_wav

def build_sfx(theme: str, out_dir: str) -> str:
    sr = 44100
    dur = PRESETS[theme]["duration"]
    total = int(sr * dur)
    sfx = [0.0] * total
    random.seed(99 if theme == "space" else 666)

    if theme == "space":
        for i in range(total):
            t = i / sr
            sfx[i] += 0.04 * math.sin(2 * math.pi * 130.81 * t) + 0.03 * math.sin(2 * math.pi * 196.0 * t) + 0.02 * math.sin(2 * math.pi * 293.66 * t)
        for i in range(int(1.4 * sr), int(2.8 * sr)):
            t = (i - 1.4 * sr) / (1.4 * sr)
            sfx[i] += math.sin(math.pi * t) * ((random.random() * 2 - 1) * 0.18 + math.sin(2 * math.pi * (280 - 180 * t) * (i / sr)) * 0.12)
        for i in range(int(3.3 * sr), int(6.8 * sr)):
            t = (i - 3.3 * sr) / (3.5 * sr)
            sfx[i] += math.sin(math.pi * t) * ((random.random() * 2 - 1) * 0.14)
        for idx, note in enumerate([1046.5, 1318.5, 1567.98, 2093.0, 2637.0, 1760.0, 2349.3]):
            s_idx = int((7.35 + idx * 0.30) * sr)
            for i in range(s_idx, min(total, s_idx + int(0.8 * sr))):
                dt = (i - s_idx) / sr
                sfx[i] += 0.11 * math.exp(-5.0 * dt) * math.sin(2 * math.pi * note * dt)
    else:
        for i in range(total):
            t = i / sr
            mod = 0.5 + 0.5 * math.sin(2 * math.pi * 0.4 * t)
            sfx[i] += 0.07 * math.sin(2 * math.pi * 55.0 * t) + 0.04 * mod * math.sin(2 * math.pi * 77.78 * t) + 0.025 * math.sin(2 * math.pi * 116.54 * t)
        for kt in [2.71, 3.54, 4.38]:
            s_idx = int(kt * sr)
            for j in range(int(0.28 * sr)):
                if s_idx + j < total:
                    dt = j / sr
                    sfx[s_idx + j] += 0.48 * math.exp(-18.0 * dt) * math.sin(2 * math.pi * (85 - 120 * dt) * dt) + 0.25 * math.exp(-45.0 * dt) * (random.random() * 2 - 1)
        for bt in [5.6, 6.3, 6.95, 7.55, 8.1, 8.6, 9.05, 9.45]:
            for off, amp in [(0.0, 0.25), (0.14, 0.18)]:
                b_idx = int((bt + off) * sr)
                for j in range(int(0.12 * sr)):
                    if b_idx + j < total:
                        dt = j / sr
                        sfx[b_idx + j] += amp * math.sin(math.pi * (dt / 0.12)) * math.sin(2 * math.pi * 52.0 * dt)
        js_start = int(9.66 * sr)
        for j in range(int(1.95 * sr)):
            if js_start + j < total:
                dt = j / sr
                shriek = 0.16 * math.sin(2 * math.pi * 622.25 * dt) + 0.16 * math.sin(2 * math.pi * 659.25 * dt) + 0.14 * math.sin(2 * math.pi * 932.33 * dt) + 0.28 * math.exp(-6.0 * dt) * math.sin(2 * math.pi * 48.0 * dt)
                sfx[js_start + j] += math.exp(-1.8 * dt) * shriek

    sfx_wav = os.path.join(out_dir, "sfx.wav")
    with wave.open(sfx_wav, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        data = bytearray()
        for val in sfx:
            data.extend(struct.pack("<h", int(max(-0.95, min(0.95, val)) * 32767)))
        wf.writeframes(bytes(data))
    return sfx_wav

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", choices=["space", "horror"], default="horror")
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    n_path = build_tts(args.theme, args.out_dir)
    s_path = build_sfx(args.theme, args.out_dir)
    print("Generated:", n_path, "and", s_path)
