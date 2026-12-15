#!/usr/bin/env python3
"""Verify a finished motion-hack prompt (English plus Chinese) before it is pasted into Seedance.

The mechanical rules of the skill lived only in text. This script checks the ones a script can.

Usage: python verify_prompt.py <prompt.txt>

The file holds the English prompt first, then the Chinese one (it starts at the [整体设定] tag).

FAIL when:
  - a tag section of the template is missing in either language, or a [placeholder] is left unfilled;
  - a beat in [SHOT TIMELINE] is shorter than 1.4 s, or the two languages disagree on the timeline;
  - an engineering spec appears (percentages, degrees, pixel sizes, opacity numbers);
  - the text rule is missing or weakened: text never covers the face, above the head or below the
    chin only, inside the central band of the frame (the safe zone for an Instagram Reel), and the
    [TEXT ANIMATION] line puts no text in the middle of the frame or over the face;
  - a style in [STYLES] does not repeat the full-frame rule (edge to edge, background included), or
    the two languages list a different number of styles;
  - the full spoken line is missing, or differs between the two languages;
  - a caption-versus-speech meta-warning is written ("the text is not the script"): it makes the
    model speak only the captions.

WARNING when a beat's lip-sync phrase is not part of the full spoken line, the full line is
repeated, beats overlap, or the last beat ends after the duration declared in [OVERALL].

Exit 0 on PASS, 1 on FAIL. Standard library only.
"""
import re
import sys
from pathlib import Path

MIN_BEAT_S = 1.4
BEAT_TOL = 0.05
ZH_START = "[整体设定]"

TAG_RE = re.compile(r"^\[([^\]\n]{1,60})\][ \t]*(.*)$")
PLACEHOLDER_RE = re.compile(r"\[[^\]\n]{1,80}\]")
QUOTE_RE = re.compile(r"[\"“]([^\"”\n]{2,400})[\"”]")
LIPSYNC_RE = re.compile(r"lip-sync\s*[\"“]([^\"”\n]+)[\"”]", re.I)

LANGS = {
    "English": {
        "tags": ["OVERALL", "MATERIAL", "CHARACTER CONSISTENCY", "FULL-FRAME RULE", "IDENTITY ANCHOR", "STYLES",
                 "FULL SPOKEN LINE", "LIP-SYNC", "TEXT RULE", "TEXT ANIMATION", "MOTION GRAPHICS", "CONTINUOUS MOTION",
                 "BEAT HITS", "ANIMATED TRANSITIONS", "BACKGROUND ANIMATION", "SFX", "SHOT TIMELINE", "QUALITY"],
        "overall": "OVERALL", "styles": "STYLES", "spoken": "FULL SPOKEN LINE", "rule": "TEXT RULE",
        "anim": "TEXT ANIMATION", "timeline": "SHOT TIMELINE",
        "window": re.compile(r"(\d+(?:\.\d+)?)\s*s?\s+to\s+(\d+(?:\.\d+)?)\s*s?\b", re.I),
        "duration": re.compile(r"\babout\s+(\d+(?:\.\d+)?)\s*s\b", re.I),
        "style_split": re.compile(r"\bStyle\s+\d+\b", re.I),
        "full_frame": re.compile(r"full[- ]frame|edge to edge|entire frame", re.I),
        "face": (r"never (?:covers|over) the face", "'never covers the face'"),
        "chin": (r"above the head or below the chin", "'above the head or below the chin only'"),
        "safe": "central band",
        "spec": re.compile(r"\b\d+(?:\.\d+)?\s*(?:%|percent\b|degrees?\b|deg\b|px\b|pixels?\b|dpi\b)|°"
                           r"|\bopacity\b\s*(?:of\s*)?[:=]?\s*\d|\b\d{3,4}\s*[x×]\s*\d{3,4}\b", re.I),
        "meta": re.compile(r"(?:text|captions?|words?)\s+(?:is|are)\s+not\s+(?:the\s+)?(?:script|speech|dialogue|spoken)"
                           r"|\bnot\s+the\s+script\b|\b(?:do not|don't|never)\s+read\s+(?:out\s+)?(?:the\s+)?(?:on-screen\s+)?"
                           r"(?:text|captions?)|\bignore\s+the\s+(?:on-screen\s+)?(?:text|captions?)", re.I),
        "bad_pos": re.compile(r"\b(?:center|centre|centered|centred|middle|mouth|over the (?:face|head|eyes)|"
                              r"on the (?:face|forehead)|across the face)\b", re.I),
        "negated": re.compile(r"never over the face", re.I),
    },
    "Chinese": {
        "tags": ["整体设定", "素材", "人物一致性", "满屏规则", "身份锚定", "风格", "完整台词", "最重要", "文字规则", "文字动画",
                 "动态图形", "全程动效", "打点", "动画转场", "背景动画", "音效", "分镜时间轴", "质量"],
        "overall": "整体设定", "styles": "风格", "spoken": "完整台词", "rule": "文字规则",
        "anim": "文字动画", "timeline": "分镜时间轴",
        "window": re.compile(r"(\d+(?:\.\d+)?)\s*(?:秒|s)?\s*到\s*(\d+(?:\.\d+)?)"),
        "duration": re.compile(r"约\s*(\d+(?:\.\d+)?)\s*秒"),
        "style_split": re.compile(r"风格\s*\d+"),
        "full_frame": re.compile(r"满屏|边到边|整个画面"),
        "face": (r"绝不盖脸", "'绝不盖脸' (never covers the face)"),
        "chin": (r"头顶上方.*下巴下方|下巴下方.*头顶上方", "'头顶上方或下巴下方' (above the head or below the chin only)"),
        "safe": "中央区域",
        "spec": re.compile(r"\d+(?:\.\d+)?\s*(?:%|％|度|像素|px)|百分之\s*\d+|透明度\s*\d"),
        "meta": re.compile(r"文字不是台词|字幕不是台词|不要读(?:出)?(?:屏幕)?(?:文字|字幕)|别读(?:字幕|文字)|忽略(?:屏幕)?(?:文字|字幕)"),
        "bad_pos": re.compile(r"居中|中间|正中|盖住脸|盖在脸上|嘴部|嘴上"),
        "negated": re.compile(r"绝不盖脸"),
    },
}


def sections(lang_text):
    """Tag name -> section text, from tags at the start of a line."""
    out, current = {}, None
    for line in lang_text.split("\n"):
        m = TAG_RE.match(line.strip())
        if m:
            current = m.group(1)
            out[current] = m.group(2)
        elif current is not None:
            out[current] += "\n" + line
    return out


def find(secs, key):
    for name, body in secs.items():
        if name.startswith(key):
            return body
    return None


def norm_words(s):
    return re.sub(r"[^\w\s]", "", s.lower().replace(chr(0x2019), "'")).split()


def check_language(label, lang_text, c, fails, warns):
    secs = sections(lang_text)
    missing = [t for t in c["tags"] if find(secs, t) is None]
    if missing:
        fails.append(f"{label}: missing section(s): " + ", ".join(f"[{t}...]" for t in missing))
    # a bracketed placeholder anywhere except the tag at the start of a line was never filled in
    for line in lang_text.split("\n"):
        s = line.strip()
        rest = TAG_RE.match(s).group(2) if TAG_RE.match(s) else s
        m = PLACEHOLDER_RE.search(rest)
        if m:
            fails.append(f"{label}: unfilled placeholder {m.group(0)!r} in: {s[:90]}")
            break
    # beats
    timeline = find(secs, c["timeline"]) or ""
    beats = [(float(a), float(b)) for a, b in c["window"].findall(timeline)]
    if not beats:
        fails.append(f"{label}: no 'start to end' beat found in the shot timeline")
    for i, (a, b) in enumerate(beats, 1):
        if b <= a:
            fails.append(f"{label}: beat {i} runs backwards ({a} to {b})")
        elif b - a < MIN_BEAT_S - BEAT_TOL:
            fails.append(f"{label}: beat {i} ({a} to {b}) is only {b - a:.1f} s; beats need {MIN_BEAT_S} s or more "
                         f"(fewer beats, or merge this one)")
    for i in range(len(beats) - 1):
        if beats[i + 1][0] < beats[i][1] - BEAT_TOL:
            warns.append(f"{label}: beats {i + 1} and {i + 2} overlap ({beats[i][1]} against {beats[i + 1][0]})")
    dm = c["duration"].search(find(secs, c["overall"]) or "")
    if dm and beats and max(b for _, b in beats) > float(dm.group(1)) + 0.3:
        warns.append(f"{label}: the last beat ends at {max(b for _, b in beats):g} s, after the {dm.group(1)} s declared "
                     f"in the overall line")
    # engineering specs and the caption meta-warning
    m = c["spec"].search(lang_text)
    if m:
        fails.append(f"{label}: engineering spec {m.group(0)!r}: describe motion and look qualitatively; only beat "
                     f"timestamps in seconds are numeric")
    m = c["meta"].search(lang_text)
    if m:
        fails.append(f"{label}: caption-versus-speech meta-warning {m.group(0)!r}: the model then speaks only the "
                     f"captions; attribute the exact spoken phrase per beat instead")
    # the text rule: never over the face, above the head or below the chin, inside the central band
    rule = find(secs, c["rule"]) or ""
    for needle, what in (c["face"], c["chin"]):
        if not re.search(needle, rule, re.I):
            fails.append(f"{label}: the text rule lacks {what}")
    if c["safe"] not in rule:
        fails.append(f"{label}: the text rule lacks the safe-zone clause (all text inside the central band of the "
                     f"frame, clear of the top, bottom and right edges)")
    anim = find(secs, c["anim"]) or ""
    if not re.search(c["face"][0], anim, re.I):
        fails.append(f"{label}: the text animation line does not say the text is never over the face")
    m = c["bad_pos"].search(c["negated"].sub(" ", anim))
    if m:
        fails.append(f"{label}: text placed at {m.group(0)!r} in the text animation line: text goes above the head or "
                     f"below the chin only")
    # every style repeats the full-frame rule
    styles = find(secs, c["styles"]) or ""
    marks = list(c["style_split"].finditer(styles))
    bodies = [styles[m.end():(marks[i + 1].start() if i + 1 < len(marks) else len(styles))] for i, m in enumerate(marks)]
    for i, body in enumerate(bodies, 1):
        if not c["full_frame"].search(body):
            fails.append(f"{label}: style {i} does not repeat the full-frame rule (edge to edge, background included)")
    if not bodies:
        fails.append(f"{label}: no numbered style found in the styles section")
    # the full spoken line, stated once
    q = QUOTE_RE.search(find(secs, c["spoken"]) or "")
    spoken = q.group(1).strip() if q else ""
    if len(spoken.split()) < 3 and len(spoken) < 8:
        fails.append(f"{label}: the full spoken line is missing from its section (put the whole line in quotes)")
    elif lang_text.count(spoken) > 1:
        warns.append(f"{label}: the full spoken line appears {lang_text.count(spoken)} times; state it once, and "
                     f"attribute only the phrase of each beat")
    return {"beats": beats, "styles": len(bodies), "spoken": spoken, "timeline": timeline}


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(sys.argv) == 2 else 2
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    path = Path(sys.argv[1])
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError as e:
        print(f"ERROR: cannot read {path}: {e}", file=sys.stderr)
        return 2
    text = "\n".join(l for l in text.replace("\r\n", "\n").split("\n") if not l.strip().startswith("```"))

    idx = text.find(ZH_START)
    if idx < 0:
        print(f"FAIL: the Chinese prompt is missing: it must follow the English one and start at {ZH_START}")
        return 1
    en_text, zh_text = text[:idx], text[idx:]
    if "[OVERALL]" not in en_text:
        print("FAIL: the English prompt is missing: it must come first and start at [OVERALL]")
        return 1

    fails, warns = [], []
    en = check_language("English", en_text, LANGS["English"], fails, warns)
    zh = check_language("Chinese", zh_text, LANGS["Chinese"], fails, warns)

    # the two languages mirror each other
    if en["styles"] != zh["styles"]:
        fails.append(f"the languages list a different number of styles (English {en['styles']}, Chinese {zh['styles']})")
    if len(en["beats"]) != len(zh["beats"]) or any(abs(a[0] - b[0]) > BEAT_TOL or abs(a[1] - b[1]) > BEAT_TOL
                                                   for a, b in zip(en["beats"], zh["beats"])):
        fails.append(f"the two timelines differ (English {en['beats']}, Chinese {zh['beats']})")
    if en["spoken"] and zh["spoken"] and " ".join(norm_words(en["spoken"])) != " ".join(norm_words(zh["spoken"])):
        fails.append("the full spoken line differs between the English and the Chinese prompt: both keep the "
                     "creator's own words")
    # the lip-sync phrase of each beat belongs to the full line
    full = " ".join(norm_words(en["spoken"]))
    for i, phrase in enumerate(LIPSYNC_RE.findall(en["timeline"]), 1):
        if full and " ".join(norm_words(phrase)) not in full:
            warns.append(f"English beat {i}: the lip-sync phrase {phrase[:50]!r} is not part of the full spoken line")

    if fails:
        print(f"FAIL: {len(fails)} problem(s)")
        for f in fails:
            print(f"  - {f}")
        for w in warns:
            print(f"WARNING: {w}")
        return 1
    print("PASS: both prompts hold the template, the beat floor, the text rules and the safe zone")
    print(f"beats: {len(en['beats'])} ({', '.join(f'{a:g}-{b:g}s' for a, b in en['beats'])}), "
          f"styles: {en['styles']}, spoken line: {len(en['spoken'].split())} words")
    for w in warns:
        print(f"WARNING: {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
