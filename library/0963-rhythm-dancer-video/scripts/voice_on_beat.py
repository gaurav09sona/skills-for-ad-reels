"""Local TTS lines placed on the beat -> STAGE/voice.wav + stage.json "voice" timing table.

usage: voice_on_beat.py STAGE_DIR LINES_JSON [--tts breeze|edge] [--instruct "..."] [--seed 7]

LINES_JSON: [{"text": "这个节奏，我记下了。", "bar": 2, "step": 0, "anchor": "节", "seed": 7}, ...]
  bar/step  : where the anchor syllable must land (bar from 0, 16th-note step 0..15)
  anchor    : optional character to land on the beat; default = first character
  seed      : optional per-line TTS seed (re-roll a single line that came out wrong)
Each line is synthesised separately (never time-stretched, so pitch stays natural), its
word timings come from whisper, and the line is shifted so the anchor's onset hits the beat.
Lines that would overlap the next one are reported, not squeezed.

TTS backends (both local/free; no key):
  breeze : BreezeTTS2 via `uv run` in $BREEZE_DIR (default ~/BreezeTTS2_Mac_Streaming)
  edge   : `uvx edge-tts` (online Microsoft voice, fallback), --voice zh-CN-XiaoyiNeural
"""
import argparse, json, os, subprocess, tempfile, wave
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("stage"); ap.add_argument("lines")
ap.add_argument("--tts", choices=["breeze", "edge"], default="breeze")
ap.add_argument("--instruct", default="一个十四岁左右的可爱女孩，声音甜而轻，带一点点撒娇，说话认真，语速适中。")
ap.add_argument("--voice", default="zh-CN-XiaoyiNeural", help="edge-tts voice")
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--duck", type=float, default=0.45); ap.add_argument("--gain", type=float, default=1.0)
a = ap.parse_args()

BREEZE = os.environ.get("BREEZE_DIR", os.path.expanduser("~/BreezeTTS2_Mac_Streaming"))
SR = 48000
cfg = json.load(open(os.path.join(a.stage, "stage.json")))
bpm, bps = cfg.get("bpm", 120), cfg.get("barsPerSection", 4)
SPB = 60 / bpm / 4
LOOP = bps * len(cfg["sections"]) * 16 * SPB
lines = json.load(open(a.lines))
work = tempfile.mkdtemp(prefix="voice_")
env = {**os.environ, "HF_HUB_OFFLINE": os.environ.get("HF_HUB_OFFLINE", "1")}


def tts(text, out_wav, seed):
    if a.tts == "breeze":
        pre = os.path.join(work, "b")
        subprocess.run(["uv", "run", "--python", "3.12", "breezetts2_mac_fast.py", "--no-play", "--runs", "1",
                        "--seed", str(seed), "--output", pre, "--text", text, "--instruct", a.instruct],
                       cwd=BREEZE, env=env, check=True, capture_output=True)
        src = pre + "_1.wav"
    else:
        src = os.path.join(work, "e.mp3")
        subprocess.run(["uvx", "edge-tts", "--voice", a.voice, "--text", text, "--write-media", src], check=True,
                       capture_output=True)
    # trim leading/trailing silence, resample to 48k mono
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                    "-ar", str(SR), "-ac", "1", out_wav], check=True)


wavs = []
for i, ln in enumerate(lines):
    w = os.path.join(work, f"line_{i:02d}.wav"); tts(ln["text"], w, ln.get("seed", a.seed)); wavs.append(w)
    print(f"tts {i}: {ln['text']}", flush=True)

# word timings for all lines in one whisper process
align = subprocess.run(
    ["uv", "run", "--python", "3.12", "--with", "mlx-whisper", "python", "-c", """
import json,sys,mlx_whisper
out=[]
args=sys.argv[1:]; n=len(args)//2
for p,txt in zip(args[:n],args[n:]):
    r=mlx_whisper.transcribe(p,path_or_hf_repo='mlx-community/whisper-large-v3-turbo',language='zh',word_timestamps=True,initial_prompt=txt)
    ws=[]
    for s in r['segments']:
        for w in s.get('words',[]):
            t=w['word'].strip()
            if not t: continue
            n=len(t); d=(w['end']-w['start'])/n
            ws+= [[c, w['start']+k*d, w['start']+(k+1)*d] for k,c in enumerate(t)]   # split to characters
    out.append({'text':r['text'].strip(),'words':ws})
print(json.dumps(out,ensure_ascii=False))
""", *wavs, *[l["text"] for l in lines]], cwd=BREEZE, env=env, check=True, capture_output=True, text=True).stdout
heard = json.loads(align.strip().splitlines()[-1])

PUNCT = set("，。、！？,.!?；;：:…—-“”\"' ")
mix = np.zeros(int(LOOP * SR) + SR, np.float32)
table, prev_end = [], -1.0
for i, (ln, w, h) in enumerate(zip(lines, wavs, heard)):
    x = np.frombuffer(wave.open(w).readframes(10 ** 9), np.int16).astype(np.float32) / 32768
    heard_chars = [c for c in h["words"] if c[0] not in PUNCT]
    want = [c for c in ln["text"]]
    chars, j = [], 0
    for c in want:
        if c in PUNCT:
            continue
        k = next((k for k in range(j, min(j + 3, len(heard_chars))) if heard_chars[k][0] == c), None)
        if k is None and j < len(heard_chars):
            k = j                       # misheard glyph: keep its timing
        if k is None:                   # ran out: extend after the last one
            last = chars[-1] if chars else [c, 0.0, 0.1]
            chars.append([c, last[2], last[2] + 0.12]); continue
        chars.append([c, heard_chars[k][1], heard_chars[k][2]]); j = k + 1
    if not chars:
        raise SystemExit(f"line {i}: whisper heard nothing")
    anchor = ln.get("anchor") or chars[0][0]
    hit = next((c for c in chars if c[0] == anchor), chars[0])
    beat = (ln["bar"] * 16 + ln.get("step", 0)) * SPB
    start = beat - hit[1]
    end = start + len(x) / SR
    if start < 0 or end > LOOP:
        print(f"  ! line {i} would run outside the loop ({start:.2f}-{end:.2f}s), clamped")
        start = min(max(0.0, start), LOOP - len(x) / SR); end = start + len(x) / SR
    if start < prev_end:
        print(f"  ! line {i} overlaps previous line by {prev_end - start:.2f}s; move it later")
    o = int(start * SR); mix[o:o + len(x)] += x
    # caption words = intended text incl. punctuation; punctuation inherits the previous char's end
    words, it = [], iter(chars)
    for c in want:
        if c in PUNCT:
            t = words[-1][2] if words else 0.0
            words.append([c, t, t])
        else:
            q = next(it); words.append([c, round(start + q[1], 3), round(start + q[2], 3)])
    table.append({"t": round(start, 3), "end": round(end, 3), "text": ln["text"], "words": words})
    prev_end = end
    strip = lambda t: "".join(c for c in t if c not in PUNCT)
    ok = "OK" if strip(h["text"]) == strip(ln["text"]) else "CHECK (heard differs: listen / try another --seed)"
    print(f"line {i}: '{anchor}' on bar {ln['bar']} step {ln.get('step', 0)} = {beat:.3f}s, "
          f"voice {start:.2f}-{end:.2f}s, heard='{h['text']}' [{ok}]")

mix = mix[:int(LOOP * SR)]
peak = float(np.abs(mix).max()) or 1.0
mix *= min(1.0, 0.89 / peak)
out = os.path.join(a.stage, "voice.wav")
with wave.open(out, "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
    f.writeframes((mix * 32767).astype(np.int16).tobytes())
cfg["voice"] = {"src": "voice.wav", "gain": a.gain, "duck": a.duck, "lines": table}
json.dump(cfg, open(os.path.join(a.stage, "stage.json"), "w"), ensure_ascii=False, indent=2)
print(f"wrote {out} ({LOOP:.2f}s) and stage.json voice table ({len(table)} lines)")
