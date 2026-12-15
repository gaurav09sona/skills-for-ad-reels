#!/usr/bin/env python3
"""
captions.py - word-timed captions for shorts and long videos.

  transcribe   audio/video -> words.json (faster-whisper, word timestamps; runs in the skill's .venv)
  ass          words.json|.srt -> animated .ass (presets: tiktok-bold, clean-minimal, karaoke, documental)
  srt          words.json -> .srt (phrase cues; for VEGAS, YouTube, players)
  overlay      words.json -> transparent video (ProRes 4444 .mov) or PNG sequence with alpha (for VEGAS / NLEs)
  titles       titles.json -> .ass (cinematic titles, lower thirds, hooks, end cards, progress bar)
  presets      list presets

Examples:
  python captions.py transcribe voice.wav -o voice.words.json --language en
  python captions.py ass voice.words.json -o caps.ass --preset tiktok-bold --size 1080x1920 --emphasis money,love
  python captions.py overlay voice.words.json -o caps.mov --size 1080x1920 --fps 30 --preset tiktok-bold
  python captions.py srt voice.words.json -o voice.srt

ffbuild.py uses this module directly for job tracks of type "captions" and "titles" (one .ass per format).
Fonts: the bundled OFL fonts in ../fonts are used through libass `fontsdir`, so output is identical on every OS.
Transcription needs faster-whisper: python -m venv .venv && .venv/bin/pip install faster-whisper (see docs/install.md);
this script re-runs itself with the skill's .venv interpreter when the current Python lacks it.
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys
for _s in (sys.stdout, sys.stderr):  # console-safe output: never crash on characters a legacy console can't show
    try:
        _s.reconfigure(errors="replace")
    except Exception:
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
FONTS_DIR = os.path.join(SKILL, "fonts")
sys.path.insert(0, HERE)
import safezones  # noqa: E402

# ------------------------------------------------------------------ words I/O

PUNCT_END = re.compile(r"[.!?…]$")
PUNCT_BREAK = re.compile(r"[,;:—–-]$")


def load_words(path):
    """words.json ({"words":[{"w","s","e"}...]}) or .srt (word times interpolated inside each cue)."""
    if path.lower().endswith(".srt"):
        return srt_to_words(open(path, encoding="utf-8-sig").read())
    d = json.load(open(path, encoding="utf-8"))
    ws = d["words"] if isinstance(d, dict) else d
    out = []
    for x in ws:
        if str(x["w"]).strip():
            w = dict(w=str(x["w"]).strip(), s=float(x["s"]), e=float(x["e"]))
            if "line" in x:          # lyric line index (lyrics.py align): phrases never cross a sung line
                w["line"] = x["line"]
            out.append(w)
    return merge_fragments(out)


def lines_to_words(lines):
    """[{"text", "start", "end"}, ...] (hand-timed lines, e.g. lyrics typed against the beat grid) -> words with
    times spread inside each line by word length (a first pass: proofread or align against the audio)"""
    out = []
    for li, ln in enumerate(lines):
        ws = str(ln["text"]).split()
        if not ws:
            continue
        s0, e0 = float(ln["start"]), float(ln["end"])
        tot = sum(len(w) + 2 for w in ws)
        t = s0
        for w in ws:
            d = (e0 - s0) * (len(w) + 2) / tot
            out.append({"w": w, "s": round(t, 3), "e": round(t + d * 0.92, 3), "line": li})
            t += d
    return out


def merge_fragments(words):
    """Whisper splits 'eighty-seven' -> 'eighty' '-seven' and "Della's" -> 'Della' "'s": glue them back."""
    out = []
    for w in words:
        if out and (w["w"][0] in "-'’" or re.match(r"[.,]\d", w["w"]) or re.fullmatch(r"[.,!?;:…%]+", w["w"])) and w["s"] - out[-1]["e"] < 0.15:
            out[-1]["w"] += w["w"]; out[-1]["e"] = w["e"]
        else:
            out.append(dict(w))
    return out


def srt_time(s):
    h, m, rest = s.strip().replace(".", ",").split(":")
    sec, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000.0


def srt_to_words(text):
    words = []
    for block in re.split(r"\n\s*\n", text.replace("\r", "")):
        lines = [l for l in block.split("\n") if l.strip()]
        k = next((i for i, l in enumerate(lines) if "-->" in l), None)
        if k is None:
            continue
        a, b = lines[k].split("-->")
        s, e = srt_time(a), srt_time(b.split()[0])
        toks = " ".join(re.sub(r"<[^>]+>|\{[^}]+\}", "", l) for l in lines[k + 1:]).split()
        toks = [t for t in toks if t not in ("-",)]
        if not toks:
            continue
        weights = [len(t) + 2 for t in toks]
        tot, acc = float(sum(weights)), 0.0
        for t, wgt in zip(toks, weights):
            ws = s + (e - s) * acc / tot
            acc += wgt
            words.append(dict(w=t, s=round(ws, 3), e=round(s + (e - s) * acc / tot, 3)))
    return words


def remap_words(words, keep):
    """Map words from source time to an edited timeline. keep = [(src_start, src_end, dst_start), ...].
    Words outside every kept range are dropped; words cut in the middle are clipped."""
    out = []
    for w in words:
        for a, b, d in keep:
            if w["e"] > a and w["s"] < b:
                s, e = max(w["s"], a), min(w["e"], b)
                if e - s < 0.04 and (w["e"] - w["s"]) > 0.08:
                    continue
                out.append(dict(w=w["w"], s=round(d + s - a, 3), e=round(d + e - a, 3)))
                break
    return out


def write_srt(words, path, max_chars=42, max_lines=2):
    cues = phrases(words, max_chars * max_lines, 7.0)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for i, c in enumerate(cues, 1):
            txt = wrap_text(" ".join(w["w"] for w in c), max_chars)
            f.write("%d\n%s --> %s\n%s\n\n" % (i, srt_ts(c[0]["s"]), srt_ts(c[-1]["e"]), txt))


def srt_ts(t):
    ms = int(round(t * 1000))
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def wrap_balanced(s, max_chars):
    """like wrap_text, but a 2-line result is balanced (no 'THE GIFT OF THE / MAGI' orphans)"""
    lines = wrap_text(s, max_chars).split("\n")
    if len(lines) != 2:
        return "\n".join(lines)
    words = s.split()
    best, bestd = None, 1e9
    for k in range(1, len(words)):
        a, b = " ".join(words[:k]), " ".join(words[k:])
        if max(len(a), len(b)) <= max_chars and abs(len(a) - len(b)) < bestd:
            best, bestd = (a, b), abs(len(a) - len(b))
    return "\n".join(best) if best else "\n".join(lines)


def wrap_text(s, max_chars):
    out, line = [], ""
    for w in s.split():
        if line and len(line) + 1 + len(w) > max_chars:
            out.append(line); line = w
        else:
            line = (line + " " + w).strip()
    if line:
        out.append(line)
    return "\n".join(out)


def fix_words(words, replace=(), drop=(), window=None):
    """Proofreading: replace=[("$1.87.", "One dollar and eighty-seven cents.")] splits the new text over the
    old word's time span (by length); drop=["us."] removes hallucinated words. window=(start,end) limits both."""
    out = []
    for w in words:
        inwin = window is None or (window[0] <= w["s"] < window[1])
        if inwin and w["w"] in drop:
            continue
        rep = dict(replace).get(w["w"]) if inwin else None
        if rep:
            toks = rep.split()
            wts = [len(t) + 1 for t in toks]
            tot, acc = float(sum(wts)), 0.0
            for t, k in zip(toks, wts):
                s0 = w["s"] + (w["e"] - w["s"]) * acc / tot
                acc += k
                out.append(dict(w=t, s=round(s0, 3), e=round(w["s"] + (w["e"] - w["s"]) * acc / tot, 3)))
        else:
            out.append(dict(w))
    return out


# ------------------------------------------------------------------ grouping

def chunks(words, max_words, max_chars, gap=0.35):
    """1-N words per 'hit': break on sentence punctuation, pauses and length."""
    out, cur = [], []
    for i, w in enumerate(words):
        if cur and (len(cur) >= max_words or len(" ".join(x["w"] for x in cur + [w])) > max_chars
                    or w["s"] - cur[-1]["e"] > gap or w.get("line", 0) != cur[-1].get("line", 0)):
            out.append(cur); cur = []
        cur.append(w)
        if PUNCT_END.search(w["w"]) or (PUNCT_BREAK.search(w["w"]) and len(cur) >= 2):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def phrases(words, max_chars, max_dur, gap=0.6):
    out, cur = [], []
    for w in words:
        if cur and (len(" ".join(x["w"] for x in cur + [w])) > max_chars or w["e"] - cur[0]["s"] > max_dur
                    or w["s"] - cur[-1]["e"] > gap or w.get("line", 0) != cur[-1].get("line", 0)):
            out.append(cur); cur = []
        cur.append(w)
        if PUNCT_END.search(w["w"]) and len(" ".join(x["w"] for x in cur)) > max_chars * 0.35:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


# ------------------------------------------------------------------ ASS helpers

def ass_color(hexrgb, alpha=0.0):
    """#RRGGBB + alpha 0 (opaque)..1 (transparent) -> &HAABBGGRR"""
    h = hexrgb.lstrip("#")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return "&H%02X%s%s%s" % (int(round(alpha * 255)), b.upper(), g.upper(), r.upper())


def ass_c(hexrgb):
    h = hexrgb.lstrip("#")
    return "&H%s%s%s&" % (h[4:6].upper(), h[2:4].upper(), h[0:2].upper())


def ass_time(t):
    t = max(0.0, t)
    cs = int(round(t * 100))
    return "%d:%02d:%02d.%02d" % (cs // 360000, cs // 6000 % 60, cs // 100 % 60, cs % 100)


def esc(s):
    return s.replace("\\", "\\\\").replace("{", "(").replace("}", ")").replace("\n", "\\N")


# average advance width per em for line-fitting (no font metrics in the stdlib)
# (measured on rendered frames: Poppins has tall line metrics, so glyphs are ~0.7 of the font size)
FONT_EM = {"Anton": 0.32, "Poppins ExtraBold": 0.30, "Poppins Bold": 0.30, "Poppins": 0.31,
           "Poppins Medium": 0.31, "Poppins Light": 0.30, "Bebas Neue": 0.27}


def text_width(s, font, size, spacing=0.0):
    up = sum(1 for c in s if c.isupper()) / max(1, len(s))
    return len(s) * (FONT_EM.get(font, 0.35) * (1 + 0.15 * up) * size + spacing)


def header(W, H, styles):
    L = ["[Script Info]", "; generated by captions.py (video-editing-pro)", "ScriptType: v4.00+",
         "PlayResX: %d" % W, "PlayResY: %d" % H, "WrapStyle: 2", "ScaledBorderAndShadow: yes",
         "YCbCr Matrix: TV.709", "", "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
         "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding"]
    for s in styles:
        L.append("Style: %(name)s,%(font)s,%(size)d,%(c1)s,%(c2)s,%(c3)s,%(c4)s,%(bold)d,0,0,0,100,100,%(spacing)s,0,%(bs)d,%(outline)s,%(shadow)s,%(align)d,%(ml)d,%(mr)d,%(mv)d,1" % s)
    L += ["", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    return L


def style(name, font, size, c1="#FFFFFF", c2="#FFFFFF", c3="#000000", c4="#000000", a1=0.0, a2=0.0, a3=0.0, a4=0.45,
          bold=0, spacing=0, bs=1, outline=0, shadow=0, align=5, ml=0, mr=0, mv=0):
    return dict(name=name, font=font, size=int(round(size)), c1=ass_color(c1, a1), c2=ass_color(c2, a2),
                c3=ass_color(c3, a3), c4=ass_color(c4, a4), bold=bold, spacing=fmt(spacing), bs=bs,
                outline=fmt(outline), shadow=fmt(shadow), align=align, ml=int(ml), mr=int(mr), mv=int(mv))


def fmt(x):
    return ("%.2f" % x).rstrip("0").rstrip(".") if isinstance(x, float) else str(x)


def dialogue(L, s, e, style_name, text, layer=0):
    if e - s >= 0.01:
        L.append("Dialogue: %d,%s,%s,%s,,0,0,0,,%s" % (layer, ass_time(s), ass_time(e), style_name, text))


# ------------------------------------------------------------------ presets

PRESETS = {
    "tiktok-bold": dict(
        desc="1-3 words per hit, UPPERCASE heavy sans, thick outline + drop shadow, pop-in, active word highlighted",
        font="Poppins ExtraBold", upper=True, words=3, chars=18, size_v=0.118, size_h=0.098,
        color="#FFFFFF", active="#FFE11A", emph="#3DFF7A", outline_v=0.0075, outline_h=0.0065, shadow=0.004,
        y_v=0.585, y_h=0.80, pop=True, mode="word"),
    "clean-minimal": dict(
        desc="sentence case, medium weight, soft shadow, up to 2 lines, gentle fades; active word full white, rest dimmed",
        font="Poppins Medium", upper=False, words=9, chars=34, chars_h=46, size_v=0.078, size_h=0.074,
        color="#FFFFFF", active="#FFFFFF", emph="#FFD166", outline_v=0.003, outline_h=0.0028, shadow=0.0025, outline_alpha=0.35,
        y_v=0.60, y_h=0.84, dim=0.35, mode="phrase-word"),
    "karaoke": dict(
        desc="one line (up to ~6 words) with a left-to-right colour sweep (\\kf) on every word",
        font="Poppins Bold", upper=False, words=6, chars=26, chars_h=40, size_v=0.092, size_h=0.076,
        color="#FFFFFF", active="#22D3EE", emph="#FFE11A", outline_v=0.006, outline_h=0.005, shadow=0.003,
        y_v=0.60, y_h=0.83, mode="karaoke"),
    "tiktok-bottom": dict(
        desc="TikTok-style captions low in the frame (just above the platform UI): 1-3 words per hit, heavy sans, pop-in, glow",
        font="Poppins ExtraBold", upper=True, words=3, chars=18, size_v=0.105, size_h=0.085,
        color="#FFFFFF", active="#FFE11A", emph="#3DFF7A", outline_v=0.007, outline_h=0.006, shadow=0.004,
        y_v=0.70, y_h=0.84, pop=True, mode="word", glow=True),
    "lyrics-bottom": dict(
        desc="song lyrics, one sung line at the bottom: the sung word lights up, the rest of the line waits dimmed",
        font="Poppins ExtraBold", upper=False, words=8, chars=26, chars_h=44, size_v=0.074, size_h=0.062,
        color="#FFFFFF", active="#FFFFFF", emph="#FFD400", outline_v=0.004, outline_h=0.0035, shadow=0.003,
        y_v=0.70, y_h=0.86, dim=0.55, mode="phrase-word", glow=True),
    "lyrics-pop": dict(
        desc="song lyrics word by word (1-2 words per hit), condensed heavy caps that pop on the vocal, glow",
        font="Anton", upper=True, words=2, chars=14, size_v=0.13, size_h=0.10,
        color="#FFFFFF", active="#FFFFFF", emph="#FF2D55", outline_v=0.004, outline_h=0.0035, shadow=0.004,
        y_v=0.68, y_h=0.80, pop=True, mode="word", glow=True),
    "lyrics-karaoke": dict(
        desc="song lyrics as a karaoke sweep: the line fills with colour as it is sung",
        font="Poppins Bold", upper=False, words=8, chars=26, chars_h=44, size_v=0.07, size_h=0.06,
        color="#FFFFFF", active="#22D3EE", emph="#FFE11A", outline_v=0.005, outline_h=0.004, shadow=0.003,
        y_v=0.70, y_h=0.86, mode="karaoke"),
    "documental": dict(
        desc="classic subtitles: phrase cues, light weight on a translucent box, bottom centre, slow fades",
        font="Poppins Medium", upper=False, words=14, chars=34, chars_h=52, size_v=0.066, size_h=0.054,
        color="#FFFFFF", active="#FFFFFF", emph="#FFFFFF", outline_v=0.012, outline_h=0.010, shadow=0,
        y_v=0.62, y_h=0.88, box=True, mode="phrase"),
}

DEFAULT_EMOJI = {"money": "💰", "dollar": "💵", "dollars": "💵", "cents": "🪙", "love": "❤️", "christmas": "🎄",
                 "gift": "🎁", "time": "⏰", "fire": "🔥", "idea": "💡", "warning": "⚠️", "fast": "⚡", "music": "🎵",
                 "sad": "😢", "happy": "😄", "win": "🏆", "secret": "🤫", "dinero": "💰", "amor": "❤️", "regalo": "🎁"}


def caption_layout(W, H, p, platform):
    vert = safezones.is_vertical(W, H)
    x0, y0, sw, sh = safezones.rect(W, H, platform if vert else "title")
    base = W if vert else H
    size = p["size_v" if vert else "size_h"] * base
    yc = p["y_v" if vert else "y_h"] * H
    # keep the block inside the safe rectangle (bottom edge of 2 lines)
    yc = min(yc, y0 + sh - size * 1.15)
    # always centred on the FRAME (centring on an asymmetric safe zone looks off-centre on a phone);
    # the width is limited symmetrically so neither side enters the platform UI
    xc = W / 2.0
    half = min(xc - x0, x0 + sw - xc)
    maxw = 2 * half * (0.96 if vert else 0.90)
    chars = p.get("chars" if vert else "chars_h", p["chars"])
    return dict(vert=vert, size=size, xc=xc, yc=yc, maxw=maxw, chars=chars,
                outline=p["outline_v" if vert else "outline_h"] * base, shadow=p["shadow"] * base)


def build_ass(words, W, H, preset="tiktok-bold", emphasis=None, emoji=False, emoji_map=None, platform="universal",
              offset=0.0, start=None, end=None, overrides=None):
    """words -> ASS text for a W x H frame. All times shifted by offset (s); optional [start,end) window."""
    p = dict(PRESETS[preset])
    p.update(overrides or {})
    lay = caption_layout(W, H, p, platform)
    emphasis = set(x.lower().strip(".,!?") for x in (emphasis or []))
    emap = dict(DEFAULT_EMOJI)
    emap.update(emoji_map or {})
    ws = merge_fragments([dict(w) for w in words])
    for w in ws:
        w["s"] += offset; w["e"] += offset
    if start is not None:
        ws = [w for w in ws if w["e"] > start]
    if end is not None:
        ws = [w for w in ws if w["s"] < end]
    size = lay["size"]
    st = style("Cap", p["font"], size, c1=p["color"], c2=p.get("c2", "#9CA3AF"), c3="#000000",
               c4="#000000", a4=0.35 if not p.get("box") else 0.45, bs=3 if p.get("box") else 1,
               outline=round(lay["outline"], 1), shadow=round(lay["shadow"], 1), align=5,
               a3=0.45 if p.get("box") else float(p.get("outline_alpha", 0.0)))
    stE = dict(st, name="Emoji", font="Noto Emoji", bold=0)
    L = header(W, H, [st, stE])
    pos = "\\pos(%d,%d)" % (lay["xc"], lay["yc"])
    blur = "\\blur%s" % fmt(round(max(0.6, lay["shadow"] * 0.5), 1)) if p["mode"] in ("phrase-word",) else ""

    def word_text(w):
        t = w["w"].upper() if p["upper"] else w["w"]
        return esc(t)

    def is_emph(w):
        return w["w"].lower().strip(".,!?¡¿\"'") in emphasis

    def emoji_for(group):
        if not emoji:
            return ""
        for w in group:
            e = emap.get(w["w"].lower().strip(".,!?¡¿\"'"))
            if e:
                return " {\\rEmoji\\fscx90\\fscy90}%s{\\r}" % e
        return ""

    def lines_for(group):
        """-> (lines, font scale): one line if it fits (shrinking up to 12 % first), else two balanced lines"""
        txt = [word_text(w) for w in group]
        full = " ".join(txt)
        wfull = text_width(full, p["font"], size)
        if wfull <= lay["maxw"] or len(group) == 1:
            return [list(range(len(group)))], min(1.0, lay["maxw"] / wfull) if wfull > 0 else 1.0
        if wfull * 0.88 <= lay["maxw"]:
            return [list(range(len(group)))], lay["maxw"] / wfull
        best, bestd = 1, 1e9
        for k in range(1, len(group)):
            a = text_width(" ".join(txt[:k]), p["font"], size); b = text_width(" ".join(txt[k:]), p["font"], size)
            d = max(a, b)
            if d < bestd:
                best, bestd = k, d
        return [list(range(best)), list(range(best, len(group)))], min(1.0, lay["maxw"] / bestd)

    mode = p["mode"]
    if mode == "word":
        groups = chunks(ws, p["words"], p["chars"])
        for gi, g in enumerate(groups):
            g_end = g[-1]["e"]
            nxt = groups[gi + 1][0]["s"] if gi + 1 < len(groups) else g_end + 0.6
            g_end = nxt if nxt - g_end < 0.45 else g_end + 0.2   # hold until the next hit if the gap is short
            lines, k = lines_for(g)
            fs = r"\fs%d" % round(size * k) if k < 0.999 else ""
            em = emoji_for(g)
            for wi, w in enumerate(g):
                s = g[0]["s"] if wi == 0 else w["s"]
                e = g[wi + 1]["s"] if wi + 1 < len(g) else g_end
                parts = []
                for li, idx in enumerate(lines):
                    seg = []
                    for j in idx:
                        ww = g[j]
                        col = p["emph"] if is_emph(ww) else (p["active"] if j == wi else p["color"])
                        sc = 108 if j == wi else 100
                        if wi == 0 and p.get("pop"):   # whole hit pops in: 70 % -> overshoot -> rest
                            anim = r"\fscx70\fscy70\t(0,90,\fscx%d\fscy%d)\t(90,160,\fscx%d\fscy%d)" % (sc + 6, sc + 6, sc, sc)
                        else:
                            anim = r"\fscx%d\fscy%d" % (sc, sc)
                        seg.append(r"{\c%s%s}" % (ass_c(col), anim) + word_text(ww))
                    parts.append(" ".join(seg))
                if p.get("glow"):
                    dialogue(L, s, e, "Cap", "{%s%s\\1a&HFF&\\3c%s\\3a&H60&\\bord%s\\blur%s\\shad0}" % (
                        pos, fs, ass_c(p.get("glowColor", p["active"])), fmt(round(size * 0.09, 1)), fmt(round(size * 0.18, 1)))
                        + r"\N".join(parts), layer=0)
                dialogue(L, s, e, "Cap", "{%s%s}" % (pos, fs) + r"\N".join(parts) + em, layer=1)
    elif mode in ("phrase-word", "phrase"):
        groups = phrases(ws, lay["chars"] * 2, 6.0)
        fade = 120 if mode == "phrase-word" else 200
        for gi, g in enumerate(groups):
            nxt = groups[gi + 1][0]["s"] if gi + 1 < len(groups) else g[-1]["e"] + 0.8
            g_end = min(nxt, g[-1]["e"] + 0.5)
            txt = [word_text(w) for w in g]
            # 2 balanced lines by characters
            full = " ".join(txt)
            if len(full) > lay["chars"]:
                best, bestd = 1, 1e9
                for k in range(1, len(g)):
                    d = max(len(" ".join(txt[:k])), len(" ".join(txt[k:])))
                    if d < bestd:
                        best, bestd = k, d
                brk = best
            else:
                brk = len(g)
            if mode == "phrase":
                body = " ".join(txt[:brk]) + ("\\N" + " ".join(txt[brk:]) if brk < len(g) else "")
                dialogue(L, g[0]["s"], g_end, "Cap", "{%s\\fad(%d,%d)}" % (pos, fade, fade) + body)
                continue
            dim = "&H%02X&" % int(p.get("dim", 0.35) * 255)
            for wi, w in enumerate(g):
                s = g[0]["s"] if wi == 0 else w["s"]
                e = g[wi + 1]["s"] if wi + 1 < len(g) else g_end
                seg = []
                for j, ww in enumerate(g):
                    a = "&H00&" if j <= wi else dim
                    col = p["emph"] if is_emph(ww) else p["color"]
                    seg.append("{\\1a%s\\c%s}" % (a, ass_c(col)) + txt[j] + ("\\N" if j == brk - 1 and brk < len(g) else " "))
                fad = "\\fad(%d,0)" % fade if wi == 0 else ""
                if wi == len(g) - 1:
                    fad += "\\fad(0,%d)" % fade if not fad else ""
                if p.get("glow"):
                    dialogue(L, s, e, "Cap", "{%s%s\\1a&HFF&\\3c%s\\3a&H90&\\bord%s\\blur%s\\shad0}" % (
                        pos, fad, ass_c(p.get("glowColor", p["emph"])), fmt(round(size * 0.08, 1)), fmt(round(size * 0.16, 1)))
                        + "".join(seg).rstrip().replace("\\1a", "\\2a"), layer=0)   # glow copy: fill stays invisible
                dialogue(L, s, e, "Cap", "{%s%s%s}" % (pos, blur, fad) + "".join(seg).rstrip(), layer=1)
    elif mode == "karaoke":
        groups = chunks(ws, p["words"], lay["chars"], gap=0.6)
        for gi, g in enumerate(groups):
            nxt = groups[gi + 1][0]["s"] if gi + 1 < len(groups) else g[-1]["e"] + 0.6
            g_end = min(nxt, g[-1]["e"] + 0.35)
            lines, k = lines_for(g)
            out, t = [], g[0]["s"]
            flat = [j for idx in lines for j in idx]
            for j in flat:
                ww = g[j]
                lead = max(0.0, ww["s"] - t)  # silence before a word joins its sweep (empty \k blocks leave artefacts)
                col = "{\\1c%s}" % ass_c(p["emph"]) if is_emph(ww) else ""
                sep = "\\N" if (len(lines) > 1 and j == lines[0][-1]) else " "
                out.append("{\\kf%d}%s%s%s" % (max(1, int(round((ww["e"] - ww["s"] + lead) * 100))), col, word_text(ww), sep))
                t = ww["e"]
            fs = r"\fs%d" % round(size * k) if k < 0.999 else ""
            text = "{%s%s\\fad(80,80)\\1c%s\\2c%s}" % (pos, fs, ass_c(p["active"]), ass_c("#FFFFFF")) + "".join(out).rstrip()
            dialogue(L, g[0]["s"] - 0.05, g_end, "Cap", text)
    txt = "\n".join(L) + "\n"
    if start is not None or end is not None:     # a caption held past `end` would sit on the end screen
        txt = clamp_ass(txt, start, end)
    return txt


def clamp_ass(text, start=None, end=None):
    """cut every Dialogue to [start, end) (seconds); lines entirely outside are dropped"""
    def ts(x):
        h, m, s_ = x.split(":")
        return int(h) * 3600 + int(m) * 60 + float(s_)
    out = []
    for line in text.splitlines():
        if line.startswith("Dialogue:"):
            head, rest = line.split(":", 1)
            parts = rest.split(",", 3)
            s0, s1 = ts(parts[1].strip()), ts(parts[2].strip())
            if start is not None:
                s0 = max(s0, float(start))
            if end is not None:
                s1 = min(s1, float(end))
            if s1 - s0 < 0.01:
                continue
            line = "%s:%s,%s,%s,%s" % (head, parts[0], ass_time(s0), ass_time(s1), parts[3])
        out.append(line)
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------ titles (cinematic, lower third, hook, end card, progress)

def build_titles_ass(items, W, H, platform="universal", accent="#FFD400", duration=None, boxes=None):
    """items: [{style, text, sub?, start, length, y?, plate?, ...}] -> ASS. Layout adapts to vertical/horizontal frames:
    everything is centred on the FRAME, sized for a phone on verticals, kept inside the platform safe zone.
    boxes (list) receives (start, end, x0, y0, x1, y1, label) of every text block for overlap checks."""
    vert = safezones.is_vertical(W, H)
    x0, y0, sw, sh = safezones.rect(W, H, platform if vert else "title")
    base = W if vert else H
    boxes = boxes if boxes is not None else []
    half = min(W / 2.0 - x0, x0 + sw - W / 2.0)           # symmetric usable half-width around the centre
    S = [style("Title", "Poppins Medium", 40, spacing=0, align=5, shadow=round(base * 0.003, 1), a4=0.5),
         style("TitleBold", "Poppins ExtraBold", 40, c3="#000000", outline=round(base * (0.007 if vert else 0.006), 1),
               shadow=round(base * 0.004, 1), align=5),
         style("Sub", "Poppins Medium", 40, align=5, shadow=round(base * 0.002, 1), a4=0.5),
         style("LTName", "Poppins Bold", 40, align=4),
         style("LTRole", "Poppins Medium", 40, c1="#E5E7EB", align=4),
         style("Box", "Poppins", 10, align=7, bs=1),
         style("Chapter", "Poppins Bold", 40, align=5, shadow=round(base * 0.002, 1))]
    L = header(W, H, S)
    for it in items:
        s0, ln = float(it["start"]), float(it["length"])
        s1 = s0 + ln
        kind = it.get("style", "cinematic")
        text = esc(it.get("text", ""))
        sub = esc(it.get("sub", ""))
        acc = it.get("accent", accent)
        label = "%s:%s" % (kind, it.get("text", "")[:18])
        if kind == "cinematic":
            # tracked caps that slowly open up + long fades; medium weight (thin weights vanish on bright skies)
            y = it.get("y", 0.40 if vert else 0.5) * H
            size = base * (0.11 if vert else 0.095) * it.get("scale", 1.0)
            sp0, sp1 = size * (0.22 if vert else 0.30), size * (0.32 if vert else 0.45)
            up = text.upper()
            lines_ = [up]
            est = text_width(up, "Poppins Medium", size, sp1)
            if est > 2 * half * 0.94 / 0.8 and " " in up and it.get("wrap", True):
                # it would shrink below 80 %: two balanced lines read better than one tiny line (verticals)
                ws_ = up.split()
                lines_ = list(min(((" ".join(ws_[:k]), " ".join(ws_[k:])) for k in range(1, len(ws_))),
                                  key=lambda ab: max(len(ab[0]), len(ab[1]))))
                est = max(text_width(t, "Poppins Medium", size, sp1) for t in lines_)
            if est > 2 * half * 0.94:
                k = 2 * half * 0.94 / est
                size *= k; sp0 *= k; sp1 *= k
            nl = len(lines_)
            fd = int(min(900, ln * 1000 * 0.25))   # fades never eat the hold: full opacity for at least half the time
            dialogue(L, s0, s1, "Title", "{\\pos(%d,%d)\\fs%d\\fsp%s\\t(0,%d,\\fsp%s)\\blur0.6\\fad(%d,%d)}%s" % (
                W / 2, y, size, fmt(round(sp0, 1)), int(ln * 1000), fmt(round(sp1, 1)), fd, fd, "\\N".join(lines_)))
            half_h = size * (0.45 + 0.6 * (nl - 1))
            ty, by = y - half_h, y + half_h
            if sub:
                fs = max(size * 0.42, base * 0.032)
                sy = y + half_h + size * 0.5
                dialogue(L, s0 + 0.5, s1, "Sub", "{\\pos(%d,%d)\\fs%d\\fsp%s\\fad(900,900)\\1c%s}%s" % (
                    W / 2, sy, fs, fmt(round(fs * 0.35, 1)), ass_c("#E5E7EB"), sub.upper()))
                by = sy + fs * 0.5
            w_ = min(2 * half, max(text_width(t, "Poppins Medium", size, sp1) for t in lines_))
            boxes.append((s0, s1, W / 2 - w_ / 2, ty, W / 2 + w_ / 2, by, label))
        elif kind == "lower-third":
            fs_n, fs_r = base * (0.070 if vert else 0.075), base * (0.048 if vert else 0.050)
            if vert:   # verticals: top of the safe zone (the bottom belongs to captions and the platform UI)
                lx, ly = x0 + base * 0.01, y0 + sh * it.get("y", 0.02)
            else:
                lx, ly = W * 0.07, H * it.get("y", 0.72)
            bw, bh = max(4, base * 0.008), fs_n * 0.95 + (fs_r * 1.15 if sub else 0) + base * 0.025
            wbox = max(text_width(text, "Poppins Bold", fs_n), text_width(sub, "Poppins Medium", fs_r)) + base * 0.06
            wbox = min(wbox, (x0 + sw if vert else W * 0.93) - lx - bw)
            dialogue(L, s0, s1, "Box", "{\\pos(%d,%d)\\p1\\1c%s\\bord0\\shad0\\fscy0\\t(0,180,\\fscy100)\\fad(0,250)}m 0 0 l %d 0 %d %d 0 %d{\\p0}" % (
                lx, ly, ass_c(acc), bw, bw, bh, bh))
            clip0 = "\\clip(%d,%d,%d,%d)" % (lx + bw, ly - 4, lx + bw + 1, ly + bh + 4)
            clip1 = "\\clip(%d,%d,%d,%d)" % (lx + bw, ly - 4, lx + bw + wbox, ly + bh + 4)
            dialogue(L, s0 + 0.12, s1, "Box", "{\\pos(%d,%d)\\p1\\1c%s\\1a&H30&\\bord0\\shad0%s\\t(0,320,\\accel(0.5)%s)\\fad(0,250)}m 0 0 l %d 0 %d %d 0 %d{\\p0}" % (
                lx + bw, ly, ass_c("#0B0F14"), clip0, clip1, wbox, wbox, bh, bh))
            tx = lx + bw + base * 0.025
            yn = ly + base * 0.0125 + fs_n * 0.5
            dialogue(L, s0 + 0.25, s1, "LTName", "{\\move(%d,%d,%d,%d,0,260)\\fs%d%s\\t(0,320,%s)\\fad(120,250)}%s" % (
                tx - base * 0.03, yn, tx, yn, fs_n, clip0, clip1, text), layer=1)
            if sub:
                yr = yn + fs_n * 0.55 + fs_r * 0.6
                dialogue(L, s0 + 0.35, s1, "LTRole", "{\\move(%d,%d,%d,%d,0,260)\\fs%d%s\\t(0,320,%s)\\fad(120,250)\\1c%s}%s" % (
                    tx - base * 0.03, yr, tx, yr, fs_r, clip0, clip1, ass_c(acc), sub), layer=1)
            boxes.append((s0, s1, lx, ly, lx + bw + wbox, ly + bh, label))
        elif kind in ("hook", "end-card"):
            y = it.get("y", (0.24 if kind == "hook" else 0.42) if vert else (0.22 if kind == "hook" else 0.45)) * H
            size = base * (0.105 if vert else 0.12) * it.get("scale", 1.0)
            up = text.upper()
            maxw = 2 * half * 0.96
            nch = max(6, int(maxw / (FONT_EM["Poppins ExtraBold"] * 1.15 * size)))
            lines = wrap_balanced(up, nch).split("\n")
            widest = max(text_width(l, "Poppins ExtraBold", size) for l in lines)
            if widest > maxw:
                size *= maxw / widest
                widest = maxw
            lh = size * 1.05
            body = "\\N".join(lines)
            hl = it.get("highlight")
            if hl:
                body = body.replace(hl.upper(), "{\\c%s}%s{\\c&HFFFFFF&}" % (ass_c(acc), hl.upper()))
            top = y - lh * len(lines) / 2
            bot = y + lh * len(lines) / 2
            fs = max(size * 0.5, base * 0.036)
            pad = size * 0.35 if it.get("plate") else 0
            subw = text_width(sub, "Poppins Medium", fs) if sub else 0
            if subw > 2 * half - 2 * pad:          # long subtitle: smaller type, never outside the safe zone
                fs *= (2 * half - 2 * pad) / subw
                subw = 2 * half - 2 * pad
            if it.get("plate"):   # one plate behind title AND subtitle, clamped to the symmetric safe width
                pw_ = min(2 * half, max(widest, subw) + 2 * pad)
                ph_ = bot - top + pad + (fs * 2.0 if sub else 0)
                dialogue(L, s0, s1, "Box", "{\\pos(%d,%d)\\p1\\1c%s\\1a&H30&\\bord0\\shad0\\fad(120,200)}m 0 0 l %d 0 %d %d 0 %d{\\p0}" % (
                    W / 2 - pw_ / 2, top - pad / 2, ass_c(it.get("plateColor", "#0B0F14")), pw_, pw_, ph_, ph_))
            dialogue(L, s0, s1, "TitleBold", "{\\pos(%d,%d)\\fs%d\\fscx60\\fscy60\\t(0,110,\\fscx106\\fscy106)\\t(110,190,\\fscx100\\fscy100)\\fad(0,200)}%s" % (
                W / 2, y, size, body), layer=1)
            if sub:
                dialogue(L, s0 + 0.2, s1, "Sub", "{\\pos(%d,%d)\\fs%d\\fad(200,200)}%s" % (W / 2, bot + fs * 0.75, fs, sub), layer=1)
                bot += fs * 1.6
            boxes.append((s0, s1, W / 2 - max(widest, subw) / 2, top, W / 2 + max(widest, subw) / 2, bot, label))
        elif kind == "callout":
            # gaming / sports hit text ("DOUBLE KILL", "+1", "CLUTCH"): slams in (160 % -> 94 % -> 100 %), tilted,
            # accent colour, thick outline; short (0.6-1.2 s)
            y = it.get("y", 0.30 if vert else 0.28) * H
            size = base * (0.13 if vert else 0.12) * it.get("scale", 1.0)
            up = text.upper()
            w_ = text_width(up, "Poppins ExtraBold", size)
            if w_ > 2 * half * 0.95:
                size *= 2 * half * 0.95 / w_
                w_ = 2 * half * 0.95
            rot = it.get("rotate", -6)
            dialogue(L, s0, s1, "TitleBold", "{\\pos(%d,%d)\\fs%d\\1c%s\\bord%s\\frz%s\\fscx160\\fscy160\\t(0,90,\\fscx94\\fscy94\\frz%s)"
                     "\\t(90,160,\\fscx100\\fscy100)\\fad(0,180)}%s" % (W / 2, y, size, ass_c(acc), fmt(round(base * 0.009, 1)),
                                                                     fmt(rot * 2), fmt(rot), up), layer=2)
            if sub:
                fs = size * 0.45
                dialogue(L, s0 + 0.05, s1, "TitleBold", "{\\pos(%d,%d)\\fs%d\\frz%s\\fad(60,180)}%s" % (W / 2, y + size * 0.85, fs, fmt(rot), sub.upper()), layer=2)
            boxes.append((s0, s1, W / 2 - w_ / 2, y - size * 0.6, W / 2 + w_ / 2, y + size * (1.2 if sub else 0.6), label))
        elif kind == "chapter":
            y = it.get("y", 0.12 if not vert else (y0 / H + 0.03)) * H
            fs = base * (0.050 if vert else 0.042)
            w_ = text_width(text.upper(), "Poppins Bold", fs, fs * 0.2)
            pad = fs * 0.5
            if it.get("plate", True):   # small labels sit on unknown footage: backing plate by default
                dialogue(L, s0, s1, "Box", "{\\pos(%d,%d)\\p1\\1c&H140F0B&\\1a&H40&\\bord0\\shad0\\fad(250,250)}m 0 0 l %d 0 %d %d 0 %d{\\p0}" % (
                    W / 2 - w_ / 2 - pad, y - fs * 0.7, w_ + 2 * pad, w_ + 2 * pad, fs * 1.4, fs * 1.4))
            dialogue(L, s0, s1, "Chapter", "{\\pos(%d,%d)\\fs%d\\fsp%s\\fad(250,250)\\1c%s}%s" % (W / 2, y, fs, fmt(round(fs * 0.2, 1)), ass_c(acc), text.upper()), layer=1)
            boxes.append((s0, s1, W / 2 - w_ / 2, y - fs * 0.6, W / 2 + w_ / 2, y + fs * 0.6, label))
        elif kind == "progress":
            d = float(it.get("length", duration or ln))
            hpx = max(4, round(base * (0.008 if vert else 0.006)))
            # always full width, edge to edge, on the very top (default) or bottom edge: an inset line that follows
            # the (asymmetric) platform safe zone looks short and off-centre
            bx, bw2 = 0, W
            by = 0 if it.get("position", "top" if vert else "bottom") == "top" else H - hpx
            col = it.get("color", acc)
            dialogue(L, s0, s1, "Box", "{\\pos(%d,%d)\\p1\\1c&HFFFFFF&\\1a&HB0&\\bord0\\shad0}m 0 0 l %d 0 %d %d 0 %d{\\p0}" % (bx, by, bw2, bw2, hpx, hpx))
            # a negative start (segmented renders) continues the bar from where it was instead of restarting it
            done = max(0.0, -s0) / d if d else 0.0
            dialogue(L, max(0.0, s0), s1, "Box", "{\\pos(%d,%d)\\p1\\1c%s\\bord0\\shad0\\fscx%s\\t(0,%d,\\fscx100)}m 0 0 l %d 0 %d %d 0 %d{\\p0}" % (
                bx, by, ass_c(col), fmt(round(100 * done, 2)), int(max(1, (d - max(0.0, -s0)) * 1000)), bw2, bw2, hpx, hpx), layer=1)
        else:
            raise ValueError("unknown title style '%s' (cinematic, lower-third, hook, end-card, callout, chapter, progress)" % kind)
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ rendering helpers

def ff_escape_path(p):
    """path for a filter argument: forward slashes, escape the drive colon and quotes"""
    p = os.path.abspath(p).replace("\\", "/")
    return p.replace(":", "\\:").replace("'", "\\'")


def shift_ass(text, dt):
    """shift every Dialogue start/end of an .ass by dt seconds (events that end before 0 are dropped)"""
    def ts(x):
        h, m, s_ = x.split(":")
        return int(h) * 3600 + int(m) * 60 + float(s_)
    out = []
    for line in text.splitlines():
        if line.startswith("Dialogue:"):
            head, rest = line.split(":", 1)
            parts = rest.split(",", 3)
            s0, s1 = ts(parts[1].strip()) + dt, ts(parts[2].strip()) + dt
            if s1 <= 0:
                continue
            line = "%s:%s,%s,%s,%s" % (head, parts[0], ass_time(max(0.0, s0)), ass_time(s1), parts[3])
        out.append(line)
    return "\n".join(out) + "\n"


def ass_filter(ass_path):
    return "ass=filename='%s':fontsdir='%s':alpha=1" % (ff_escape_path(ass_path), ff_escape_path(FONTS_DIR))   # alpha=1: text also writes the alpha channel (transparent overlays)


def render_overlay(ass_text, out, W, H, fps, duration, workdir=None):
    """ASS -> transparent ProRes 4444 .mov (or PNG sequence if out has no extension / ends with %05d.png)."""
    workdir = workdir or os.path.dirname(os.path.abspath(out))
    ass_path = os.path.splitext(os.path.abspath(out))[0] + ".ass"
    with open(ass_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(ass_text)
    src = "color=c=black@0:s=%dx%d:r=%s:d=%s,format=rgba,%s" % (W, H, fps, duration, ass_filter(ass_path))
    if out.lower().endswith(".png") or "%" in out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-y", "-f", "lavfi", "-i", src, "-c:v", "png", out]
    else:
        cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-y", "-f", "lavfi", "-i", src, "-c:v", "prores_ks",
               "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "16", "-vendor", "apl0", out]
    subprocess.run(cmd, check=True, cwd=workdir)
    return out


# ------------------------------------------------------------------ transcription

def venv_python():
    for p in (os.path.join(SKILL, ".venv", "Scripts", "python.exe"), os.path.join(SKILL, ".venv", "bin", "python")):
        if os.path.exists(p):
            return p
    return None


def add_cuda_dlls():
    """Windows: CUDA 12 runtime from pip wheels (nvidia-cublas-cu12, nvidia-cudnn-cu12) inside the venv."""
    if os.name != "nt":
        return
    import site
    for sp in site.getsitepackages():
        root = os.path.join(sp, "nvidia")
        if os.path.isdir(root):
            for sub in os.listdir(root):
                b = os.path.join(root, sub, "bin")
                if os.path.isdir(b):
                    os.add_dll_directory(b)
                    os.environ["PATH"] = b + os.pathsep + os.environ.get("PATH", "")


def transcribe(media, out, model="small", language=None, device="auto", prompt=None, vad=True, music=False):
    """music=True: sung / rapped vocals - no VAD (it classifies singing over a beat as non-speech and returns nothing),
    no_speech_threshold 0.9, temperature fallback; pass a vocal stem or a vocal-band mix (lyrics.py does both)."""
    if music:
        vad = False
    try:
        add_cuda_dlls()
        from faster_whisper import WhisperModel
    except ImportError:
        vp = venv_python()
        if vp and os.path.abspath(sys.executable).lower() != os.path.abspath(vp).lower():
            args = [vp, os.path.abspath(__file__), "transcribe", media, "-o", out, "--model", model, "--device", device]
            if language:
                args += ["--language", language]
            if prompt:
                args += ["--prompt", prompt]
            if not vad:
                args += ["--no-vad"]
            if music:
                args += ["--music"]
            return subprocess.run(args).returncode
        sys.exit("faster-whisper is not installed. Create the skill venv: see docs/install.md (python -m venv .venv; pip install faster-whisper)")
    models = os.environ.get("VEP_MODELS") or os.path.join(SKILL, ".models")
    if device == "auto":
        try:
            import ctranslate2
            device = "cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu"
        except Exception:
            device = "cpu"
    compute = "float16" if device == "cuda" else "int8"
    # decode with the system ffmpeg (16 kHz mono float32): avoids PyAV version breakage and handles any container
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-i", media, "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    try:
        wm = WhisperModel(model, device=device, compute_type=compute, download_root=models)
        segs, info = wm.transcribe(audio, language=language, word_timestamps=True, vad_filter=vad, no_speech_threshold=0.9 if music else 0.6,
                                   initial_prompt=prompt, condition_on_previous_text=False)
        segs = list(segs)
    except Exception as e:  # CUDA libraries missing etc. -> CPU
        if device == "cpu":
            raise
        print("cuda failed (%s); retrying on CPU" % str(e).splitlines()[0][:120], file=sys.stderr)
        wm = WhisperModel(model, device="cpu", compute_type="int8", download_root=models)
        segs, info = wm.transcribe(audio, language=language, word_timestamps=True, vad_filter=vad, no_speech_threshold=0.9 if music else 0.6,
                                   initial_prompt=prompt, condition_on_previous_text=False)
        segs = list(segs)
        device = "cpu"
    words, segments = [], []
    for s in segs:
        segments.append(dict(s=round(s.start, 3), e=round(s.end, 3), text=s.text.strip()))
        for w in (s.words or []):
            words.append(dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3), p=round(w.probability, 3)))
    d = dict(source=os.path.basename(media), language=info.language, model=model, device=device,
             duration=round(info.duration, 3), words=words, segments=segments)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print("words: %d  segments: %d  language: %s  device: %s -> %s" % (len(words), len(segments), info.language, device, out))
    return 0


# ------------------------------------------------------------------ CLI

def parse_size(s):
    m = re.match(r"^(\d+)x(\d+)$", s or "")
    if not m:
        raise argparse.ArgumentTypeError("size must be WIDTHxHEIGHT, e.g. 1080x1920")
    return int(m.group(1)), int(m.group(2))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Word-timed animated captions (ASS/SRT/alpha overlay) + transcription.",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("transcribe", help="audio/video -> words.json (faster-whisper)")
    t.add_argument("media"); t.add_argument("-o", "--out", required=True)
    t.add_argument("--model", default="small", help="tiny|base|small|medium|large-v3 (default small)")
    t.add_argument("--language", help="ISO code (en, es, ...); default: auto-detect")
    t.add_argument("--device", default="auto", choices=["auto", "cuda", "cpu"])
    t.add_argument("--prompt", help="initial prompt: names/terms to spell right")
    t.add_argument("--no-vad", action="store_true", help="no voice-activity filter (songs: VAD drops sung words)")
    t.add_argument("--music", action="store_true", help="sung/rapped vocals: no VAD, no_speech_threshold 0.9 (see lyrics.py)")
    for name, hlp in (("ass", "words -> .ass"), ("overlay", "words -> alpha .mov / PNG sequence")):
        a = sub.add_parser(name, help=hlp)
        a.add_argument("words", help="words.json or .srt"); a.add_argument("-o", "--out", required=True)
        a.add_argument("--preset", default="tiktok-bold", choices=sorted(PRESETS))
        a.add_argument("--size", type=parse_size, default=(1080, 1920), help="WxH (default 1080x1920)")
        a.add_argument("--platform", default="universal", help="safe zone: universal|tiktok|reels|shorts (vertical)")
        a.add_argument("--emphasis", default="", help="comma-separated keywords in the accent colour")
        a.add_argument("--emoji", action="store_true", help="append an emoji to hits containing mapped keywords")
        a.add_argument("--offset", type=float, default=0.0, help="shift all times (s)")
        if name == "overlay":
            a.add_argument("--fps", default="30"); a.add_argument("--duration", type=float)
    s = sub.add_parser("srt", help="words -> .srt"); s.add_argument("words"); s.add_argument("-o", "--out", required=True)
    s.add_argument("--max-chars", type=int, default=42)
    ti = sub.add_parser("titles", help="titles JSON (list of items) -> .ass")
    ti.add_argument("items"); ti.add_argument("-o", "--out", required=True)
    ti.add_argument("--size", type=parse_size, default=(1920, 1080))
    fx = sub.add_parser("fix", help="proofread a words file: replace / drop words, keep timings")
    fx.add_argument("words"); fx.add_argument("-o", "--out", required=True)
    fx.add_argument("--replace", action="append", default=[], help="OLD=>NEW (NEW may be several words)")
    fx.add_argument("--drop", action="append", default=[], help="word to delete (hallucination)")
    fx.add_argument("--window", nargs=2, type=float, help="only between these source times (s)")
    fx.add_argument("--range", nargs=2, type=float, help="keep only words inside this range (s)")
    sub.add_parser("presets", help="list caption presets")
    a = ap.parse_args(argv)

    if a.cmd == "presets":
        for k, v in PRESETS.items():
            print("%-14s %s" % (k, v["desc"]))
        return 0
    if a.cmd == "transcribe":
        return transcribe(a.media, a.out, a.model, a.language, a.device, a.prompt, vad=not a.no_vad, music=a.music)
    if a.cmd == "fix":
        ws = load_words(a.words)
        if a.range:
            ws = [w for w in ws if a.range[0] <= w["s"] < a.range[1]]
        ws = fix_words(ws, [tuple(r.split("=>", 1)) for r in a.replace], a.drop, tuple(a.window) if a.window else None)
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump({"words": ws, "fixed": True}, f, ensure_ascii=False, indent=0)
        print("fixed:", a.out, "(%d words)" % len(ws)); return 0
    if a.cmd == "srt":
        write_srt(load_words(a.words), a.out, a.max_chars)
        print("srt:", a.out); return 0
    if a.cmd == "titles":
        items = json.load(open(a.items, encoding="utf-8"))
        W, H = a.size
        open(a.out, "w", encoding="utf-8", newline="\n").write(build_titles_ass(items, W, H))
        print("ass:", a.out); return 0
    W, H = a.size
    words = load_words(a.words)
    txt = build_ass(words, W, H, a.preset, [x for x in a.emphasis.split(",") if x], a.emoji, platform=a.platform, offset=a.offset)
    if a.cmd == "ass":
        open(a.out, "w", encoding="utf-8", newline="\n").write(txt)
        print("ass:", a.out, "(%d words)" % len(words)); return 0
    dur = a.duration or (max(w["e"] for w in words) + a.offset + 0.5)
    render_overlay(txt, a.out, W, H, a.fps, dur)
    print("overlay:", a.out); return 0


if __name__ == "__main__":
    sys.exit(main())
