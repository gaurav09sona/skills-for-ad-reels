"""Catalog of an SFX library (folder of audio files and/or ZIP archives), without extracting anything to disk.

For each sound: collection, file, duration, sample peak of the original file (dBFS, all channels), peak position (début, milieu, fin = start, middle, end),
brightness (spectral centroid), inferred family (name + sound shape) and suggested use. Writes <output>.json and <output>.md.
Local computation (ffmpeg, numpy). Usage: python -I catalogue_sons.py <folder> <output without extension> [--max 0]
Source files are never modified or copied.
"""
import argparse, io, json, os, re, subprocess, sys, zipfile
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser(); ap.add_argument("dossier"); ap.add_argument("sortie"); ap.add_argument("--max", type=int, default=0)
a = ap.parse_args()
EXT = (".wav", ".mp3", ".aif", ".aiff", ".ogg", ".flac")
SR = 22050
FAMILLES = [  # (family, name keywords, use)
    ("souffle", r"whoosh|swoosh|swish|woosh|swipe|fly ?by|pass ?by|air", "transitions, quick entrances of text or cards"),
    ("montée", r"rise|riser|sweep ?up|build|uplifter|tension|suck|reverse", "before a reveal, before a logo, build into a high-energy moment"),
    ("balayage", r"sweep|filter|swell", "soft transitions, section changes"),
    ("impact", r"impact|hit|boom|slam|punch|thud|kick|braam|stomp|smash", "logo reveal, a word that slams in, a number that drops"),
    ("drop", r"drop|downlifter|down ?sweep|fall", "end of a build, release after a high-energy moment"),
    ("glitch", r"glitch|stutter|bitcrush|digital|data|error|static|scratch|tape", "tech branding, cut, 'signal lost'"),
    ("électronique", r"bleep|beep|blip|laser|zap|synth|computer|robot|phuture|modul", "interfaces, counters, numbers, technology"),
    ("clic", r"click|tick|tap|button|switch|key|type", "UI actions, cursor, presses"),
    ("cloche", r"bell|chime|ding|sparkle|shimmer|glitter|magic|twinkle", "confirmation, elegant appearance, positive ending"),
    ("liquide", r"liquid|water|drip|bubble|splash|pour", "organic transitions, fades"),
    ("élément", r"element|imaging|logo|sting|stinger|ident|jingle|id\b", "radio and TV branding, sonic signatures"),
    ("fête", r"christmas|xmas|halloween|horror|spooky|santa|ghost", "seasonal branding"),
]
def decode(data):
    p = subprocess.run(["ffmpeg", "-v", "quiet", "-i", "pipe:0", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], input=data, capture_output=True)
    return np.frombuffer(p.stdout, np.float32)
def vraie_crete(data):
    # sample peak of the original file (all channels, original sample rate): the 22 kHz mono version used for the analysis underestimates it
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", "pipe:0", "-af", "volumedetect", "-f", "null", "-"], input=data, capture_output=True).stderr.decode("utf-8", "replace")
    m = re.search(r"max_volume: (-?[0-9.]+) dB", r); return float(m.group(1)) if m else None
def analyse(x, crete=None):
    if len(x) < 64: return None
    dur = len(x) / SR
    hop = 256; n = max(1, len(x) // hop)
    env = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
    pk_i = int(np.argmax(env)); pos = pk_i / max(1, n - 1)
    peak_db = crete if crete is not None else 20 * np.log10(np.max(np.abs(x)) + 1e-9)
    seg = x[: min(len(x), SR * 2)]
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); f = np.fft.rfftfreq(len(seg), 1 / SR)
    centro = float((sp * f).sum() / (sp.sum() + 1e-9))
    first = env[: max(1, n // 4)].mean(); last = env[-max(1, n // 4):].mean()
    return {"duree_s": round(dur, 2), "crete_dbfs": round(float(peak_db), 1), "pic": "début" if pos < 0.2 else ("fin" if pos > 0.7 else "milieu"),
            "brillance_hz": int(centro), "pente": "montante" if last > 2 * first else ("descendante" if first > 2 * last else "plate")}
GENERIQUES = re.compile(r"imaging|element|global|fx one|x-pack|xx fx|efx|^sfx|zone|air cuts|splitter|modulation")
def famille(nom, coll, m):
    use = {f: u for f, _, u in FAMILLES}
    # 1. the file name, if it says something
    if not re.fullmatch(r"[\d\s_\-]*", nom):
        for fam, rx, u in FAMILLES:
            if re.search(rx, nom.lower()): return fam, u
    # 2. the collection name, if it is explicit (Impact, Sweep, Glitch, Drops & Hits...)
    if not GENERIQUES.search(coll.lower()):
        if re.search(r"drop", coll.lower()):
            return ("impact", use["impact"]) if m["pic"] == "début" else ("drop", use["drop"])
        for fam, rx, u in FAMILLES:
            if fam != "élément" and re.search(rx, coll.lower()): return fam, u
    # 3. the shape of the sound
    d = m["duree_s"]
    if d < 0.6: return "clic", use["clic"]
    if m["pente"] == "montante" or m["pic"] == "fin": return "montée", use["montée"]
    if m["pic"] == "début" and d <= 4: return "impact", use["impact"]
    if m["pic"] == "milieu" and d <= 3: return "souffle", use["souffle"]
    if d > 4: return "élément", use["élément"]
    return "divers", "listen before use"
items = []; erreurs = []
for racine, _, fichiers in os.walk(a.dossier):
    for fn in sorted(fichiers):
        p = os.path.abspath(os.path.join(racine, fn))
        if fn.lower().endswith(".zip"):
            try: z = zipfile.ZipFile(p)
            except (zipfile.BadZipFile, OSError) as e: erreurs.append(f"{fn}: unreadable ZIP archive ({type(e).__name__})"); continue
            coll = os.path.splitext(fn)[0]
            for name in z.namelist():
                if name.startswith("__MACOSX/") or os.path.basename(name).startswith("._"): continue   # macOS metadata, not sounds
                if name.lower().endswith(EXT): items.append((coll, p, name, lambda z=z, name=name: z.read(name)))
        elif fn.lower().endswith(EXT):
            items.append((os.path.basename(racine), p, fn, lambda p=p: open(p, "rb").read()))
if a.max: items = items[: a.max]
cat = []
for k, (coll, src, name, read) in enumerate(items, 1):
    try:
        data = read(); m = analyse(decode(data), vraie_crete(data))
    except Exception as e:
        erreurs.append(f"{coll} / {name}: {type(e).__name__}"); continue
    if not m:
        erreurs.append(f"{coll} / {name}: unreadable"); continue
    nom = os.path.splitext(os.path.basename(name))[0]
    fam, use = famille(nom, coll, m)
    cat.append({"collection": coll, "archive": src, "fichier": name, "nom": nom, "famille": fam, "usage": use, **m})
    if k % 100 == 0: print(k, "/", len(items), flush=True)
json.dump(cat, open(a.sortie + ".json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
from collections import Counter, defaultdict
par = defaultdict(list)
for c in cat: par[c["famille"]].append(c)
md = [f"# Sound catalog: {os.path.basename(os.path.normpath(a.dossier))}", "", f"{len(cat)} sounds, {len({c['collection'] for c in cat})} collections. Extract a sound into a project: `python -I scripts/extrait_son.py <catalog.json> \"<name>\" <project>/assets/sfx/`.", "",
      "| Family | Count | Suggested use |", "|---|---|---|"]
md += [f"| {f} | {len(v)} | {v[0]['usage']} |" for f, v in sorted(par.items(), key=lambda kv: -len(kv[1]))]
for f, v in sorted(par.items(), key=lambda kv: -len(kv[1])):
    md += ["", f"## {f} ({len(v)})", "", "| Name | Collection | Duration | Peak position | Slope | Brightness | Peak |", "|---|---|---|---|---|---|---|"]
    md += [f"| {c['nom']} | {c['collection']} | {c['duree_s']} s | {c['pic']} | {c['pente']} | {c['brillance_hz']} Hz | {c['crete_dbfs']} dB |" for c in sorted(v, key=lambda c: (c["collection"], c["nom"]))]
if erreurs: md += ["", f"## Unreadable files ({len(erreurs)})", ""] + [f"- {e}" for e in erreurs]
open(a.sortie + ".md", "w", encoding="utf-8").write("\n".join(md) + "\n")
if erreurs: print(len(erreurs), "unreadable files (listed at the end of the catalog)")
print(len(cat), "sounds cataloged →", a.sortie + ".md / .json"); print(Counter(c["famille"] for c in cat).most_common())
