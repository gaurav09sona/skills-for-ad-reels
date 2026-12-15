#!/usr/bin/env python3
"""
documentary-video -- research, narrate, and cut a short documentary film.

A project is a folder with two JSON files:

  project.json  look + audio settings
  shots.json    the film, one shot at a time

Commands
  doctor                    check this machine
  new <dir> --title "..."   scaffold a project
  archive <dir> --query ... pull public-domain / CC stills from Wikimedia
  tts <dir>                 narrate every shot
  build <dir>               render out/<slug>.mp4
  srt <dir>                 write out/<slug>.srt
  sheet <dir>               contact sheet of the finished film
  clean <dir>               drop cached clips

Visual styles: vox (flat, bold, kinetic) and archival (muted, grainy, slow).
Only stdlib + ffmpeg. No Node, no Chrome, no cloud required.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

PY = sys.executable
WPM = 155.0  # spoken words per minute for the default narrator
UA = "documentary-video-skill/1.0 (offline video tool; contact: local user)"

STYLES = {
    # Flat, bright, fast: the explainer look. No grain, no vignette, big type.
    "vox": {
        "look": {"grade": "punch", "grain": 0, "vignette": 0,
                 "letterbox": False},
        "zoom": 1.22, "fade_in": 0.25, "fade_out": 0.35,
        "card_bg": "0x1155FF", "card_fg": "0xFFFFFF", "card_sub": "0xE4EBFF",
        "accent": "0xFFD400", "caption_bg": "0xFFD400@0.94",
        "caption_fg": "0x0A0A0A", "sub_colour": "&H00FFFFFF",
        "sub_outline": 3, "sub_margin": 58, "sub_bold": -1,
    },
    # Muted, grainy, slow: the archival-film look.
    "archival": {
        "look": {"grade": "warm", "grain": 5, "vignette": 0.28,
                 "letterbox": False},
        "zoom": 1.14, "fade_in": 0.6, "fade_out": 0.8,
        "card_bg": "0x0E0D0B", "card_fg": "0xE8E2D6", "card_sub": "0xB8AF9E",
        "accent": "0x8C8578", "caption_bg": "0x000000@0.30",
        "caption_fg": "0xEDE7DB", "sub_colour": "&H00E8E2D6",
        "sub_outline": 2, "sub_margin": 42, "sub_bold": 0,
    },
}

VOX_CARD_COLORS = ("0x1155FF", "0xE8315B", "0x00A878", "0x7B2FF7", "0xF5A623")

DEFAULT_PROJECT = {
    "slug": "untitled",
    "title": "Untitled",
    "subtitle": "",
    "width": 1920,
    "height": 1080,
    "fps": 30,
    "style": "vox",
    "look": dict(STYLES["vox"]["look"]),
    "audio": {"pad": 0.75, "music_gain": 0.14, "voice_id": ""},
}

SERIF_FONTS = [
    "/system/fonts/NotoSerif-Regular.ttf",
    "/system/fonts/NotoSerif.ttf",
    "/system/fonts/RobotoSerif-Regular.ttf",
    "/system/fonts/Roboto-Regular.ttf",
    "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "/usr/share/fonts/TTF/DejaVuSerif.ttf",
    "/System/Library/Fonts/Supplemental/Georgia.ttf",
    "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
    "/Library/Fonts/Georgia.ttf",
]

SANS_BOLD_FONTS = [
    "/system/fonts/DroidSans-Bold.ttf",
    "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
]

FONT_CANDIDATES = SERIF_FONTS  # backwards-compatible alias

MOTIONS = ("zoom-in", "zoom-out", "pan-left", "pan-right", "pan-up", "pan-down", "static")


# --------------------------------------------------------------------------- io

def die(msg, code=1):
    print(f"doc: {msg}", file=sys.stderr)
    raise SystemExit(code)


def note(msg):
    print(f"doc: {msg}")


def run(cmd, quiet=True, capture=True):
    if not quiet:
        print("  $ " + " ".join(str(c) for c in cmd))
    proc = subprocess.run(
        [str(c) for c in cmd],
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
    )
    if proc.returncode != 0:
        err = (proc.stderr or b"").decode("utf-8", "replace").strip().splitlines()
        tail = "\n".join(err[-12:]) if err else "(no stderr)"
        die(f"command failed ({proc.returncode}):\n  {' '.join(str(c) for c in cmd)}\n{tail}")
    return (proc.stdout or b"").decode("utf-8", "replace")


def have(cmd):
    return shutil.which(cmd) is not None


def load(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def save(path, data):
    tmp = str(path) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    os.replace(tmp, path)


def project_paths(root):
    root = Path(root)
    return {
        "root": root,
        "project": root / "project.json",
        "shots": root / "shots.json",
        "img": root / "work" / "img",
        "audio": root / "work" / "audio",
        "pad": root / "work" / "pad",
        "clips": root / "work" / "clips",
        "out": root / "out",
        "sources": root / "sources.json",
        "credits": root / "CREDITS.md",
        "research": root / "research.md",
        "script": root / "script.md",
    }


def load_project(root):
    p = project_paths(root)
    if not p["project"].exists():
        die(f"no project.json in {root} (run: doc.py new <dir> --title ...)")
    cfg = dict(DEFAULT_PROJECT)
    user = load(p["project"])
    # Projects made before the style switch were all archival.
    user.setdefault("style", "archival")
    if user["style"] not in STYLES:
        die(f"unknown style {user['style']!r} (use: {', '.join(STYLES)})")
    for k, v in user.items():
        if isinstance(v, dict) and isinstance(cfg.get(k), dict):
            cfg[k] = {**cfg[k], **v}
        else:
            cfg[k] = v
    for k in ("width", "height", "fps"):
        cfg[k] = int(cfg[k])
    p["cfg"] = cfg
    return p


def ensure_dirs(p):
    for key in ("img", "audio", "pad", "clips", "out"):
        p[key].mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------------- utilities

def ffprobe_duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "default=nw=1:nk=1", path])
    try:
        return float(out.strip())
    except ValueError:
        return 0.0


def estimate_seconds(text):
    words = len([w for w in re.split(r"\s+", text.strip()) if w])
    return max(2.5, words / (WPM / 60.0) + 0.6)


def find_font(style="archival"):
    bold = style == "vox"
    for cand in (SANS_BOLD_FONTS if bold else SERIF_FONTS):
        if Path(cand).exists():
            return cand
    if bold and Path("/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans.ttf").exists():
        return "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans.ttf"
    if have("fc-match"):
        pattern = "sans:style=Bold" if bold else "serif"
        try:
            hit = run(["fc-match", "-f", "%{file}", pattern]).strip()
            if hit and Path(hit).exists():
                return hit
        except SystemExit:
            pass
    return None


def available_filters():
    try:
        out = run(["ffmpeg", "-hide_banner", "-filters"])
    except SystemExit:
        return set()
    names = set()
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 3 and not line.startswith("Filters:"):
            names.add(parts[1].rstrip(":"))
            names.add(parts[1])
    return names


def has_encoder(name):
    try:
        out = run(["ffmpeg", "-hide_banner", "-encoders"])
    except SystemExit:
        return False
    return re.search(rf"\b{re.escape(name)}\b", out) is not None


def slugify(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "untitled"


# -------------------------------------------------------------------- doctor

def cmd_doctor(args):
    ok = True
    print("documentary-video doctor\n")
    checks = [
        ("python3", have(PY) or have("python3"), sys.version.split()[0]),
        ("ffmpeg", have("ffmpeg"), "required"),
        ("ffprobe", have("ffprobe"), "required"),
        ("libx264", has_encoder("libx264"), "encoder"),
        ("aac", has_encoder("aac"), "encoder"),
        ("drawtext", "drawtext" in available_filters(), "title cards"),
        ("subtitles", "subtitles" in available_filters(), "burned captions"),
        ("zoompan", "zoompan" in available_filters(), "camera moves"),
        ("noise", "noise" in available_filters(), "film grain"),
        ("vignette", "vignette" in available_filters(), "vignette"),
        ("espeak-ng", have("espeak-ng"), "offline voice"),
        ("termux-tts-speak", have("termux-tts-speak"), "offline voice (Android)"),
        ("say", have("say"), "offline voice (macOS)"),
        ("ELEVENLABS_API_KEY", bool(os.environ.get("ELEVENLABS_API_KEY")), "best voice"),
    ]
    for name, good, why in checks:
        print(f"  [{'x' if good else ' '}] {name:<22} {why}")
        if not good and name in ("ffmpeg", "ffprobe"):
            ok = False
    serif = find_font("archival")
    sans = find_font("vox")
    print(f"\n  font (archival): {serif or 'none'}")
    print(f"  font (vox):      {sans or 'none'}")
    if not serif and not sans:
        print("  no font found -- title cards will be skipped")
    if not ok:
        print("\nInstall ffmpeg first.  Termux: pkg install ffmpeg   |   macOS: brew install ffmpeg")
        return 1
    print("\nReady.")
    return 0


# ----------------------------------------------------------------------- new

def cmd_new(args):
    root = Path(args.dir)
    if (root / "project.json").exists() and not args.force:
        die(f"{root} already has project.json (use --force to overwrite)")
    p = project_paths(root)
    ensure_dirs(p)
    title = args.title or root.name
    style = args.style
    if style not in STYLES:
        die(f"unknown style {style!r} (use: {', '.join(STYLES)})")
    cfg = dict(DEFAULT_PROJECT)
    cfg.update({
        "slug": slugify(args.slug or title),
        "title": title,
        "subtitle": args.subtitle or "",
        "width": args.width,
        "height": args.height,
        "fps": args.fps,
        "style": style,
        "look": dict(STYLES[style]["look"]),
    })
    save(p["project"], cfg)
    if not p["shots"].exists():
        save(p["shots"], {"shots": [
            {"id": "s01", "kind": "card", "text": cfg["title"].upper(),
             "sub": cfg["subtitle"] or "", "hold": 4.0},
            {"id": "s02", "line": "Open with the fact that makes a stranger stop walking.",
             "img": "work/img/example.jpg", "motion": "zoom-in",
             "caption": "Place, year"},
        ]})
    if not p["research"].exists():
        p["research"].write_text(
            "# Research\n\nThree to five sources. Every claim in the script must trace to one.\n\n"
            "1. \n2. \n3. \n", encoding="utf-8")
    if not p["script"].exists():
        p["script"].write_text(
            "# Script\n\n## Act I -- the question\n\n## Act II -- the mechanism\n\n"
            "## Act III -- what it cost\n\n## Coda\n", encoding="utf-8")
    note(f"created {root}")
    note("next: research.md -> script.md -> shots.json -> doc.py archive/tts/build")
    return 0


# ------------------------------------------------------------------ archive

def _meta(ext, key):
    raw = ext.get(key) or {}
    val = raw.get("value") if isinstance(raw, dict) else raw
    if not val:
        return ""
    val = re.sub(r"<[^>]+>", "", str(val))
    return re.sub(r"\s+", " ", val).strip()


def _license_ok(name, mode):
    low = (name or "").lower()
    if mode == "any":
        return True
    if "public domain" in low or low.startswith("pd") or "cc0" in low:
        return True
    if mode == "pd":
        return False
    if "cc by" in low or "cc-by" in low:
        return "nc" not in low and "nd" not in low
    return False


def _fetch(url, timeout=90, tries=3):
    """GET with a polite backoff; Wikimedia rate-limits hard."""
    import time
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code not in (429, 503):
                break
            time.sleep(2.0 * (attempt + 1))
        except Exception as exc:  # noqa: BLE001
            last = exc
            break
    raise last if last else RuntimeError("fetch failed")


def cmd_archive(args):
    p = load_project(args.dir)
    ensure_dirs(p)
    sources = load(p["sources"]) if p["sources"].exists() else {"items": []}
    seen = {it["url"] for it in sources["items"]}
    got = 0
    for query in args.query:
        params = {
            "action": "query", "format": "json", "generator": "search",
            "gsrsearch": f"{query} filetype:bitmap", "gsrnamespace": "6",
            "gsrlimit": str(max(6, args.n * 3)), "prop": "imageinfo",
            "iiprop": "url|extmetadata|size", "iiurlwidth": "2560",
        }
        url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
        data = json.loads(_fetch(url, timeout=45).decode("utf-8"))
        pages = list((data.get("query") or {}).get("pages", {}).values())
        pages.sort(key=lambda pg: -(pg.get("imageinfo", [{}])[0].get("width") or 0))
        for page in pages:
            if got >= args.n:
                continue
            info = (page.get("imageinfo") or [{}])[0]
            ext = info.get("extmetadata") or {}
            lic = _meta(ext, "LicenseShortName") or _meta(ext, "UsageTerms")
            if not _license_ok(lic, args.license):
                continue
            src = info.get("thumburl") or info.get("url")
            if not src or src in seen:
                continue
            name = re.sub(r"[^a-z0-9]+", "-", page.get("title", "image").lower())
            name = name.replace("file-", "").strip("-")[:60] or f"img{got + 1}"
            dest = p["img"] / f"{name}.jpg"
            try:
                dest.write_bytes(_fetch(src, timeout=120))
            except Exception as exc:  # noqa: BLE001
                note(f"skip {name}: {exc}")
                continue
            seen.add(src)
            got += 1
            item = {
                "file": str(dest.relative_to(p["root"])),
                "title": page.get("title", "").replace("File:", ""),
                "license": lic or "unknown",
                "author": _meta(ext, "Artist"),
                "credit": _meta(ext, "Credit"),
                "source": info.get("descriptionurl", ""),
                "query": query,
            }
            sources["items"].append(item)
            note(f"  + {item['file']}  [{lic or 'unknown'}]")
            if got >= args.n:
                break
    if not got:
        note("nothing downloaded (try a wider query, or --license any)")
        return 1
    save(p["sources"], sources)
    lines = ["# Credits\n", "Every still is listed with its source and licence.\n"]
    for it in sources["items"]:
        lines.append(f"- **{it['title']}** -- {it['author'] or 'unknown author'} "
                     f"({it['license']})\n  {it['source']}")
        if it.get("credit"):
            lines.append(f"  _{it['credit']}_")
        lines.append("")
    p["credits"].write_text("\n".join(lines), encoding="utf-8")
    note(f"wrote {p['credits']}")
    return 0


# ----------------------------------------------------------------------- tts

def eleven_voice_id(p, explicit):
    return (explicit or p["cfg"]["audio"].get("voice_id")
            or os.environ.get("ELEVENLABS_VOICE_ID") or "21m00Tcm4TlvDq8ikWAM")


def eleven_tts(text, dest, voice_id):
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        return False
    import json as _json
    url = (f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
           "?output_format=mp3_44100_128")
    body = _json.dumps({
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {"stability": 0.45, "similarity_boost": 0.75,
                           "style": 0.15, "use_speaker_boost": True},
    }).encode()
    req = urllib.request.Request(url, data=body, headers={
        "xi-api-key": key, "Content-Type": "application/json",
        "Accept": "audio/mpeg", "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            dest.write_bytes(resp.read())
        return dest.stat().st_size > 2000
    except Exception as exc:  # noqa: BLE001
        note(f"elevenlabs failed: {exc}")
        return False


def local_tts(text, dest):
    """Best available offline voice. Returns True on success."""
    txt = dest.with_suffix(".txt")
    txt.write_text(text, encoding="utf-8")
    tries = []
    if have("termux-tts-speak"):
        tries.append(["termux-tts-speak", "-o", str(dest), "-f", str(txt)])
        tries.append(["termux-tts-speak", "-o", str(dest), text])
    if have("espeak-ng"):
        tries.append(["espeak-ng", "-v", "en-us", "-s", "150", "-p", "35",
                      "-w", str(dest), text])
    if have("say"):
        tries.append(["say", "-v", "Samantha", "-r", "165",
                      "-o", str(dest.with_suffix(".aiff")), text])
    for cmd in tries:
        try:
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           timeout=240)
        except Exception:  # noqa: BLE001
            continue
        for cand in (dest, dest.with_suffix(".aiff")):
            if cand.exists() and cand.stat().st_size > 1200:
                if cand != dest:
                    run(["ffmpeg", "-y", "-i", cand, "-ar", "48000", "-ac", "1",
                         str(dest.with_suffix(".wav"))])
                    return dest.with_suffix(".wav")
                return cand
    return False


def cmd_tts(args):
    p = load_project(args.dir)
    ensure_dirs(p)
    shots = load(p["shots"])["shots"]
    voice = eleven_voice_id(p, args.voice)
    made, silent = [], []
    for shot in shots:
        text = (shot.get("line") or shot.get("text") or "").strip()
        audio = p["audio"] / f"{shot['id']}.mp3"
        if audio.exists() and not args.force:
            made.append(shot["id"])
            continue
        if not text:
            silent.append(shot["id"])
            continue
        ok = False
        if not args.offline:
            ok = eleven_tts(text, audio, voice)
        if not ok:
            got = local_tts(text, audio)
            if got:
                if got.suffix != ".mp3":
                    run(["ffmpeg", "-y", "-i", got, "-ar", "24000", "-ac", "1",
                         "-b:a", "96k", str(audio)])
                    got.unlink(missing_ok=True)
                ok = True
        if ok:
            made.append(shot["id"])
            note(f"  {shot['id']}  {text[:52]}{'...' if len(text) > 52 else ''}")
        else:
            silent.append(shot["id"])
    if silent:
        note(f"no voice for: {', '.join(silent)} (timing will be estimated)")
    note(f"{len(made)} narrated -> {p['audio']}")
    return 0


# ---------------------------------------------------------------------- srt

def wrap_caption(text, max_words=11):
    words = text.split()
    if len(words) <= max_words:
        return [text]
    mid = len(words) // 2
    return [" ".join(words[:mid]), " ".join(words[mid:])]


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def shot_durations(p, shots):
    pad = float(p["cfg"]["audio"].get("pad", 0.75))
    durs = []
    for shot in shots:
        audio = p["audio"] / f"{shot['id']}.mp3"
        if audio.exists():
            d = ffprobe_duration(audio) + pad
        elif shot.get("hold"):
            d = float(shot["hold"])
        else:
            d = estimate_seconds(shot.get("line") or shot.get("text") or "")
        durs.append(max(2.0, d))
    return durs


def write_srt(p, shots, durs):
    out, idx = [], 0
    t = 0.0
    for shot, d in zip(shots, durs):
        text = (shot.get("line") or shot.get("caption") or "")
        if shot.get("kind") != "card" and text.strip():
            chunks = wrap_caption(text)
            weights = [max(1, len(c.split())) for c in chunks]
            total = sum(weights)
            cursor = t
            for chunk, w in zip(chunks, weights):
                span = d * w / total
                idx += 1
                out.append(f"{idx}\n{srt_time(cursor)} --> {srt_time(cursor + span)}\n"
                           f"{chunk.strip()}\n")
                cursor += span
        t += d
    path = p["out"] / f"{p['cfg']['slug']}.srt"
    path.write_text("\n".join(out), encoding="utf-8")
    note(f"wrote {path}")
    return path


def cmd_srt(args):
    p = load_project(args.dir)
    ensure_dirs(p)
    shots = load(p["shots"])["shots"]
    write_srt(p, shots, shot_durations(p, shots))
    return 0


# -------------------------------------------------------------------- render

def resolve_image(shot, p):
    raw = shot.get("img") or ""
    if not raw:
        die(f"shot {shot['id']} has no img and is not a card")
    for cand in (Path(raw), p["root"] / raw, p["img"] / Path(raw).name):
        if cand.exists():
            return cand
    die(f"shot {shot['id']}: image not found: {raw}")


def motion_expr(motion, n, style="archival"):
    spec = STYLES.get(style, STYLES["archival"])
    zmax = float(spec["zoom"])
    delta = zmax - 1.0
    cx, cy = "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"
    # Vox moves punch in fast and then settle; archival creeps linearly.
    pulse = f"sqrt(on/{n})" if style == "vox" else f"on/{n}"
    if motion == "zoom-in":
        return f"z='min(1+{delta:.6f}*{pulse},{zmax})':x='{cx}':y='{cy}'"
    if motion == "zoom-out":
        return f"z='max({zmax}-{delta:.6f}*{pulse},1)':x='{cx}':y='{cy}'"
    if motion == "pan-left":
        return f"z='{zmax}':x='(iw-iw/zoom)*(1-on/{n})':y='{cy}'"
    if motion == "pan-right":
        return f"z='{zmax}':x='(iw-iw/zoom)*on/{n}':y='{cy}'"
    if motion == "pan-up":
        return f"z='{zmax}':x='{cx}':y='(ih-ih/zoom)*(1-on/{n})'"
    if motion == "pan-down":
        return f"z='{zmax}':x='{cx}':y='(ih-ih/zoom)*on/{n}'"
    return f"z='1.001':x='{cx}':y='{cy}'"


def dt_escape(text):
    return (text.replace("\\", r"\\\\").replace(":", r"\:")
                .replace("'", r"\'").replace("%", r"\%"))


def card_color(shot, style):
    if shot.get("bg"):
        return shot["bg"]
    if style == "vox":
        digest = hashlib.sha1(str(shot.get("id", "0")).encode()).digest()
        return VOX_CARD_COLORS[int.from_bytes(digest[:2], "big") % len(VOX_CARD_COLORS)]
    return STYLES["archival"]["card_bg"]


def card_vf(shot, cfg, n, font, style="archival"):
    W, H = cfg["width"], cfg["height"]
    spec = STYLES.get(style, STYLES["archival"])
    bold = style == "vox"
    filters = []
    if bold:
        bar = max(3, int(H * 0.010))
        filters.append(f"drawbox=x=0:y=0:w=iw:h={bar}:color={spec['accent']}:t=fill")
        filters.append(
            f"drawbox=x=0:y=ih-{bar}:w=iw:h={bar}:color={spec['accent']}:t=fill")
    if font:
        text = (shot.get("text") or "").upper()
        sub = shot.get("sub") or ""
        size = int(H * (0.100 if bold else 0.072))
        wrap = 12 if bold else 18
        chunks, line = [], ""
        for word in text.split():
            if len(line) + len(word) + 1 > wrap and line:
                chunks.append(line)
                line = word
            else:
                line = f"{line} {word}".strip()
        if line:
            chunks.append(line)
        chunks = chunks[:3]
        text = "\n".join(chunks)
        sub_size = int(H * (0.032 if bold else 0.028))
        title_h = size * (1.18 if bold else 1.24) * len(chunks)
        gap = int(H * (0.040 if bold else 0.035))
        block = title_h + (gap + sub_size * 1.3 if sub else 0)
        top = max(0.0, (H - block) / 2)
        fg = (shot.get("fg") or spec["card_fg"]).split("x")[-1]
        filters.append(
            f"drawtext=fontfile='{font}':text='{dt_escape(text)}':"
            f"fontcolor=0x{fg}:fontsize={size}:"
            f"x=(w-text_w)/2:y={top:.1f}:"
            f"line_spacing={int(size * (0.18 if bold else 0.24))}")
        if sub:
            sub_color = (spec["card_sub"] if bold else "0xB8AF9E").split("x")[-1]
            filters.append(
                f"drawtext=fontfile='{font}':text='{dt_escape(sub)}':"
                f"fontcolor=0x{sub_color}:fontsize={sub_size}:"
                f"x=(w-text_w)/2:y={top + title_h + gap:.1f}")
    else:
        filters.append("format=yuv420p")
    return ",".join(filters) if filters else "null"


def render_clip(shot, dur, p, first, last, font, filters, cap_lift=0.0,
                style="archival"):
    cfg = p["cfg"]
    spec = STYLES.get(style, STYLES["archival"])
    vox = style == "vox"
    W, H, FPS = cfg["width"], cfg["height"], cfg["fps"]
    n = max(2, int(round(dur * FPS)))
    out = p["clips"] / f"{shot['id']}.mp4"
    chain = []

    if shot.get("kind") == "card":
        bg = card_color(shot, style)
        src = ["-f", "lavfi", "-i", f"color=c={bg}:s={W}x{H}:r={FPS}"]
        chain.append(card_vf(shot, cfg, n, font, style))
    else:
        img = resolve_image(shot, p)
        src = ["-i", str(img)]
        scale_w, scale_h = W * 2, H * 2
        motion = shot.get("motion", "zoom-in")
        if motion not in MOTIONS:
            motion = "zoom-in"
        chain.append(
            f"scale={scale_w}:{scale_h}:force_original_aspect_ratio=increase,"
            f"crop={scale_w}:{scale_h},setsar=1")
        chain.append(
            f"zoompan={motion_expr(motion, n, style)}:d={n}:s={W}x{H}:fps={FPS}")
        if shot.get("caption") and font:
            cap = dt_escape(shot["caption"])
            size = max(14, int(H * (0.032 if vox else 0.023)))
            left = int(W * 0.055)
            # Vox labels slide in from the left on the first beat.
            x = (f"if(lt(t\\,0.3)\\,{left}-text_w*n/9\\,{left})"
                 if vox else str(left))
            chain.append(
                f"drawtext=fontfile='{font}':text='{cap}':"
                f"fontcolor={spec['caption_fg']}:fontsize={size}:x='{x}':"
                f"y=h-text_h-{int(H * (0.095 + cap_lift))}:"
                f"box=1:boxcolor={spec['caption_bg']}:"
                f"boxborderw={max(6, int(size * (0.6 if vox else 0.5)))}")

    chain.append("format=yuv420p")
    if first:
        chain.append(f"fade=t=in:st=0:d={spec['fade_in']}")
    if last:
        out_d = float(spec["fade_out"])
        chain.append(f"fade=t=out:st={max(0.1, dur - out_d):.2f}:d={out_d}")

    vf = ",".join(c for c in chain if c)
    key = p["clips"] / f"{shot['id']}.key"
    stamp = json.dumps({"shot": shot, "w": W, "h": H, "fps": FPS, "n": n,
                        "font": font, "style": style,
                        "lift": round(cap_lift, 3),
                        "first": first, "last": last}, sort_keys=True)
    if out.exists() and key.exists() and key.read_text(encoding="utf-8") == stamp:
        return out, n / FPS
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *src,
           "-vf", vf, "-frames:v", str(n), "-r", str(FPS),
           "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-pix_fmt", "yuv420p", "-video_track_timescale", "90000", str(out)]
    run(cmd, quiet=True)
    key.write_text(stamp, encoding="utf-8")
    return out, n / FPS


def pad_audio(p, shot, dur):
    src = p["audio"] / f"{shot['id']}.mp3"
    dest = p["pad"] / f"{shot['id']}.wav"
    if src.exists():
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src),
             "-af", "apad", "-t", f"{dur:.3f}", "-ar", "48000", "-ac", "2",
             "-c:a", "pcm_s16le", str(dest)])
    else:
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
             "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
             "-t", f"{dur:.3f}", "-c:a", "pcm_s16le", str(dest)])
    return dest


def concat_list(paths, dest):
    listing = dest.with_suffix(".txt")
    listing.write_text("".join(f"file '{Path(x).resolve()}'\n" for x in paths),
                       encoding="utf-8")
    return listing


def cmd_build(args):
    p = load_project(args.dir)
    ensure_dirs(p)
    cfg = dict(p["cfg"])
    if args.draft:
        cfg["width"] = max(320, (cfg["width"] // 2) // 2 * 2)
        cfg["height"] = max(180, (cfg["height"] // 2) // 2 * 2)
        p["cfg"] = cfg
    style = args.style or cfg.get("style", "archival")
    if style not in STYLES:
        die(f"unknown style {style!r} (use: {', '.join(STYLES)})")
    cfg["style"] = style
    p["cfg"] = cfg
    spec = STYLES[style]
    filters = available_filters()
    font = find_font(style)
    shots = load(p["shots"])["shots"]
    if not shots:
        die("shots.json is empty")

    durs = shot_durations(p, shots)
    total_est = sum(durs)
    note(f"{len(shots)} shots, ~{total_est / 60:.1f} min  [{style}]"
         + (f" @ {cfg['width']}x{cfg['height']} (draft)" if args.draft else ""))

    clips, wavs, cursor = [], [], 0.0
    for i, shot in enumerate(shots):
        dur = durs[i]
        first, last = i == 0, i == len(shots) - 1
        note(f"  [{i + 1}/{len(shots)}] {shot['id']}  {dur:5.2f}s  "
             f"{shot.get('motion', 'card')}")
        clip, real = render_clip(shot, dur, p, first, last, font, filters,
                                 cap_lift=0.07 if args.subs else 0.0,
                                 style=style)
        clips.append(clip)
        wavs.append(pad_audio(p, shot, real))
        cursor += real

    vlist = concat_list(clips, p["clips"] / "video")
    alist = concat_list(wavs, p["pad"] / "audio")
    silent = p["pad"] / "silent.mp4"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat",
         "-safe", "0", "-i", str(vlist), "-c", "copy", str(silent)])
    narration = p["pad"] / "narration.wav"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat",
         "-safe", "0", "-i", str(alist), "-c", "copy", str(narration)])

    # final grade: flat punch for vox, grain + vignette for archival
    vchain = []
    look = cfg.get("look", {})
    if style == "vox":
        if "eq" in filters:
            vchain.append("eq=contrast=1.08:saturation=1.16:gamma=1.02")
    else:
        grade = look.get("grade", "warm")
        if "colorbalance" in filters:
            if grade == "warm":
                vchain.append("colorbalance=rs=0.05:gs=0.01:bs=-0.04")
            elif grade == "cold":
                vchain.append("colorbalance=rs=-0.04:gs=0.0:bs=0.06")
        if "eq" in filters:
            vchain.append("eq=contrast=1.04:saturation=0.9:gamma=0.98")
        if "vignette" in filters and float(look.get("vignette", 0)) > 0:
            vchain.append(
                f"vignette=angle=PI/{max(2.5, 4.5 - float(look['vignette'])):.2f}")
        if "noise" in filters and int(look.get("grain", 0)) > 0:
            vchain.append(f"noise=alls={int(look['grain'])}:allf=t+u")
        if look.get("letterbox"):
            vchain.append("drawbox=x=0:y=0:w=iw:h=ih*0.055:color=black:t=fill")
            vchain.append(
                "drawbox=x=0:y=ih-ih*0.055:w=iw:h=ih*0.055:color=black:t=fill")
    subs = None
    if args.subs:
        if "subtitles" not in filters:
            note("burned captions need an ffmpeg build with libass -- skipping")
        else:
            subs = write_srt(p, shots, [ffprobe_duration(c) for c in clips])
            base = 22 if style == "vox" else 20
            sub_style = (
                f"FontName=DejaVu Sans,FontSize={max(12, int(base * cfg['height'] / 1080))},"
                f"PrimaryColour={spec['sub_colour']},"
                f"OutlineColour={'&H00000000' if style == 'vox' else '&H64000000'},"
                f"Bold={spec['sub_bold']},BorderStyle=1,Outline={spec['sub_outline']},"
                f"Shadow=0,MarginV={spec['sub_margin']},Alignment=2")
            vchain.append(f"subtitles=filename='{subs}':force_style='{sub_style}'")

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(silent)]
    music = Path(args.music) if args.music else None
    if music and music.exists():
        cmd += ["-stream_loop", "-1", "-i", str(music)]
    cmd += ["-i", str(narration)]

    audio_map = "1:a"
    if music and music.exists():
        gain = float(cfg["audio"].get("music_gain", 0.14))
        cmd += ["-filter_complex",
                f"[0:v]{','.join(vchain) if vchain else 'null'}[v];"
                f"[2:a]volume={gain}[m];"
                f"[m][1:a]sidechaincompress=threshold=0.02:ratio=12:attack=20:"
                f"release=600[duck];"
                f"[duck][1:a]amix=inputs=2:duration=first:normalize=0[a]",
                "-map", "[v]", "-map", "[a]"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a"]
        if vchain:
            cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                   "-i", str(silent), "-i", str(narration), "-filter_complex",
                   f"[0:v]{','.join(vchain)}[v]", "-map", "[v]", "-map", "1:a"]

    out = p["out"] / f"{cfg['slug']}.mp4"
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart", "-shortest", str(out)]
    if args.draft:
        cmd[cmd.index("-crf") + 1] = "27"
        cmd[cmd.index("-preset") + 1] = "veryfast"
    run(cmd, quiet=True)
    note(f"wrote {out}  ({ffprobe_duration(out):.1f}s)")
    return 0


# -------------------------------------------------------------------- sheet

def cmd_sheet(args):
    p = load_project(args.dir)
    cfg = p["cfg"]
    film = p["out"] / f"{cfg['slug']}.mp4"
    if not film.exists():
        die(f"no film yet: {film}")
    dur = ffprobe_duration(film)
    n = args.n
    cols = 4
    rows = (n + cols - 1) // cols
    frames = p["pad"] / "sheet"
    frames.mkdir(parents=True, exist_ok=True)
    for old in frames.glob("*.jpg"):
        old.unlink()
    for i in range(n):
        t = dur * (i + 0.5) / n
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.2f}",
             "-i", str(film), "-frames:v", "1", "-vf", "scale=480:-1",
             str(frames / f"{i:02d}.jpg")])
    dest = p["out"] / "contact.jpg"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-framerate", "1",
         "-i", str(frames / "%02d.jpg"), "-vf",
         f"tile={cols}x{rows}:padding=6:color=0x1a1a1a", "-frames:v", "1", str(dest)])
    note(f"wrote {dest}")
    return 0


# -------------------------------------------------------------------- clean

def cmd_clean(args):
    p = project_paths(args.dir)
    for key in ("clips", "pad"):
        target = p[key]
        if target.exists():
            shutil.rmtree(target)
    note("dropped cached clips")
    return 0


# --------------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(prog="doc.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor")

    n = sub.add_parser("new")
    n.add_argument("dir")
    n.add_argument("--title")
    n.add_argument("--subtitle", default="")
    n.add_argument("--slug")
    n.add_argument("--width", type=int, default=1920)
    n.add_argument("--height", type=int, default=1080)
    n.add_argument("--fps", type=int, default=30)
    n.add_argument("--style", choices=list(STYLES), default="vox")
    n.add_argument("--force", action="store_true")

    a = sub.add_parser("archive")
    a.add_argument("dir")
    a.add_argument("--query", action="append", required=True)
    a.add_argument("--n", type=int, default=3)
    a.add_argument("--license", choices=["pd", "cc", "any"], default="cc")

    t = sub.add_parser("tts")
    t.add_argument("dir")
    t.add_argument("--voice", default="")
    t.add_argument("--force", action="store_true")
    t.add_argument("--offline", action="store_true")

    sub.add_parser("srt").add_argument("dir")

    b = sub.add_parser("build")
    b.add_argument("dir")
    b.add_argument("--draft", action="store_true")
    b.add_argument("--subs", action="store_true")
    b.add_argument("--music", default="")
    b.add_argument("--style", choices=list(STYLES), default=None,
                   help="override project.json style for this render")

    s = sub.add_parser("sheet")
    s.add_argument("dir")
    s.add_argument("--n", type=int, default=12)

    sub.add_parser("clean").add_argument("dir")

    args = ap.parse_args(argv)
    return {
        "doctor": cmd_doctor, "new": cmd_new, "archive": cmd_archive,
        "tts": cmd_tts, "srt": cmd_srt, "build": cmd_build,
        "sheet": cmd_sheet, "clean": cmd_clean,
    }[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
