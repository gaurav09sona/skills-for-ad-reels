"""Builds the review pack for the built-in experts from a rendered video: one frame per shot (at its midpoint), color
and sound measurements per shot, overall loudness, voice-to-bed gap. Local computation (ffmpeg, numpy); writes only into <output folder>.

Shots: read from <project>/STORYBOARD.md (durations); otherwise a regular 5 s split.
Usage: python -I dossier_revue.py <video.mp4> <project> <output folder>
Outputs: plans/NN.jpg, mesures.json, MESURES.md
"""
import json, os, re, subprocess, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
video, projet, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(os.path.join(out, "plans"), exist_ok=True)
def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)
dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video]).stdout)
plans = []
sb = os.path.join(projet, "STORYBOARD.md")
if os.path.exists(sb):
    s = open(sb, encoding="utf-8").read(); t = 0.0
    for f in re.split(r"(?=^## (?:Frame|Beat|Scene) \d+)", s, flags=re.M)[1:]:
        m = re.match(r"## (?:Frame|Beat|Scene) (\d+)\s*[\u2014:\-]?\s*(.*)", f)
        d = re.search(r"^- duration: ([0-9.]+)", f, re.M)
        if m and d:
            plans.append({"plan": int(m.group(1)), "titre": m.group(2).strip(), "debut_s": round(t, 2), "duree_s": float(d.group(1))}); t += float(d.group(1))
if not plans:
    t = 0.0; k = 1
    while t < dur: plans.append({"plan": k, "titre": "", "debut_s": round(t, 2), "duree_s": min(5.0, dur - t)}); t += 5.0; k += 1
def couleur(t):
    r = run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf", "signalstats,metadata=print:file=-", "-f", "null", "-"]).stdout
    g = lambda k: float(re.search(k + r"=([0-9.]+)", r).group(1)) if re.search(k + r"=([0-9.]+)", r) else None
    return {"luma_moy": g("YAVG"), "luma_min": g("YMIN"), "luma_max": g("YMAX"), "saturation_moy": g("SATAVG")}
def sonie(t0, d):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{t0:.2f}", "-t", f"{d:.2f}", "-i", video, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    i = re.findall(r"I:\s+(-?[0-9.]+) LUFS", r); p = re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", r)
    return (float(i[-1]) if i else None), (float(p[-1]) if p else None)
for p in plans:
    mid = p["debut_s"] + p["duree_s"] / 2
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{mid:.2f}", "-i", video, "-frames:v", "1", "-vf", "scale=960:-1", "-q:v", "3", os.path.join(out, "plans", f"{p['plan']:02d}.jpg")])
    p.update(couleur(mid))
    p["sonie_lufs"], p["crete_dbfs"] = sonie(p["debut_s"], max(p["duree_s"], 0.5))
glob_i, glob_p = sonie(0, dur)
res = {"video": os.path.basename(video), "duree_s": round(dur, 2), "sonie_lufs": glob_i, "crete_dbfs": glob_p, "plans": plans}
# voice-to-bed gap if the project's tracks exist
meta_p = os.path.join(projet, "audio_meta.json")
if os.path.exists(meta_p):
    meta = json.load(open(meta_p, encoding="utf-8"))
    bgm = meta.get("bgm", {}).get("path")
    if bgm and os.path.exists(os.path.join(projet, bgm)):
        r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", os.path.join(projet, bgm), "-af", "ebur128", "-f", "null", "-"]).stderr
        fb = re.findall(r"I:\s+(-?[0-9.]+) LUFS", r)
        vs = [os.path.join(projet, v["path"]) for v in meta.get("voices", []) if os.path.exists(os.path.join(projet, v["path"]))]
        if vs and fb:
            lst = os.path.join(out, "voix.txt")
            open(lst, "w", encoding="utf-8").write("".join(f"file '{os.path.abspath(v).replace(chr(92), '/')}'\n" for v in vs))
            r2 = run(["ffmpeg", "-hide_banner", "-nostats", "-f", "concat", "-safe", "0", "-i", lst, "-af", "ebur128", "-f", "null", "-"]).stderr
            fv = re.findall(r"I:\s+(-?[0-9.]+) LUFS", r2)
            if fv: res["voix_lufs"] = float(fv[-1]); res["fond_lufs"] = float(fb[-1]); res["ecart_voix_fond_db"] = round(float(fv[-1]) - float(fb[-1]), 1)
json.dump(res, open(os.path.join(out, "mesures.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
md = [f"# Measurements for the review: {res['video']}", "", f"- Duration {dur:.1f} s; loudness {glob_i} LUFS; peak {glob_p} dBFS"]
if "ecart_voix_fond_db" in res: md.append(f"- Voice alone {res['voix_lufs']} LUFS; music bed alone {res['fond_lufs']} LUFS; gap {res['ecart_voix_fond_db']} dB (target: about 12 dB)")
md += ["", "| Shot | Start | Duration | Avg luma | Luma min-max | Saturation | Loudness | Peak | Frame |", "|---|---|---|---|---|---|---|---|---|"]
md += [f"| {p['plan']:02d} {p['titre'][:28]} | {p['debut_s']} s | {p['duree_s']:.1f} s | {p['luma_moy']} | {p['luma_min']}-{p['luma_max']} | {p['saturation_moy']} | {p['sonie_lufs']} | {p['crete_dbfs']} | plans/{p['plan']:02d}.jpg |" for p in plans]
md += ["", "Benchmarks: legal TV levels in 8-bit = 16 to 235 (luma min below 16 or max above 235 = out of spec for broadcast); loudness web -16 LUFS, TV -23 LUFS."]
open(os.path.join(out, "MESURES.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print(f"{len(plans)} shots measured → {out}")

# origin sheet: the review folder must come from the judged MP4 alone (never from sheets made during the build)
import datetime, hashlib
h = hashlib.sha256(open(video, "rb").read()).hexdigest()[:16]
st = os.stat(video)
open(os.path.join(out, "SOURCE.txt"), "w", encoding="utf-8").write(
    f"Vidéo jugée : {os.path.abspath(video)}\nTaille : {st.st_size} octets\nModifiée le : {datetime.datetime.fromtimestamp(st.st_mtime):%Y-%m-%d %H:%M:%S}\n"
    f"Empreinte SHA-256 (16 premiers caractères) : {h}\nDossier de revue créé le : {datetime.datetime.now():%Y-%m-%d %H:%M:%S}\n")
print("SOURCE.txt : empreinte", h)
