#!/usr/bin/env python3
"""
Build a styled .ass subtitle from asr.json, fixing ASR mishears to match the
verbatim script.

The CORRECTIONS list below is PER-VIDEO — whisper mis-hears proper nouns and
homophones (brand names, English terms, technical 同音字). Edit it for each video:
run `extract-text`-style review of asr.json, spot the wrong characters, add
(wrong -> right) pairs. The examples here are from the first build; replace them.

For long videos it's often easier to do a fuller pass: keep whisper's timing but
replace each segment's text with the matching slice of the user's script. The
dict approach is fine when only a handful of tokens are wrong.

Style notes baked in (tuned for vertical 1080x1920):
  - PingFang SC, size 56, bold, white with dark outline + soft shadow box
  - MarginV 210 -> sits ABOVE the bottom ~360px, which we reserve so it never
    collides with the knowledge-graphic bottom callouts (keep graphic content
    above y~1540). Also clears most platform UI chrome.

Usage:
  generate_subs.py asr.json subs.ass
"""
import json, sys
LAND = "--land" in sys.argv
if LAND: sys.argv.remove("--land")
RX, RY, MV = (1920, 1080, 90) if LAND else (1080, 1920, 210)

# ---- EDIT PER VIDEO: (mis-heard, correct) ----
CORRECTIONS = [
    ("施实验", "湿实验"),
    ("indie", "Indeed"), ("Indie", "Indeed"),
    ("做PUT吗", "做 PPT 吗"), ("PUT", "PPT"),
    # ... add this video's brand names / 同音字 fixes here ...
]

def fix(t):
    for a, b in CORRECTIONS:
        t = t.replace(a, b)
    return t.strip()

def ts(sec):
    h = int(sec // 3600); m = int((sec % 3600) // 60); s = sec % 60
    return f"{h:d}:{m:02d}:{s:05.2f}"

inp = sys.argv[1] if len(sys.argv) > 1 else "asr.json"
out = sys.argv[2] if len(sys.argv) > 2 else "subs.ass"
segs = json.load(open(inp))

HEAD = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {RX}
PlayResY: {RY}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,PingFang SC,56,&H00FFFFFF,&H00FFFFFF,&H00141414,&H78000000,1,0,0,0,100,100,0,0,1,5,2,2,90,90,{MV},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

lines = [HEAD]
for sg in segs:
    txt = fix(sg["text"])
    if txt:
        lines.append(f"Dialogue: 0,{ts(sg['s'])},{ts(sg['e'])},Sub,,0,0,0,,{txt}")
open(out, "w").write("\n".join(lines))
print(f"WROTE {out} ({len(segs)} events). Review CORRECTIONS for this video's mishears.")
