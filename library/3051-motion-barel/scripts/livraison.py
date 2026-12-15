"""Delivery versions of a rendered video: web master (-16 LUFS), TV (-23 LUFS, EBU R128), light WhatsApp version (28 MB by default, a cap chosen
by the skill: see --mo), poster frame. Fixed gain, no compression; the true peak is measured on the encoded file and the gain lowered if it exceeds the target.

Never touches the input file; writes into the output folder without overwriting an existing file (suffix -2, -3...).
Usage: python -I livraison.py <video.mp4> <folder> [--nom ad] [--web] [--tv] [--whatsapp] [--affiche SECONDS] [--mo 28]
No option: --web --whatsapp. Each file is measured (loudness, true peak, size). WhatsApp: the official help states 2 GB for a file sent as a document;
the limit for a video sent as a video (16 MB according to unofficial sources) could not be confirmed: --mo 15 to aim for it, otherwise send the master as a document.
"""
import argparse, json, os, re, subprocess, sys, tempfile
sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("dossier"); ap.add_argument("--nom", default="video")
ap.add_argument("--web", action="store_true"); ap.add_argument("--tv", action="store_true"); ap.add_argument("--whatsapp", action="store_true")
ap.add_argument("--affiche", type=float); ap.add_argument("--mo", type=float, default=28.0)
a = ap.parse_args()
if not (a.web or a.tv or a.whatsapp or a.affiche is not None): a.web = a.whatsapp = True
os.makedirs(a.dossier, exist_ok=True)
def libre(nom):
    p = os.path.join(a.dossier, nom); base, ext = os.path.splitext(p); i = 2
    while os.path.exists(p): p = f"{base}-{i}{ext}"; i += 1
    return p
def run(cmd): subprocess.run(cmd, check=True)
def mesure(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[0-9.]+) LUFS", r); tp = re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", r)
    return (i[-1] if i else "?"), (tp[-1] if tp else "?")
def duree(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
def loudnorm(src, dst, I, TP):
    # Fixed gain, never compression: the mix (voice, music ducking) stays exactly as it was set.
    # (Two-pass loudnorm falls back to dynamic mode as soon as the film's loudness range exceeds its LRA target, and the
    #  music then creeps up between sentences: issue found by the sound engineer on the Bissap Lagune ad, 10/11/2026.)
    # No limiter: a sample limiter does not bound the TRUE peak, and AAC adds further overshoot. The true peak is therefore
    # MEASURED on the encoded file; if it exceeds the target, the gain is lowered by the overshoot and the encode redone (6 tries at most).
    # Loudness below the target (a mix with peaky transients) is reported, never compensated with compression.
    if "?" in mesure(src): sys.exit("no measurable audio track (file without sound or total silence): " + src)
    def encode(gain):
        run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-c:v", "copy", "-af", f"volume={gain:.2f}dB,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst])
    i0, tp0 = (float(v) for v in mesure(src)); gain = I - i0; plafond = None
    if tp0 + gain > TP - 0.2: gain = TP - 0.2 - tp0; plafond = gain               # start at the gain the true peak allows (beyond it, the AAC encoder clips at 0 dBFS)
    for essai in range(1, 7):
        encode(gain); fait = gain; i1, tp1 = (float(v) for v in mesure(dst))
        if tp1 > TP: gain -= tp1 - TP + 0.05; plafond = gain; continue            # true peak too high after encoding: gain lowered by the overshoot
        ecart = I - i1
        if abs(ecart) <= 0.3 or (plafond is not None and ecart > 0): break        # loudness met, or capped by the peak
        gain += ecart                                                             # loudness to correct (AAC shifts it by a few hundredths)
    print(f"  gain {fait:+.2f} dB; no dynamic compression" + (", gain lowered to hold the true peak" if plafond is not None else ""))
    if tp1 > TP: print(f"  WARNING: true peak {tp1} dBTP above the {TP} dBTP target after {essai} tries: do not deliver this file as is")
    elif i1 < I - 0.5: print(f"  WARNING: loudness {i1} LUFS below the {I} LUFS target (the true peak imposes it): mix too peaky, soften the transients in the mix")
def rapport(p): i, tp = mesure(p); print(f"{os.path.basename(p)}: {os.path.getsize(p) / 1e6:.1f} MB, {duree(p):.1f} s, {i} LUFS, peak {tp} dBFS")
web = None
if a.web or a.whatsapp:
    web = libre(f"{a.nom}-web.mp4"); loudnorm(a.video, web, -16, -1.5); rapport(web)
if a.tv:
    tv = libre(f"{a.nom}-tv-R128.mp4"); loudnorm(a.video, tv, -23, -1); rapport(tv)
    print("  TV: reference file at -23 LUFS. The broadcast master (ProRes or XDCAM, 1080i50 or 1080p25) follows the channel's delivery spec.")
if a.whatsapp:
    d = duree(web); vk = int(a.mo * 8 * 1000 / d - 128)
    wa = libre(f"{a.nom}-whatsapp.mp4"); log = os.path.join(tempfile.gettempdir(), "motionbarel2pass")
    run(["ffmpeg", "-loglevel", "error", "-y", "-i", web, "-c:v", "libx264", "-preset", "slow", "-b:v", f"{vk}k", "-pass", "1", "-passlogfile", log, "-an", "-f", "null", os.devnull])
    run(["ffmpeg", "-loglevel", "error", "-i", web, "-c:v", "libx264", "-preset", "slow", "-b:v", f"{vk}k", "-maxrate", f"{int(vk * 1.7)}k", "-bufsize", f"{int(vk * 2)}k",
         "-pass", "2", "-passlogfile", log, "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-movflags", "+faststart", wa])
    rapport(wa)
if a.affiche is not None:
    jp = libre(f"{a.nom}-affiche.jpg")
    run(["ffmpeg", "-loglevel", "error", "-ss", str(a.affiche), "-i", a.video, "-frames:v", "1", "-q:v", "2", jp]); print(os.path.basename(jp), ": poster frame at", a.affiche, "s")
