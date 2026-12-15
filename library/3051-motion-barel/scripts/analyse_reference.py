"""Analyzes a reference video for Motion-Barel (kickoff step 2): the skill's own code, no other skill required.

Input: a link (YouTube, Vimeo, X, TikTok... via yt-dlp) or a local video file. Outputs in <folder>:
  video.mp4 (for a link), plans/NN_tMMmSS.jpg (one frame per shot), accroche/aNN_tSS.jpg (first 10 s at 2 frames/s),
  planche-plans.jpg, planche-accroche.jpg (contact sheets), son.wav, analyse.json, REFERENCE-brut.md (measurements + outline to fill in).
Measurements: cuts (shot change detection), shot lengths, cuts per minute, motion intensity per second,
loudness, music (tempo, cuts landing on the beat), voice. Whisper transcription (OpenAI, paid: the video's audio is sent
to an online service) is OFF by default; it runs only on explicit request with --whisper (OPENAI_API_KEY in the environment,
~/.config/motion-barel/.env or ~/.config/watch/.env).
Output file names and JSON keys are kept from the original (French) build, since other steps read them back.
Usage: python -I analyse_reference.py <link or file> <folder> [--debut 12] [--fin 45] [--seuil 0.30] [--max-plans 40] [--largeur 640] [--whisper]
  (--debut / --fin: start and end in seconds; --seuil: cut threshold; --largeur: frame width; --whisper: transcribe the voice, paid, sends the audio online)
Requirements: ffmpeg and ffprobe; yt-dlp for a link (pip install yt-dlp).
"""
import argparse, json, os, re, shutil, subprocess, sys, uuid, urllib.request
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("source"); ap.add_argument("dossier")
ap.add_argument("--debut", type=float, default=0.0); ap.add_argument("--fin", type=float)
ap.add_argument("--seuil", type=float, default=0.30, help="shot detection sensitivity (0.2 sensitive, 0.4 strict)")
ap.add_argument("--max-plans", type=int, default=40, help="maximum number of shot frames")
ap.add_argument("--largeur", type=int, default=640)
ap.add_argument("--whisper", action="store_true", help="transcribe the voice with Whisper (OpenAI, paid, sends the audio online); off by default")
a = ap.parse_args()
out = os.path.abspath(a.dossier); os.makedirs(out, exist_ok=True)
ICI = os.path.dirname(os.path.abspath(__file__))
def run(cmd, **kw): return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
mmss = lambda t: f"{int(t // 60)}:{t % 60:04.1f}".replace(".", ",")

# 1. the video
titre = ""
if re.match(r"https?://", a.source):
    ytdlp = [shutil.which("yt-dlp")] if shutil.which("yt-dlp") else [sys.executable, "-m", "yt_dlp"]
    if run(ytdlp + ["--version"]).returncode != 0:
        sys.exit("yt-dlp not found: install it with \"pip install yt-dlp\", or provide the video file.")
    titre = run(ytdlp + ["--no-playlist", "--print", "title", a.source]).stdout.strip()
    r = run(ytdlp + ["--no-playlist", "-f", "bv*[height<=720]+ba/b[height<=720]/b", "--merge-output-format", "mp4",
                     "-o", os.path.join(out, "video.%(ext)s"), "--force-overwrites", a.source])
    video = os.path.join(out, "video.mp4")
    if not os.path.exists(video): sys.exit("download failed (private, blocked or deleted link): ask for the file.\n" + r.stderr[-400:])
else:
    video = os.path.abspath(a.source)
    if not os.path.exists(video): sys.exit("file not found: " + video)
info = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate,duration",
                       "-of", "json", video]).stdout)
dur_tot = float(info["format"]["duration"]); vs = next(s for s in info["streams"] if s["codec_type"] == "video")
num, den = (int(v) for v in vs["r_frame_rate"].split("/")); fps = num / den if den else 25.0
try: dur_tot = min(dur_tot, float(vs["duration"]))   # audio track longer than the picture: the analysis stops at the last frame
except (KeyError, ValueError): pass
t0 = max(0.0, a.debut); t1 = min(dur_tot, a.fin) if a.fin else dur_tot; D = t1 - t0
if D <= 0: sys.exit(f"nothing to analyze: --debut {a.debut} / --fin {a.fin} for a {dur_tot:.1f} s video")
a_son = any(s["codec_type"] == "audio" for s in info["streams"])
cut = ["-ss", f"{t0:.3f}", "-t", f"{D:.3f}"]

# 2. cuts and motion (frame change score, 5 readings per second for the curve, every frame for the cuts)
r = run(["ffmpeg", "-hide_banner"] + cut + ["-i", video, "-vf", f"select='gt(scene,{a.seuil})',showinfo", "-an", "-f", "null", "-"])
coupes = [round(float(t), 3) for t in re.findall(r"pts_time:([0-9.]+)", r.stderr)]
coupes = [c for i, c in enumerate(coupes) if 0.25 < c < D - 0.1 and (i == 0 or c - coupes[i - 1] > 0.25)]
r = run(["ffmpeg", "-hide_banner"] + cut + ["-i", video, "-vf", "fps=5,scale=320:-1,select='gte(scene,0)',metadata=print:key=lavfi.scene_score",
                                           "-an", "-f", "null", "-"])
sc = np.array([float(v) for v in re.findall(r"lavfi\.scene_score=([0-9.]+)", r.stderr)] or [0.0])
if len(sc) > 6: sc = sc[1:-1]   # the first and last readings are skewed by the file edges
mouv = [round(float(sc[i:i + 5].mean()) * 100, 1) for i in range(0, len(sc), 5)]   # % of change per second

bords = [0.0] + coupes + [D]
plans = [{"n": i + 1, "debut": round(bords[i], 2), "fin": round(bords[i + 1], 2), "duree": round(bords[i + 1] - bords[i], 2)} for i in range(len(bords) - 1)]
durees = np.array([p["duree"] for p in plans])
rythme = {"plans": len(plans), "coupes": len(coupes), "coupes_par_minute": round(len(coupes) / (D / 60), 1) if D else 0,
          "duree_moyenne_plan_s": round(float(durees.mean()), 2), "duree_mediane_plan_s": round(float(np.median(durees)), 2),
          "plan_le_plus_court_s": round(float(durees.min()), 2), "plan_le_plus_long_s": round(float(durees.max()), 2)}

# 3. frames: one in the middle of each shot (spread out if there are too many shots), plus evenly spaced frames if the video has few cuts
def image(t, chemin):
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0 + t:.3f}", "-i", video, "-frames:v", "1", "-vf", f"scale={a.largeur}:-1", "-q:v", "3", chemin])
choix = plans if len(plans) <= a.max_plans else [plans[int(i)] for i in np.linspace(0, len(plans) - 1, a.max_plans)]
temps = sorted({round((p["debut"] + p["fin"]) / 2, 2) for p in choix})
pas = max(1.0, D / 24)
if len(temps) < 12:
    temps = sorted(set(temps) | {round(x, 2) for x in np.arange(pas / 2, D, pas)})
os.makedirs(os.path.join(out, "plans"), exist_ok=True); os.makedirs(os.path.join(out, "accroche"), exist_ok=True)
images = []
for i, t in enumerate(temps):
    nom = f"{i + 1:02d}_t{int((t0 + t) // 60):02d}m{(t0 + t) % 60:04.1f}s.jpg".replace(".", ",", 1).replace(",jpg", ".jpg")
    image(t, os.path.join(out, "plans", nom)); images.append((round(t0 + t, 2), "plans/" + nom))
accroche = []
for i, t in enumerate(np.arange(0, min(10.0, D), 0.5)):
    nom = f"a{i + 1:02d}_t{t0 + t:04.1f}s.jpg".replace(".", ",", 1).replace(",jpg", ".jpg")
    image(t, os.path.join(out, "accroche", nom)); accroche.append((round(t0 + t, 2), "accroche/" + nom))
images = [(t, f) for t, f in images if os.path.exists(os.path.join(out, f))]; accroche = [(t, f) for t, f in accroche if os.path.exists(os.path.join(out, f))]   # missing frame: not counted
def planche(liste, dest, col):
    if not liste: return
    seq = os.path.join(out, "_seq"); os.makedirs(seq, exist_ok=True)
    for i, (_, f) in enumerate(liste): shutil.copy(os.path.join(out, f), os.path.join(seq, f"{i:04d}.jpg"))
    lignes = -(-len(liste) // col)
    run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(seq, "%04d.jpg"), "-vf", f"scale=320:-1,tile={col}x{lignes}:padding=4:color=white",
         "-frames:v", "1", "-q:v", "3", dest]); shutil.rmtree(seq)
planche(images, os.path.join(out, "planche-plans.jpg"), 6); planche(accroche, os.path.join(out, "planche-accroche.jpg"), 5)

# 4. sound: loudness, music (tempo and cut sync), voice
son = {"present": a_son}
if a_son:
    wav = os.path.join(out, "son.wav")
    run(["ffmpeg", "-v", "error", "-y"] + cut + ["-i", video, "-vn", "-ac", "2", "-ar", "44100", wav])
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    g = lambda p: (float(re.findall(p, r)[-1]) if re.findall(p, r) else None)
    son.update({"sonie_lufs": g(r"I:\s+(-?[0-9.]+) LUFS"), "lra_lu": g(r"LRA:\s+(-?[0-9.]+) LU"), "crete_dbfs": g(r"Peak:\s+(-?[0-9.]+) dBFS")})
    cal = os.path.join(ICI, "calage_musique.py")
    if os.path.exists(cal) and D >= 8:
        cj = os.path.join(out, "son.calage.json")
        if os.path.exists(cj): os.remove(cj)   # no cue sheet left over from a previous analysis
        rc = run([sys.executable, "-I", cal, wav, "--sortie", out])
        if not os.path.exists(cj):
            son["tempo_note"] = ((rc.stderr or rc.stdout).strip().splitlines() or ["cue sheet failed"])[-1][:140]
        if os.path.exists(cj):
            c = json.load(open(cj, encoding="utf-8")); per = 60 / c["tempo_bpm"]
            temps_m = np.arange(c["premier_temps_s"], D + per, per)
            sur_temps = [x for x in coupes if np.min(np.abs(temps_m - x)) < 0.08] if len(coupes) else []
            son.update({"tempo_bpm": c["tempo_bpm"], "confiance_tempo": c.get("confiance_tempo"), "moment_fort_s": c["moment_fort_s"],
                        "coupes_sur_les_temps_pct": round(100 * len(sur_temps) / len(coupes)) if coupes else None})
    cle = os.environ.get("OPENAI_API_KEY") if a.whisper else None
    for envf in (("~/.config/motion-barel/.env", "~/.config/watch/.env") if a.whisper else ()):
        p = os.path.expanduser(envf)
        if not cle and os.path.exists(p):
            for l in open(p, encoding="utf-8-sig"):
                m = re.match(r"\s*OPENAI_API_KEY\s*=\s*['\"]?([^'\"\s]+)", l)
                if m: cle = m.group(1)
    if cle:
        mp3 = os.path.join(out, "_voix.mp3"); run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ac", "1", "-ar", "16000", "-b:a", "48k", mp3])
        b = uuid.uuid4().hex; data = open(mp3, "rb").read(); os.remove(mp3)
        body = b"".join(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
                        for k, v in (("model", "whisper-1"), ("response_format", "verbose_json")))
        body += f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a.mp3\"\r\nContent-Type: audio/mpeg\r\n\r\n".encode() + data + f"\r\n--{b}--\r\n".encode()
        try:
            j = json.loads(urllib.request.urlopen(urllib.request.Request("https://api.openai.com/v1/audio/transcriptions", data=body,
                headers={"Authorization": "Bearer " + cle, "Content-Type": "multipart/form-data; boundary=" + b}), timeout=300).read())
            json.dump(j, open(os.path.join(out, "whisper-brut.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
            FANTOMES = ("thanks for watching", "thank you for watching", "sous-titres", "amara.org", "subscribe", "merci d'avoir regard")
            # reliable test: mean confidence and speech rate (no_speech_prob is misleading for a voice mixed with music)
            ok = [s for s in j.get("segments", []) if s["avg_logprob"] > -1.0 and s["compression_ratio"] < 2.4 and len(s["text"].split()) >= 2
                  and len(s["text"].split()) / max(s["end"] - s["start"], 0.1) >= 0.8 and not any(f in s["text"].lower() for f in FANTOMES)]
            mots = sum(len(s["text"].split()) for s in ok); parle = sum(s["end"] - s["start"] for s in ok)
            son["voix"] = {"detectee": bool(ok), "langue": j.get("language") if ok else None,
                           "segments": [(round(t0 + s["start"], 1), round(t0 + s["end"], 1), s["text"].strip()) for s in ok],
                           "debit_mots_par_s": round(mots / parle, 1) if parle else None}
        except Exception as e:
            son["voix"] = {"erreur": str(e)[:160]}
    else:
        son["voix"] = {"detectee": None, "note": ("--whisper requested but no OPENAI_API_KEY found: listen to son.wav to tell whether there is a voice" if a.whisper else
                       "transcription is off (nothing sent online): rerun with --whisper to transcribe with Whisper (OpenAI, paid, needs OPENAI_API_KEY); otherwise listen to son.wav")}

# 5. outputs
res = {"source": a.source, "titre": titre, "fichier": video, "duree_totale_s": round(dur_tot, 2), "partie_analysee_s": [round(t0, 2), round(t1, 2)],
       "format": f"{vs.get('width')}x{vs.get('height')}", "images_par_s": round(fps, 3), "rythme": rythme, "plans": plans,
       "mouvement_pct_par_seconde": mouv, "son": son, "images": images, "accroche": accroche}
json.dump(res, open(os.path.join(out, "analyse.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
pics = sorted(range(len(mouv)), key=lambda i: -mouv[i])[:5]
v = son.get("voix", {})
L = [f"# Reference (raw measurements): {titre or os.path.basename(video)}", "",
     f"- Source: {a.source}", f"- Duration: {mmss(dur_tot)}; part analyzed {mmss(t0)} to {mmss(t1)}; format {res['format']}, {fps:.2f} frames/s",
     f"- Pacing: {rythme['plans']} shot{'s' if rythme['plans'] > 1 else ''}, {rythme['coupes_par_minute']} cuts per minute, average shot {rythme['duree_moyenne_plan_s']} s "
     f"(median {rythme['duree_mediane_plan_s']} s, from {rythme['plan_le_plus_court_s']} to {rythme['plan_le_plus_long_s']} s)",
     f"- Motion: average {np.mean(mouv):.1f}% change per second; busiest seconds: " + ", ".join(f"{t0 + i:.0f} s ({mouv[i]} %)" for i in pics),
     f"- Sound: {son.get('sonie_lufs')} LUFS, LRA {son.get('lra_lu')} LU; tempo {(str(son['tempo_bpm']) + ' BPM, confidence ' + str(son.get('confiance_tempo'))) if son.get('tempo_bpm') else 'not estimated (' + son.get('tempo_note', 'no cue sheet') + ')'}; music peak moment {son.get('moment_fort_s', '?')} s; "
     f"cuts on the beat: " + (f"{son['coupes_sur_les_temps_pct']}%" if son.get("coupes_sur_les_temps_pct") is not None else "not applicable (no cuts)"),
     "- Voice: " + ("no reliable voice detected (probably music only)" if v.get("detectee") is False else
                    f"yes, {v.get('langue')}, {v.get('debit_mots_par_s')} words/s" if v.get("detectee") else v.get("note", v.get("erreur", "not measured"))),
     "", "Contact sheets: `planche-plans.jpg` (one frame per shot) and `planche-accroche.jpg` (first 10 seconds, 2 frames/s).", "",
     "## Shots", "", "| No. | Start | Duration | Frame |", "|---|---|---|---|"]
for p in plans:
    m = (t0 + (p["debut"] + p["fin"]) / 2); img = min(images, key=lambda x: abs(x[0] - m))[1]
    L.append(f"| {p['n']} | {mmss(t0 + p['debut'])} | {p['duree']} s | `{img}` |")
if v.get("segments"):
    L += ["", "## Words (reliable segments)", ""] + [f"- {mmss(s)} to {mmss(e)}: {t}" for s, e, t in v["segments"]]
L += ["", "## To be filled in by Claude after looking at every frame (see references/reference-and-brand.md)", "",
      "- Structure (shot by shot: what is seen, what is heard)", "- Hook (first 10 seconds: which device)",
      "- Visual grammar (shot types, transitions, moves, depth)", "- Typography and palette", "- Signature effects (3 to 6)",
      "- Sound (voice, music, sound effects)", "- To reuse", "- Not to reuse"]
open(os.path.join(out, "REFERENCE-brut.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L[:9])); print("→", os.path.join(out, "REFERENCE-brut.md"))
