#!/usr/bin/env python3
"""Check subtitle cues for readability, timing, and safe-zone fit.

    subtitle_check.py cues.srt
    subtitle_check.py cues.srt --script thai
    subtitle_check.py cues.srt --platform tiktok-ad --band 240,900,840,1080 --font-size 48
    subtitle_check.py plan.json --platform tiktok-ad          # reads plan.captions

Accepts .srt, .vtt, or an Edit Plan .json. Standard library only.
Exit 0 = clean, 1 = errors. --strict also fails on warnings.

The layout check measures each cue with the same width model the renderer should
use, wraps it to the band, and reports the block that would actually be drawn.
It is an estimate: confirm with a rendered frame before shipping.
"""
import argparse, json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ZONES = os.path.join(HERE, "..", "..", "platform-safe-zones", "references", "platforms.json")

MIN_DUR, MAX_DUR, MIN_GAP = 1.2, 7.0, 0.08
DEFAULT_LINE_HEIGHT, DEFAULT_PADDING = 1.35, 10

# per-script: max chars/second, average glyph advance as a fraction of font size
SCRIPTS = {
    "latin": {"cps": 20.0, "advance": 0.50, "spaced": True},
    "thai":  {"cps": 12.0, "advance": 0.58, "spaced": False},
    "cjk":   {"cps": 12.0, "advance": 1.00, "spaced": False},
    "arabic": {"cps": 16.0, "advance": 0.52, "spaced": True},
}

errors, warnings, notes = [], [], []


def err(m): errors.append(m)
def warn(m): warnings.append(m)


def detect_script(text):
    counts = {}
    for ch in text:
        if not ch.strip():
            continue
        try:
            name = unicodedata.name(ch)
        except ValueError:
            continue
        for key, tag in (("THAI", "thai"), ("CJK", "cjk"), ("HIRAGANA", "cjk"),
                         ("KATAKANA", "cjk"), ("ARABIC", "arabic"), ("LATIN", "latin")):
            if name.startswith(key):
                counts[tag] = counts.get(tag, 0) + 1
                break
    return max(counts, key=counts.get) if counts else "latin"


def is_combining(ch):
    """Thai/Arabic/Devanagari marks stack; they take no horizontal space."""
    return unicodedata.combining(ch) != 0 or unicodedata.category(ch) in ("Mn", "Me")


def visible_len(text):
    return sum(1 for ch in text if not is_combining(ch))


def text_width(text, font_size, script):
    """Approximate rendered width in px. Combining marks add no advance."""
    adv = SCRIPTS[script]["advance"]
    w = 0.0
    for ch in text:
        if is_combining(ch):
            continue
        if unicodedata.east_asian_width(ch) in ("W", "F"):
            w += font_size * 1.0
        elif ch == " ":
            w += font_size * 0.28
        else:
            w += font_size * adv
    return w


def wrap(text, max_px, font_size, script):
    """Wrap to the band width. Spaced scripts break on spaces; unspaced greedily."""
    lines = []
    for para in text.split("\n"):
        para = para.strip()
        if not para:
            continue
        if SCRIPTS[script]["spaced"]:
            cur = ""
            for word in para.split():
                cand = (cur + " " + word).strip()
                if cur and text_width(cand, font_size, script) > max_px:
                    lines.append(cur)
                    cur = word
                else:
                    cur = cand
            if cur:
                lines.append(cur)
        else:
            cur = ""
            for ch in para:
                if is_combining(ch):
                    cur += ch
                    continue
                if cur and text_width(cur + ch, font_size, script) > max_px:
                    lines.append(cur)
                    cur = ch
                else:
                    cur += ch
            if cur:
                lines.append(cur)
    return lines or [""]


def ts(v):
    v = v.replace(",", ".")
    parts = [float(p) for p in v.split(":")]
    while len(parts) < 3:
        parts.insert(0, 0.0)
    return parts[0] * 3600 + parts[1] * 60 + parts[2]


def parse_srt(raw):
    cues = []
    for block in re.split(r"\n\s*\n", raw.strip()):
        lines = [l for l in block.splitlines() if l.strip()]
        if not lines:
            continue
        if re.match(r"^\d+$", lines[0].strip()):
            lines = lines[1:]
        if not lines:
            continue
        m = re.match(r"\s*([\d:,.]+)\s*-->\s*([\d:,.]+)", lines[0])
        if not m:
            continue
        cues.append({"start": ts(m.group(1)), "end": ts(m.group(2)),
                     "text": "\n".join(lines[1:])})
    return cues


def load_cues(path):
    if path.lower().endswith(".json"):
        with open(path, encoding="utf-8") as fh:
            plan = json.load(fh)
        caps = plan.get("captions") or {}
        return caps.get("cues", []), caps.get("band"), plan
    with open(path, encoding="utf-8") as fh:
        raw = fh.read()
    raw = re.sub(r"^WEBVTT.*?\n\n", "", raw, flags=re.S)
    return parse_srt(raw), None, None


def zone_for(name):
    with open(ZONES, encoding="utf-8") as fh:
        zones = {k: v for k, v in json.load(fh).items() if not k.startswith("$")}
    if name not in zones:
        sys.exit("unknown platform %r" % name)
    return zones[name]


def danger(zone):
    w, h = zone["canvas"]
    out = []
    if zone["top"]:
        out.append((0, 0, w, zone["top"], "top UI"))
    if zone["bottom"]:
        out.append((0, h - zone["bottom"], w, zone["bottom"], "bottom UI"))
    if zone["left"]:
        out.append((0, 0, zone["left"], h, "left margin"))
    if zone["right"]:
        out.append((w - zone["right"], 0, zone["right"], h, "right margin"))
    r = zone.get("rail")
    if r:
        rh = h - zone["bottom"] - r["from_y"]
        if rh > 0:
            rx = w - r["w"] if r.get("side", "right") == "right" else 0
            out.append((rx, r["from_y"], r["w"], rh, "icon rail"))
    return out


def check_rules(cues, script, max_lines):
    prev_end = None
    for i, c in enumerate(cues):
        tag = "cue %d" % (i + 1)
        s, e = float(c["start"]), float(c["end"])
        dur = e - s
        if dur <= 0:
            err("%s: end is not after start" % tag)
            continue
        if prev_end is not None:
            if s < prev_end - 1e-6:
                err("%s: overlaps the previous cue" % tag)
            elif s - prev_end < MIN_GAP:
                warn("%s: only %.0f ms after the previous cue - cues will not visibly change"
                     % (tag, (s - prev_end) * 1000))
        prev_end = e

        if dur < MIN_DUR:
            err("%s: %.2fs - under %.1fs reads as a flicker" % (tag, dur, MIN_DUR))
        elif dur > MAX_DUR:
            warn("%s: %.2fs - over %.1fs should be split" % (tag, dur, MAX_DUR))

        n = visible_len(c["text"].replace("\n", ""))
        cps = n / dur
        limit = SCRIPTS[script]["cps"]
        if cps > limit:
            err("%s: %.1f chars/sec over %s (limit %.0f) - shorten it or hold it longer"
                % (tag, cps, script, limit))
        elif cps > limit * 0.85:
            warn("%s: %.1f chars/sec - close to the %s limit of %.0f"
                 % (tag, cps, script, limit))

        hard = c["text"].count("\n") + 1
        if hard > max_lines:
            err("%s: %d hard-wrapped lines - maximum is %d, split it into two cues"
                % (tag, hard, max_lines))


def check_layout(cues, band, zone, font_size, line_height, padding, script, max_lines):
    x1, y1, x2, y2 = band
    usable_w = (x2 - x1) - 2 * padding
    if usable_w <= 0:
        err("band is narrower than its padding")
        return

    if zone:
        for x, y, w, h, label in danger(zone):
            if x1 < x + w and x2 > x and y1 < y + h and y2 > y:
                err("band %s collides with %s (x %d-%d, y %d-%d)"
                    % (list(band), label, x, x + w, y, y + h))

    need = max_lines * font_size * line_height + 2 * padding
    have = y2 - y1
    if have < need:
        err("band is %.0f px tall but %d lines at %d px need %.0f px - "
            "the extra line will overflow" % (have, max_lines, font_size, need))

    worst = None
    for i, c in enumerate(cues):
        lines = wrap(c["text"], usable_w, font_size, script)
        if len(lines) > max_lines:
            err("cue %d wraps to %d lines in a %.0f px band - rewrite it or widen the band"
                % (i + 1, len(lines), usable_w))
        widest = max((text_width(l, font_size, script) for l in lines), default=0)
        if widest > usable_w + 0.5:
            err("cue %d: a line is %.0f px wide in %.0f px of usable width"
                % (i + 1, widest, usable_w))
        block_h = len(lines) * font_size * line_height
        # bottom-anchored, grows upward
        top = y2 - padding - block_h
        cx = (x1 + x2) / 2.0
        box = (cx - widest / 2.0, top, cx + widest / 2.0, y2 - padding)
        if worst is None or len(lines) > worst[0]:
            worst = (len(lines), i + 1, box)
        if zone:
            for x, y, w, h, label in danger(zone):
                if box[0] < x + w and box[2] > x and box[1] < y + h and box[3] > y:
                    err("cue %d (%d line(s), box %.0f,%.0f-%.0f,%.0f) collides with %s"
                        % (i + 1, len(lines), box[0], box[1], box[2], box[3], label))

    if worst:
        notes.append("worst case: cue %d at %d line(s), block %.0f,%.0f - %.0f,%.0f "
                     "(bottom-anchored at y=%d)"
                     % (worst[1], worst[0], worst[2][0], worst[2][1],
                        worst[2][2], worst[2][3], y2 - padding))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cues", help=".srt, .vtt, or an Edit Plan .json")
    ap.add_argument("--platform", help="key from platforms.json - enables the safe-zone check")
    ap.add_argument("--band", help="x1,y1,x2,y2 (defaults to the plan's captions.band)")
    ap.add_argument("--font-size", type=int, default=48)
    ap.add_argument("--line-height", type=float, default=DEFAULT_LINE_HEIGHT)
    ap.add_argument("--padding", type=int, default=DEFAULT_PADDING)
    ap.add_argument("--max-lines", type=int, default=2)
    ap.add_argument("--script", choices=sorted(SCRIPTS), help="default: auto-detect")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()

    try:
        cues, plan_band, _ = load_cues(a.cues)
    except (OSError, ValueError) as exc:
        print("cannot read cues: %s" % exc)
        return 1
    if not cues:
        print("no cues found in %s" % a.cues)
        return 1

    script = a.script or detect_script(" ".join(c["text"] for c in cues))
    print("%d cue(s), script detected as %s, %d px type\n" % (len(cues), script, a.font_size))

    check_rules(cues, script, a.max_lines)

    band = None
    if a.band:
        band = [float(v) for v in a.band.split(",")]
    elif plan_band:
        band = list(plan_band)
    zone = zone_for(a.platform) if a.platform else None

    if band:
        check_layout(cues, band, zone, a.font_size, a.line_height,
                     a.padding, script, a.max_lines)
    elif a.platform:
        warn("no band given - safe-zone layout not checked (pass --band x1,y1,x2,y2)")

    for n in notes:
        print("      " + n)
    for w in warnings:
        print("WARN  " + w)
    for e in errors:
        print("ERROR " + e)

    print()
    if errors:
        print("%d error(s), %d warning(s)" % (len(errors), len(warnings)))
        return 1
    if warnings and a.strict:
        print("0 errors, %d warning(s) - failing on --strict" % len(warnings))
        return 1
    print("OK - %d error(s), %d warning(s). Now check a rendered frame with the "
          "longest cue up." % (0, len(warnings)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
