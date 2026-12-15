"""Lossless-VAD voice trimmer, per-sentence audio clarity auditor, and sidechain-ducked BGM mixer.
Prevents word-aligner edge cutoffs by expanding bounds via real RMS energy (-47 dB + 90ms/140ms safety margins).

Usage:
    python vad_voice_mix.py <in_voice.wav> <in_subs.json> <music_dir> <out_dir> [tempo=1.16]
"""
import json
import os
import subprocess
import sys
import wave
import numpy as np


def read_wav_mono(path):
    with wave.open(path, "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return sr, (arr.reshape(-1, ch).mean(axis=1) if ch > 1 else arr)


def write_wav_mono(path, sr, arr):
    pcm = np.clip(arr * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def find_true_speech_bounds(audio, sr, approx_start, approx_end, min_bound, max_bound):
    win = int(0.015 * sr)
    hop = int(0.005 * sr)
    thresh = 0.0045  # ~ -47 dB
    s_idx = max(int(min_bound * sr), int((approx_start - 0.35) * sr))
    e_idx = min(int(max_bound * sr), int((approx_end + 0.45) * sr))
    if e_idx <= s_idx + win:
        return max(min_bound, approx_start), min(max_bound, approx_end)
    seg = audio[s_idx:e_idx]
    n_frames = max(1, (len(seg) - win) // hop)
    rms = np.array([np.sqrt(np.mean(seg[i * hop:i * hop + win] ** 2)) for i in range(n_frames)])
    active = np.where(rms > thresh)[0]
    if len(active) == 0:
        return max(min_bound, approx_start), min(max_bound, approx_end)
    true_start = s_idx / sr + (active[0] * hop) / sr - 0.09
    true_end = s_idx / sr + (active[-1] * hop + win) / sr + 0.14
    return max(min_bound, true_start), min(max_bound, true_end)


def main():
    if len(sys.argv) < 5:
        print("Usage: python vad_voice_mix.py <in_voice.wav> <in_subs.json> <music_dir> <out_dir> [tempo=1.16]")
        sys.exit(1)

    in_wav, in_subs, music_dir, out_dir = sys.argv[1:5]
    tempo = float(sys.argv[5]) if len(sys.argv) > 5 else 1.16
    os.makedirs(out_dir, exist_ok=True)

    trimmed_wav = os.path.join(out_dir, "voice_trimmed.wav")
    tight_wav = os.path.join(out_dir, "voice_tight.wav")
    timeline_json = os.path.join(out_dir, "voice_timeline.json")
    master_wav = os.path.join(out_dir, "master_voice_bgm.wav")

    sr, audio = read_wav_mono(in_wav)
    total_raw_dur = len(audio) / sr
    subs = [s for s in json.load(open(in_subs, encoding="utf-8")) if s.get("words")]

    raw_starts = [s["words"][0]["startTime"] for s in subs]
    raw_ends = [s["words"][-1]["endTime"] for s in subs]

    chunks = [np.zeros(int(0.35 * sr), dtype=np.float32)]
    cur_t = 0.35
    new_subs = []

    print("=== AUDIO CLARITY AUDIT (ALL SENTENCES) ===", flush=True)
    for i, s in enumerate(subs):
        min_b = 0.0 if i == 0 else (raw_ends[i - 1] + raw_starts[i]) / 2.0
        max_b = total_raw_dur if i == len(subs) - 1 else (raw_ends[i] + raw_starts[i + 1]) / 2.0
        t0, t1 = find_true_speech_bounds(audio, sr, raw_starts[i], raw_ends[i], min_b, max_b)
        seg = audio[int(t0 * sr):int(t1 * sr)].copy()

        rms_db = 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)
        peak_db = 20 * np.log10(np.max(np.abs(seg)) + 1e-9)
        if rms_db < -30.0:
            print(f"  [WARN] Sentence {i:02d} RMS is very low ({rms_db:.1f} dB)!", flush=True)

        fn = min(len(seg) // 6, int(0.008 * sr))
        if fn > 1:
            seg[:fn] *= np.linspace(0, 1, fn)
            seg[-fn:] *= np.linspace(1, 0, fn)

        seg_dur = len(seg) / sr
        st_out, en_out = cur_t / tempo, (cur_t + seg_dur) / tempo
        new_subs.append({"idx": i, "text": s["text"].strip(), "start": round(st_out, 3), "end": round(en_out, 3)})
        print(f"  [{i:02d}] {st_out:5.2f}s->{en_out:5.2f}s | RMS {rms_db:5.1f}dB Peak {peak_db:5.1f}dB | {s['text'].strip()}", flush=True)

        chunks.append(seg)
        cur_t += seg_dur
        chunks.append(np.zeros(int(0.14 * sr), dtype=np.float32))
        cur_t += 0.14

    chunks.append(np.zeros(int(1.6 * sr), dtype=np.float32))
    write_wav_mono(trimmed_wav, sr, np.concatenate(chunks))

    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-i", trimmed_wav,
        "-af", f"atempo={tempo},highpass=f=85,equalizer=f=2800:width_type=q:width=1.4:g=2.5,acompressor=threshold=-18dB:ratio=2.8:attack=6:release=110,loudnorm=I=-14:TP=-1.2:LRA=6",
        "-ar", "44100", "-ac", "1", tight_wav,
    ])

    total_dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", tight_wav,
    ]).decode().strip())

    with open(timeline_json, "w", encoding="utf-8") as f:
        json.dump({"total_dur": round(total_dur, 2), "subs": new_subs}, f, ensure_ascii=False, indent=2)

    news_sting = os.path.join(music_dir, "NewsSting.mp3")
    the_complex = os.path.join(music_dir, "The_Complex.mp3")
    fade_out_st = max(1.0, total_dur - 1.5)
    fc = (
        f"[0:a]pan=stereo|c0=c0|c1=c0,volume=1.30[vox];"
        f"[1:a]atrim=0:4.6,afade=t=out:st=3.7:d=0.9,volume=0.24[m1];"
        f"[2:a]atrim=52:{52 + total_dur + 1.0},asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d=0.8,afade=t=out:st={fade_out_st - 3.6:.2f}:d=1.5,"
        f"adelay=3600|3600,volume=0.17[m2];"
        f"[m1][m2]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total_dur:.2f}[bgm];"
        f"[bgm][vox]sidechaincompress=threshold=0.03:ratio=5.0:attack=10:release=220[bgm_ducked];"
        f"[vox][bgm_ducked]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[out]"
    )
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-i", tight_wav, "-i", news_sting, "-i", the_complex,
        "-filter_complex", fc, "-map", "[out]", "-ar", "44100", "-ac", "2", master_wav,
    ])
    print(f"SUCCESS! Master audio ({total_dur:.2f}s): {master_wav}", flush=True)


if __name__ == "__main__":
    main()
