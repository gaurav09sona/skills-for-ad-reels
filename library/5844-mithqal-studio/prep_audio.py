#!/usr/bin/env python3
"""Mithqal Studio — prepare the speaker's audio.
usage: prep_audio.py CLIP OUTDIR [--keep-end] [--trim A B] [--cut A B]...
 - takes the original audio (voice + any background stays as is)
 - removes the TikTok outro (short burst after a pause at the very end) unless --keep-end
 - --trim A B: keep only A..B seconds;  --cut A B: remove A..B (an ad, a second speaker) — joined with a 30 ms crossfade
 - adds 0.6 s silence before (the hook shows), fades the end, adds 1.2 s tail (for the loop), −16 LUFS (two-pass)
writes OUTDIR/voice.wav and prints the speech start / end in the final file."""
import sys, os, re, json, subprocess, argparse

ap = argparse.ArgumentParser()
ap.add_argument("clip"); ap.add_argument("out")
ap.add_argument("--keep-end", action="store_true")
ap.add_argument("--trim", nargs=2, type=float)
ap.add_argument("--cut", nargs=2, type=float, action="append", default=[])
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
run = lambda *c: subprocess.run(list(c), capture_output=True, text=True)
LEAD, TAIL = 0.6, 1.2

src = os.path.join(a.out, "src.wav")
r = run("ffmpeg", "-y", "-i", a.clip, "-vn", "-ac", "2", "-ar", "48000", src)
if not os.path.exists(src): sys.exit("no audio track in the clip:\n" + r.stderr[-400:])
dur = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src).stdout)

def silences(f, db=-38, d=.18):
    o = run("ffmpeg", "-i", f, "-af", f"silencedetect=n={db}dB:d={d}", "-f", "null", "-").stderr
    s = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", o)]; e = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", o)]
    return list(zip(s, e + [dur] * (len(s) - len(e))))

def is_speech(a0, a1):
    """The short burst at the end: words (keep) or the TikTok outro (cut)? Uses Whisper if available."""
    M = os.environ.get("MS_ASR", "").rstrip("/") + "/"
    if not os.path.exists(M + "turbo-tokens.txt"): return False
    try:
        import numpy as np, soundfile as sf, sherpa_onnx
        x, sr = sf.read(src, dtype="float32"); x = x.mean(1) if x.ndim == 2 else x
        seg = x[int(a0 * sr):int(a1 * sr)]; idx = np.linspace(0, len(seg) - 1, int(len(seg) * 16000 / sr))
        seg = np.interp(idx, np.arange(len(seg)), seg).astype(np.float32)
        rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=M + "turbo-encoder.int8.onnx", decoder=M + "turbo-decoder.int8.onnx", tokens=M + "turbo-tokens.txt", language="ar")
        st = rec.create_stream(); st.accept_waveform(16000, seg); rec.decode_stream(st)
        return len(re.findall(r"[\u0600-\u06FF]{2,}", st.result.text)) >= 2
    except Exception:
        return False

keep = [(0.0, dur)]
if a.trim: keep = [(max(0, a.trim[0]), min(dur, a.trim[1]))]
end = keep[-1][1]
if not a.keep_end and not a.trim:
    # TikTok outro: after the last pause ≥0.25 s inside the final 4.5 s, a burst shorter than 3.2 s → cut at the pause
    sil = [(s, e) for s, e in silences(src, -38, .25) if s > dur - 4.5 and e < dur - .3]
    if sil:
        s, e = sil[-1]
        if dur - e < 3.2 and not is_speech(e, dur): end = s + .25; print(f"outro removed from {s + .25:.2f}s")
        elif dur - e < 3.2: print(f"the last {dur - e:.1f}s are speech — kept (use --trim to cut by hand)")
keep = [(keep[0][0], min(keep[-1][1], end))]
for c0, c1 in sorted(a.cut):
    nk = []
    for k0, k1 in keep:
        if c1 <= k0 or c0 >= k1: nk.append((k0, k1)); continue
        if c0 > k0: nk.append((k0, c0))
        if c1 < k1: nk.append((c1, k1))
    keep = nk

# build the filter: segments joined with 30 ms crossfades, lead silence, end fade, tail
parts, fc = [], []
for i, (k0, k1) in enumerate(keep):
    fc.append(f"[0:a]atrim={k0:.3f}:{k1:.3f},asetpts=PTS-STARTPTS[s{i}]"); parts.append(f"s{i}")
cur = parts[0]
for i, p in enumerate(parts[1:], 1):
    fc.append(f"[{cur}][{p}]acrossfade=d=0.03[x{i}]"); cur = f"x{i}"
body = sum(k1 - k0 for k0, k1 in keep) - .03 * (len(keep) - 1)
fade = min(1.6, body * .12)
fc.append(f"[{cur}]afade=t=in:d=0.25,afade=t=out:st={body - fade:.3f}:d={fade:.3f},adelay={int(LEAD * 1000)}|{int(LEAD * 1000)},apad=pad_dur={TAIL}[o]")
pre = os.path.join(a.out, "pre.wav")
run("ffmpeg", "-y", "-i", src, "-filter_complex", ";".join(fc), "-map", "[o]", "-c:a", "pcm_f32le", pre)

# loudness: two-pass to −16 LUFS
m = run("ffmpeg", "-i", pre, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-").stderr
j = json.loads(m[m.rfind("{"):m.rfind("}") + 1])
out = os.path.join(a.out, "voice.wav")
run("ffmpeg", "-y", "-i", pre, "-af", f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
    f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000",
    "-c:a", "pcm_s16le", out)
for f in (pre,): os.remove(f)
fd = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out).stdout)
sp = [(s, e) for s, e in silences(out, -40, .12)]
first = sp[0][1] if sp and sp[0][0] < .05 else 0.0
print(json.dumps({"voice": out, "duration": round(fd, 3), "speech_start": round(first, 3), "kept": [[round(x, 2), round(y, 2)] for x, y in keep]}))
