#!/usr/bin/env python3
"""Voice your script with ElevenLabs and write the timing file the film is cut to.

Usage (from your project folder):  python3 scripts/voice.py <script.txt> . [--voice VOICE_ID] [--only l03]

script.txt: one narration line per paragraph (blank line between lines). Each line is voiced on its own, so you can
re-voice a single line later with --only. Lines can start with "[pause 1.5]" to add extra silence before them.

Writes <starter-dir>/public/vo/lNN.mp3 and <starter-dir>/src/episode/timing.json:
  { fps, total, lines: [{id, text, src, at, end, words[frame], wt[word]}], subs: [{at, end, text}] }

Needs:  ELEVENLABS_API_KEY in your environment (never paste it into a file you share).
        Pick a narrator from the ElevenLabs voice library and pass its id with --voice (or set ELEVENLABS_VOICE_ID).
        Optional: ELEVENLABS_MODEL (default eleven_multilingual_v2).
"""
import argparse, base64, json, os, re, sys, urllib.error, urllib.request

FPS, GAP = 30, 0.35  # gap = breath between lines, seconds

ap = argparse.ArgumentParser()
ap.add_argument("script"); ap.add_argument("starter")
ap.add_argument("--voice", default=os.environ.get("ELEVENLABS_VOICE_ID"))
ap.add_argument("--only", help="re-voice one line id, e.g. l03")
a = ap.parse_args()
key = os.environ.get("ELEVENLABS_API_KEY")
if not key: sys.exit("Set ELEVENLABS_API_KEY first (export ELEVENLABS_API_KEY=...).")
if not a.voice: sys.exit("Pass --voice <voice_id> (find one in the ElevenLabs voice library).")
model = os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2")

paras = [p.strip().replace("\n", " ") for p in re.split(r"\n\s*\n", open(a.script).read()) if p.strip()]
vo = os.path.join(a.starter, "public", "vo"); os.makedirs(vo, exist_ok=True)
outdir = os.path.join(a.starter, "src", "episode"); os.makedirs(outdir, exist_ok=True)
cache_path = os.path.join(vo, "words.json")
cache = json.load(open(cache_path)) if os.path.exists(cache_path) else {}

def tts(text):
    body = {"text": text, "model_id": model, "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{a.voice}/with-timestamps?output_format=mp3_44100_128",
                                 data=json.dumps(body).encode(), headers={"xi-api-key": key, "Content-Type": "application/json"})
    try: r = json.load(urllib.request.urlopen(req, timeout=600))
    except urllib.error.HTTPError as e: sys.exit(f"ElevenLabs error {e.code}: {e.read()[:300]}")
    al = r.get("alignment") or r.get("normalized_alignment")
    words, cur, s, last = [], "", 0.0, 0.0
    for c, t0, t1 in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c.isspace():
            if cur: words.append([cur, s]); cur = ""
        else:
            if not cur: s = t0
            cur += c; last = t1
    if cur: words.append([cur, s])
    return base64.b64decode(r["audio_base64"]), words, last

lines, t = [], 0.5
for i, p in enumerate(paras):
    m = re.match(r"\[pause ([\d.]+)\]\s*", p); extra = float(m.group(1)) if m else 0.0; text = p[m.end():] if m else p
    lid = f"l{i:02d}"; mp3 = os.path.join(vo, f"{lid}.mp3")
    if a.only in (None, lid) and (a.only or lid not in cache or cache[lid]["text"] != text or not os.path.exists(mp3)):
        audio, words, dur = tts(text); open(mp3, "wb").write(audio)
        cache[lid] = {"text": text, "words": words, "dur": dur}; print(f"voiced {lid} ({dur:.1f}s): {text[:60]}")
    c = cache[lid]; t += extra
    at = round(t * FPS)
    lines.append({"id": lid, "text": text, "src": f"vo/{lid}.mp3", "at": at, "end": round((t + c["dur"]) * FPS),
                  "words": [at + round(w[1] * FPS) for w in c["words"]], "wt": [w[0] for w in c["words"]]})
    t += c["dur"] + GAP
json.dump(cache, open(cache_path, "w"))

# captions: short chunks (<= 42 chars, break after sentences), timed to the first word of each chunk
subs = []
for L in lines:
    chunk, start = [], None
    for k, (w, f) in enumerate(zip(L["wt"], L["words"])):
        if not chunk: start = f
        chunk.append(w)
        nxt = L["words"][k + 1] if k + 1 < len(L["words"]) else L["end"] + 6
        if len(" ".join(chunk)) > 34 or w[-1] in ".?!" or k == len(L["wt"]) - 1:
            subs.append({"at": start, "end": nxt, "text": " ".join(chunk)}); chunk = []
total = round((t + 1.0) * FPS)
json.dump({"fps": FPS, "total": total, "lines": lines, "subs": subs}, open(os.path.join(outdir, "timing.json"), "w"), indent=1)
print(f"{len(lines)} lines, {total / FPS:.1f}s -> src/episode/timing.json")
