"""Extracts a sound from a catalog (made by catalogue_sons.py) into a project folder, as a 48 kHz stereo WAV.

The source (file or ZIP archive) is never modified; the output file never replaces an existing file (suffix -2, -3...).
Usage: python -I extrait_son.py <catalog.json> "<name or part of the name>" <output folder> [--collection "Impact"]
"""
import argparse, json, os, subprocess, sys, zipfile
sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser(); ap.add_argument("catalogue"); ap.add_argument("nom"); ap.add_argument("sortie"); ap.add_argument("--collection")
a = ap.parse_args()
cat = json.load(open(a.catalogue, encoding="utf-8"))
hits = [c for c in cat if a.nom.lower() in c["nom"].lower() and (not a.collection or a.collection.lower() in c["collection"].lower())]
if not hits: sys.exit("no sound matches")
if len(hits) > 1:
    exact = [c for c in hits if c["nom"].lower() == a.nom.lower()]
    if len(exact) == 1: hits = exact
    else:
        for c in hits[:20]: print(f"- {c['nom']} ({c['collection']}, {c['duree_s']} s, {c['famille']})")
        sys.exit(f"{len(hits)} sounds match: narrow the name or use --collection")
c = hits[0]
data = zipfile.ZipFile(c["archive"]).read(c["fichier"]) if c["archive"].lower().endswith(".zip") else open(c["archive"], "rb").read()
os.makedirs(a.sortie, exist_ok=True)
base = "".join(ch if ch.isalnum() or ch in "-_" else "-" for ch in c["nom"]).strip("-").lower() or "son"
out = os.path.join(a.sortie, base + ".wav"); i = 2
while os.path.exists(out): out = os.path.join(a.sortie, f"{base}-{i}.wav"); i += 1
subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-ar", "48000", "-ac", "2", out], input=data, check=True)
print(f"{c['nom']} ({c['collection']}, {c['duree_s']} s, {c['famille']}) → {out}")
