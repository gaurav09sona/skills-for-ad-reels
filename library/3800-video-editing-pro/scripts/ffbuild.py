#!/usr/bin/env python3
"""
ffbuild.py - render a job JSON (the VegasBuild format of the vegas-pro-19 skill, plus extensions) with ffmpeg.

Same job file, second engine: no VEGAS window, no .veg, one ffmpeg run per output format.
Fields that ffmpeg cannot reproduce are reported as warnings (never silently dropped).
Full field reference: ../docs/job-format.md   Equivalence with VEGAS: ../references/engines.md

Usage:
  python ffbuild.py job.json                       # every format in job.formats (or the single project size)
  python ffbuild.py job.json --format 9x16         # one format only
  python ffbuild.py job.json --draft --qc          # fast preview + automatic QC + contact sheet
  python ffbuild.py job.json --dry-run             # print the ffmpeg command + filter graph only
  python ffbuild.py job.json --encoder h264_nvenc  # GPU encode (auto-detected with --encoder auto)
  python ffbuild.py job.json --validate            # check the job and exit

Extensions over the VEGAS job format (VegasBuild ignores unknown keys; vegas_prep.py translates them):
  formats / byFormat / only / extends / vars   one job -> 16:9 + 9:16 ... (see jobfile.py)
  look                                         "cinematic" | "film" | "teal-orange" | "clean" | "noir" | {...}
  track type "captions"                        word-timed animated captions (captions.py presets)
  track type "titles"                          cinematic titles, lower thirds, hooks, end cards, progress bar
  track aboveLook / blend                      draw over the grade + letterbox / screen, add, multiply ... blend
  event focus / punch / zoom                   reframe on a point of interest, punch-in, Ken Burns
  event anchor / plate / safe / margin         text anchored to the safe zone with an optional backing plate
  event transitionIn {plugin: Whip|Zoom|Flash|Dip}   whip pan, zoom-through, flash, dip to black
  event speedRamp / stabilize                  speed ramps, vid.stab stabilisation
  event generator "lightLeak"                  procedural light leak (use on a blend: screen track)
  audio event sfx                              synthesised whoosh / riser / impact ... (sfx.py)
  audio track voice / denoise / volumeEnvelope / duck   voice chain, envelopes, ducking under another track
  render.loudness                              {"i": -14, "tp": -1} by default (two-pass, linear); false = off
  render.ffmpeg                                {encoder, crf, cq, preset, pixFmt, audioKbps, audioCodec, alpha, extra[]}
Requires: ffmpeg + ffprobe >= 6.1 in PATH (tested with 9.0.2 on Windows 11; CI on Ubuntu).
"""
import argparse
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
for _s in (sys.stdout, sys.stderr):  # console-safe output: never crash on characters a legacy console can't show
    try:
        _s.reconfigure(errors="replace")
    except Exception:
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import jobfile  # noqa: E402
import quality  # noqa: E402
import motion  # noqa: E402
import safezones  # noqa: E402

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp", ".gif"}
FONTS_DIR = os.path.join(SKILL, "fonts")
LUT_DIR = os.path.join(SKILL, "luts")
load_jsonc = jobfile.load_jsonc  # backwards compatibility

# ------------------------------------------------------------------ looks

LOOKS = {
    # lut (luts/<name>.cube), lutStrength 0..1, contrast (S-curve amount), saturation, grain (0..20),
    # vignette (0..1), halation (0..0.5), bloom (0..0.5), letterbox (aspect, e.g. 2.39; skipped on vertical frames)
    "cinematic":   dict(lut="teal-orange", lutStrength=0.75, contrast=0.04, saturation=0.96, grain=4, vignette=0.3,
                        halation=0.12, letterbox=2.39),
    "film":        dict(lut="film-warm", lutStrength=0.9, contrast=0.02, saturation=0.95, grain=5, vignette=0.3, halation=0.1),
    "teal-orange": dict(lut="teal-orange", lutStrength=1.0),
    "clean":       dict(lut="clean-contrast", lutStrength=0.7, saturation=1.03),
    "noir":        dict(lut="noir", lutStrength=1.0, grain=7, vignette=0.45, letterbox=2.0),
    "night":       dict(lut="cool-night", lutStrength=0.85, grain=5, vignette=0.4, bloom=0.12),
    "bleach":      dict(lut="bleach-bypass", lutStrength=0.85, grain=5, vignette=0.25),
    "none":        dict(),
}

VOICE_CHAINS = {
    "light":  "highpass=f=80,afftdn=nf=-25:nt=w,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150:makeup=1.5",
    "normal": "highpass=f=80,afftdn=nf=-25:nt=w,deesser=i=0.4,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,"
              "equalizer=f=3000:t=q:w=1:g=1.5",
    "strong": "highpass=f=90,afftdn=nf=-30:nt=w:tn=1,deesser=i=0.5,acompressor=threshold=-24dB:ratio=4:attack=5:release=100:makeup=3,"
              "equalizer=f=3000:t=q:w=1:g=2,alimiter=limit=0.9:level=false",
}

# ------------------------------------------------------------------ helpers


def fnum(x):
    """number -> short string for filter graphs"""
    if isinstance(x, str):
        return x
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return ("%.6f" % x).rstrip("0").rstrip(".")


def parse_color(s):
    s = s.strip().lstrip("#")
    a = int(s[6:8], 16) / 255.0 if len(s) == 8 else 1.0
    return s[0:6].upper(), a


def ff_color(s):
    rgb, a = parse_color(s)
    return "0x%s@%s" % (rgb, fnum(round(a, 4)))


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError("ffprobe failed on %s: %s" % (path, r.stderr.strip()))
    return json.loads(r.stdout)


BUNDLED = {  # family (lower) -> (regular, bold) files in ../fonts
    "poppins": ("Poppins-Medium.ttf", "Poppins-Bold.ttf"), "poppins medium": ("Poppins-Medium.ttf", "Poppins-Bold.ttf"),
    "poppins bold": ("Poppins-Bold.ttf", "Poppins-ExtraBold.ttf"), "poppins extrabold": ("Poppins-ExtraBold.ttf", "Poppins-ExtraBold.ttf"),
    "poppins light": ("Poppins-Light.ttf", "Poppins-Medium.ttf"), "anton": ("Anton-Regular.ttf", "Anton-Regular.ttf"),
    "bebas neue": ("BebasNeue-Regular.ttf", "BebasNeue-Regular.ttf"),
}


def find_font(name, bold):
    """family name -> font file. Order: fonts bundled with the skill, Windows registry, fontconfig (Linux/macOS),
    common macOS folders. Returns (path, got_bold)."""
    want = name.lower().strip()
    if want in BUNDLED:
        f = BUNDLED[want][1 if bold else 0]
        p = os.path.join(FONTS_DIR, f)
        if os.path.exists(p):
            return p, bold
    cands = []
    try:
        import winreg
        roots = [(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts", os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")),
                 (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts", os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Microsoft\Windows\Fonts"))]
        for hive, key, folder in roots:
            try:
                k = winreg.OpenKey(hive, key)
            except OSError:
                continue
            i = 0
            while True:
                try:
                    disp, f, _ = winreg.EnumValue(k, i)
                except OSError:
                    break
                i += 1
                d = re.sub(r"\s*\((TrueType|OpenType)\)\s*$", "", disp, flags=re.I).lower()
                path = f if os.path.isabs(f) else os.path.join(folder, f)
                cands.append((d, path))
    except ImportError:
        pass

    def pick(label):
        for d, p in cands:
            for part in d.split("&"):
                if part.strip() == label and os.path.exists(p):
                    return p
        return None
    if cands:
        if bold:
            p = pick(want + " bold")
            if p:
                return p, True
        p = pick(want) or pick(want + " regular")
        if p:
            return p, False
    if shutil.which("fc-match"):  # Linux / macOS with fontconfig
        r = subprocess.run(["fc-match", "-f", "%{file}\n%{style}", "%s:%s" % (name, "bold" if bold else "regular")],
                           capture_output=True, text=True)
        lines = r.stdout.splitlines()
        if r.returncode == 0 and lines and os.path.exists(lines[0]):
            fam = subprocess.run(["fc-match", "-f", "%{family}", name], capture_output=True, text=True).stdout.lower()
            if want.split()[0] in fam:
                return lines[0], bold and "bold" in (lines[1].lower() if len(lines) > 1 else "")
    for folder in ("/System/Library/Fonts", "/Library/Fonts", os.path.expanduser("~/Library/Fonts")):
        for ext in (".ttf", ".otf", ".ttc"):
            for nm in ([name + " Bold"] if bold else []) + [name]:
                p = os.path.join(folder, nm + ext)
                if os.path.exists(p):
                    return p, nm.endswith("Bold")
    return None, False


class Kf:
    def __init__(self, t, vals, smooth):
        self.t, self.vals, self.smooth = t, vals, smooth


def piecewise(kfs, idx, T):
    """ffmpeg expression for value idx of keyframes kfs (sorted) as a function of T.
    Like VEGAS: the curve of a segment is the type of its first keyframe (smooth = ease in/out)."""
    if len(kfs) == 1:
        return fnum(kfs[0].vals[idx])
    expr = fnum(kfs[-1].vals[idx])
    for a, b in reversed(list(zip(kfs[:-1], kfs[1:]))):
        va, vb = a.vals[idx], b.vals[idx]
        dur = max(b.t - a.t, 1e-6)
        u = "(%s-%s)/%s" % (T, fnum(a.t), fnum(dur))
        if a.smooth:
            u = "(%s)*(%s)*(3-2*(%s))" % (u, u, u)
        seg = "%s+(%s)*%s" % (fnum(va), fnum(vb - va), u) if abs(vb - va) > 1e-9 else fnum(va)
        expr = "if(lt(%s,%s),%s,%s)" % (T, fnum(b.t), seg, expr)
    if kfs[0].t > 0:
        expr = "if(lt(%s,%s),%s,%s)" % (T, fnum(kfs[0].t), fnum(kfs[0].vals[idx]), expr)
    return expr


_GPU = {}


def gpu_encoder(codec="h264"):
    """h264_nvenc / h264_videotoolbox / h264_qsv / h264_amf (or the hevc / av1 variant) if ffmpeg has it and a quick
    probe works, else the CPU encoder. Probed once per process."""
    if codec in _GPU:
        return _GPU[codec]
    if codec != "h264":
        for enc in ("%s_nvenc" % codec, "%s_qsv" % codec, "%s_amf" % codec):
            r = subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-f", "lavfi", "-i", "color=s=256x256:d=0.1", "-c:v", enc,
                                "-f", "null", "-"], capture_output=True)
            if r.returncode == 0:
                _GPU[codec] = enc
                return enc
        _GPU[codec] = {"hevc": "libx265", "av1": "libsvtav1"}.get(codec, "libx264")
        return _GPU[codec]
    _GPU[codec] = _gpu_h264()
    return _GPU[codec]


def _gpu_h264():
    order = {"Darwin": ["h264_videotoolbox"]}.get(platform.system(), ["h264_nvenc", "h264_qsv", "h264_amf", "h264_vaapi"])
    for enc in order:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-f", "lavfi", "-i", "color=s=256x256:d=0.1", "-c:v", enc,
                            "-f", "null", "-"], capture_output=True)
        if r.returncode == 0:
            return enc
    return "libx264"


AFADE_CURVE = {"linear": "tri", "smooth": "hsin", "fast": "qsin", "slow": "squ", "sharp": "cub"}


# ------------------------------------------------------------------ builder

class Build:
    @property
    def tmp(self):
        if self._tmp is None:
            self._tmp = tempfile.mkdtemp(prefix="ffbuild-")
        return self._tmp

    def __init__(self, job, job_path, args):
        self.job, self.args = job, args
        self.base = os.path.dirname(os.path.abspath(job_path))
        proj = job.get("project", {})
        self.W = int(round(proj.get("width", 1920)))
        self.H = int(round(proj.get("height", 1080)))
        self.fps = float(proj.get("fps", 60))
        self.sr = int(proj.get("sampleRate", 48000))
        self.fmt = proj.get("format")
        self.vertical = safezones.is_vertical(self.W, self.H)
        self.inputs, self.graph, self.warnings, self.notes = [], [], [], []
        self._tmp = None             # created on first use (geometry-only users never leave empty dirs)
        self.n = 0
        self.probes = {}
        self.render = job.get("render") or {}
        self.ff = self.render.get("ffmpeg", {}) if isinstance(self.render, dict) else {}
        self.prepasses = []
        self.src_pixels = []            # decoded source frame sizes (memory estimate)
        self.use_proxies = bool(self.ff.get("proxies")) or (self.render.get("memory") == "low" if isinstance(self.render, dict) else False)
        self.seg_peaks = []
        cpu = os.cpu_count() or 4
        self.dec_threads = int(self.ff.get("decodeThreads", 2))
        self.filter_threads = int(self.ff.get("filterThreads", max(2, min(6, cpu // 2))))
        # CPU cap for the whole render (filters + encoder): parallel renders and the user's apps keep some cores
        cap = self.ff.get("maxThreads") or os.environ.get("VEP_MAX_THREADS")
        self.max_threads = int(cap) if cap else max(2, int(cpu * 0.75))
        self.filter_threads = min(self.filter_threads, self.max_threads)
        self.text_boxes = []   # (start, end, x0, y0, x1, y1, name) for text-on-text checks
        self.fonts_copied = False

    def warn(self, s):
        if s not in self.warnings:
            self.warnings.append(s)

    def note(self, s):
        if s not in self.notes:
            self.notes.append(s)

    def full(self, p):
        return os.path.abspath(p if os.path.isabs(p) else os.path.join(self.base, p))

    def label(self, prefix):
        self.n += 1
        return "%s%d" % (prefix, self.n)

    def add_input(self, args):
        self.inputs.append(args)
        return len(self.inputs) - 1

    def get_probe(self, path):
        if path not in self.probes:
            self.probes[path] = probe(path)
        return self.probes[path]

    def tmpfile(self, name):
        return os.path.join(self.tmp, name)

    def fontsdir(self):
        """fonts copied into the temp dir: libass gets a relative path (no drive-letter escaping on Windows)"""
        if not self.fonts_copied:
            shutil.copytree(FONTS_DIR, self.tmpfile("fonts"))
            self.fonts_copied = True
        return "fonts"

    # -------------------------------------------------------------- timeline

    def timeline_length(self):
        end = 0.0
        for t in self.job.get("tracks", []):
            if str(t.get("name", "")).startswith("AUTO SFX"):
                continue     # generated SFX (a boom after the last drop) never lengthen the edit
            for e in t.get("events", []):
                end = max(end, float(e["start"]) + float(e["length"]))
            for it in t.get("items", []) if t.get("type") == "titles" else []:
                end = max(end, float(it["start"]) + float(it["length"]))
        return end

    def run(self):
        job = self.job
        if "veg" in job:
            self.note("'veg' ignored: ffbuild renders straight to a file (use VegasBuild for an editable .veg)")
        if job.get("action", "build") != "build":
            raise RuntimeError("action '%s' is VEGAS-only (inspect/template-data)" % job.get("action"))
        if job.get("regions"):
            self.note("regions ignored (they only exist inside a .veg)")
        if any(t.get("type") == "effects" for t in job.get("tracks", [])):
            self.job = job = dict(job, tracks=motion.expand_auto(job.get("tracks", []), self.full, self.warn, job.get("style")))
        t_sfx = []
        for t_ in job.get("tracks", []):          # key clicks of typed text, intro / outro preset SFX
            if t_.get("type") == "titles" and not t_.get("mute"):
                t_sfx += motion.title_sfx(t_.get("items", []), self.fps)
        if t_sfx and not any(t_.get("name") == "AUTO SFX (titles)" for t_ in job.get("tracks", [])):
            self.job = job = dict(job, tracks=job.get("tracks", []) + [
                {"type": "audio", "name": "AUTO SFX (titles)", "overlap": "mix", "events": t_sfx}])
        total = self.timeline_length()
        r = self.render if isinstance(self.render, dict) else {}
        r_start = float(r.get("start", 0))
        r_len = float(r.get("length", total - r_start))
        if total <= 0:
            raise RuntimeError("empty timeline")
        self.total = total
        alpha_out = bool(self.ff.get("alpha", False))

        tracks = job.get("tracks", [])
        above = [t for t in tracks if t.get("aboveLook") or t.get("type") in ("captions", "titles", "ass")
                 or (t.get("type") == "effects" and t.get("aboveLook", True))]
        below = [t for t in tracks if t not in above]

        cur = self.label("base")
        bg = "black@0" if alpha_out else "black"
        self.graph.append("color=c=%s:s=%dx%d:r=%s:d=%s,format=rgba[%s]" % (bg, self.W, self.H, fnum(self.fps), fnum(total), cur))
        for track in reversed(below):
            cur = self.composite_track(track, cur)
        cur = self.apply_look(cur)
        trans = motion.transition_items(tracks)       # FX transitions (glitch, rgb, punch, spin ...) around the cuts
        for t_ in tracks:                              # end-screen variants that also move the picture (aggressive, cinematic)
            if t_.get("type") == "titles" and not t_.get("mute"):
                trans += motion.endscreen_fx(t_.get("items", []), job.get("style"))
                for it_ in t_.get("items", []):
                    if it_.get("style") == "intro":
                        trans += motion.intro_items(it_, job.get("style"), self.full)[1]
                    elif it_.get("style") == "outro":
                        trans += motion.outro_items(it_)[1]
        if trans:
            cur = motion.Effects(self).apply(cur, trans)
            self.note("fx transitions: %d effect windows around cuts" % len(trans))
        # effects tracks act on the picture, never on text / .ass / graphics overlays (unless "affectText": true):
        # they are applied before those overlays whatever their position in the track list
        fx_first = [t for t in reversed(above) if t.get("type") == "effects" and not t.get("affectText")]
        for track in fx_first + [t for t in reversed(above) if t not in fx_first]:
            cur = self.composite_track(track, cur)
        self.check_text_overlaps()

        oW, oH, ofps = self.output_format()
        pix = self.ff.get("pixFmt") or self.default_pixfmt(alpha_out)
        steps = []
        if r_start > 0 or r_len < total:
            steps.append("trim=start=%s:duration=%s,setpts=PTS-STARTPTS" % (fnum(r_start), fnum(r_len)))
        if (oW, oH) != (self.W, self.H):
            rr = self.render if isinstance(self.render, dict) else {}
            steps.append("scale=%d:%d:flags=%s" % (oW, oH, "spline" if rr.get("scaler") == "spline36" else "lanczos"))
            if oW * oH > self.W * self.H and float(rr.get("sharpen", 0)) > 0:   # upscaling only; very light, luma only
                steps.append("unsharp=5:5:%s:5:5:0" % fnum(min(1.0, float(rr["sharpen"]))))
        if abs(ofps - self.fps) > 1e-6:
            if ofps > self.fps * 1.01:
                self.warn("render fps %s > project fps %s: frames are repeated, not real %s fps (raise project.fps and "
                          "use native or interpolated sources)" % (fnum(ofps), fnum(self.fps), fnum(ofps)))
            steps.append("fps=%s" % fnum(ofps))
        if pix.startswith("yuv"):
            steps.append("scale=out_color_matrix=bt709:out_range=limited")
        steps.append("format=%s" % pix)
        if pix.startswith("yuv"):  # frame tags win over -color_* output options in recent ffmpeg
            steps.append("setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709")
        self.graph.append("[%s]" % cur + ",".join(steps) + "[vout]")

        if self.args.no_audio:
            if any(t.get("type") == "audio" for t in tracks):
                self.warn("--no-audio: audio tracks not rendered")
        else:
            self.audio(total, r_start, r_len)
        return r_len

    def composite_track(self, track, cur):
        typ = track.get("type", "video")
        if typ == "audio":
            return cur
        if track.get("mute"):
            self.note("muted track skipped: " + track.get("name", "?"))
            return cur
        if typ == "captions":
            return self.captions_track(track, cur)
        if typ == "ass":       # a hand-made / generated .ass overlay (per format with byFormat), e.g. a custom end card
            return self.captions_track(dict(track, assFile=track["file"]), cur)
        if typ == "titles":
            return self.titles_track(track, cur)
        if typ == "effects":
            return motion.Effects(self).apply(cur, track.get("items", []))
        blend = (track.get("blend") or "").lower()
        if blend in ("", "normal", "srcalpha"):
            for ev in self.prepare_events(track, video=True):
                if ev.get("backdrop"):
                    bg = self.backdrop_event(ev)
                    blab = self.video_event(bg, track)
                    if blab is not None:
                        cur = self.overlay(cur, blab, bg)
                lab = self.video_event(ev, track)
                if lab is None:
                    continue
                cur = self.overlay(cur, lab, ev)
                if ev.get("_hud"):
                    hl, hx, hy = ev["_hud"]
                    nxt = self.label("v")
                    self.graph.append("[%s][%s]overlay=x=%d:y=%d:eof_action=pass:format=auto[%s]" % (cur, hl, hx, hy, nxt))
                    cur = nxt
            return cur
        # blend modes: events composited on an opaque black layer, then blended over everything below
        modes = {"screen": "screen", "add": "addition", "multiply": "multiply", "overlay": "overlay",
                 "softlight": "softlight", "lighten": "lighten", "darken": "darken", "difference": "difference",
                 "hardlight": "hardlight"}
        if blend not in modes:
            raise RuntimeError("track '%s': blend '%s' unknown (%s)" % (track.get("name"), blend, ", ".join(sorted(modes))))
        neutral = "white" if blend in ("multiply", "darken") else ("gray" if blend in ("overlay", "softlight", "hardlight") else "black")
        layer = self.label("lay")
        self.graph.append("color=c=%s:s=%dx%d:r=%s:d=%s,format=rgba[%s]" % (neutral, self.W, self.H, fnum(self.fps), fnum(self.total), layer))
        op = float(track.get("opacity", 1))
        tr = dict(track, opacity=1)
        for ev in self.prepare_events(tr, video=True):
            lab = self.video_event(ev, tr)
            if lab is not None:
                layer = self.overlay(layer, lab, ev)
        a, b, nxt = self.label("ba"), self.label("bb"), self.label("v")
        self.graph.append("[%s]format=gbrp[%s];[%s]format=gbrp[%s]" % (cur, a, layer, b))
        self.graph.append("[%s][%s]blend=all_mode=%s:all_opacity=%s,format=rgba[%s]" % (a, b, modes[blend], fnum(op), nxt))
        return nxt

    def overlay(self, cur, lab, ev):
        x, y = ev.get("_ox", "0"), ev.get("_oy", "0")
        nxt = self.label("v")
        if ev.get("_wrap"):  # whip pans: a second copy one frame-width away fills the gap (wrap-around pan)
            dx, dy = ev["_wrap"]
            a, b, mid = self.label("wa"), self.label("wb"), self.label("v")
            self.graph.append("[%s]split[%s][%s]" % (lab, a, b))
            self.graph.append("[%s][%s]overlay=x='%s':y='%s':eof_action=pass:format=auto[%s]" % (cur, a, x, y, mid))
            self.graph.append("[%s][%s]overlay=x='%s+(%s)':y='%s+(%s)':eof_action=pass:format=auto[%s]" % (mid, b, x, dx, y, dy, nxt))
            return nxt
        self.graph.append("[%s][%s]overlay=x='%s':y='%s':eof_action=pass:format=auto[%s]" % (cur, lab, x, y, nxt))
        return nxt

    # -------------------------------------------------------------- look

    def apply_look(self, cur):
        lk = self.job.get("look")
        if not lk:
            return cur
        if isinstance(lk, str):
            if lk not in LOOKS:
                raise RuntimeError("look '%s' unknown (%s)" % (lk, ", ".join(LOOKS)))
            L = dict(LOOKS[lk])
        else:
            L = dict(LOOKS.get(lk.get("preset", "none"), {}))
            L.update({k: v for k, v in lk.items() if k != "preset"})
        if not L:
            return cur
        W, H = self.W, self.H
        base = min(W, H)
        g = []
        a = self.label("lk")
        g.append("[%s]format=gbrp[%s]" % (cur, a))  # 8-bit: colorchannelmixer/blend do not clip in 16-bit here (wrapped highlights)
        if L.get("lut"):
            lut = L["lut"]
            path = lut if (os.path.sep in lut or "/" in lut or lut.endswith(".cube")) else os.path.join(LUT_DIR, lut + ".cube")
            path = self.full(path) if not os.path.isabs(path) and not os.path.exists(path) else path
            if not os.path.exists(path):
                raise FileNotFoundError("LUT not found: " + path)
            shutil.copyfile(path, self.tmpfile("look.cube"))
            s = float(L.get("lutStrength", 1.0))
            b = self.label("lk")
            if s >= 0.999:
                g.append("[%s]lut3d=file=look.cube:interp=tetrahedral[%s]" % (a, b))
            else:
                o, l1, l2 = self.label("lo"), self.label("ll"), self.label("lm")
                g.append("[%s]split[%s][%s]" % (a, o, l1))
                g.append("[%s]lut3d=file=look.cube:interp=tetrahedral[%s]" % (l1, l2))
                g.append("[%s][%s]blend=all_mode=normal:all_opacity=%s[%s]" % (o, l2, fnum(s), b))
            a = b
        ch = []
        c = float(L.get("contrast", 0))
        lift = float(L.get("lift", 0))     # raise the mids/shadows (detail in dark scenes), blacks stay at 0
        if c or lift:
            ch.append("curves=all='0/0 0.1/%s 0.25/%s 0.5/%s 0.75/%s 1/1'" % (
                fnum(round(0.1 + lift * 0.6, 3)), fnum(round(0.25 - c + lift, 3)), fnum(round(0.5 + lift * 0.9, 3)),
                fnum(round(0.75 + c + lift * 0.4, 3))))
        sat = float(L.get("saturation", 1.0))
        if abs(sat - 1) > 1e-3:
            # luma-preserving saturation matrix (Rec.709 weights)
            lr, lg, lb = 0.2126 * (1 - sat), 0.7152 * (1 - sat), 0.0722 * (1 - sat)
            ch.append("colorchannelmixer=rr=%s:rg=%s:rb=%s:gr=%s:gg=%s:gb=%s:br=%s:bg=%s:bb=%s" % tuple(
                fnum(round(v, 4)) for v in (lr + sat, lg, lb, lr, lg + sat, lb, lr, lg, lb + sat)))
        if ch:
            b = self.label("lk")
            g.append("[%s]%s[%s]" % (a, ",".join(ch), b)); a = b
        for kind in ("halation", "bloom"):
            amt = float(L.get(kind, 0))
            if amt > 0:
                o, h1, h2, b = self.label("ho"), self.label("hh"), self.label("hg"), self.label("lk")
                tint = "colorchannelmixer=rr=1:gg=0.42:bb=0.22" if kind == "halation" else "null"
                g.append("[%s]split[%s][%s]" % (a, o, h1))
                g.append("[%s]curves=all='0/0 0.72/0 1/1',gblur=sigma=%s,%s[%s]" % (h1, fnum(round(base * 0.012, 1)), tint, h2))
                g.append("[%s][%s]blend=all_mode=screen:all_opacity=%s[%s]" % (o, h2, fnum(amt), b))
                a = b
        tail = []
        ro = L.get("rolloff", 0.96)
        if ro:   # highlight roll-off: whites land at ~96 % with a soft shoulder instead of a hard clip
            tail.append("curves=all='0/0 0.78/0.77 0.92/0.89 1/%s'" % fnum(float(ro)))
        v = float(L.get("vignette", 0))
        if v > 0:
            tail.append("format=rgb24,vignette=angle=%s:mode=forward" % fnum(round(0.25 + 0.5 * v, 3)))
        gr = float(L.get("grain", 0))
        # grain (or, without grain, a faint dither against banding in skies/gradients): a separate full-resolution
        # luma noise plate, gaussian + temporal, softened to ~1.5 px grains, blended in soft light
        gn = gr if gr > 0 else float(L.get("dither", 1.5))
        if gn > 0:
            pre = self.label("lk")
            g.append("[%s]%s[%s]" % (a, ",".join(tail + ["format=gbrp"]), pre))
            tail = []
            nz, b2 = self.label("gn"), self.label("lk")
            g.append("color=c=0x808080:s=%dx%d:r=%s:d=%s,format=gray,noise=c0s=%s:c0f=t,gblur=sigma=%s,format=gbrp[%s]" % (
                W, H, fnum(self.fps), fnum(self.total), fnum(round(gn * 3.0, 2)), "0.7" if gr > 0 else "0.4", nz))
            g.append("[%s][%s]blend=all_mode=softlight:all_opacity=%s[%s]" % (pre, nz, "0.9" if gr > 0 else "0.6", b2))
            a = b2
        lb = L.get("letterbox")
        if lb:
            if self.vertical and not L.get("letterboxVertical"):
                self.note("look: letterbox %s skipped on a vertical frame (set look.letterboxVertical true to force)" % lb)
            else:
                hc = int(round(W / float(lb) / 2)) * 2
                if hc < H:
                    tail.append("crop=%d:%d:0:%d,pad=%d:%d:0:%d:color=black" % (W, hc, (H - hc) // 2, W, H, (H - hc) // 2))
                    self.letterbox = (H - hc) // 2
        tail.append("format=rgba")
        b = self.label("lk")
        g.append("[%s]%s[%s]" % (a, ",".join(tail), b))
        self.graph += g
        self.note("look: %s" % ", ".join("%s=%s" % (k, v) for k, v in sorted(L.items())))
        return b

    # -------------------------------------------------------------- captions / titles

    def captions_track(self, track, cur):
        import captions as C
        name = track.get("name", "captions")
        i = self.n
        if track.get("assFile"):
            # raw .ass: "offset" shifts it (segmented renders pass -window start, so late events are not lost)
            txt = open(self.full(track["assFile"]), encoding="utf-8-sig").read()
            if abs(float(track.get("offset", 0))) > 1e-6:
                txt = C.shift_ass(txt, float(track.get("offset", 0)))
            open(self.tmpfile("cap%d.ass" % i), "w", encoding="utf-8", newline="\n").write(txt)
        else:
            words = C.lines_to_words(track["lines"]) if track.get("lines") and not track.get("words") else C.load_words(self.full(track["words"]))
            keep = track.get("keep") or track.get("range")
            if keep:
                if isinstance(keep, str):   # a jumpcut.py cut list
                    keep = json.load(open(self.full(keep), encoding="utf-8"))["keep"]
                if keep and not isinstance(keep[0], (list, tuple)):
                    keep = [keep]
                words = C.remap_words(words, [tuple(k) for k in keep])
            sel = track.get("select")
            if sel:   # selective lyrics: only the key words, or some lines (a montage does not need every word)
                import re as _re
                nrm = lambda w_: _re.sub(r"[^\w']+", "", w_.lower())
                if sel == "keywords":
                    keys = set(nrm(x) for x in track.get("emphasis", []))
                    words = [w for w in words if nrm(w["w"]) in keys]
                elif isinstance(sel, dict) and sel.get("lines") is not None:
                    keep_l = set(int(x) for x in sel["lines"])
                    words = [w for w in words if int(w.get("line", -1)) in keep_l]
                elif isinstance(sel, dict) and sel.get("every"):
                    ev_ = int(sel["every"])
                    words = [w for w in words if int(w.get("line", 0)) % ev_ == int(sel.get("first", 0)) % ev_]
            if not words:
                self.warn("captions '%s': no words in range" % name)
                return cur
            opts = track.get("options") or {}
            ass = C.build_ass(words, self.W, self.H, track.get("preset", "tiktok-bold"), track.get("emphasis"),
                              bool(track.get("emoji")), track.get("emojiMap"), track.get("platform", "universal"),
                              float(track.get("offset", 0)), track.get("start"), track.get("end"), opts)
            open(self.tmpfile("cap%d.ass" % i), "w", encoding="utf-8", newline="\n").write(ass)
            lay = C.caption_layout(self.W, self.H, dict(C.PRESETS[track.get("preset", "tiktok-bold")], **opts), track.get("platform", "universal"))
            s0 = min(w["s"] for w in words) + float(track.get("offset", 0))
            e0 = max(w["e"] for w in words) + float(track.get("offset", 0))
            if track.get("start") is not None:
                s0 = max(s0, float(track["start"]))
            if track.get("end") is not None:
                e0 = min(e0, float(track["end"]))
            self.text_boxes.append((s0, e0, lay["xc"] - lay["maxw"] / 2, lay["yc"] - lay["size"] * 0.8,
                                    lay["xc"] + lay["maxw"] / 2, lay["yc"] + lay["size"] * 0.8, "captions:" + name))
        nxt = self.label("v")
        self.graph.append("[%s]ass=filename=cap%d.ass:fontsdir=%s:alpha=1[%s]" % (cur, i, self.fontsdir(), nxt))
        return nxt

    def titles_track(self, track, cur):
        import captions as C
        i = self.n
        boxes = []
        items = track.get("items", [])
        if motion.STYLES.get(self.job.get("style") or "", {}).get("endScreen") == "aggressive":
            # montages: no progress bar unless asked for explicitly ("enabled": true)
            drop = [it for it in items if it.get("style") == "progress" and not it.get("enabled")]
            if drop:
                self.note("progress bar off in a '%s' edit (add \"enabled\": true to the item to keep it)" % self.job.get("style"))
                items = [it for it in items if it not in drop]
        exp_ = []
        for it in items:          # intro / outro sequences expand into animated text items (+ effects, see run())
            if it.get("style") == "intro":
                exp_ += motion.intro_items(it, self.job.get("style"), self.full)[0]
            elif it.get("style") == "outro":
                exp_ += motion.outro_items(it)[0]
            else:
                exp_.append(it)
        items = exp_
        mo = [it for it in items if it.get("style") in motion.MOTION_STYLES]
        items = [it for it in items if it.get("style") not in motion.MOTION_STYLES]
        if mo:
            evs = []
            for it in mo:
                if it.get("style") == "end-screen" and float(it["length"]) < 4 and \
                        (it.get("variant") or motion.STYLES.get(self.job.get("style") or "", {}).get("endScreen")) == "slam":
                    self.warn("end screen at %.1f s lasts %.1f s: give it 4-6 s so the CTA and socials can be read" % (
                        float(it["start"]), float(it["length"])))
                acc_ = self.accent(track, it)
                if it.get("accent") == "auto":
                    it = dict(it, accent=acc_)
                evs += motion.text_events(it, self.W, self.H, track.get("platform", "universal"), acc_, boxes,
                                          style=self.job.get("style"), language=self.job.get("language"),
                                          socials=self.job.get("socials"))
            open(self.tmpfile("mo%d.ass" % i), "w", encoding="utf-8", newline="\n").write(motion.ass_document(self.W, self.H, evs))
            nxt = self.label("v")
            self.graph.append("[%s]ass=filename=mo%d.ass:fontsdir=%s:alpha=1[%s]" % (cur, i, self.fontsdir(), nxt))
            cur = nxt
            if not items:
                self.text_boxes += boxes
                return cur
        ass = C.build_titles_ass(items, self.W, self.H, track.get("platform", "universal"),
                                 track.get("accent", "#FFD400"), self.total, boxes)
        open(self.tmpfile("tit%d.ass" % i), "w", encoding="utf-8", newline="\n").write(ass)
        self.text_boxes += boxes
        nxt = self.label("v")
        self.graph.append("[%s]ass=filename=tit%d.ass:fontsdir=%s:alpha=1[%s]" % (cur, i, self.fontsdir(), nxt))
        return nxt

    def intended_black(self):
        """time ranges where the edit itself is black: gaps between picture events and fades to/from black.
        Passed to qc.py so a deliberate black beat is not reported as a fault."""
        spans, fades = [], []
        for t in self.job.get("tracks", []):
            if t.get("type", "video") != "video" or t.get("mute") or t.get("blend") or t.get("aboveLook"):
                continue
            for e in t.get("events", []):
                if "text" in e and "color" not in e:
                    continue
                s, L = float(e["start"]), float(e["length"])
                spans.append((s, s + L))
                if float(e.get("fadeIn", 0)) > 0:
                    fades.append((s, s + float(e["fadeIn"])))
                if float(e.get("fadeOut", 0)) > 0:
                    fades.append((s + L - float(e["fadeOut"]), s + L))
        spans.sort()
        gaps, t = [], 0.0
        for a, b in spans:
            if a > t + 1e-3:
                gaps.append((t, a))
            t = max(t, b)
        if t < self.total - 1e-3:
            gaps.append((t, self.total))
        return gaps + fades

    def check_text_overlaps(self):
        bx = sorted(self.text_boxes)
        for i in range(len(bx)):
            for j in range(i + 1, len(bx)):
                a, b = bx[i], bx[j]
                if b[0] >= a[1] - 0.02:
                    continue
                if a[2] < b[4] and b[2] < a[4] and a[3] < b[5] and b[3] < a[5]:
                    self.warn("text overlap: '%s' and '%s' share screen space at %.2f-%.2f s (text on text is unreadable)" % (
                        a[6], b[6], b[0], min(a[1], b[1])))

    def default_pixfmt(self, alpha):
        enc = self.encoder()
        if enc == "prores_ks":
            return "yuva444p10le" if alpha else "yuv422p10le"
        if alpha:
            return "yuva420p"
        rr = self.render if isinstance(self.render, dict) else {}
        if enc in ("libx265", "hevc_nvenc", "av1_nvenc", "libsvtav1") and (self.ff.get("tenBit") or rr.get("tenBit")):
            return "yuv420p10le"
        return "yuv420p"

    def output_format(self):
        r = self.render if isinstance(self.render, dict) else {}
        t = r.get("template")
        W, H, fps = self.W, self.H, self.fps
        if isinstance(t, dict):
            if self.fmt and ("width" in t or "height" in t) and (t.get("width"), t.get("height")) != (self.W, self.H):
                self.note("render.template size %sx%s ignored for format %s (the format sets %dx%d)" % (t.get("width"), t.get("height"), self.fmt, W, H))
            elif not self.fmt:
                W, H = int(t.get("width", W)), int(t.get("height", H))
            fps = float(t.get("fps", fps))
        elif isinstance(t, str) and t and t != "Default Template":
            m = re.search(r"(\d{3,4})x(\d{3,4})", t)
            if m:
                W, H = int(m.group(1)), int(m.group(2))
            else:
                m = re.search(r"\b(720|1080|1440|2160|4320)[pi]\b", t)
                if m:
                    H = int(m.group(1)); W = {720: 1280, 1080: 1920, 1440: 2560, 2160: 3840, 4320: 7680}[H]
            m = re.search(r"(\d{2}(?:[.,]\d+)?)\s*(?:fps|p\b)", t)
            if m:
                fps = float(m.group(1).replace(",", "."))
                fps = {29.97: 30000 / 1001, 59.94: 60000 / 1001, 23.976: 24000 / 1001}.get(round(fps, 3), fps)
            self.note("stock template '%s' read as %dx%d @ %s (bitrate: see render.ffmpeg)" % (t, W, H, fnum(round(fps, 3))))
        res = r.get("resolution") or r.get("upscale")
        if not res and r.get("destination") == "youtube" and W >= H:
            res = "2160p"   # YouTube: 4K by default (more bitrate, VP9/AV1 on playback), upscaled if needed
        if res:   # the short side becomes 720/1080/1440/2160; aspect kept
            if str(res).lower() not in quality.RESOLUTIONS:
                raise RuntimeError("render.resolution must be one of %s (got %r)" % (sorted(quality.RESOLUTIONS), res))
            W, H = quality.size_for(W, H, res)
        if r.get("fps"):
            fps = float(r["fps"])
        return W, H, fps

    def quality_level(self):
        rr = self.render if isinstance(self.render, dict) else {}
        lv = rr.get("quality")
        if not lv and (rr.get("destination") or rr.get("resolution") or rr.get("upscale")):
            lv = "high"
        if lv and self.args.draft:
            lv = "draft"
        if lv and lv not in quality.LEVELS and lv != "master":
            raise RuntimeError("render.quality must be draft, standard, high, max or master (got %r)" % lv)
        return lv

    def upload_kbps(self, W, H, fps):
        """YouTube recommended SDR upload bitrates (support.google.com/youtube/answer/1722171, fetched 22-11-2026):
        2160p 35-45 / 53-68 Mbps, 1440p 16 / 24, 1080p 8 / 12 (standard / 48-60 fps). Upper half of each range."""
        hi = fps > 40
        short = min(W, H)
        if short >= 2160:
            return 62000 if hi else 42000
        if short >= 1440:
            return 30000 if hi else 20000
        return 16000 if hi else 10000

    # -------------------------------------------------------------- events

    def prepare_events(self, track, video):
        evs = [dict(e) for e in track.get("events", [])]
        evs.sort(key=lambda e: float(e["start"]))
        prev = None
        for e in evs:
            e["start"], e["length"] = float(e["start"]), float(e["length"])
            tr = e.get("transitionIn") or {}
            plug = str(tr.get("plugin", "")).lower()
            if prev is not None:
                ov = prev["start"] + prev["length"] - e["start"]
                if video and plug in ("whip", "whip pan", "zoom", "flash", "dip", "dip to black", "dip to white"):
                    d = float(tr.get("length", 0.3 if plug.startswith("whip") else 0.4))
                    if ov > 1e-6:
                        self.warn("event '%s': %s transition expects a hard cut, the %.2fs overlap is kept as a crossfade" % (self.ev_name(e), plug, ov))
                    elif plug.startswith("whip"):
                        dr = tr.get("direction", "left")
                        prev["_whipOut"] = (dr, d / 2); e["_whipIn"] = (dr, d / 2)
                    elif plug == "zoom":
                        prev["_zoomOut"] = d / 2; e["_zoomIn"] = d / 2
                    else:
                        col = "white" if plug in ("flash", "dip to white") else "black"
                        prev["_dipOut"] = (col, d / 2); e["_dipIn"] = (col, d / 2)
                    e["_trDone"] = True
                elif ov > 1e-6 and not video and not self.audio_crossfade(track, prev, e, ov):
                    pass          # SFX / short sounds overlap = they MIX (a click over a bed, a boom on a hit), no fades
                elif ov > 1e-6:
                    # VEGAS: overlapping events on one track = automatic crossfade of the overlap length
                    e["fadeIn"] = ov
                    e["_xfade"] = True
                    if not video:
                        prev["fadeOut"] = ov
                    elif self.is_texty(prev) and self.is_texty(e):
                        self.warn("events '%s' -> '%s': crossfade between two text/graphic events shows both texts "
                                  "at once (double image). Fade the first out, then the second in, or hard-cut." % (self.ev_name(prev), self.ev_name(e)))
            prev = e
        return evs

    def audio_crossfade(self, track, a, b, ov):
        """overlapping audio events: crossfade (VEGAS behaviour) only for two music/voice files on a track that does
        not say otherwise; SFX and short sounds always mix. track.overlap = "auto" | "mix" | "crossfade"."""
        mode = track.get("overlap", "auto")
        if mode == "mix":
            return False
        if mode == "crossfade":
            return True
        if a.get("sfx") or b.get("sfx") or min(a["length"], b["length"]) < 1.5:
            return False
        self.note("audio '%s' -> '%s': %.2f s overlap crossfaded (track 'overlap': 'mix' to layer them)" % (
            self.ev_name(a), self.ev_name(b), ov))
        return True

    @staticmethod
    def is_texty(e):
        if "text" in e:
            return True
        f = str(e.get("file", "")).lower()
        return f.endswith((".png", ".webp", ".mov")) and e.get("alpha", "straight") != "none"

    @staticmethod
    def ev_name(ev):
        return ev.get("name") or ev.get("file") or ev.get("text") or ev.get("color") or ev.get("generator") or "event"

    def video_event(self, ev, track):
        W, H, fps = self.W, self.H, self.fps
        L = ev["length"]
        rate = float(ev.get("rate", 1))
        name = self.ev_name(ev)
        for k in ev:
            if k not in jobfile.EVENT_KEYS and not k.startswith("_"):
                self.warn("event '%s': unknown key '%s' ignored" % (name, k))
        steps = []
        if ev.get("velocity") and not ev.get("speedRamp"):
            ev["speedRamp"] = self.velocity_ramp(ev["velocity"])
        if ev.get("_clipCut"):
            self.unclip(ev)
        if ev.get("sync"):
            ev["offset"] = self.sync_offset(ev)
        st_ = motion.STYLES.get(self.job.get("style") or "", {})
        if "file" in ev and not st_.get("fastOk", True) and not ev.get("allowFast"):
            fastest = max([float(k["rate"]) for k in ev.get("speedRamp") or []] + [float(ev.get("rate", 1))])
            if fastest > 1.05:
                self.warn("event '%s': %.2gx speed in a '%s' edit reads as fast-forward (x2/x4), not as a real combo. "
                          "Keep gameplay at 1x (slow-mo on hits), pick clips whose rhythm fits the music and cut between "
                          "combos on beats; set \"allowFast\": true on the event if it is deliberate (B-roll, a transition)"
                          % (name, fastest, self.job.get("style")))
        if "file" in ev:
            path = self.full(ev["file"])
            if not os.path.exists(path):
                raise FileNotFoundError(path)
            ext = os.path.splitext(path)[1].lower()
            pr = self.get_probe(path)
            vstreams = [s for s in pr["streams"] if s.get("codec_type") == "video"]
            si = int(ev.get("stream", 0))
            if si >= len(vstreams):
                raise RuntimeError("no video stream %d in %s" % (si, path))
            vs = vstreams[si]
            mw, mh = int(vs["width"]), int(vs["height"])
            rot = 0
            for sd in vs.get("side_data_list", []) or []:
                if "rotation" in sd:
                    rot = int(sd["rotation"]) % 180
            if rot:
                mw, mh = mh, mw
            still = ext in IMAGE_EXT and int(vs.get("nb_frames", "1") or 1) <= 1
            ramp = self.speed_ramp(ev) if ev.get("speedRamp") else None
            need = ramp[1] if ramp else L * rate
            off = float(ev.get("offset", 0))
            freeze = bool(ev.get("freeze")) and not still
            if freeze:     # freeze frame: one decoded frame of the clip at `offset`, held for the event length
                ramp, need, rate = None, L, 1.0
                idx = self.add_input(["-threads", str(self.dec_threads), "-ss", fnum(off), "-t", fnum(3 / fps), "-i", path])
            if still:
                idx = self.add_input(["-loop", "1", "-framerate", fnum(fps), "-t", fnum(L + 1 / fps), "-i", path])
            elif freeze:
                pass
            elif self.use_proxies and mw * mh > 2.2 * W * H and not ev.get("stabilize"):
                # proxy: decode the 4K source once to a small high-quality intermediate of the needed size
                k = max(W / float(mw), H / float(mh)) * float(ev.get("punch", 1.0)) * max([float(z) for z in (ev.get("zoom") or [1.0])]) * 1.12
                k = min(1.0, k)
                pw_, ph_ = int(math.ceil(mw * k / 2) * 2), int(math.ceil(mh * k / 2) * 2)
                prox = "proxy%d.mkv" % len(self.prepasses)
                pa = ["ffmpeg", "-hide_banner", "-v", "error", "-y", "-threads", str(self.dec_threads)] + self.hwaccel_args(mw, mh)
                src_dur = float(pr["format"].get("duration") or 0)
                if ev.get("loop", True) and src_dur and off + need > src_dur - 0.05:
                    pa += ["-stream_loop", "-1"]
                if off > 0:
                    pa += ["-ss", fnum(off)]
                pa += ["-t", fnum(need + 2 / fps), "-i", path, "-map", "0:v:%d" % si, "-vf", "scale=%d:%d:flags=lanczos" % (pw_, ph_),
                       "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p", "-an", prox]
                self.prepasses.append(pa)
                idx = self.add_input(["-threads", str(self.dec_threads), "-i", prox])
                si, off = 0, 0.0
                mw, mh = pw_, ph_
                self.src_pixels.append(mw * mh)
                self.note("proxy: %s decoded once to %dx%d" % (os.path.basename(path), mw, mh))
            else:
                a = ["-threads", str(self.dec_threads)] + self.hwaccel_args(mw, mh)   # few decoder frame threads per input
                src_dur = float(pr["format"].get("duration") or 0)
                if ev.get("loop", True) and (not src_dur or off + need > src_dur - 0.05):
                    a += ["-stream_loop", "-1"]           # loop only when the clip is really shorter than its use
                if off > 0:
                    a += ["-ss", fnum(off)]
                a += ["-t", fnum(need + 2 / fps), "-i", path]
                idx = self.add_input(a)
                self.src_pixels.append(mw * mh * (2 if "10" in vs.get("pix_fmt", "") or "12" in vs.get("pix_fmt", "") else 1))
            hud = self.hud_plan(ev, mw, mh)
            if hud and hud["keep"]:
                ha, hb = self.label("ha"), self.label("hb")
                self.graph.append("[%d:v:%d]setpts=PTS-STARTPTS,split[%s][%s]" % (idx, si, ha, hb))
                steps.append("[%s]null" % ha)
            else:
                steps.append("[%d:v:%d]setpts=PTS-STARTPTS" % (idx, si))
            if freeze:
                steps.append("trim=end_frame=1,loop=loop=%d:size=1,setpts=N/(%s*TB)" % (int(L * fps) + 2, fnum(fps)))
                still = True
            crop = hud["crop"] if hud else ev.get("crop")
            if crop:   # [x, y, w, h] fractions of the source: everything after this sees the cropped picture
                cx_, cy_ = int(round(float(crop[0]) * mw / 2) * 2), int(round(float(crop[1]) * mh / 2) * 2)
                cw_, ch_ = int(round(float(crop[2]) * mw / 2) * 2), int(round(float(crop[3]) * mh / 2) * 2)
                cw_, ch_ = min(cw_, mw - cx_), min(ch_, mh - cy_)
                steps.append("crop=%d:%d:%d:%d" % (cw_, ch_, cx_, cy_))
                mw, mh = cw_, ch_
            if ev.get("stabilize") and not still:
                steps.append(self.stabilize(ev, path, off, need))
            # pre-scale big sources (4K on a 1080p timeline) to the size actually needed (fit x punch x zoom x margin):
            # interpolation, grading and compositing then work on ~1/4 of the pixels; detail is kept (lanczos)
            zl = [float(z) for z in (ev.get("zoom") or [1.0])]
            foc = ev.get("focus")
            static = (not ev.get("motion") and not ev.get("box") and ev.get("fit", "letterbox") == "fill" and max(zl) - min(zl) < 1e-6
                      and not (foc and isinstance(foc[0], dict)))
            zoomable = (not static and not ev.get("motion") and not ev.get("box") and ev.get("fit", "letterbox") == "fill"
                        and not (foc and isinstance(foc[0], dict)) and min(zl) >= 1.0)
            if zoomable and mw * mh > 1.5 * W * H:
                # animated zoom on a big source: crop to the window visible at the smallest zoom, scale it to the frame,
                # and let the zoom run on that frame-sized picture (zoompan on 4K was ~20x slower and memory-hungry)
                zmin = min(zl)
                r0 = self.reframe_motion(dict(ev, length=L, zoom=[zmin, zmin]), mw, mh)[0]
                sx = mw / float(r0["w"])
                cw, ch = min(mw, int(round(W * sx / 2) * 2)), min(mh, int(round(H * sx / 2) * 2))
                cx = min(max(0, int(round(-r0["x"] * sx))), mw - cw)
                cy = min(max(0, int(round(-r0["y"] * sx))), mh - ch)
                steps.append("crop=%d:%d:%d:%d,scale=%d:%d:flags=lanczos" % (cw, ch, cx, cy, W, H))
                f0 = foc or [0.5, 0.5]
                ev["focus"] = [min(1.0, max(0.0, (f0[0] * mw - cx) / cw)), min(1.0, max(0.0, (f0[1] * mh - cy) / ch))]
                ev["zoom"] = [z / zmin for z in zl]
                ev["punch"] = 1.0
                mw, mh = W, H
            if static:
                r0 = self.reframe_motion(dict(ev, length=L), mw, mh)[0]
                sx = mw / float(r0["w"])
                cw, ch = min(mw, int(round(W * sx / 2) * 2)), min(mh, int(round(H * sx / 2) * 2))
                cx = min(max(0, int(round(-r0["x"] * sx))), mw - cw)
                cy = min(max(0, int(round(-r0["y"] * sx))), mh - ch)
                steps.append("crop=%d:%d:%d:%d,scale=%d:%d:flags=lanczos" % (cw, ch, cx, cy, W, H))
                mw, mh = W, H
                ev["_static"] = True
            elif not ev.get("motion"):
                fit = ev.get("fit", "letterbox")
                if ev.get("box"):
                    bb = ev["box"]; s_fit = max(float(bb[2]) / mw, float(bb[3]) / mh)
                elif fit == "fill" or ("focus" in ev or "punch" in ev or "zoom" in ev) and fit != "letterbox":
                    s_fit = max(W / float(mw), H / float(mh))
                elif fit == "letterbox":
                    s_fit = min(W / float(mw), H / float(mh))
                elif isinstance(fit, dict):
                    s_fit = float(fit.get("w", mw)) / mw
                else:
                    s_fit = 1.0
                zmax = max([float(z) for z in (ev.get("zoom") or [1.0])])
                s_need = s_fit * float(ev.get("punch", 1.0)) * zmax * (1.1 if ev.get("shake") or ev.get("transitionIn") else 1.03)
                if s_need < 0.8:
                    nw, nh = int(math.ceil(mw * s_need / 2) * 2), int(math.ceil(mh * s_need / 2) * 2)
                    steps.append("scale=%d:%d:flags=lanczos" % (nw, nh))
                    mw, mh = nw, nh
            t_from = len(steps)
            if ramp:
                steps.append("setpts='(%s)/TB'" % ramp[0])
                if ev.get("rampInterp") == "blend":
                    steps.append("framerate=fps=%s:interp_start=32:interp_end=224" % fnum(fps))
            elif abs(rate - 1) > 1e-9:
                steps.append("setpts=PTS/%s" % fnum(rate))
            if ev.get("resample", "disable") == "smart":
                self.warn("event '%s': resample 'smart' (frame blending) approximated by plain fps conversion" % name)
            sfps = 0.0
            try:
                n_, d_ = (vs.get("avg_frame_rate") or vs.get("r_frame_rate") or "0/1").split("/")
                sfps = float(n_) / float(d_) * (rate if not ramp else 1.0)
            except (ValueError, ZeroDivisionError):
                pass
            interp = ev.get("interpolate", self.job.get("project", {}).get("interpolate"))
            slowmo = ramp is not None and min(float(k["rate"]) for k in ev["speedRamp"]) < 0.95
            if not still and ev.get("interpolate") and slowmo and not (sfps and sfps < fps * 0.95):
                sfps = min(sfps or fps, fps * min(float(k["rate"]) for k in ev["speedRamp"]))   # ramps: optical-flow slow motion
            # frame-rate conform policy (docs/frame-rates.md): conform = auto | speed | cadence | blend | interpolate
            conform = ev.get("conform", self.job.get("project", {}).get("conform", "auto"))
            if conform == "interpolate":
                interp = interp or "mci"
            if not still and sfps and not ramp and abs(sfps / fps - 1) > 1e-4:
                r_ = sfps / fps
                if conform == "speed" or (conform == "auto" and abs(r_ - 1) <= 0.011):
                    # every source frame becomes exactly one output frame (59.94 -> 60, 29.97 -> 30: 0.1 % speed change)
                    steps.append("setpts=PTS*%s" % fnum(round(r_, 6)))
                    (self.note if abs(r_ - 1) <= 0.011 else self.warn)(
                        "event '%s': %.4g fps conformed to %s fps by retiming (%+.1f %% speed, no repeated/dropped frames)"
                        % (name, sfps, fnum(fps), (1 / r_ - 1) * 100))
                    sfps = fps
                elif conform == "blend":
                    steps.append("framerate=fps=%s" % fnum(fps))
                    self.note("event '%s': %.4g fps blended to %s fps (frame blending: soft on motion)" % (name, sfps, fnum(fps)))
                    sfps = fps
                elif r_ > 1.05 and abs(r_ - round(r_)) > 0.05 and conform == "auto":
                    self.warn("event '%s': %.4g fps -> %s fps drops frames unevenly (judder). Use a project fps that divides the "
                              "source (%s), or conform: \"blend\"" % (name, sfps, fnum(fps), ", ".join(
                                  fnum(round(sfps / k, 3)) for k in (2, 3, 4) if sfps / k >= 23)))
            if not still and sfps and sfps < fps * 0.995 and conform != "cadence":
                if interp in ("mci", "motion"):
                    # motion-compensated interpolation: real new frames, but warping artefacts on fast motion/edges
                    steps.append("minterpolate=fps=%s:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" % fnum(fps))
                    self.warn("event '%s': %.3g fps source interpolated to %s fps (minterpolate): check edges, hands and "
                              "text for warping artefacts" % (name, sfps, fnum(fps)))
                elif interp == "blend":
                    steps.append("framerate=fps=%s" % fnum(fps))
                    self.warn("event '%s': %.3g fps source blended to %s fps (ghosting on motion)" % (name, sfps, fnum(fps)))
                elif abs(fps / sfps - round(fps / sfps)) < 0.01:
                    k_ = int(round(fps / sfps))     # 30 -> 60: every frame exactly k times, an even cadence (no judder)
                    self.warn("event '%s': %.4g fps source in a %s fps project: even %s cadence (frames will be repeated, each shown %d times, "
                              "motion is %.4g fps); fine for B-roll, deliver gameplay at its real rate or interpolate knowingly"
                              % (name, sfps, fnum(fps), ":".join([str(k_)] * 2), k_, sfps))
                else:
                    self.warn("event '%s': source is %.4g fps but the project is %s fps: frames will be repeated (uneven "
                              "cadence, looks laggy). Options: project.fps = %s (keep the source rate), conform: \"speed\" "
                              "(%+.1f %% speed), or interpolate knowingly; \"conform\": \"cadence\" accepts it"
                              % (name, sfps, fnum(fps), fnum(round(sfps, 3)), (fps / sfps - 1) * 100))
            steps.append("fps=%s" % fnum(fps))
            if ev.get("motionBlur"):
                mb = self.motion_blur(ev, rate, name)
                if mb:
                    steps.append(mb)
            steps.append("trim=duration=%s,setpts=PTS-STARTPTS" % fnum(L))
            pf = vs.get("pix_fmt", "")
            if pf.startswith(("yuv", "nv", "p01")):
                cs = vs.get("color_space") or ""
                matrix = "bt709" if cs in ("", "unknown", "reserved") and mh >= 720 else ({"bt470bg": "bt601", "smpte170m": "bt601", "bt2020nc": "bt2020"}.get(cs, cs or "bt601"))
                rng = "full" if vs.get("color_range") == "pc" or pf.startswith("yuvj") else "limited"
                steps.append("scale=in_color_matrix=%s:in_range=%s" % (matrix, rng))
            alpha = ev.get("alpha", "")
            steps.append("format=rgba")
            if alpha == "none":
                steps.append("colorchannelmixer=aa=1")
            elif alpha == "premultiplied":
                steps.append("unpremultiply=inplace=1")
            if hud and hud["keep"]:
                self.hud_layer(ev, hud, hb, [x for x in steps[t_from:] if not x.startswith("tmix")], L)
        elif "color" in ev or "text" in ev or "generator" in ev:
            gen = ev.get("generator", "")
            if gen and gen.lower() in ("lightleak", "light leak", "light-leak"):
                steps.append(self.light_leak(ev, L))
                mw, mh = W, H
            elif gen and not ("color" in ev or "text" in ev):
                self.warn("event '%s': VEGAS generator '%s' has no ffmpeg equivalent; event skipped" % (name, gen))
                return None
            else:
                if ev.get("preset"):
                    self.warn("event '%s': generator preset '%s' is VEGAS-only, ignored" % (name, ev["preset"]))
                if ev.get("params"):
                    self.warn("event '%s': OFX params %s are VEGAS-only, ignored" % (name, sorted(ev["params"].keys())))
                mw, mh = W, H
                col = ff_color(ev["color"]) if "color" in ev else "black@0"
                steps.append("color=c=%s:s=%dx%d:r=%s:d=%s,format=rgba" % (col, W, H, fnum(fps), fnum(L)))
                if "text" in ev:
                    steps.append(self.drawtext(ev, name))
        else:
            raise RuntimeError("event '%s' needs file, color, text or generator" % name)

        # box: fill a window [x, y, w, h] of the frame (split screens, framed 1:1 card on a vertical, PiP);
        # focus/punch act inside the window, which is cropped exactly
        box = ev.get("box")
        if box:
            bx, by, bw, bh = [int(round(float(v))) for v in box]
            bw += bw % 2; bh += bh % 2
            s = max(bw / float(mw), bh / float(mh)) * float(ev.get("punch", 1.0))
            sw_, sh_ = int(math.ceil(mw * s / 2) * 2), int(math.ceil(mh * s / 2) * 2)
            foc = ev.get("focus") or [0.5, 0.5]
            if isinstance(foc[0], dict):
                self.warn("event '%s': animated focus is not supported inside a box; first key used" % name)
                foc = [foc[0].get("x", 0.5), foc[0].get("y", 0.5)]
            cx = min(max(0, int(foc[0] * sw_ - bw / 2)), sw_ - bw)
            cy = min(max(0, int(foc[1] * sh_ - bh / 2)), sh_ - bh)
            steps.append("scale=%d:%d:flags=lanczos,crop=%d:%d:%d:%d" % (sw_, sh_, bw, bh, cx, cy))
            ev["_boxed"] = (bx, by, bw, bh)
            ev.pop("motion", None)
        # reframing sugar -> motion keyframes (focus point, punch-in, Ken Burns zoom)
        if not box and not ev.get("_static") and ("focus" in ev or "punch" in ev or "zoom" in ev) and not ev.get("motion"):
            ev["motion"] = self.reframe_motion(ev, mw, mh)

        out_x, out_y = "0", "0"
        pw, ph = mw, mh
        if ev.get("_boxed"):
            out_x, out_y = str(ev["_boxed"][0]), str(ev["_boxed"][1])
            pw, ph = ev["_boxed"][2], ev["_boxed"][3]
        elif "motion" in ev and ev["motion"]:
            kfs = []
            for i, k in enumerate(ev["motion"]):
                t = 0.0 if i == 0 else float(k["t"])
                kfs.append(Kf(t, self.rect(k, mw, mh), bool(k.get("smooth"))))
            kfs.sort(key=lambda k: k.t)
            for k in kfs:
                if abs(k.vals[3] - k.vals[2] * mh / mw) > 1:
                    self.warn("event '%s': motion keyframe at %ss changes the aspect ratio; ffmpeg keeps it (VEGAS would stretch)" % (name, fnum(k.t)))
            sizes = set((round(k.vals[2]), round(k.vals[3])) for k in kfs)
            if len(sizes) == 1:
                w, h = sizes.pop()
                if (w, h) != (mw, mh):
                    steps.append("scale=%d:%d:flags=lanczos" % (max(1, w), max(1, h)))
                pw, ph = w, h
                T = "(t-%s)" % fnum(ev["start"])
                out_x, out_y = piecewise(kfs, 0, T), piecewise(kfs, 1, T)
            else:
                steps.append(self.zoompan(kfs, mw, mh))
                pw, ph = W, H
        else:
            fit = ev.get("fit", "letterbox")
            x, y, w, h = self.fit_rect(fit, mw, mh)
            if (round(w), round(h)) != (mw, mh):
                steps.append("scale=%d:%d:flags=lanczos" % (max(1, round(w)), max(1, round(h))))
            out_x, out_y = fnum(round(x)), fnum(round(y))
            pw, ph = round(w), round(h)

        for fx in ev.get("fx", []):
            steps += self.map_fx(fx, name)
        if ev.get("ffmpegFx"):
            steps.append(ev["ffmpegFx"])

        # whip / zoom / flash transitions (built from motion + blur, see prepare_events)
        T = "(t-%s)" % fnum(ev["start"])
        dx = dy = None
        if ev.get("_whipOut") or ev.get("_whipIn"):
            parts_x, parts_y = [], []
            for kind in ("_whipOut", "_whipIn"):
                if not ev.get(kind):
                    continue
                dr, h = ev[kind]
                sx = {"left": -1, "right": 1}.get(dr, 0); sy = {"up": -1, "down": 1}.get(dr, 0)
                if kind == "_whipOut":
                    u = "pow(clip((%s-%s)/%s,0,1),2)" % (T, fnum(L - h), fnum(h))
                    off_ = u
                    steps.append("dblur=angle=%d:radius=%d:enable='gte(t,%s)'" % (0 if sx else 90, int(base_px(W, H) * 0.03), fnum(L - h * 0.8)))
                else:
                    u = "pow(1-clip(%s/%s,0,1),2)" % (T, fnum(h))
                    off_ = "(-%s)" % u
                    steps.append("dblur=angle=%d:radius=%d:enable='lte(t,%s)'" % (0 if sx else 90, int(base_px(W, H) * 0.03), fnum(h * 0.8)))
                if sx:
                    parts_x.append("%d*%d*%s" % (sx, pw if pw >= W else W, off_))
                if sy:
                    parts_y.append("%d*%d*%s" % (sy, ph if ph >= H else H, off_))
            if parts_x:
                out_x = "(%s)+%s" % (out_x, "+".join(parts_x))
            if parts_y:
                out_y = "(%s)+%s" % (out_y, "+".join(parts_y))
            # wrap-around copy one frame away (fills the gap while the shot slides)
            ev["_wrap"] = (self.wrap_offset(ev, "x", max(pw, W)), self.wrap_offset(ev, "y", max(ph, H)))
        if ev.get("_zoomOut") or ev.get("_zoomIn"):
            zo, zi = ev.get("_zoomOut"), ev.get("_zoomIn")
            z = "1"
            if zo:
                z = "1+0.6*pow(clip((in_time-%s)/%s,0,1),2)" % (fnum(L - zo), fnum(zo))
            if zi:
                z = "(%s)*(1+0.6*pow(1-clip(in_time/%s,0,1),2))" % (z, fnum(zi))
            pw2, ph2 = pw + pw % 2, ph + ph % 2
            steps.append("scale=%d:%d,zoompan=z='%s':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=%dx%d:fps=%s,format=rgba" % (
                pw2, ph2, z, pw2, ph2, fnum(fps)))
            if zo:
                steps.append("gblur=sigma=12:enable='gte(t,%s)'" % fnum(L - zo * 0.7))
            if zi:
                steps.append("gblur=sigma=12:enable='lte(t,%s)'" % fnum(zi * 0.7))
        for kind in ("_dipOut", "_dipIn"):
            if ev.get(kind):
                col, h = ev[kind]
                if kind == "_dipOut":
                    steps.append("fade=t=out:st=%s:d=%s:color=%s" % (fnum(max(0, L - h)), fnum(h), col))
                else:
                    steps.append("fade=t=in:st=0:d=%s:color=%s" % (fnum(h), col))

        if ev.get("punches"):
            # 9:16: the crop is already ~2x magnified -> half the punch by default (nametags/HUD text stay readable)
            steps += motion.punch_steps(ev["punches"], pw, ph, fps, ev.get("focus"),
                                        float(ev.get("punchScale", 0.5 if self.vertical else 1.0)))
        if ev.get("shake"):
            out_x, out_y, sh_steps = self.shake(ev, out_x, out_y, pw, ph)
            steps += sh_steps
        fi, fo = float(ev.get("fadeIn", 0)), float(ev.get("fadeOut", 0))
        tr = ev.get("transitionIn")
        if tr and not ev.get("_trDone") and tr.get("plugin", "Dissolve").lower() not in motion.TRANSITIONS and tr.get("plugin", "Dissolve").lower() not in ("dissolve", "whip", "whip pan", "zoom", "flash", "dip", "dip to black", "dip to white"):
            self.warn("event '%s': transition '%s' rendered as a dissolve (Whip, Zoom, Flash, Dip and the motion.py FX transitions glitch, rgb, shake, punch, spin, blur, burn, strobe, zoom-blur are native)" % (name, tr.get("plugin")))
        if ev.get("fadeCurve", "smooth") not in ("linear", "smooth") and (fi or fo):
            self.warn("event '%s': video fadeCurve '%s' rendered linear" % (name, ev["fadeCurve"]))
        if fi > 0:
            steps.append("fade=t=in:st=0:d=%s:alpha=1" % fnum(fi))
        if fo > 0:
            steps.append("fade=t=out:st=%s:d=%s:alpha=1" % (fnum(max(0, L - fo)), fnum(fo)))
        op = float(track.get("opacity", 1))
        if op < 1:
            steps.append("colorchannelmixer=aa=%s" % fnum(op))
        steps.append("setpts=PTS+%s/TB" % fnum(ev["start"]))
        lab = self.label("e")
        first, rest = steps[0], steps[1:]
        self.graph.append(first + ("," + ",".join(rest) if rest else "") + "[%s]" % lab)
        ev["_ox"], ev["_oy"] = out_x, out_y
        return lab

    # -------------------------------------------------------------- velocity, motion blur, HUD, backdrop

    @staticmethod
    def consumed(ev, tau):
        """source seconds played during the first tau timeline seconds of the event (rate / speedRamp)"""
        if ev.get("speedRamp"):
            ks = sorted((float(k["src"]), float(k["rate"])) for k in ev["speedRamp"])

            def rate_at(x):
                if x <= ks[0][0]:
                    return ks[0][1]
                for a, b in zip(ks, ks[1:]):
                    if a[0] <= x <= b[0]:
                        return a[1] + (b[1] - a[1]) * (x - a[0]) / max(1e-9, b[0] - a[0])
                return ks[-1][1]
            s_, g, ds = 0.0, 0.0, 0.002
            while g < tau and s_ < 3600:
                r0, r1 = rate_at(s_), rate_at(s_ + ds)
                g += ds * 0.5 * (1 / r0 + 1 / r1)
                s_ += ds
            return s_
        return tau * float(ev.get("rate", 1))

    def sync_offset(self, ev):
        """sync: {"src": s, "at": t}: source time s (seconds in the file) lands at timeline time t (a kill frame on
        a beat) -> the offset, whatever rate / speedRamp / velocity the event has"""
        sy = ev["sync"]
        tau = float(sy["at"]) - float(ev["start"])
        if not 0 <= tau <= float(ev["length"]) + 1e-6:
            self.warn("event '%s': sync.at %.3f is outside the event" % (self.ev_name(ev), float(sy["at"])))
        off = float(sy["src"]) - self.consumed(ev, tau)
        if off < 0:
            self.warn("event '%s': sync needs offset %.3f < 0 (start the event later or slow the ramp)" % (self.ev_name(ev), off))
        return round(max(0.0, off), 4)

    def unclip(self, ev):
        """an event a segment window cut at its start (_clipCut s): resolve sync with the original start, then
        advance the offset by the source played during the cut part and shift the ramp keys accordingly"""
        cut = float(ev.pop("_clipCut"))
        if ev.get("sync"):
            ev["offset"] = self.sync_offset(dict(ev, start=float(ev["start"]) - cut, length=float(ev["length"]) + cut))
            ev.pop("sync")
        used = self.consumed(ev, cut)
        ev["offset"] = round(float(ev.get("offset", 0)) + used, 4)
        if ev.get("speedRamp"):
            ev["speedRamp"] = [dict(k, src=float(k["src"]) - used) for k in ev["speedRamp"]]

    @staticmethod
    def velocity_ramp(v):
        """velocity edit sugar -> speedRamp. {"hit": s (seconds into the clip), "fast": 2.5, "slow": 1.0,
        "ramp": 0.3 (source seconds of the slow-down), "hold": s at slow speed, "after": rate after the hold}"""
        hit = float(v.get("hit", 1.0)); fast = float(v.get("fast", 1.0)); slow = float(v.get("slow", 0.5))
        rp = float(v.get("ramp", 0.3))
        keys = [{"src": 0, "rate": fast}, {"src": max(0.0, hit - rp), "rate": fast}, {"src": hit, "rate": slow}]
        if v.get("hold") is not None:
            h = hit + float(v["hold"])
            after = float(v.get("after", fast))
            keys += [{"src": h, "rate": slow}, {"src": h + rp, "rate": after}, {"src": h + rp + 600, "rate": after}]
        else:
            keys.append({"src": hit + 600, "rate": slow})
        return keys

    def motion_blur(self, ev, rate, name):
        """motionBlur: N (legacy) or {"frames": 2-5, "strength": 0..1, "when": "fast" | "always", "threshold": 1.5}.
        Frame averaging only where the clip really moves fast (speed-ups of a ramp, rate >= threshold): normal-speed
        60 fps gameplay must stay crisp. Weights are centre-heavy so the current frame dominates."""
        mb = ev["motionBlur"]
        cfg = mb if isinstance(mb, dict) else {"frames": min(3, int(mb))}
        if isinstance(self.render, dict) and self.render.get("motionBlur") is False:
            self.note("render.motionBlur false: motion blur off")
            return ""
        n = max(2, min(5, int(cfg.get("frames", 3))))
        st = max(0.05, min(1.0, float(cfg.get("strength", 0.5))))
        thr = float(cfg.get("threshold", 1.5))
        w = {2: [st, 1], 3: [st, 1, st], 4: [st * 0.5, st, 1, st], 5: [st * 0.5, st, 1, st, st * 0.5]}[n]
        tm = "tmix=frames=%d:weights='%s'" % (n, " ".join(fnum(round(x, 3)) for x in w))
        if cfg.get("when", "fast") == "always":
            return tm
        if ev.get("speedRamp"):
            ks = sorted((float(k["src"]), float(k["rate"])) for k in ev["speedRamp"])

            def rate_at(s_):
                if s_ <= ks[0][0]:
                    return ks[0][1]
                for a, b in zip(ks, ks[1:]):
                    if a[0] <= s_ <= b[0]:
                        return a[1] + (b[1] - a[1]) * (s_ - a[0]) / max(1e-9, b[0] - a[0])
                return ks[-1][1]
            wins, s_, g, ds, open_ = [], 0.0, 0.0, 0.01, None
            while g < ev["length"] + 0.05 and s_ < 3600:
                r = rate_at(s_)
                if r >= thr and open_ is None:
                    open_ = g
                elif r < thr and open_ is not None:
                    wins.append((open_, g)); open_ = None
                g += ds / r; s_ += ds
            if open_ is not None:
                wins.append((open_, g))
            if not wins:
                self.note("event '%s': motionBlur skipped (no part of the ramp is faster than %sx)" % (name, fnum(thr)))
                return ""
            return tm + ":enable='%s'" % "+".join("between(t,%s,%s)" % (fnum(round(a, 3)), fnum(round(b, 3))) for a, b in wins)
        if rate >= thr:
            return tm
        self.warn("event '%s': motionBlur ignored at %sx speed (it would only smear normal-speed footage; "
                  "set \"motionBlur\": {\"when\": \"always\"} to force it)" % (name, fnum(rate)))
        return ""

    HUD_PRESETS = {
        # [x, y, w, h] fractions of a 16:9 source. Game HUDs scale with the game's GUI setting: check one frame
        # (vep.py hud clip.mp4 finds the static region) and pass "region" explicitly when it differs.
        "bottom-center": [0.33, 0.86, 0.34, 0.14],
        "minecraft": [0.34, 0.835, 0.32, 0.165],       # hotbar + hearts/armour/hunger at GUI scale 2, 1080p (measured)
        "minecraft-gui4": [0.30, 0.78, 0.40, 0.22],
    }

    def hud_plan(self, ev, mw, mh):
        """hud: "keep" | "drop" | {"mode", "region": [x,y,w,h] or preset, "center": bool, "y": 0..1, "width": 0..1}.
        drop: crop the source above the HUD (center: also crop the top so the crosshair stays centred);
        keep: same crop for the action + the HUD region as a steady band (never zoomed or shaken)."""
        h = ev.get("hud")
        if not h:
            return None
        if isinstance(h, str):
            h = {"mode": h}
        reg = h.get("region", "minecraft")
        if isinstance(reg, str):
            if reg not in self.HUD_PRESETS:
                raise RuntimeError("hud.region preset '%s' unknown (%s)" % (reg, ", ".join(self.HUD_PRESETS)))
            reg = self.HUD_PRESETS[reg]
        rx, ry, rw, rh = [float(v) for v in reg]
        base = ev.get("crop") or [0, 0, 1, 1]
        top = float(base[1])
        bottom = min(ry, float(base[1]) + float(base[3]))
        if h.get("center"):
            top = max(top, 1 - bottom)
        crop = [float(base[0]), top, float(base[2]), max(0.1, bottom - top)]
        mode = h.get("mode", "keep")
        if mode not in ("keep", "drop"):
            raise RuntimeError("hud.mode must be keep or drop (got %r)" % mode)
        return {"keep": mode == "keep", "crop": crop, "region": [rx, ry, rw, rh], "cfg": h, "src": (mw, mh)}

    def hud_layer(self, ev, hud, src_label, timing, L):
        """the HUD region of the same source, same timing, scaled into a steady band"""
        mw, mh = hud["src"]          # size of the decoded input at the split (a proxy may be smaller than the file)
        rx, ry, rw, rh = hud["region"]
        cw, ch = int(rw * mw) // 2 * 2, int(rh * mh) // 2 * 2
        cfg = hud["cfg"]
        tw = int(self.W * float(cfg.get("width", 0.62 if self.vertical else rw))) // 2 * 2
        th = max(2, int(round(ch * tw / float(cw) / 2)) * 2)
        x = (self.W - tw) // 2
        y = int(float(cfg.get("y", 0.72 if self.vertical else ry + rh / 2)) * self.H - th / 2)
        st = ["[%s]crop=%d:%d:%d:%d" % (src_label, cw, ch, int(rx * mw), int(ry * mh))] + timing + [
            "scale=%d:%d:flags=lanczos" % (tw, th), "format=rgba"]
        fi, fo = float(ev.get("fadeIn", 0)), float(ev.get("fadeOut", 0))
        if fi > 0:
            st.append("fade=t=in:st=0:d=%s:alpha=1" % fnum(fi))
        if fo > 0:
            st.append("fade=t=out:st=%s:d=%s:alpha=1" % (fnum(max(0, L - fo)), fnum(fo)))
        st.append("setpts=PTS+%s/TB" % fnum(ev["start"]))
        lab = self.label("hud")
        self.graph.append(",".join(st) + "[%s]" % lab)
        ev["_hud"] = (lab, x, y)
        self.note("hud keep: %dx%d band at y=%d (steady over the action layer)" % (tw, th, y))

    def accent(self, track, it):
        """item / track accent; "auto" = a colour taken from the footage under the item (dominant saturated hue,
        brightened) so the card matches the shot instead of a default yellow"""
        a = it.get("accent") or track.get("accent", "#FFD400")
        if a != "auto":
            return a
        import colorsys
        t = float(it.get("start", 0)) + 0.1
        for tr in self.job.get("tracks", []):
            if tr.get("type", "video") != "video" or tr.get("mute"):
                continue
            for ev in tr.get("events", []):
                s0, L = float(ev["start"]), float(ev["length"])
                if "file" not in ev or not s0 <= t < s0 + L or self.is_texty(ev):
                    continue
                src = float(ev.get("offset", 0)) + (0 if ev.get("freeze") else (t - s0) * float(ev.get("rate", 1)))
                raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", fnum(round(src, 3)), "-i", self.full(ev["file"]),
                                      "-frames:v", "1", "-vf", "scale=48:27,format=rgb24", "-f", "rawvideo", "-"],
                                     capture_output=True).stdout
                bins = [0.0] * 12
                for i in range(0, len(raw) - 2, 3):
                    h, s_, v = colorsys.rgb_to_hsv(raw[i] / 255.0, raw[i + 1] / 255.0, raw[i + 2] / 255.0)
                    if s_ > 0.3 and v > 0.25:
                        bins[int(h * 12) % 12] += s_ * v
                if sum(bins) < 3:
                    self.note("accent auto: footage at %.1f s is nearly neutral -> white" % t)
                    return "#FFFFFF"
                k = max(range(12), key=lambda j: bins[j])
                r, g, b = colorsys.hsv_to_rgb((k + 0.5) / 12.0, 0.8, 1.0)
                col = "#%02X%02X%02X" % (int(r * 255), int(g * 255), int(b * 255))
                self.note("accent auto at %.1f s -> %s (dominant hue of the footage)" % (t, col))
                return col
        return "#FFFFFF"

    def backdrop_event(self, ev):
        """backdrop: true | "blur" | {"blur": sigma, "dim": 0..1, "zoom": 1.0+, "saturation"}: the same shot filling
        the frame, blurred and darkened behind the event (16:9 inside a 9:16 frame without black bars)."""
        b = ev["backdrop"] if isinstance(ev["backdrop"], dict) else {}
        bg = {k: v for k, v in ev.items() if not k.startswith("_") and k not in (
            "backdrop", "hud", "shake", "transitionIn", "box", "motion", "zoom", "zoomEase", "punch", "name", "fx",
            "ffmpegFx", "motionBlur", "fit", "focus")}
        bg.update(fit="fill", punch=float(b.get("zoom", 1.1)), name="backdrop:" + self.ev_name(ev))
        foc = ev.get("focus")
        bg["focus"] = foc if foc and not isinstance(foc[0], dict) else [0.5, 0.5]
        sw, sh = max(32, self.W // 8) // 2 * 2, max(32, self.H // 8) // 2 * 2
        bg["ffmpegFx"] = "scale=%d:%d,gblur=sigma=%s,scale=%d:%d:flags=bicubic,eq=brightness=%s:saturation=%s" % (
            sw, sh, fnum(float(b.get("blur", 6))), self.W, self.H, fnum(-float(b.get("dim", 0.3)) * 0.5),
            fnum(float(b.get("saturation", 0.85))))
        return bg

    def shake(self, ev, out_x, out_y, pw=0, ph=0):
        """camera shake on impacts: shake = {"hits": [t, ...] (s from the event start), "amp": px, "freq": Hz,
        "decay": 1/s} or a list of {t, amp}. Damped sine offsets on x and y; give the event a punch (1.05+) so the
        frame edges never show."""
        sh = ev["shake"]
        hits = sh if isinstance(sh, list) else [{"t": t, "amp": sh.get("amp", 24)} for t in sh.get("hits", [0])]
        freq = float((sh if isinstance(sh, dict) else {}).get("freq", 18))
        dec = float((sh if isinstance(sh, dict) else {}).get("decay", 9))
        T = "(t-%s)" % fnum(ev["start"])
        tx, ty = [], []
        for h in hits:
            t0, amp = float(h["t"] if isinstance(h, dict) else h), float(h.get("amp", 24) if isinstance(h, dict) else 24)
            u = "(%s-%s)" % (T, fnum(t0))
            env = "gte(%s,0)*%s*exp(-%s*%s)" % (u, fnum(amp), fnum(dec), u)
            tx.append("%s*sin(2*PI*%s*%s)" % (env, fnum(freq), u))
            ty.append("%s*cos(2*PI*%s*%s+1.3)" % (env, fnum(freq * 1.37), u))
        sh_ = ev["shake"]
        amp_max = max([float(h.get("amp", 24)) if isinstance(h, dict) else 24.0 for h in sh_] if isinstance(sh_, list)
                      else [float(sh_.get("amp", 24))])
        margin = min(pw - self.W, ph - self.H) / 2.0 if pw and ph else 0.0   # picture larger than the frame (motion keys)
        if margin < amp_max and pw >= self.W - 1 and ph >= self.H - 1:
            # a frame-sized picture (fill, motion keys, zoompan) has no margin: shake INSIDE the frame with a covering
            # zoom (perspective) instead of moving the picture - edges never show, no warning needed
            hits_ = [{"t": float(h["t"] if isinstance(h, dict) else h),
                      "amp": float(h.get("amp", 24) if isinstance(h, dict) else (sh.get("amp", 24) if isinstance(sh, dict) else 24))}
                     for h in hits]
            return out_x, out_y, motion.shake_steps(hits_, pw, ph, self.fps, freq, dec)
        return "(%s)+%s" % (out_x, "+".join(tx)), "(%s)+%s" % (out_y, "+".join(ty)), []

    def hwaccel_args(self, mw, mh):
        """hardware decoding for big sources (>= 2560 px): render.ffmpeg.hwaccel = auto (default) | cuda | d3d11va |
        videotoolbox | vaapi | none. Frames come back to system memory; unsupported codecs fall back to software."""
        hw = self.ff.get("hwaccel", "auto")
        # "auto": only big sources (>= hwaccelMinSize, default 2560 px); an explicit "cuda" / "d3d11va" ... = every source
        if hw in (None, False, "none") or (hw == "auto" and max(mw, mh) < int(self.ff.get("hwaccelMinSize", 2560))):
            return []
        return ["-hwaccel", hw]

    def wrap_offset(self, ev, axis, size):
        """offset of the wrap-around copy that fills the gap a sliding shot leaves: when the shot leaves
        (whip out, moving left) the gap is on the right (+size); when it arrives (whip in, coming from the
        right) the gap is on the left (-size). An event with both uses the first half for the in-whip."""
        offs = {}
        for kind in ("_whipOut", "_whipIn"):
            if ev.get(kind):
                dr = ev[kind][0]
                sgn = 0
                if axis == "x" and dr in ("left", "right"):
                    sgn = 1 if dr == "left" else -1
                if axis == "y" and dr in ("up", "down"):
                    sgn = 1 if dr == "up" else -1
                offs[kind] = sgn * size * (1 if kind == "_whipOut" else -1)
        if not offs:
            return "0"
        if len(offs) == 1:
            return str(list(offs.values())[0])
        return "if(lt(t-%s,%s),%d,%d)" % (fnum(ev["start"]), fnum(ev["length"] / 2), offs["_whipIn"], offs["_whipOut"])

    def reframe_motion(self, ev, mw, mh):
        """focus [fx,fy] or [{t,x,y}], punch (scale), zoom [z0,z1] -> VEGAS-compatible motion keyframes."""
        W, H = float(self.W), float(self.H)
        fit = ev.get("fit", "fill")
        s0 = max(W / mw, H / mh) if fit != "letterbox" else min(W / mw, H / mh)
        punch = float(ev.get("punch", 1.0))
        z = ev.get("zoom") or [1.0, 1.0]
        foc = ev.get("focus") or [0.5, 0.5]
        if isinstance(foc[0], dict):
            fk = sorted([(float(k.get("t", 0)), float(k.get("x", 0.5)), float(k.get("y", 0.5))) for k in foc])
        else:
            fk = [(0.0, float(foc[0]), float(foc[1]))]
        L = ev["length"]
        times = sorted(set([0.0, L] + [t for t, _, _ in fk if 0 < t < L]))

        def focus_at(t):
            if t <= fk[0][0]:
                return fk[0][1:]
            for a, b in zip(fk, fk[1:]):
                if a[0] <= t <= b[0]:
                    u = (t - a[0]) / max(1e-6, b[0] - a[0])
                    u = u * u * (3 - 2 * u)
                    return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u
            return fk[-1][1:]
        out = []
        for t in times:
            zz = float(z[0]) + (float(z[1]) - float(z[0])) * (t / L if L else 0)
            s = s0 * punch * zz
            w, h = mw * s, mh * s
            fx, fy = focus_at(t)
            x = W / 2 - fx * w
            y = H / 2 - fy * h
            x = min(0.0, max(W - w, x)) if w >= W else (W - w) / 2
            y = min(0.0, max(H - h, y)) if h >= H else (H - h) / 2
            out.append({"t": t, "x": round(x, 2), "y": round(y, 2), "w": round(w, 2), "h": round(h, 2),
                        "smooth": bool(ev.get("zoomEase", len(fk) > 1))})
        return out

    def speed_ramp(self, ev):
        """speedRamp [{src, rate}] (src = seconds into the clip after offset) -> (setpts expression of T, source seconds needed).
        Output time g(s) = integral of 1/rate; rate interpolated linearly between keys, constant outside."""
        ks = sorted((float(k["src"]), float(k["rate"])) for k in ev["speedRamp"])

        def rate_at(s):
            if s <= ks[0][0]:
                return ks[0][1]
            for a, b in zip(ks, ks[1:]):
                if a[0] <= s <= b[0]:
                    return a[1] + (b[1] - a[1]) * (s - a[0]) / max(1e-9, b[0] - a[0])
            return ks[-1][1]
        L = ev["length"]
        pts, s, g, ds = [(0.0, 0.0)], 0.0, 0.0, 0.02
        while g < L + 0.1 and s < 3600:
            r0, r1 = rate_at(s), rate_at(s + ds)
            g += ds * 0.5 * (1 / r0 + 1 / r1)
            s += ds
            pts.append((s, g))
        # thin the samples: keep points where the slope changes
        keep = [pts[0]]
        for i in range(1, len(pts) - 1):
            if abs(rate_at(pts[i][0]) - rate_at(keep[-1][0])) > 0.02 or pts[i][0] - keep[-1][0] > 2.0:
                keep.append(pts[i])
        keep.append(pts[-1])
        kfs = [Kf(a, [b], False) for a, b in keep]
        return piecewise(kfs, 0, "T"), s

    def stabilize(self, ev, path, off, need):
        o = ev["stabilize"] if isinstance(ev["stabilize"], dict) else {}
        i = len(self.prepasses)
        trf = "stab%d.trf" % i
        cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-y"]
        if off > 0:
            cmd += ["-ss", fnum(off)]
        cmd += ["-t", fnum(need + 2 / self.fps), "-i", path, "-vf",
                "vidstabdetect=shakiness=%d:accuracy=15:result=%s" % (int(o.get("shakiness", 6)), trf), "-f", "null", "-"]
        self.prepasses.append(cmd)
        self.note("stabilize: vid.stab two-pass on '%s' (smoothing %s)" % (os.path.basename(path), o.get("smoothing", 15)))
        return "vidstabtransform=input=%s:smoothing=%d:optzoom=1:zoomspeed=0.25:interpol=bicubic,unsharp=5:5:0.5" % (trf, int(o.get("smoothing", 15)))

    def light_leak(self, ev, L):
        """procedural light leak: warm radial gradients interleaved with black, crushed so only a few hot spots
        remain, blurred and drifting. Meant for a blend:screen track at 40-80 % opacity."""
        import random
        p = ev.get("params") or {}
        rnd = random.Random(int(p.get("seed", 7)))
        W, H = self.W, self.H
        sw, sh = max(64, W // 8) // 2 * 2, max(64, H // 8) // 2 * 2   # render small, blur, upscale: cheap + soft
        sp = float(p.get("speed", 0.015)) * 40                       # drift speed (rad/s)
        k = float(p.get("intensity", 1.0))
        blobs = []
        for i in range(int(p.get("blobs", 3))):
            edge = rnd.choice([0.0, 1.0])                             # leaks come in from a frame edge
            ax, bx = (edge * 1.1 - 0.05), rnd.uniform(0.08, 0.25) * (1 if edge == 0 else -1)
            ay, by = rnd.uniform(0.15, 0.85), rnd.uniform(0.05, 0.2)
            r = rnd.uniform(0.13, 0.24) * sw
            ph, ph2 = rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)
            blobs.append("exp(-(pow(X-W*(%.3f+%.3f*sin(%.3f*T+%.2f)),2)+pow(Y-H*(%.3f+%.3f*cos(%.3f*T+%.2f)),2))/%.1f)" % (
                ax, bx, sp, ph, ay, by, sp * 0.7, ph2, r * r))
        I = "pow(%s,1.4)*%s" % ("+".join(blobs), fnum(k))
        if ev.get("_genOffset"):     # a segment window cut this event: continue its motion instead of restarting it
            I = I.replace("T", "(T+%s)" % fnum(float(ev["_genOffset"])))
        warm = p.get("tint", [1.0, 0.58, 0.22])   # r, g, b response: warm orange by default
        geq = "geq=r='255*min(1,%s*%s)':g='255*min(1,%s*pow(%s,1.25))':b='255*min(1,%s*pow(%s,1.6))'" % (
            fnum(warm[0]), I, fnum(warm[1]), I, fnum(warm[2]), I)
        return ("color=c=black:s=%dx%d:r=%s:d=%s,format=rgb24,%s,gblur=sigma=%s,scale=%d:%d:flags=bicubic,format=rgba" % (
            sw, sh, fnum(self.fps), fnum(L), geq, fnum(max(2, sw / 40)), W, H))

    def drawtext(self, ev, name):
        i = self.n
        txt = os.path.join(self.tmp, "t%d.txt" % i)
        with open(txt, "w", encoding="utf-8", newline="\n") as f:
            f.write(ev["text"])
        fam = ev.get("font", "Arial")
        bold = bool(ev.get("bold", False))
        font, got_bold = find_font(fam, bold)
        if not font:
            self.warn("event '%s': font '%s' not found, using a bundled font" % (name, fam))
            font, got_bold = find_font("Poppins", bold)
        if bold and not got_bold:
            self.warn("event '%s': no bold file for '%s', regular used" % (name, fam))
        ext = os.path.splitext(font)[1]
        shutil.copyfile(font, os.path.join(self.tmp, "f%d%s" % (i, ext)))
        rgb, a = parse_color(ev.get("textColor", "#FFFFFF"))
        size = float(ev.get("size", 64))
        W, H = self.W, self.H
        lines = ev["text"].split("\n")
        # estimated box (no font metrics in the stdlib): width ~0.55 em per char, line height 1.2 em
        est_w = max(len(l) for l in lines) * size * (0.58 if bold else 0.54)
        est_h = len(lines) * size * 1.2
        extra = ""
        plate = ev.get("plate")
        pad = 0
        if plate:
            pl = plate if isinstance(plate, dict) else {}
            pad = int(pl.get("pad", round(size * 0.45)))
            extra += ":box=1:boxcolor=%s:boxborderw=%d" % (ff_color(pl.get("color", "#000000B3")), pad)
        if ev.get("outline"):
            extra += ":borderw=%s:bordercolor=0x000000" % fnum(float(ev["outline"]))
        if ev.get("shadow"):
            extra += ":shadowx=%s:shadowy=%s:shadowcolor=0x000000@0.55" % (fnum(float(ev["shadow"])), fnum(float(ev["shadow"])))
        if ev.get("lineSpacing"):
            extra += ":line_spacing=%s" % fnum(float(ev["lineSpacing"]))
        anchor = ev.get("anchor")
        plat = ev.get("safe", "universal" if self.vertical else "title")
        st, sb, sl, sr = safezones.margins(W, H, plat)
        if anchor:
            m = float(ev.get("margin", 0))
            ya = {"top": "%s" % fnum(st + m + pad), "upper-third": "h*0.30-text_h/2", "center": "(h-text_h)/2",
                  "lower-third": "h*0.70-text_h/2", "bottom": "h-%s-text_h" % fnum(sb + m + pad)}[anchor]
            if self.vertical and anchor == "lower-third":
                ya = "min(h*0.62-text_h/2,h-%s-text_h)" % fnum(sb + pad)  # lower third must stay above the UI zone
            align = ev.get("align", "center")
            xa = {"center": "(w-text_w)/2", "left": fnum(sl + pad + m), "right": "w-text_w-%s" % fnum(sr + pad + m)}[align]
            yc = {"top": st + m + pad + est_h / 2, "upper-third": H * 0.3, "center": H / 2, "lower-third": H * 0.7,
                  "bottom": H - sb - m - pad - est_h / 2}[anchor]
            xc = {"center": W / 2, "left": sl + pad + est_w / 2, "right": W - sr - pad - est_w / 2}[align]
        else:
            lx, ly = (ev.get("location") or [0.5, 0.5])[:2]
            xa, ya = "w*%s-text_w/2" % fnum(lx), "h*%s-text_h/2" % fnum(ly)
            xc, yc = W * lx, H * ly
        box = (xc - est_w / 2 - pad, yc - est_h / 2 - pad, xc + est_w / 2 + pad, yc + est_h / 2 + pad)
        x0, y0, sw, sh = safezones.rect(W, H, plat)
        if box[0] < x0 - 2 or box[1] < y0 - 2 or box[2] > x0 + sw + 2 or box[3] > y0 + sh + 2:
            self.warn("event '%s': text box ~(%d,%d)-(%d,%d) invades the '%s' safe zone (%d,%d)-(%d,%d); use \"anchor\" "
                      "or a smaller size" % (name[:30], box[0], box[1], box[2], box[3], plat, x0, y0, x0 + sw, y0 + sh))
        if not plate and not ev.get("outline") and not ev.get("shadow") and ev.get("color") is None:
            self.note("event '%s': text without plate/outline/shadow; check contrast on bright footage" % name[:30])
        self.text_boxes.append((ev["start"], ev["start"] + ev["length"], box[0], box[1], box[2], box[3], "text:" + name[:20]))
        return ("drawtext=fontfile=f%d%s:textfile=t%d.txt:fontsize=%s:fontcolor=0x%s@%s:text_align=C:"
                "x='%s':y='%s'%s" % (i, ext, i, fnum(size), rgb, fnum(round(a, 4)), xa, ya, extra))

    def map_fx(self, fx, name):
        p = fx.get("plugin", "")
        table = {
            "Gaussian Blur": "gblur=sigma=8",
            "Black and White": "hue=s=0",
            "Sepia": "colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131",
            "Invert": "negate",
            "Sharpen": "unsharp=5:5:0.8",
            "Unsharp Mask": "unsharp=5:5:1.0",
            "Vignette": "vignette",
            "Film Grain": "format=yuv444p,noise=c0s=8:c0f=t+u,format=rgba",
        }
        if fx.get("ffmpeg"):
            return [fx["ffmpeg"]]
        if p in table:
            if fx.get("params") or fx.get("preset"):
                self.warn("event '%s': fx '%s' mapped to '%s'; its params/preset are not translated" % (name, p, table[p]))
            return [table[p]]
        self.warn("event '%s': video FX '%s' has no ffmpeg mapping; skipped (add \"ffmpeg\": \"<filter>\" to the fx item or use ffmpegFx)" % (name, p))
        return []

    def rect(self, k, mw, mh):
        if "scale" in k:
            s = float(k["scale"]); w, h = mw * s, mh * s
            cx = float(k.get("cx", self.W / 2.0)); cy = float(k.get("cy", self.H / 2.0))
            return [cx - w / 2, cy - h / 2, w, h]
        w = float(k.get("w", mw))
        h = float(k["h"]) if "h" in k else w * mh / mw
        return [float(k.get("x", 0)), float(k.get("y", 0)), w, h]

    def fit_rect(self, fit, mw, mh):
        W, H = float(self.W), float(self.H)
        if isinstance(fit, dict):
            return self.rect(fit, mw, mh)
        if fit == "stretch":
            return [0, 0, W, H]
        s = max(W / mw, H / mh) if fit == "fill" else min(W / mw, H / mh)
        w, h = mw * s, mh * s
        return [(W - w) / 2, (H - h) / 2, w, h]

    def zoompan(self, kfs, mw, mh):
        """Animated size: VEGAS-style source-space crop (bounds) on a transparent padded canvas, via zoompan."""
        W, H = float(self.W), float(self.H)
        os_ = max(1, int(self.ff.get("zoompanOversample", 1)))
        b = []
        for k in kfs:
            x, y, w, h = k.vals
            l = -x * mw / w; t = -y * mh / h
            b.append(Kf(k.t, [l, t, l + W * mw / w, t + H * mh / h], k.smooth))
        minL = math.floor(min([0.0] + [k.vals[0] for k in b]))
        minT = math.floor(min([0.0] + [k.vals[1] for k in b]))
        maxR = math.ceil(max([float(mw)] + [k.vals[2] for k in b]))
        maxB = math.ceil(max([float(mh)] + [k.vals[3] for k in b]))
        Pw, Ph = maxR - minL, maxB - minT
        if Pw / Ph < W / H:
            Pw = int(math.ceil(Ph * W / H))
        else:
            Ph = int(math.ceil(Pw * H / W))
        Pw += Pw % 2; Ph += Ph % 2
        T = "(on/%s)" % fnum(self.fps)
        L, Tt, R = piecewise(b, 0, T), piecewise(b, 1, T), piecewise(b, 2, T)
        z = "%s/((%s)-(%s))" % (fnum(Pw), R, L)
        s = "pad=%d:%d:%d:%d:color=black@0" % (Pw, Ph, -minL, -minT)
        if os_ > 1:
            s += ",scale=%d:%d:flags=lanczos" % (Pw * os_, Ph * os_)
        s += ",zoompan=z='%s':x='((%s)-(%s))*%d':y='((%s)-(%s))*%d':d=1:s=%dx%d:fps=%s" % (
            z, L, fnum(minL), os_, Tt, fnum(minT), os_, self.W, self.H, fnum(self.fps))
        s += ",format=rgba"
        self.note("animated Pan/Crop size rendered with zoompan (integer positions; raise render.ffmpeg.zoompanOversample to 2-4 if a slow zoom shimmers)")
        return s

    # -------------------------------------------------------------- audio

    def db_envelope_expr(self, pts):
        """[{t, db}] (timeline seconds) -> volume expression (linear gain) of t"""
        kfs = [Kf(float(p["t"]), [float(p.get("db", 0))], p.get("curve", "linear") == "smooth") for p in sorted(pts, key=lambda p: float(p["t"]))]
        return "pow(10,(%s)/20)" % piecewise(kfs, 0, "t")

    def duck_points(self, track):
        d = track.get("duck")
        if not d:
            return []
        regs = []
        if d.get("words"):
            import captions as C
            ws = C.load_words(self.full(d["words"]))
            off = float(d.get("offset", 0))
            keep = d.get("keep")
            if keep:
                if isinstance(keep, str):
                    keep = json.load(open(self.full(keep), encoding="utf-8"))["keep"]
                ws = C.remap_words(ws, [tuple(k) for k in keep])
            regs = [(w["s"] + off, w["e"] + off) for w in ws]
        else:
            for t in self.job.get("tracks", []):
                if t.get("name") == d.get("under"):
                    regs += [(float(e["start"]), float(e["start"]) + float(e["length"])) for e in t.get("events", [])]
        if not regs:
            self.warn("duck on '%s': no speech regions found" % track.get("name"))
            return []
        regs.sort()
        gap, att, rel, low = float(d.get("mergeGap", 1.0)), float(d.get("attack", 0.15)), float(d.get("release", 0.5)), float(d.get("db", -12))
        m = []
        for a, b in regs:
            if m and a - m[-1][1] < gap:
                m[-1][1] = max(m[-1][1], b)
            else:
                m.append([a, b])
        pts = [{"t": 0, "db": 0}]
        for a, b in m:
            pts += [{"t": max(0, a - att), "db": 0, "curve": "smooth"}, {"t": max(0, a - att) + att, "db": low},
                    {"t": b, "db": low, "curve": "smooth"}, {"t": b + rel, "db": 0}]
        clean = []
        for p in pts:  # strictly increasing times
            if clean and p["t"] <= clean[-1]["t"]:
                p = dict(p, t=clean[-1]["t"] + 0.001)
            clean.append(p)
        self.note("duck '%s': %d speech regions, %s dB" % (track.get("name"), len(m), fnum(low)))
        return clean

    def audio(self, total, r_start, r_len):
        sr = self.sr
        labels = []
        sil = self.label("sil")
        self.graph.append("anullsrc=r=%d:cl=stereo,atrim=duration=%s[%s]" % (sr, fnum(total), sil))
        labels.append(sil)
        for track in self.job.get("tracks", []):
            if track.get("type", "video") != "audio":
                continue
            if track.get("mute"):
                self.note("muted audio track skipped: " + track.get("name", "?"))
                continue
            tdb = float(track.get("volumeDb", 0))
            env = []
            if track.get("volumeEnvelope"):
                env.append(self.db_envelope_expr(track["volumeEnvelope"]))
            dp = self.duck_points(track)
            if dp:
                env.append(self.db_envelope_expr(dp))
            chain = ""
            v = track.get("voice")
            if v:
                chain = VOICE_CHAINS["normal" if v is True else v]
            if track.get("ffmpegAf"):   # raw audio filter chain for the whole track (ffmpeg only)
                chain = (chain + "," if chain else "") + track["ffmpegAf"]
            dn = track.get("denoise")
            if dn:
                if isinstance(dn, str) and dn.startswith("arnndn:"):
                    shutil.copyfile(self.full(dn.split(":", 1)[1]), self.tmpfile("rnn.rnnn"))
                    chain = "arnndn=m=rnn.rnnn" + ("," + chain if chain else "")
                elif not v:
                    chain = "afftdn=nf=%s:nt=w" % fnum(float(dn) if not isinstance(dn, (bool, str)) else -25)
            for ev in self.prepare_events(track, video=False):
                name = ev.get("name") or ev.get("file") or ev.get("sfx", "audio")
                for k in ev:
                    if k not in ("file", "start", "length", "offset", "fadeIn", "fadeOut", "fadeCurve", "name", "gainDb",
                                 "loop", "stream", "rate", "transitionIn", "_xfade", "sfx", "keepPitch", "notes", "byFormat", "only"):
                        self.warn("audio event '%s': key '%s' ignored" % (name, k))
                if ev.get("sfx"):
                    import sfx as S
                    key_ = (ev["sfx"], round(float(ev.get("length") or 0), 3))
                    cache = self.__dict__.setdefault("_sfx_cache", {})
                    if key_ not in cache:        # 40 typewriter clicks = one synthesis
                        cache[key_] = self.tmpfile("sfx%d.wav" % self.n)
                        S.make(ev["sfx"], cache[key_], ev.get("length"))
                    path = cache[key_]
                    ev.setdefault("loop", False)
                    if "gainDb" not in ev and ev["sfx"] in S.DEFAULT_GAIN and ev["sfx"] not in (
                            "whoosh", "swish", "riser", "impact", "hit", "downer", "drone", "boom"):
                        ev["gainDb"] = S.DEFAULT_GAIN[ev["sfx"]]   # newer kinds: a sane level under the music
                else:
                    path = self.full(ev["file"])
                if not os.path.exists(path):
                    raise FileNotFoundError(path)
                L, rate = ev["length"], float(ev.get("rate", 1))
                a = []
                if ev.get("loop", True):
                    a += ["-stream_loop", "-1"]
                if float(ev.get("offset", 0)) > 0:
                    a += ["-ss", fnum(float(ev["offset"]))]
                a += ["-t", fnum(L * rate + 0.05), "-i", path]
                idx = self.add_input(a)
                st = ["[%d:a:%d]asetpts=PTS-STARTPTS,aresample=%d,aformat=sample_fmts=fltp:channel_layouts=stereo" % (idx, int(ev.get("stream", 0)), sr)]
                if chain:
                    st.append(chain)
                if abs(rate - 1) > 1e-9:
                    if ev.get("keepPitch", True):
                        r, parts = rate, []
                        while r > 2.0:
                            parts.append(2.0); r /= 2.0
                        while r < 0.5:
                            parts.append(0.5); r /= 0.5
                        parts.append(r)
                        st += ["atempo=%s" % fnum(p) for p in parts]
                        self.note("audio rate uses atempo (pitch preserved); VEGAS keeps pitch only with keepPitch (PitchLock)")
                    else:
                        st.append("asetrate=%d,aresample=%d" % (int(sr * rate), sr))
                st.append("atrim=duration=%s" % fnum(L))
                curve = AFADE_CURVE.get(ev.get("fadeCurve", "smooth"), "hsin")
                fi, fo = float(ev.get("fadeIn", 0)), float(ev.get("fadeOut", 0))
                if fi > 0:
                    st.append("afade=t=in:st=0:d=%s:curve=%s" % (fnum(fi), curve))
                if fo > 0:
                    st.append("afade=t=out:st=%s:d=%s:curve=%s" % (fnum(max(0, L - fo)), fnum(fo), curve))
                gain = tdb + float(ev.get("gainDb", 0))
                if abs(gain) > 1e-9:
                    st.append("volume=%sdB" % fnum(gain))
                if ev["start"] > 0:
                    st.append("adelay=delays=%d:all=1" % int(round(ev["start"] * 1000)))
                for e in env:   # envelopes are in timeline time: applied after the delay
                    st.append("volume='%s':eval=frame" % e)
                lab = self.label("a")
                self.graph.append(",".join(st) + "[%s]" % lab)
                labels.append(lab)
        mix = "".join("[%s]" % l for l in labels)
        tail = "atrim=duration=%s" % fnum(total)
        if r_start > 0 or r_len < total:
            tail += ",atrim=start=%s:duration=%s,asetpts=PTS-STARTPTS" % (fnum(r_start), fnum(r_len))
        self.graph.append("%samix=inputs=%d:normalize=0:duration=longest,%s[aout]" % (mix, len(labels), tail))

    # -------------------------------------------------------------- encode

    def encoder(self):
        if self.quality_level() == "master":
            return "prores_ks"
        e = self.args.encoder or self.ff.get("encoder")
        gpu = (self.render.get("gpu") if isinstance(self.render, dict) else None)
        if gpu is None:
            gpu = os.environ.get("VEP_GPU")
        if not e:
            lv = self.quality_level()
            # drafts / previews: hardware encoder by default (the CPU stays free for the filter graph); deliveries keep
            # x264 unless render.gpu true / VEP_GPU=1 (NVENC p7 is close, x264 slow is still cleaner on dark gradients)
            fast = self.args.draft or lv in ("draft",)
            if str(gpu).lower() in ("1", "true", "yes") or gpu is True or (fast and str(gpu).lower() not in ("0", "false", "no")):
                e = "auto"
            else:
                e = "libx264"
        if e in ("auto", "auto-hevc", "auto-av1"):
            e = gpu_encoder({"auto": "h264", "auto-hevc": "hevc", "auto-av1": "av1"}[e])
            if not getattr(self, "_gpu_noted", False) and e.endswith(("_nvenc", "_qsv", "_amf", "_videotoolbox")):
                self._gpu_noted = True
                self.note("hardware encoder %s: check banding / blocking in dark gradients and fine HUD text in the QC "
                          "1:1 crops before delivering" % e)
        return e

    def command(self, out_file, duration):
        enc = self.encoder()
        cmd = ["ffmpeg", "-hide_banner", "-y", "-v", "error", "-stats", "-filter_complex_threads", str(self.filter_threads),
               "-filter_threads", str(self.filter_threads)]
        for a in self.inputs:
            cmd += a
        script = os.path.join(self.tmp, "graph.txt")
        with open(script, "w", encoding="utf-8", newline="\n") as f:
            f.write(";\n".join(self.graph))
        cmd += ["-/filter_complex", script, "-map", "[vout]"]
        ext = os.path.splitext(out_file)[1].lower()
        if not self.args.no_audio:
            cmd += ["-map", "[aout]"]
        t = self.render.get("template") if isinstance(self.render, dict) else None
        kbps = float(t.get("videoKbps", 0)) if isinstance(t, dict) else 0
        maxk = float(t.get("maxKbps", 0)) if isinstance(t, dict) else 0
        crf = self.ff.get("crf")
        rr = self.render if isinstance(self.render, dict) else {}
        if self.ff.get("youtubeBitrate") and not kbps:
            oW, oH, ofps = self.output_format()
            kbps = float(self.ff.get("videoKbps") or self.upload_kbps(oW, oH, ofps))
            maxk = kbps * 1.5
            crf = None
            self.note("upload bitrate %d kbps VBR (YouTube recommended table, upper half)" % kbps)
        preset = self.ff.get("preset")
        lv = self.quality_level()
        self.qkbps = 0
        if lv:
            oW, oH, ofps = self.output_format()
            if lv == "master":
                cmd += ["-c:v", "prores_ks", "-profile:v", "4444" if self.ff.get("alpha") else "3", "-vendor", "apl0"]
            else:
                self.qkbps = quality.target_kbps(oW, oH, ofps, lv)
                ten = bool(self.ff.get("tenBit") or rr.get("tenBit"))
                cmd += quality.encoder_args(enc, lv, self.qkbps, ten)
            self.note("quality '%s': %s at %dx%d@%s%s" % (lv, enc, oW, oH, fnum(round(ofps, 3)),
                                                         (", target %d kbps" % self.qkbps) if self.qkbps else ""))
        else:
            cmd += ["-c:v", enc]
        if lv:
            pass
        elif self.args.draft:
            if enc in ("libx264", "libx265"):
                cmd += ["-preset", "ultrafast", "-crf", "28"]
            elif "nvenc" in enc:
                cmd += ["-preset", "p1", "-cq", "30"]
        elif enc in ("libx264", "libx265"):
            cmd += ["-preset", preset or "slow"]
            if kbps and crf is None:
                cmd += ["-b:v", "%dk" % kbps, "-maxrate", "%dk" % (maxk or kbps * 1.5), "-bufsize", "%dk" % (2 * (maxk or kbps * 1.5))]
            else:
                cmd += ["-crf", str(crf if crf is not None else (18 if enc == "libx264" else 20))]
            if enc == "libx264":
                cmd += ["-profile:v", "high"]
            else:
                cmd += ["-tag:v", "hvc1"]
        elif "nvenc" in enc or "_amf" in enc or "_qsv" in enc or "videotoolbox" in enc or "vaapi" in enc:
            if "nvenc" in enc:
                cmd += ["-preset", preset or ("p7" if rr.get("upscale") else "p5"), "-tune", "hq", "-rc", "vbr",
                        "-spatial-aq", "1", "-temporal-aq", "1", "-rc-lookahead", "32"]
            if kbps and crf is None:
                cmd += ["-b:v", "%dk" % kbps, "-maxrate", "%dk" % (maxk or kbps * 1.5), "-bufsize", "%dk" % (2 * (maxk or kbps * 1.5))]
            elif "nvenc" in enc:
                cmd += ["-cq", str(self.ff.get("cq", 19)), "-b:v", "0"]
            elif "videotoolbox" in enc:
                cmd += ["-q:v", str(self.ff.get("q", 65))]
            if enc.startswith("hevc"):
                cmd += ["-tag:v", "hvc1"]
        elif enc == "prores_ks":
            cmd += ["-profile:v", str(self.ff.get("profile", "4444" if self.ff.get("alpha") else "hq")), "-vendor", "apl0"]
        elif enc == "libvpx-vp9":
            cmd += ["-b:v", "%dk" % kbps if kbps else "0", "-crf", str(crf if crf is not None else 30), "-row-mt", "1"]
        pix = self.ff.get("pixFmt") or self.default_pixfmt(bool(self.ff.get("alpha")))
        cmd += ["-pix_fmt", pix]
        if pix.startswith("yuv"):
            cmd += ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
        if not self.args.no_audio:
            acodec = self.ff.get("audioCodec") or ("libopus" if ext == ".webm" else ("pcm_s24le" if ext == ".mov" and enc == "prores_ks" else "aac"))
            cmd += ["-c:a", acodec, "-ar", str(self.sr)]
            if acodec in ("aac", "libopus", "libmp3lame"):
                cmd += ["-b:a", "%dk" % int(self.ff.get("audioKbps", 256 if acodec == "aac" else 160))]
        if ext in (".mp4", ".mov", ".m4v"):
            cmd += ["-movflags", "+faststart"]
        meta = self.chapters()
        if meta:
            cmd_inputs_end = cmd.index("-/filter_complex")
            cmd[cmd_inputs_end:cmd_inputs_end] = ["-f", "ffmetadata", "-i", meta]
            cmd += ["-map_chapters", str(len(self.inputs))]
        cmd += [str(x) for x in self.ff.get("extra", [])]
        if enc in ("libx264", "libx265", "libsvtav1", "libvpx-vp9") and "-threads" not in [str(x) for x in self.ff.get("extra", [])]:
            cmd += ["-threads", str(self.max_threads)]          # encoder threads capped (render.ffmpeg.maxThreads)
        cmd += ["-t", fnum(duration), out_file]
        return cmd

    def chapters(self):
        r = self.render if isinstance(self.render, dict) else {}
        mk = sorted(self.job.get("markers", []), key=lambda m: float(m["t"]))
        if not mk:
            return None
        if not r.get("includeMarkers"):
            self.note("markers not written (set render.includeMarkers true to get them as MP4 chapters)")
            return None
        path = os.path.join(self.tmp, "chapters.txt")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(";FFMETADATA1\n")
            for i, m in enumerate(mk):
                st = int(float(m["t"]) * 1000)
                en = int(float(mk[i + 1]["t"]) * 1000) if i + 1 < len(mk) else int(self.total * 1000)
                title = str(m.get("label", "")).replace("=", "\\=").replace(";", "\\;").replace("#", "\\#")
                f.write("[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%s\n" % (st, en, title))
        return path


def base_px(W, H):
    return min(W, H)


def summarize(path):
    pr = probe(path)
    out = {"duration": float(pr["format"].get("duration", 0)), "sizeBytes": int(pr["format"].get("size", 0)), "streams": []}
    for s in pr["streams"]:
        d = {"type": s.get("codec_type"), "codec": s.get("codec_name")}
        if s.get("codec_type") == "video":
            d.update(width=s.get("width"), height=s.get("height"), fps=s.get("r_frame_rate"), pix_fmt=s.get("pix_fmt"),
                     color=[s.get("color_space"), s.get("color_range")])
        elif s.get("codec_type") == "audio":
            d.update(sample_rate=s.get("sample_rate"), channels=s.get("channels"))
        out["streams"].append(d)
    return out


def normalize_loudness(path, I=-14.0, TP=-1.0, LRA=11.0, kbps=256):
    """two-pass loudnorm (linear when possible) in place; video stream copied."""
    import loudnorm as LN
    tmp = os.path.splitext(path)[0] + ".loudnorm" + os.path.splitext(path)[1]
    res = LN.normalize(path, tmp, I, TP, LRA, "aac", kbps)
    os.replace(tmp, path)
    return res


# ------------------------------------------------------------------ memory: estimate, free RAM, segmented render

def free_ram():
    """available physical memory in bytes (Windows, Linux, macOS best effort) or None"""
    try:
        if os.name == "nt":
            import ctypes

            class MS(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong),
                            ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong),
                            ("ullAvailPageFile", ctypes.c_ulonglong), ("ullTotalVirtual", ctypes.c_ulonglong),
                            ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            m = MS()
            m.dwLength = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return int(m.ullAvailPhys)
        if os.path.exists("/proc/meminfo"):
            for line in open("/proc/meminfo"):
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) * 1024
        if platform.system() == "Darwin":
            out = subprocess.run(["vm_stat"], capture_output=True, text=True).stdout
            pg = 4096
            m = re.search(r"page size of (\d+)", out)
            if m:
                pg = int(m.group(1))
            free = sum(int(re.search(r"Pages %s:\s+(\d+)" % k, out).group(1)) for k in ("free", "inactive"))
            return free * pg
    except Exception:
        return None
    return None


def run_measured(cmd, cwd):
    """-> (returncode, stderr, peak_bytes or None, seconds)"""
    t0 = time.time()
    p = subprocess.Popen(cmd, cwd=cwd, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    err = p.communicate()[1]
    peak = None
    try:
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes

            class PMC(ctypes.Structure):
                _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                            ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                            ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]
            c = PMC()
            c.cb = ctypes.sizeof(PMC)
            if ctypes.windll.psapi.GetProcessMemoryInfo(wintypes.HANDLE(int(p._handle)), ctypes.byref(c), c.cb):
                peak = int(c.PeakWorkingSetSize)
        else:
            import resource
            m = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
            peak = int(m if platform.system() == "Darwin" else m * 1024)
    except Exception:
        peak = None
    return p.returncode, err, peak, round(time.time() - t0, 1)


def memory_limit(r, args):
    """bytes the render may use: --max-ram / render.maxRamGB, else by render.memory (auto|low|high).
    auto = 50 % of the free RAM, never leaving less than VEP_MIN_FREE_GB (default 4) free; low = 2 GB;
    high = free - VEP_MIN_FREE_GB."""
    fr = free_ram()
    keep = float(os.environ.get("VEP_MIN_FREE_GB", r.get("minFreeGB", 4))) * 1e9
    if getattr(args, "max_ram", None):
        return float(args.max_ram) * 1e9, fr
    if r.get("maxRamGB"):
        return float(r["maxRamGB"]) * 1e9, fr
    mode = r.get("memory", "auto")
    if mode == "low":
        return 2e9, fr
    if not fr:
        return 4e9, fr
    if mode == "high":
        return max(1.5e9, fr - keep), fr
    return max(1.5e9, min(0.5 * fr, fr - keep)), fr


def estimate_ram(b):
    """rough peak RAM of one ffmpeg run, bytes: decoder frame buffers per input + RGBA frames queued in the graph"""
    dec = sum((b.dec_threads + 6) * px * 1.5 for px in b.src_pixels)
    graph = b.W * b.H * 4 * (len(b.inputs) * 3 + 24)
    g = ";".join(b.graph)
    # optical-flow interpolation keeps several frames + motion-vector planes per instance (measured: 60 fps
    # 1080p windows with 4-5 mci instances peaked at 7-8 GB, i.e. ~1.4 GB each); motion blur (tmix) keeps N frames
    mci = g.count("mi_mode=mci") * b.W * b.H * 700
    tmix = sum(int(n) for n in re.findall(r"tmix=frames=(\d+)", g)) * b.W * b.H * 4
    try:   # the encoder at the OUTPUT size (lookahead + frame threads; a 4K upscale of a 1080p edit adds ~1.5 GB)
        oW, oH, _ = b.output_format()
    except Exception:
        oW, oH = b.W, b.H
    # measured: a 1080p edit upscaled to 2160p peaked at 6.9 GB where ~4 GB was estimated -> encoder lookahead/threads
    # at the output size count for ~200 frames; every split branch (effects, HUD, backdrop) queues a few frames more
    enc = oW * oH * 1.5 * (200 if oW * oH > b.W * b.H * 1.5 else 120)
    splits = (g.count("split") + g.count("maskedmerge")) * b.W * b.H * 4 * 6
    return int(dec + graph + mci + tmix + enc + splits + 350e6)


SPECIAL_TR = ("whip", "whip pan", "zoom", "flash", "dip", "dip to black", "dip to white")


def choose_windows(job, total, max_len):
    """time windows cut only where no video event, title item or special transition spans the boundary"""
    cands = cut_candidates(job, total)
    wins, t0 = [], 0.0
    while t0 < total - 1e-3:
        ok = [c for c in cands if t0 + 1.0 < c <= t0 + max_len]
        nxt = ok[-1] if ok else next((c for c in cands if c > t0 + 1.0), total)
        if total - nxt < 1.0:
            nxt = total
        wins.append((t0, nxt))
        t0 = nxt
    return wins


def cut_candidates(job, total):
    """times where the picture can be cut into independent windows"""
    spans, bad = [], set()
    for t in job.get("tracks", []):
        typ = t.get("type", "video")
        if typ == "audio" or t.get("mute"):
            continue
        if typ == "titles":
            for it in t.get("items", []):
                if it.get("style") != "progress":
                    spans.append((float(it["start"]), float(it["start"]) + float(it["length"])))
            continue
        for e in t.get("events", []):
            s0 = float(e["start"])
            spans.append((s0, s0 + float(e["length"])))
            if str((e.get("transitionIn") or {}).get("plugin", "")).lower() in SPECIAL_TR:
                bad.add(round(s0, 3))
    cands = sorted(set(round(x, 3) for a, b in spans for x in (a, b) if 0.5 < x < total - 0.5))
    return [c for c in cands if c not in bad and not any(a < c - 1e-3 and b > c + 1e-3 for a, b in spans)]


def window_job(job, t0, t1):
    j = json.loads(json.dumps(job))
    tracks = []
    for t in j.get("tracks", []):
        typ = t.get("type", "video")
        if typ == "audio":
            continue
        if typ in ("captions", "ass"):
            t["offset"] = float(t.get("offset", 0)) - t0
            # the track's own start/end (timeline) survive the shift; clipped to the window
            t["start"] = max(0.0, float(t["start"]) - t0) if t.get("start") is not None else 0.0
            t["end"] = min(t1 - t0, float(t["end"]) - t0) if t.get("end") is not None else t1 - t0
        elif typ == "titles":
            t["items"] = [dict(it, start=float(it["start"]) - t0) for it in t.get("items", [])
                          if float(it["start"]) < t1 and float(it["start"]) + float(it["length"]) > t0]
        elif typ == "effects":
            items = []
            for it in t.get("items", []):
                if it.get("auto"):   # windows are cut from the expanded job (Build.job): no auto items left here
                    raise RuntimeError("window_job: effects 'auto' items must be expanded first (use Build.job)")
                if it.get("times"):
                    ts = [float(x) - t0 for x in it["times"] if float(x) < t1 and float(x) + float(it.get("length", 0.25)) > t0]
                    if ts:
                        items.append(dict(it, times=ts))
                elif float(it.get("start", 0)) < t1 and float(it.get("start", 0)) + float(it.get("length", 0.25)) > t0:
                    items.append(dict(it, start=float(it.get("start", 0)) - t0))
            t["items"] = items
        else:
            evs = []
            for e in t.get("events", []):
                s0, L = float(e["start"]), float(e["length"])
                if s0 < t1 and s0 + L > t0:
                    if e.get("sync"):
                        e = dict(e, sync=dict(e["sync"], at=float(e["sync"]["at"]) - t0))
                    e = dict(e, start=s0 - t0)
                    if s0 < t0:   # safety: clip events crossing the window (boundaries are chosen to avoid it)
                        cut = t0 - s0
                        if e.get("sync") or e.get("speedRamp") or e.get("velocity"):
                            e["_clipCut"] = cut      # resolved in video_event (needs the ramp integral)
                            e["start"] = 0.0
                            e["length"] = L - cut
                            if float(e["start"]) + float(e["length"]) > t1 - t0:
                                e["length"] = (t1 - t0) - float(e["start"])
                            evs.append(e)
                            continue
                        if e.get("generator"):
                            e["_genOffset"] = float(e.get("_genOffset", 0)) + cut
                        if not e.get("freeze"):      # a freeze frame shows the SAME source frame in every window
                            e["offset"] = float(e.get("offset", 0)) + cut * float(e.get("rate", 1))
                        e["start"] = 0.0
                        e["length"] = L - cut
                    if float(e["start"]) + float(e["length"]) > t1 - t0:
                        e["length"] = (t1 - t0) - float(e["start"])
                    evs.append(e)
            t["events"] = evs
        tracks.append(t)
    tracks.append({"type": "video", "name": "_span", "events": [{"color": "#000000", "start": 0, "length": t1 - t0}]})
    j["tracks"] = tracks
    j["markers"] = []
    # items that continue past the window (a progress bar spanning the whole video) must not lengthen it
    j["render"] = dict(j.get("render") or {}, start=0, length=round(t1 - t0, 6))
    return j


def render_segmented(job, job_path, args, b, out, dur, limit, est):
    """renders the picture in windows (each its own ffmpeg, same encoder settings), the audio once, then joins the
    windows by stream copy and muxes the audio. Peak RAM ~ one window."""
    import copy
    ratio = max(1.0, est / float(limit))
    max_len = max(1.5, min(20.0, b.total / ratio))
    wins = choose_windows(job, b.total, max_len)
    rr = b.render if isinstance(b.render, dict) else {}
    rs = float(rr.get("start", 0))
    re_ = rs + float(rr.get("length", b.total - rs))
    if rs > 0 or re_ < b.total - 1e-3:   # a range (preview of the end): only the windows that intersect it, clipped
        wins = [(max(a_, rs), min(b_, re_)) for a_, b_ in wins if b_ > rs + 1e-3 and a_ < re_ - 1e-3]
        b.note("segmented render of the range %.2f-%.2f s only" % (rs, re_))
    b.note("segmented render: estimated %.1f GB > budget %.1f GB -> %d windows of <= %.1f s" % (est / 1e9, limit / 1e9, len(wins), max_len))
    seg_dir = os.path.join(b.tmp, "segments")
    os.makedirs(seg_dir, exist_ok=True)
    a2 = copy.copy(args)
    a2.no_audio = True
    files = []
    cands = cut_candidates(job, b.total)
    queue, i = list(wins), -1
    calib = 1.0                      # measured peak / estimate of the windows so far (the estimate can be low)
    while queue:
        t0, t1 = queue.pop(0)
        wb = Build(window_job(b.job, t0, t1), job_path, a2)   # b.job: beat-map effects expanded
        wb.use_proxies = True            # heavy sources become small intermediates first (lower decode memory)
        try:
            wd = wb.run()
            west = estimate_ram(wb) * calib
            inner = [c for c in cands if t0 + 0.3 < c < t1 - 0.3]
            if west > limit and not inner and t1 - t0 > 2.0:
                inner = [round((t0 + t1) / 2, 3)]   # no cut inside: split mid-shot (the event is continued exactly)
            if west > limit and inner:
                # this window alone would not fit (dense cuts, interpolation): split it at the cut nearest its middle
                mid = min(inner, key=lambda c: abs(c - (t0 + t1) / 2))
                queue[0:0] = [(t0, mid), (mid, t1)]
                continue
            if west > limit:
                b.warn("window %.2f-%.2f s estimated %.1f GB > budget %.1f GB and cannot be split further" % (t0, t1, west / 1e9, limit / 1e9))
            i += 1
            f = os.path.join(seg_dir, "seg%03d%s" % (i, os.path.splitext(out)[1]))
            cmd = wb.command(f, wd)
            for c in wb.prepasses:
                subprocess.run(c, cwd=wb.tmp, check=True, capture_output=True)
            rc_, err_, peak, secs = run_measured(cmd, wb.tmp)
            b.seg_peaks.append(peak or 0)
            if peak and west:
                calib = max(calib, peak / (west / calib))
                if peak > limit * 1.15:
                    b.note("window %.2f-%.2f s peaked at %.1f GB (budget %.1f GB): later windows are split smaller" % (
                        t0, t1, peak / 1e9, limit / 1e9))
            if rc_ != 0:
                raise RuntimeError("segment %d (%.2f-%.2f s) failed: %s" % (i, t0, t1, err_.strip()[-1500:]))
            pd = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True)
            try:
                got = float(pd.stdout.strip())
            except ValueError:
                got = -1.0
            if abs(got - (t1 - t0)) > 0.1:   # a wrong window length would shift everything after it
                raise RuntimeError("segment %d (%.2f-%.2f s) is %.2f s long instead of %.2f s" % (i, t0, t1, got, t1 - t0))
            files.append(f)
            for w in wb.warnings:
                b.warn(w)
        finally:
            if wb._tmp:
                shutil.rmtree(wb._tmp, ignore_errors=True)   # the temp dir that window created (exact path)
    audio = None
    if not args.no_audio and any(t.get("type") == "audio" for t in job.get("tracks", [])):
        aj = json.loads(json.dumps(job))
        aj["tracks"] = [t for t in aj["tracks"] if t.get("type") == "audio"] + [
            {"type": "video", "name": "_span", "events": [{"color": "#000000", "start": 0, "length": b.total}]}]
        aj["project"] = dict(aj.get("project", {}), width=16, height=16)
        aj.pop("look", None)
        aj["render"] = {"file": "audio.mkv", "ffmpeg": {"encoder": "libx264", "audioCodec": "pcm_s24le"}}
        if rs > 0 or re_ < b.total - 1e-3:
            aj["render"].update(start=rs, length=re_ - rs)
        a3 = copy.copy(args)
        a3.draft, a3.no_audio, a3.encoder = True, False, "libx264"
        ab = Build(aj, job_path, a3)
        try:
            ad = ab.run()
            audio = os.path.join(seg_dir, "audio.mkv")
            p = subprocess.run(ab.command(audio, ad), cwd=ab.tmp, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
            if p.returncode != 0:
                raise RuntimeError("audio pass failed: " + p.stderr.strip()[-1500:])
        finally:
            shutil.rmtree(ab.tmp, ignore_errors=True)
    with open(os.path.join(seg_dir, "list.txt"), "w", encoding="utf-8", newline="\n") as fh:
        for f in files:
            fh.write("file '%s'\n" % os.path.basename(f))
    cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt"]
    if audio:
        cmd += ["-i", "audio.mkv", "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac",
                "-b:a", "%dk" % int(b.ff.get("audioKbps", 256)), "-ar", str(b.sr)]
    cmd += ["-c:v", "copy", "-t", fnum(dur)]
    if out.lower().endswith((".mp4", ".mov", ".m4v")):
        cmd += ["-movflags", "+faststart"]
    p = subprocess.run(cmd + [out], cwd=seg_dir, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError("joining segments failed: " + p.stderr.strip()[-1500:])
    return len(files)


def build_one(job, job_path, args, fmt):
    b = Build(job, job_path, args)
    res = {"format": fmt, "size": "%dx%d" % (b.W, b.H)}
    try:
        dur = b.run()
        r = job.get("render") or {}
        out = args.output or (b.full(r["file"]) if r.get("file") else None)
        if args.output and fmt and len(jobfile.job_formats(args._job)) > 1 and len(getattr(args, "format", None) or []) != 1:
            bb, e = os.path.splitext(args.output)
            out = "%s-%s%s" % (bb, fmt, e)
        if not out:
            raise RuntimeError("no render.file in the job and no --output")
        out = os.path.abspath(out)
        if os.path.exists(out) and r.get("overwrite", True) is False:
            raise RuntimeError("output exists: " + out)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        final = out
        out = "%s.partial%s" % os.path.splitext(final)      # written here, renamed over `final` only when complete
        res["partial"] = out
        cmd = b.command(out, dur)
        res["command"] = subprocess.list2cmdline(cmd)
        res["graph"] = b.graph
        res["prepasses"] = [subprocess.list2cmdline(c) for c in b.prepasses]
        # memory strategy: one graph if the estimate fits the limit, otherwise segments (see memory_limit)
        est = estimate_ram(b)
        limit, fr = memory_limit(r, args)
        res["memory"] = {"mode": r.get("memory", "auto"), "estimateGB": round(est / 1e9, 2), "limitGB": round(limit / 1e9, 2),
                         "freeAtStartGB": round(fr / 1e9, 2) if fr else None}
        # many simultaneous inputs make ffmpeg queue frames of the events that start later (measured: a 16-input
        # 1080x1920 job grew past 6 GB although each input was small) -> segments of a few inputs each
        n_video_inputs = len(b.src_pixels)
        max_inputs = int(r.get("maxInputs", 6 if any(px > 4e6 for px in b.src_pixels) else 8))
        res["memory"]["videoInputs"] = n_video_inputs
        if n_video_inputs > max_inputs:
            est = max(est, limit * n_video_inputs / float(max_inputs) + 1)
        force_seg = args.segments or r.get("segments") is True
        no_seg = args.no_segments or r.get("segments") is False
        segmented = (est > limit or force_seg) and not no_seg and not b.ff.get("alpha")
        if args.dry_run:
            print(res["command"]); print(";\n".join(b.graph))
            print("memory estimate %.1f GB, limit %.1f GB%s" % (est / 1e9, limit / 1e9, " -> segmented render" if segmented else ""))
        elif segmented:
            t0 = time.time()
            b.seg_peaks = []
            res["segments"] = render_segmented(job, job_path, args, b, out, dur, limit, est)
            res["memory"]["peakGB"] = round(max(b.seg_peaks or [0]) / 1e9, 2)
        else:
            t0 = time.time()
            for c in b.prepasses:
                p = subprocess.run(c, cwd=b.tmp, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
                if p.returncode != 0:
                    raise RuntimeError("pre-pass failed: %s" % p.stderr.strip()[-1500:])
            rc_, err_, peak, secs = run_measured(cmd, b.tmp)
            res["memory"]["peakGB"] = round(peak / 1e9, 2) if peak else None
            res["memory"]["ffmpegSeconds"] = secs
            if rc_ != 0:
                raise RuntimeError("ffmpeg failed (%d): %s" % (rc_, err_.strip()[-3000:]))
        if not args.dry_run:
            ld = r.get("loudness", {"i": -14, "tp": -1, "lra": 11})
            if ld and not args.no_audio and not args.no_loudnorm:
                ld = ld if isinstance(ld, dict) else {}
                res["loudness"] = normalize_loudness(out, float(ld.get("i", -14)), float(ld.get("tp", -1)), float(ld.get("lra", 11)),
                                                     int(b.ff.get("audioKbps", 256)))
            os.replace(out, final)
            out = final
            res.pop("partial", None)
            res["seconds"] = round(time.time() - t0, 1)
            res["render"] = {"file": out, **summarize(out)}
            r0 = float(r.get("start", 0))
            res["render"]["range"] = [round(r0, 3), round(r0 + dur, 3)]   # timeline range of this file (previews)
            if args.qc:
                oW, oH, ofps = b.output_format()
                prof = "shorts" if b.vertical and (oW, oH) == (1080, 1920) else ("youtube" if (oW, oH) == (1920, 1080) else None)
                qc = [sys.executable, os.path.join(HERE, "qc.py"), out, "--fps", fnum(ofps),
                      "--duration", fnum(dur), "--sheet", os.path.splitext(out)[0] + "-sheet.png",
                      "--json", os.path.splitext(out)[0] + "-qc.json", "--width", str(oW), "--height", str(oH),
                      "--crops", os.path.splitext(out)[0] + "-crops.png"]
                if (r.get("qc") or {}).get("motion"):
                    qc += ["--motion"]
                lv = b.quality_level()
                if lv and lv not in ("master", "draft"):
                    lo, hi = quality.kbps_range(oW, oH, ofps, lv)
                    qc += ["--min-kbps", str(lo), "--max-kbps", str(hi), "--quality", lv]
                if prof:
                    qc += ["--profile", prof]
                if b.vertical:
                    qc += ["--safe", "universal"]
                if getattr(b, "letterbox", 0):
                    qc += ["--allow-bars"]
                for g0, g1 in b.intended_black():
                    qc += ["--allow-black", "%.2f-%.2f" % (g0, g1)]
                q = subprocess.run(qc, capture_output=True, text=True, encoding="utf-8", errors="replace")
                res["qc"] = {"exit": q.returncode, "report": q.stdout.strip().splitlines()}
        res["status"] = "ok"
    except Exception as e:  # report, never hide
        res["status"] = "error"
        res["error"] = "%s: %s" % (type(e).__name__, e)
        if res.get("partial") and os.path.exists(res["partial"]):
            os.remove(res["partial"])      # the unfinished file this run wrote (exact path); the previous output is intact
    res["warnings"], res["notes"] = b.warnings, b.notes
    if not args.keep_temp:
        if b._tmp:
            shutil.rmtree(b._tmp, ignore_errors=True)  # the temp dir this run created (exact path)
    else:
        res["temp"] = b.tmp
    return res


def main():
    ap = argparse.ArgumentParser(description="Render a job JSON with ffmpeg (VegasBuild format + extensions).",
                                 epilog="Field reference: docs/job-format.md")
    ap.add_argument("job")
    ap.add_argument("--format", action="append", help="only this format (repeatable); default: every format in the job")
    ap.add_argument("--output", help="override render.file (with several formats, -<format> is appended)")
    ap.add_argument("--result", help="result JSON path (default: <job>.ffbuild.result.json next to the job)")
    ap.add_argument("--encoder", help="libx264 (default) | libx265 | h264_nvenc | hevc_nvenc | prores_ks | auto (detect GPU) ...")
    ap.add_argument("--draft", action="store_true", help="fast low-quality preview")
    ap.add_argument("--qc", action="store_true", help="run qc.py on each output (+ contact sheet <out>-sheet.png)")
    ap.add_argument("--dry-run", action="store_true", help="print the command and filter graph, do not run")
    ap.add_argument("--validate", action="store_true", help="validate the job and exit")
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--no-loudnorm", action="store_true", help="skip the default -14 LUFS / -1 dBTP normalisation")
    ap.add_argument("--keep-temp", action="store_true")
    ap.add_argument("--segments", action="store_true", help="force the segmented (low-memory) render")
    ap.add_argument("--max-ram", type=float, help="memory limit in GB for this render (default: render.memory auto = 50 %% of free RAM, keeping 4 GB free)")
    ap.add_argument("--no-segments", action="store_true", help="never segment, even above the RAM budget")
    args = ap.parse_args()

    job_path = os.path.abspath(args.job)
    try:
        job = jobfile.load_job(job_path)
    except jobfile.JobError as e:
        print("ERROR", e, file=sys.stderr); sys.exit(2)
    args._job = job
    fmts = jobfile.job_formats(job)
    if args.format:
        unknown = [f for f in args.format if f not in fmts]
        if unknown and fmts != [None]:
            print("ERROR format(s) %s not in job.formats %s" % (unknown, fmts), file=sys.stderr); sys.exit(2)
        fmts = args.format if fmts != [None] else [None]
    resolved = [(f, jobfile.resolve_format(job, f)) for f in fmts]
    bad = False
    for f, j in resolved:
        E, Wn = jobfile.validate(j, f)
        for e in E:
            print("ERROR %s%s" % ("[%s] " % f if f else "", e), file=sys.stderr)
        for w in Wn:
            print("warn  %s%s" % ("[%s] " % f if f else "", w))
        bad = bad or bool(E)
    if bad:
        sys.exit(2)
    if args.validate:
        print("job OK"); sys.exit(0)

    res_path = args.result or os.path.splitext(job_path)[0] + ".ffbuild.result.json"
    result = {"job": os.path.basename(job_path), "engine": "ffmpeg", "started": time.strftime("%Y-%m-%dT%H:%M:%S"), "outputs": []}
    rc = 0
    for f, j in resolved:
        print("== %s" % (f or "%sx%s" % (j.get("project", {}).get("width", 1920), j.get("project", {}).get("height", 1080))))
        r = build_one(j, job_path, args, f)
        result["outputs"].append(r)
        for w in r["warnings"]:
            print("WARN", w)
        for n in r["notes"]:
            print("note", n)
        if r["status"] != "ok":
            print(r["error"], file=sys.stderr); rc = 1
        elif "render" in r:
            rr = r["render"]
            ld = r.get("loudness") or {}
            print("render:", rr["file"], "%.2fs" % rr["duration"], "(timeline %.2f-%.2f s)" % tuple(rr.get("range", [0, rr["duration"]])),
                  "%.1f MB" % (rr["sizeBytes"] / 1e6), "in %ss" % r["seconds"],
                  ("| %s LUFS %s dBTP" % (ld.get("output_i"), ld.get("encoded_tp", ld.get("output_tp")))) if ld else "")
            if r.get("qc"):
                print("\n".join(r["qc"]["report"][:1] + [l for l in r["qc"]["report"][1:] if l.strip().startswith(("FAIL", "WARN"))]))
                if r["qc"]["exit"] != 0:
                    rc = 1
    result["status"] = "ok" if rc == 0 else "error"
    result["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    if len(result["outputs"]) == 1:   # flat layout kept for single-format jobs (backwards compatible)
        o = result["outputs"][0]
        for k in ("command", "graph", "render", "warnings", "notes", "error", "seconds", "loudness", "qc"):
            if k in o:
                result[k] = o[k]
    with open(res_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print("status:", result["status"], "| result:", res_path)
    sys.exit(rc)


if __name__ == "__main__":
    main()
