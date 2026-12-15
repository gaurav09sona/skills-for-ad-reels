"""Processes the generated voices (one per shot): silence trimming, "big voice" processing, tempo, padding; writes assets/voice/NN.wav and voices.json.

Input: <project>/assets/voice-raw/NN/<one audio file> (NN = shot number, 01, 02...).
Output: <project>/assets/voice/NN.wav (48 kHz mono) and <project>/voices.json [{frame, path, duration_s, words: []}].
Settings proven in production (ElevenLabs "Brian" voice): lows +3.5 dB at 110 Hz, -1.5 dB at 320 Hz, +1.5 dB at 3.2 kHz, 3:1 compression (threshold -20 dB) with +6 dB makeup gain
(makeup=2: in acompressor, a linear factor, 2 = +6.02 dB).
10 ms fade-in and 80 ms fade-out on each line: no hard cut at the joins. Lines come from generation in blocks of ideas,
cut at the natural pauses (see references/sound-voice-music.md).
Usage: python -I voix_traitement.py <project> [tempo, e.g. 1.06] [--sans-traitement]
Only overwrites the old assets/voice/NN.wav files it regenerates.
"""
import glob, json, os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
proj = sys.argv[1]
args = [x for x in sys.argv[2:] if not x.startswith("--")]
tempo = float(args[0]) if args else 1.0
brut = "--sans-traitement" in sys.argv
raws = sorted(d for d in glob.glob(os.path.join(proj, "assets", "voice-raw", "*")) if os.path.isdir(d))
if not raws: sys.exit("no assets/voice-raw/NN folder")
out = os.path.join(proj, "assets", "voice"); os.makedirs(out, exist_ok=True)
last = int(os.path.basename(raws[-1]))
res = []
for d in raws:
    n = int(os.path.basename(d))
    srcs = [f for f in glob.glob(os.path.join(d, "*")) if os.path.splitext(f)[1].lower() in (".mp3", ".wav", ".m4a", ".ogg", ".flac")]
    if not srcs: sys.exit(f"no audio file in {d}")
    wav = os.path.join(out, f"{n:02d}.wav")
    lead = 0.45 if n == 1 else 0.15
    tail = 1.4 if n == last else 0.35
    chain = ("silenceremove=start_periods=1:start_threshold=-50dB,afade=t=in:d=0.01,areverse,"
             "silenceremove=start_periods=1:start_threshold=-50dB,afade=t=in:d=0.08,areverse,")  # fades: 10 ms in, 80 ms out
    if tempo != 1.0: chain += f"atempo={tempo},"
    if not brut:
        chain += ("highpass=f=55,equalizer=f=110:t=q:w=1.0:g=3.5,equalizer=f=320:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1.5:g=1.5,"
                  "acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,")  # linear factor: +6.02 dB
    chain += f"adelay={int(lead * 1000)}:all=1,apad=pad_dur={tail}"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", sorted(srcs)[-1], "-af", chain, "-ar", "48000", "-ac", "1", wav], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav], capture_output=True, text=True).stdout)
    res.append({"frame": n, "path": f"assets/voice/{n:02d}.wav", "duration_s": round(dur, 3), "words": []})
json.dump(res, open(os.path.join(proj, "voices.json"), "w", encoding="utf-8"), indent=1)
print([r["duration_s"] for r in res], "total", round(sum(r["duration_s"] for r in res), 1), "s")
