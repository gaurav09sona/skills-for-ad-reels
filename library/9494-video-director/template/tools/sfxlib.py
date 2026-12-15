"""Cut the film's sound kit (assets/sfx/<cue>.wav) from sfxmap.json. Each cue names ONE source:
  "earshot": "page/turn"      a design id from earshot (sounds rendered in code, MIT, offline)
  "want": "a soft page turn"  earshot picks the design from words (check the printed pick)
  "openverse": "page turn"    first CC0 recording on Openverse, credit written to assets/sfx/CREDITS.md
  "file": "sub/name.mp3"      a file from your own SFX folder (pass the folder with --lib)
For each cue it keeps only the FIRST sound in the file (library files often hold several takes)
and shifts it so its loudest moment sits at a known offset, which is what lets a whoosh's peak
land exactly on the swap of a transition.

usage: python tools/sfxlib.py [sfxmap.json] [--lib "D:/path/to/your/SFX"]
       python tools/sfxlib.py "D:/path/to/your/SFX" sfxmap.json      (older form, still works)
options per cue: peak (s from file start to the loudest moment), len (max length kept, faded out),
  start (skip seconds first), seed (earshot take), bed (true: long background layer, just
  start/len with fades), out (write somewhere else, e.g. assets/music.wav)
shaping per cue (how one library sound becomes the sound the shot needs):
  pitch (semitones; also changes the speed, like a tape: -3 makes a whoosh longer and deeper),
  reverse (true: an impact played backwards is a riser that ends on its peak),
  lowpass / highpass (Hz: muffle a sound so it sits under the voice, or thin it out),
  reverb (0..1: push a sound into the distance or give a dry hit a tail),
  pan (-1 left .. 1 right)
"""
import sys, json, subprocess, pathlib, shutil, tempfile, urllib.request, urllib.parse
import numpy as np, wave

SR = 48000
args = sys.argv[1:]
lib = None
if "--lib" in args:
    i = args.index("--lib"); lib = pathlib.Path(args[i + 1]); del args[i:i + 2]
if args and pathlib.Path(args[0]).is_dir():
    lib = pathlib.Path(args.pop(0))
mp = json.loads(pathlib.Path(args[0] if args else "sfxmap.json").read_text(encoding="utf-8"))
out = pathlib.Path("assets/sfx"); out.mkdir(parents=True, exist_ok=True)
tmp = pathlib.Path(tempfile.mkdtemp(prefix="sfx_"))
credits = []

def earshot_bin():
    # the installer puts earshot in its own venv; fall back to whatever is on PATH
    import os
    if os.environ.get("EARSHOT_BIN"): return os.environ["EARSHOT_BIN"]
    home = pathlib.Path.home() / ".claude" / "tools" / "earshot-venv"
    for p in (home / "Scripts" / "earshot.exe", home / "bin" / "earshot"):
        if p.exists(): return str(p)
    found = shutil.which("earshot")
    if not found:
        sys.exit("earshot is not installed. Run the partner installer, or: pip install \"earshot @ git+https://github.com/Leonxlnx/earshot\"")
    return found

def fetch(name, o):
    if "file" in o:
        if lib is None: sys.exit(f"{name}: 'file' needs your SFX folder: --lib \"D:/your/SFX\"")
        return lib / o["file"], o["file"]
    if "earshot" in o or "want" in o:
        dst = tmp / f"{name}.wav"
        cmd = [earshot_bin(), "make", "-o", str(dst), "--seed", str(o.get("seed", 1))]
        cmd += ["--sound", o["earshot"]] if "earshot" in o else [o["want"]]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode or not dst.exists(): sys.exit(f"{name}: earshot failed\n{r.stdout}{r.stderr}")
        return dst, "earshot " + (o.get("earshot") or r.stdout.split("(")[0].split(":")[-1].strip())
    if "openverse" in o:
        q = urllib.parse.urlencode({"q": o["openverse"], "license": "cc0", "page_size": 20})
        req = urllib.request.Request("https://api.openverse.org/v1/audio/?" + q, headers={"User-Agent": "video-director-sfx"})
        res = json.load(urllib.request.urlopen(req, timeout=30))["results"]
        res = [r for r in res if r.get("duration") and r["duration"] <= o.get("max_ms", 15000)] or res
        if not res: sys.exit(f"{name}: no CC0 result on Openverse for '{o['openverse']}'")
        r = res[o.get("pick", 0)]
        dst = tmp / (name + pathlib.Path(urllib.parse.urlparse(r["url"]).path).suffix)
        urllib.request.urlretrieve(r["url"], dst)
        credits.append(f"- `{name}`: \"{r['title']}\" by {r.get('creator') or 'unknown'}, CC0, {r.get('foreign_landing_url') or r['url']}")
        return dst, "openverse " + r["title"]
    sys.exit(f"{name}: give one of earshot / want / openverse / file")

def shape(o):
    # one ffmpeg filter chain per cue, in the order an editor would reach for them
    f = []
    if o.get("reverse"): f.append("areverse")
    if o.get("pitch"): f += [f"asetrate={SR}*{2 ** (o['pitch'] / 12):.5f}", f"aresample={SR}"]
    if o.get("highpass"): f.append(f"highpass=f={o['highpass']}")
    if o.get("lowpass"): f.append(f"lowpass=f={o['lowpass']}")
    if o.get("reverb"): k = float(o["reverb"]); f.append(f"aecho=0.8:{0.3 + 0.5 * k:.2f}:40|73|127:{0.5 * k:.2f}|{0.35 * k:.2f}|{0.22 * k:.2f}")
    if o.get("pan"): a = float(o["pan"]); f.append(f"pan=stereo|c0={min(1, 1 - a):.2f}*c0|c1={min(1, 1 + a):.2f}*c1")
    return f

def load(p, o={}):
    chain = [f"aresample={SR}", *shape(o)]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-af", ",".join(chain), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2).copy()

def save(path, x):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())

for name, o in mp.items():
    src, label = fetch(name, o)
    x = load(src, o); x = x[int(o.get("start", 0) * SR):]
    L = int(o.get("len", 2.0) * SR)
    if o.get("bed"):
        y = x[:L]; f = int(min(1.5, o.get("fade", 1.0)) * SR)
        y[:f] *= np.linspace(0, 1, f)[:, None]; y[-f:] *= np.linspace(1, 0, f)[:, None]
        dst = pathlib.Path(o["out"]) if "out" in o else out / f"{name}.wav"; save(dst, y); print(f"{name:10s} bed   {len(y) / SR:5.2f}s  {label}"); continue
    hop = 480; env = np.array([np.abs(x[i:i + hop]).max() for i in range(0, len(x) - hop, hop)])
    th = env.max() * 0.04; on = np.where(env > th)[0]; a = on[0]
    gap = int(0.3 * SR / hop); b = a
    for i in on:                      # first event ends at the first quiet gap longer than 0.3 s
        if i - b > gap: break
        b = i
    seg = x[max(0, a * hop - 240):(b + 12) * hop]
    pk = int(np.argmax(np.abs(seg).max(axis=1)))
    if "peak" in o:
        want = int(o["peak"] * SR)
        seg = seg[pk - want:] if pk > want else np.concatenate([np.zeros((want - pk, 2), dtype=seg.dtype), seg])
        f = min(int(0.05 * SR), want); seg[:f] *= np.linspace(0, 1, f)[:, None]; pk = want
    if o.get("reverse") and "peak" not in o:      # a riser ends on its peak: keep the build-up, cut right after the hit
        end = min(len(seg), pk + int(0.03 * SR)); seg = seg[max(0, end - L):end].copy()
        f = min(int(0.3 * SR), len(seg)); seg[:f] *= np.linspace(0, 1, f)[:, None]; pk = len(seg) - int(0.03 * SR)
    seg = seg[:L]; f = min(int(0.02 * SR) if o.get("reverse") else int(0.12 * SR), len(seg)); seg[-f:] *= np.linspace(1, 0, f)[:, None]
    for old in out.glob(f"{name}.*"): old.unlink()
    save(out / f"{name}.wav", seg); print(f"{name:10s} peak@{pk / SR:4.2f}s len {len(seg) / SR:4.2f}s  {label}")

if credits:
    (out / "CREDITS.md").write_text("# SFX credits (Openverse, CC0)\n\n" + "\n".join(credits) + "\n", encoding="utf-8")
    print("credits:", out / "CREDITS.md")
shutil.rmtree(tmp, ignore_errors=True)
