"""Compose an original beat track in code: drums + bass + chords, with an exact cue sheet.

usage: compose_beat.py SONG_JSON OUT_DIR
Writes OUT_DIR/music.wav (48k stereo) and OUT_DIR/cues.json:
  {"bpm":..,"length":..,"sections":[{"name","start","end","energy"}],
   "hits":[{"t":sec,"type":"kick|snare|hat|clap|crash|riser"}], "bars":[sec,...], "accents":[sec,...]}
The cue sheet is the single source of truth for stage lighting and for writing choreography prompts.

SONG_JSON example (see references/music.md for the full field list):
{ "bpm": 112, "key": "A minor", "swing": 0.08,
  "chords": ["Am","F","C","G"],                       # one per bar, cycled
  "sections": [
    {"name":"INTRO","bars":4,"drums":"intro","bass":false,"pad":true, "energy":0.3},
    {"name":"GROOVE","bars":4,"drums":"groove","bass":true,"pad":true, "energy":0.6},
    {"name":"DROP","bars":4,"drums":"drop","bass":true,"pad":true,"lead":true,"energy":1.0},
    {"name":"OUTRO","bars":4,"drums":"outro","bass":true,"pad":true,"energy":0.4}]}
Drum presets: intro | groove | drop | half | outro | none, or an explicit
{"kick":"x...x...","snare":"....x...","hat":"x.x.x.x.","clap":"","open":""} (16 chars per bar, x=hit, X=accent).
"""
import json, math, os, sys, wave
import numpy as np

SR = 48000
song = json.load(open(sys.argv[1])); out_dir = sys.argv[2]; os.makedirs(out_dir, exist_ok=True)
BPM = song["bpm"]; SPB = 60 / BPM / 4; BAR = SPB * 16
SWING = song.get("swing", 0.0)
rng = np.random.default_rng(song.get("seed", 1))

PRESETS = {
    "intro":  {"kick": "x.......x.......", "snare": "", "hat": "..x...x...x...x.", "clap": "", "open": ""},
    "groove": {"kick": "x.....x...x.....", "snare": "....x.......x...", "hat": "x.x.x.x.x.x.x.x.", "clap": "", "open": "..............x."},
    "drop":   {"kick": "x..x..x...x..x..", "snare": "....X.......X...", "hat": "xxxxxxxxxxxxxxxx", "clap": "....x.......x...", "open": "..x...x...x...x."},
    "half":   {"kick": "x.........x.....", "snare": "........X.......", "hat": "x...x...x...x...", "clap": "", "open": ""},
    "outro":  {"kick": "x.......x.......", "snare": "....x.......x...", "hat": "x...x...x...x...", "clap": "", "open": ""},
    "none":   {"kick": "", "snare": "", "hat": "", "clap": "", "open": ""},
}
NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def chord_notes(name):
    root = name[:2] if len(name) > 1 and name[1] in "#b" else name[:1]
    minor = name[len(root):].startswith("m")
    r = NOTE[root]
    return r, [r, r + (3 if minor else 4), r + 7]


def hz(semi, octave):  # semitone above C in given octave
    return 440.0 * 2 ** ((semi + 12 * (octave + 1) - 69) / 12)


def env(n, a, d, sustain=0.0, rel=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * (sustain + (1 - sustain) * np.exp(-t / max(d, 1e-4)))
    if rel:
        e *= np.clip((n / SR - t) / rel, 0, 1)
    return e


def kick(acc):
    n = int(.45 * SR); t = np.arange(n) / SR
    f = 48 + 110 * np.exp(-t / .035)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .16)
    x += .25 * rng.uniform(-1, 1, n) * env(n, .0005, .004)          # beater click
    return np.tanh(x * (1.6 if acc else 1.3)) * (1.0 if acc else .9)


def snare(acc):
    n = int(.3 * SR); t = np.arange(n) / SR
    noise = rng.uniform(-1, 1, n); noise = noise - np.convolve(noise, np.ones(8) / 8, "same")  # brighten
    body = np.sin(2 * np.pi * 190 * t) * env(n, .001, .05)
    return (noise * env(n, .001, .11) * .7 + body * .5) * (1.0 if acc else .75)


def clap():
    n = int(.25 * SR); x = np.zeros(n); noise = rng.uniform(-1, 1, n)
    for k, g in enumerate((1, .8, .6)):
        o = int(k * .011 * SR); x[o:] += noise[:n - o] * env(n - o, .0005, .035 if k < 2 else .12) * g
    return (x - np.convolve(x, np.ones(16) / 16, "same")) * .6


def hat(acc, open_=False):
    n = int((.32 if open_ else .06) * SR)
    x = rng.uniform(-1, 1, n); x = x - np.convolve(x, np.ones(4) / 4, "same")
    return x * env(n, .0005, .12 if open_ else .018) * (.35 if acc else .22)


def crash():
    n = int(1.6 * SR); x = rng.uniform(-1, 1, n); x = x - np.convolve(x, np.ones(3) / 3, "same")
    return x * env(n, .002, .55) * .32


def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.uniform(-1, 1, n); k = 2 + (t / dur) ** 2 * 40                    # opening filter by moving average
    y = np.array([0.0] * n); acc = 0.0
    for i in range(n):
        a = min(1.0, k[i] / 60); acc += a * (x[i] - acc); y[i] = acc
    return y * (t / dur) ** 2 * .35


def bass_note(f, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    x = 2 * ((f * t) % 1) - 1                                                  # saw
    x = np.convolve(x, np.ones(24) / 24, "same")                               # soft low-pass
    x += .6 * np.sin(2 * np.pi * f * t)
    return np.tanh(x * 1.4) * env(n, .004, .18, .55, .03) * .5


def pad_chord(freqs, dur):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for f in freqs:
        for det in (-.12, .12):
            ff = f * 2 ** (det / 12)
            x += 2 * ((ff * t + rng.random()) % 1) - 1
    x = np.convolve(x, np.ones(40) / 40, "same")
    a = np.minimum(1, t / .25) * np.clip((dur - t) / .3, 0, 1)
    return x * a * .05


def pluck(f, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.sign(np.sin(2 * np.pi * f * t)) * .5 + np.sin(2 * np.pi * 2 * f * t) * .3
    return np.convolve(x, np.ones(6) / 6, "same") * env(n, .002, .12) * .18


total_bars = sum(s["bars"] for s in song["sections"]); LEN = total_bars * BAR
drums = np.zeros(int(LEN * SR) + SR * 2); music = np.zeros_like(drums)
hits, bars, sections, accents = [], [], [], []


def put(buf, x, t, pan=0.0):
    o = int(t * SR); e = min(len(buf), o + len(x)); buf[o:e] += x[:e - o]


chords = song.get("chords", ["Am", "F", "C", "G"])
bar_idx = 0
for si, sec in enumerate(song["sections"]):
    pat = sec["drums"] if isinstance(sec["drums"], dict) else PRESETS[sec["drums"]]
    s0 = bar_idx * BAR
    sections.append({"name": sec["name"], "start": round(s0, 4), "end": round(s0 + sec["bars"] * BAR, 4),
                     "energy": sec.get("energy", .5)})
    if si > 0 and sec.get("energy", .5) >= .8:
        put(drums, crash(), s0); hits.append({"t": round(s0, 4), "type": "crash"}); accents.append(round(s0, 4))
    nxt = song["sections"][si + 1] if si + 1 < len(song["sections"]) else None
    for b in range(sec["bars"]):
        tb = (bar_idx + b) * BAR; bars.append(round(tb, 4))
        last_bar = b == sec["bars"] - 1
        root, tri = chord_notes(chords[(bar_idx + b) % len(chords)])
        for step in range(16):
            t = tb + step * SPB + (SWING * SPB if step % 2 else 0)
            # fill: last bar before a high-energy section gets a snare roll on the last beat
            fill = last_bar and nxt and nxt.get("energy", .5) >= .8 and step >= 12
            for inst, fn in (("kick", kick), ("snare", snare), ("hat", None), ("clap", None), ("open", None)):
                p = pat.get(inst, "")
                c = p[step] if step < len(p) else "."
                if fill and inst == "snare":
                    c = "X" if step in (12, 14) else "x"
                if c in "xX":
                    acc = c == "X"
                    x = {"kick": lambda: kick(acc), "snare": lambda: snare(acc), "hat": lambda: hat(acc),
                         "clap": clap, "open": lambda: hat(True, True)}[inst]()
                    put(drums, x, t)
                    if inst != "open":
                        hits.append({"t": round(t, 4), "type": inst if inst != "open" else "hat"})
                    if acc:
                        accents.append(round(t, 4))
            if sec.get("bass") and pat.get("kick", "") and step < len(pat["kick"]) and pat["kick"][step] in "xX":
                put(music, bass_note(hz(root, 1), SPB * 3), t)
            if sec.get("lead") and step % 2 == 0:
                arp = [tri[0], tri[1], tri[2], tri[1] + 12][(step // 2) % 4]
                put(music, pluck(hz(arp, 4), SPB * 1.8), t)
        if sec.get("pad"):
            put(music, pad_chord([hz(n, 3) for n in tri], BAR), tb)
        if last_bar and nxt and nxt.get("energy", .5) >= .8:
            put(music, riser(BAR), tb); hits.append({"t": round(tb + BAR, 4), "type": "riser"})
    bar_idx += sec["bars"]

# side-chain: music dips under each kick
duck = np.ones_like(music)
for h in hits:
    if h["type"] == "kick":
        o = int(h["t"] * SR); n = int(.22 * SR); e = min(len(duck), o + n)
        duck[o:e] = np.minimum(duck[o:e], 1 - .55 * np.exp(-np.arange(e - o) / SR / .06))
mix = drums * .9 + music * duck
mix = mix[:int(LEN * SR)]
# simple stereo: drums centre, music widened with a short Haas delay
d = int(.012 * SR); mus = (music * duck)[:len(mix)]
L = mix; R = mix - mus + np.concatenate([np.zeros(d), mus[:-d]])
st = np.stack([L, R], 1); st = np.tanh(st * 1.1); st *= .89 / max(1e-6, np.abs(st).max())
with wave.open(os.path.join(out_dir, "music.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
hits.sort(key=lambda h: h["t"])
cues = {"bpm": BPM, "length": round(LEN, 4), "bar": round(BAR, 4), "sections": sections, "bars": bars,
        "hits": hits, "accents": sorted(set(accents))}
json.dump(cues, open(os.path.join(out_dir, "cues.json"), "w"), indent=1)
cnt = {k: sum(1 for h in hits if h["type"] == k) for k in ("kick", "snare", "clap", "hat", "crash", "riser")}
print(f"music.wav {LEN:.2f}s @ {BPM} BPM, {total_bars} bars; sections: "
      + ", ".join(f"{s['name']} {s['start']:.1f}-{s['end']:.1f}s" for s in sections))
print("hits:", cnt)
