"""Builds a readable storyboard (table of timings, voice, transitions, then shot by shot) from the HyperFrames STORYBOARD.md.

Usage: python -I storyboard_lisible.py <project> <output .md file> ["Title"]
"""
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
proj, out = sys.argv[1], sys.argv[2]
titre = sys.argv[3] if len(sys.argv) > 3 else "Storyboard"
s = open(proj + "/STORYBOARD.md", encoding="utf-8").read()
m = re.search(r"## Video direction\n(.*?)\n## (?:Frame|Beat|Scene)", s, re.S)
vd = m.group(1).strip() if m else ""
frames = re.split(r"(?=^## (?:Frame|Beat|Scene) \d+)", s, flags=re.M)[1:]
def tc(x):
    mi, se = divmod(x, 60); return f"{int(mi)}:{se:05.2f}".replace(".", ",")
t = 0.0; rows = []; det = []
for f in frames:
    h = re.match(r"## (?:Frame|Beat|Scene) (\d+)\s*[\u2014:\-]?\s*(.*)", f)
    n, name = int(h.group(1)), h.group(2).strip()
    def g(k):
        mm = re.search(r"^- %s: (.*)$" % k, f, re.M); return mm.group(1).strip() if mm else ""
    d = float((g("duration") or "0").rstrip("s") or 0)
    vo = g("voiceover").strip('"')
    rows.append(f"| {n:02d} | {tc(t)} to {tc(t + d)} | {name} | {vo} | {g('transition_in')} |")
    scenes = "\n".join(l for l in f.splitlines() if l.startswith("Scene"))
    det.append(f"### {n:02d}. {name} ({tc(t)} to {tc(t + d)}, {d:.1f} s)\n\n**Voice**: \"{vo}\"\n\n"
               f"**Entrance**: {g('transition_in')} · **Layout**: {g('blueprint')} · **Images**: {g('asset_candidates')}\n\n{scenes}\n")
    t += d
doc = (f"# {titre} ({tc(t)})\n\n## Overview\n\n| Shot | Time | Title | Voice-over | Entrance |\n|---|---|---|---|---|\n"
       + "\n".join(rows) + f"\n\n## Art direction\n\n{vd}\n\n## Shot by shot\n\n" + "\n".join(det))
open(out, "w", encoding="utf-8").write(doc)
print("ok", tc(t), "→", out)
