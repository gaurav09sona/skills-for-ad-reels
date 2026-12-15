#!/usr/bin/env python3
"""
jobfile.py - load, expand and validate job JSON files (shared by ffbuild.py, vegas_prep.py, vep.py and the tests).

  python jobfile.py job.json                 # validate; print errors/warnings with JSON paths
  python jobfile.py job.json --format 9x16   # print the resolved job for one format

Features on top of plain JSON (all optional):
  // comments and trailing commas
  "extends": "../templates/short.json"       base job, deep-merged (objects merge, lists/values replace)
  "vars": {"MEDIA": "media"}                  ${MEDIA} in any string; environment variables win (VEP_MEDIA, ...)
  "formats": ["16x9", "9x16"]                 one render per format from the same job
  "byFormat": {"9x16": {...}}                 on ANY object: deep-merged into that object for that format
  "only": "9x16" | ["16x9"]                   on any object/event/track: kept only for those formats
  render.file "out/x-{format}.mp4"            {format} placeholder (otherwise "-<format>" is appended when >1 format)
"""
import argparse
import copy
import json
import os
import re
import sys

FORMAT_SIZES = {
    "16x9": (1920, 1080), "9x16": (1080, 1920), "1x1": (1080, 1080), "4x5": (1080, 1350),
    "4k": (3840, 2160), "9x16-4k": (2160, 3840), "21x9": (2560, 1080),
}


def strip_jsonc(s):
    out, i, n, in_str = [], 0, len(s), False
    while i < n:  # strip // and /* */ comments outside strings
        c = s[i]
        if in_str:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(s[i + 1]); i += 2; continue
            if c == '"':
                in_str = False
            i += 1; continue
        if c == '"':
            in_str = True
        elif c == "/" and i + 1 < n and s[i + 1] == "/":
            while i < n and s[i] != "\n":
                i += 1
            continue
        elif c == "/" and i + 1 < n and s[i + 1] == "*":
            j = s.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        out.append(c); i += 1
    s = "".join(out)
    out, i, n, in_str = [], 0, len(s), False
    while i < n:  # drop trailing commas outside strings
        c = s[i]
        if in_str:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(s[i + 1]); i += 2; continue
            if c == '"':
                in_str = False
            i += 1; continue
        if c == '"':
            in_str = True
        elif c == ",":
            j = i + 1
            while j < n and s[j].isspace():
                j += 1
            if j < n and s[j] in "}]":
                i += 1; continue
        out.append(c); i += 1
    return "".join(out)


def load_jsonc(path):
    s = open(path, encoding="utf-8-sig").read()
    try:
        return json.loads(strip_jsonc(s))
    except json.JSONDecodeError as e:
        raise JobError("%s: invalid JSON at line %d col %d: %s" % (path, e.lineno, e.colno, e.msg))


class JobError(Exception):
    pass


def deep_merge(base, over):
    if isinstance(base, dict) and isinstance(over, dict):
        out = dict(base)
        for k, v in over.items():
            out[k] = deep_merge(base[k], v) if k in base else copy.deepcopy(v)
        return out
    return copy.deepcopy(over)


def load_job(path, _seen=None):
    """JSONC + extends (relative to the file that extends). Relative paths in a base stay relative to the
    final job file (documented: write base templates with ${VARS} or paths valid from the job)."""
    path = os.path.abspath(path)
    _seen = _seen or set()
    if path in _seen:
        raise JobError("extends loop at " + path)
    _seen.add(path)
    job = load_jsonc(path)
    if not isinstance(job, dict):
        raise JobError("%s: the job must be a JSON object" % path)
    ext = job.pop("extends", None)
    if ext:
        for e in ([ext] if isinstance(ext, str) else ext):
            bp = e if os.path.isabs(e) else os.path.join(os.path.dirname(path), e)
            job = deep_merge(load_job(bp, _seen), job)
    return job


def expand_vars(obj, vars_):
    def sub(s):
        def rep(m):
            k = m.group(1) or m.group(2)
            if k in os.environ:
                return os.environ[k]
            if k in vars_:
                return str(vars_[k])
            return m.group(0)
        return re.sub(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}|\$([A-Z_][A-Z0-9_]*)", rep, s)
    if isinstance(obj, dict):
        return {k: expand_vars(v, vars_) for k, v in obj.items()}
    if isinstance(obj, list):
        return [expand_vars(v, vars_) for v in obj]
    if isinstance(obj, str):
        return sub(obj)
    return obj


def job_formats(job):
    f = job.get("formats")
    if not f:
        return [None]
    return list(f.keys()) if isinstance(f, dict) else list(f)


def _resolve(obj, fmt):
    if isinstance(obj, dict):
        o = dict(obj)
        bf = o.pop("byFormat", None)
        if bf and fmt in bf:
            o = deep_merge(o, bf[fmt])
            o.pop("byFormat", None)
        only = o.pop("only", None)
        if only is not None and fmt is not None:
            ok = [only] if isinstance(only, str) else only
            if fmt not in ok:
                return _DROP
        out = {}
        for k, v in o.items():
            r = _resolve(v, fmt)
            if r is not _DROP:
                out[k] = r
        return out
    if isinstance(obj, list):
        return [r for r in (_resolve(v, fmt) for v in obj) if r is not _DROP]
    return obj


_DROP = object()


def resolve_format(job, fmt):
    """job for one format: byFormat/only applied, project size set, {format} in render paths."""
    fdef = job.get("formats")
    # derived formats: {"youtube-4k-upload": {"base": "16x9", "render": {"upscale": "2160p"}}} = the base format's
    # timeline (its byFormat/only) with extra overrides and its own output name
    base = fdef[fmt].get("base", fmt) if isinstance(fdef, dict) and isinstance(fdef.get(fmt), dict) else fmt
    j = _resolve(copy.deepcopy(job), base)
    if fmt:
        # the format sets the frame size; explicit overrides (formats object, top-level byFormat) win
        proj = j.setdefault("project", {})
        if base in FORMAT_SIZES:
            proj["width"], proj["height"] = FORMAT_SIZES[base]
        over = (job.get("byFormat") or {}).get(fmt, {}).get("project", {})
        for k in ("width", "height"):
            if k in over:
                proj[k] = over[k]
        proj["format"] = fmt
    if isinstance(fdef, dict) and isinstance(fdef.get(fmt), dict):
        j = deep_merge(j, {k: v for k, v in fdef[fmt].items() if k != "base"})
    j.pop("formats", None)
    if fmt:
        n = len(job_formats(job))
        for r in [j.get("render")] + list(j.get("renders") or []):
            if isinstance(r, dict) and r.get("file"):
                if "{format}" in r["file"]:
                    r["file"] = r["file"].replace("{format}", fmt)
                elif n > 1:
                    b, e = os.path.splitext(r["file"])
                    r["file"] = "%s-%s%s" % (b, fmt, e)
        if isinstance(j.get("veg"), str):
            if "{format}" in j["veg"]:
                j["veg"] = j["veg"].replace("{format}", fmt)
            elif n > 1:
                b, e = os.path.splitext(j["veg"])
                j["veg"] = "%s-%s%s" % (b, fmt, e)
    vars_ = dict(j.get("vars", {}))
    for _ in range(4):   # vars may reference other vars (VEP_GAMEPLAY = ${VEP_MEDIA}/...)
        vars_ = expand_vars(vars_, vars_)
    j = expand_vars(j, vars_)
    return j


# ------------------------------------------------------------------ validation

TOP_KEYS = {"$schema", "name", "notes", "veg", "exit", "project", "tracks", "markers", "regions", "render", "renders",
            "action", "formats", "byFormat", "look", "vars", "extends", "only", "style", "language", "socials"}
TRACK_KEYS = {"type", "name", "events", "opacity", "mute", "volumeDb", "aboveLook", "blend", "adjustment", "fx",
              "volumeEnvelope", "opacityEnvelope", "duck", "voice", "denoise", "byFormat", "only", "notes",
              # captions / titles tracks
              "words", "preset", "emphasis", "emoji", "emojiMap", "platform", "offset", "range", "keep", "assFile",
              "items", "accent", "start", "end", "options", "overlay", "mergeOverlaps", "ffmpegAf", "keepCrossfades", "lines", "file", "overlap", "select"}
EVENT_KEYS = {"file", "alpha", "start", "length", "offset", "fit", "motion", "fadeIn", "fadeOut", "fadeCurve", "name",
              "rate", "resample", "stream", "fx", "transitionIn", "text", "font", "size", "textColor", "bold",
              "location", "color", "generator", "params", "preset", "loop", "ffmpegFx", "gainDb", "byFormat", "only",
              "focus", "punch", "zoom", "zoomEase", "speedRamp", "stabilize", "anchor", "plate", "safe", "margin",
              "align", "lineSpacing", "sfx", "keepPitch", "notes", "outline", "shadow", "rampInterp", "box",
              "shake", "motionBlur", "interpolate", "crop", "hud", "backdrop", "velocity", "freeze", "punches", "sync", "allowFast", "conform", "punchScale"}
TRACK_TYPES = {"video", "audio", "captions", "titles", "effects", "ass"}


def validate(job, fmt=None):
    """-> (errors, warnings), each a list of 'path: message'. Run on a resolved (single-format) job."""
    E, W = [], []
    if job.get("action", "build") != "build":
        return E, W
    for k in job:
        if k not in TOP_KEYS:
            W.append("$.%s: unknown top-level key (ignored)" % k)
    p = job.get("project", {})
    if not isinstance(p, dict):
        E.append("$.project: must be an object")
        p = {}
    for k in ("width", "height"):
        v = p.get(k)
        if v is not None and (not isinstance(v, (int, float)) or v <= 0 or int(v) % 2):
            E.append("$.project.%s: must be a positive even number (got %r)" % (k, v))
    if "fps" in p and (not isinstance(p["fps"], (int, float)) or not 1 <= p["fps"] <= 240):
        E.append("$.project.fps: 1..240 (got %r)" % p.get("fps"))
    if job.get("style") is not None:
        import motion
        if job["style"] not in motion.STYLES:
            E.append("$.style: '%s' is not one of %s" % (job["style"], sorted(motion.STYLES)))
    tracks = job.get("tracks")
    if not isinstance(tracks, list) or not tracks:
        E.append("$.tracks: needs a non-empty list of tracks")
        return E, W
    names = set()
    for ti, t in enumerate(tracks):
        tp = "$.tracks[%d]" % ti
        if not isinstance(t, dict):
            E.append(tp + ": must be an object"); continue
        typ = t.get("type", "video")
        if typ not in TRACK_TYPES:
            E.append("%s.type: '%s' is not one of %s" % (tp, typ, sorted(TRACK_TYPES)))
        for k in t:
            if k not in TRACK_KEYS:
                W.append("%s.%s: unknown track key (ignored)" % (tp, k))
        if t.get("name"):
            names.add(t["name"])
        if typ == "captions":
            if not (t.get("words") or t.get("assFile") or t.get("lines")):
                E.append(tp + ": a captions track needs \"words\" (words.json / .srt), \"lines\" or \"assFile\"")
            continue
        if typ == "effects":
            import motion
            for ii, it in enumerate(t.get("items", [])):
                ip = "%s.items[%d]" % (tp, ii)
                if it.get("auto"):
                    import beatmap
                    if it.get("preset", "montage") not in beatmap.PRESETS:
                        E.append("%s.preset: '%s' is not one of %s" % (ip, it.get("preset"), sorted(beatmap.PRESETS)))
                    continue
                if str(it.get("fx", "")).lower() not in motion.EFFECTS:
                    E.append("%s.fx: '%s' is not one of %s" % (ip, it.get("fx"), sorted(motion.EFFECTS)))
                if not isinstance(it.get("start"), (int, float)) and not it.get("times"):
                    E.append("%s.start: number required (or \"times\": [...])" % ip)
                if "length" in it and not (isinstance(it["length"], (int, float)) and it["length"] > 0):
                    E.append("%s.length: number > 0" % ip)
            continue
        if typ == "titles":
            import motion
            for ii, it in enumerate(t.get("items", [])):
                for k in ("start", "length"):
                    if not isinstance(it.get(k), (int, float)):
                        E.append("%s.items[%d].%s: number required" % (tp, ii, k))
                if it.get("style") in motion.MOTION_STYLES:
                    for k, table in (("in", motion.TEXT_IN), ("out", motion.TEXT_OUT)):
                        if k in it and it[k] not in table:
                            E.append("%s.items[%d].%s: '%s' is not one of %s" % (tp, ii, k, it[k], sorted(table)))
            continue
        evs = t.get("events", [])
        if not isinstance(evs, list):
            E.append(tp + ".events: must be a list"); continue
        for ei, e in enumerate(evs):
            ep = "%s.events[%d]" % (tp, ei)
            if not isinstance(e, dict):
                E.append(ep + ": must be an object"); continue
            for k in ("start", "length"):
                if not isinstance(e.get(k), (int, float)):
                    E.append("%s.%s: number required (seconds)" % (ep, k))
            if isinstance(e.get("length"), (int, float)) and e["length"] <= 0:
                E.append(ep + ".length: must be > 0")
            for k in e:
                if k not in EVENT_KEYS and not k.startswith("_"):
                    W.append("%s.%s: unknown event key (ignored)" % (ep, k))
            if typ == "audio":
                if not (e.get("file") or e.get("sfx")):
                    E.append(ep + ": audio event needs \"file\" or \"sfx\"")
            elif not any(k in e for k in ("file", "color", "text", "generator")):
                E.append(ep + ": video event needs one of file, color, text, generator")
            if "fit" in e and not (e["fit"] in ("letterbox", "fill", "stretch") or isinstance(e["fit"], dict)):
                E.append("%s.fit: letterbox | fill | stretch | {x,y,w[,h]} (got %r)" % (ep, e["fit"]))
            if "anchor" in e and e["anchor"] not in ("top", "center", "bottom", "upper-third", "lower-third"):
                E.append("%s.anchor: top | upper-third | center | lower-third | bottom (got %r)" % (ep, e["anchor"]))
            if "focus" in e and not (isinstance(e["focus"], list) and e["focus"]):
                E.append("%s.focus: [fx, fy] (0..1) or [{t, x, y}, ...]" % ep)
            if "punch" in e and not (isinstance(e["punch"], (int, float)) and 1.0 <= e["punch"] <= 3.0):
                E.append("%s.punch: scale 1.0..3.0 (e.g. 1.15)" % ep)
            if "speedRamp" in e:
                sr = e["speedRamp"]
                if not (isinstance(sr, list) and len(sr) >= 2 and all(isinstance(k, dict) and "src" in k and "rate" in k for k in sr)):
                    E.append("%s.speedRamp: list of >= 2 {src, rate} keyframes (src = seconds into the clip)" % ep)
                elif any(k["rate"] <= 0 for k in sr):
                    E.append("%s.speedRamp: rates must be > 0" % ep)
            if "hud" in e:
                h = e["hud"] if isinstance(e["hud"], dict) else {"mode": e["hud"]}
                if h.get("mode", "keep") not in ("keep", "drop"):
                    E.append("%s.hud.mode: keep | drop (got %r)" % (ep, h.get("mode")))
            if "crop" in e and not (isinstance(e["crop"], list) and len(e["crop"]) == 4):
                E.append("%s.crop: [x, y, w, h] fractions of the source" % ep)
            if isinstance(e.get("motionBlur"), (int, float)) and e["motionBlur"] > 3:
                W.append("%s.motionBlur: %s frames smears gameplay; 2-3 (only on fast parts) is the sane range" % (ep, e["motionBlur"]))
            if "file" in e and isinstance(e["file"], str) and "${" in e["file"]:
                E.append("%s.file: unresolved variable in %s (set it in the environment or in \"vars\")" % (ep, e["file"]))
    for ti, t in enumerate(tracks):
        d = t.get("duck") if isinstance(t, dict) else None
        if d and d.get("under") and d["under"] not in names and not d.get("words"):
            E.append("$.tracks[%d].duck.under: no track named '%s'" % (ti, d["under"]))
    r = job.get("render")
    if r is not None and not isinstance(r, dict):
        E.append("$.render: must be an object")
    lk = job.get("look")
    if lk is not None and not isinstance(lk, (str, dict)):
        E.append("$.look: a preset name or an object")
    return E, W


def main():
    ap = argparse.ArgumentParser(description="Validate / resolve a job JSON (extends, vars, formats).")
    ap.add_argument("job")
    ap.add_argument("--format", help="print the resolved job for this format")
    a = ap.parse_args()
    try:
        job = load_job(a.job)
    except JobError as e:
        print("ERROR", e); return 1
    fmts = job_formats(job)
    if a.format:
        print(json.dumps(resolve_format(job, a.format), indent=2, ensure_ascii=False)); return 0
    bad = 0
    for f in fmts:
        E, W = validate(resolve_format(job, f), f)
        tag = "[%s] " % f if f else ""
        for e in E:
            print("ERROR %s%s" % (tag, e))
        for w in W:
            print("warn  %s%s" % (tag, w))
        bad += len(E)
    print("%s: %s" % (a.job, "OK" if not bad else "%d error(s)" % bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
