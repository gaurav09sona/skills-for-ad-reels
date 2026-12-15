#!/usr/bin/env python3
"""OCR the extracted slides and drop text-near-duplicates.

Usage:
    python3 ocr_slides.py

Reads slides_manifest.txt (idx<TAB>seconds<TAB>path), runs tesseract
chi_sim+eng on each slide, drops slides whose text is near-identical to the
previous kept slide, and writes slides_ocr.md (## [MM:SS] file + OCR text).
"""
import subprocess, glob, os, re, difflib

slides = []
with open("slides_manifest.txt") as f:
    for line in f:
        idx, t, name = line.rstrip("\n").split("\t")
        slides.append((int(idx), int(t), name))


def fmt(t):
    return f"{t // 60:02d}:{t % 60:02d}"


def ocr(path):
    r = subprocess.run(
        ["tesseract", path, "stdout", "-l", "chi_sim+eng", "--psm", "3"],
        capture_output=True, text=True,
    )
    txt = r.stdout
    lines = []
    for ln in txt.splitlines():
        ln = re.sub(r"\s+", " ", ln.strip())
        if len(ln) >= 2:
            lines.append(ln)
    return "\n".join(lines)


results = []
for idx, t, name in slides:
    txt = ocr(name)
    results.append((idx, t, name, txt))
    print(f"[{idx:03d}] {fmt(t)}  chars={len(txt)}", flush=True)


def norm(s):
    return re.sub(r"\s+", "", s)


final = []
for idx, t, name, txt in results:
    if not final:
        final.append([idx, t, name, txt])
        continue
    prev = final[-1][3]
    ratio = difflib.SequenceMatcher(None, norm(prev), norm(txt)).ratio()
    if ratio > 0.85:
        continue  # near-duplicate slide text, skip
    final.append([idx, t, name, txt])

print("after text-dedup:", len(final))

with open("slides_ocr.md", "w") as f:
    for idx, t, name, txt in final:
        f.write(f"\n## [{fmt(t)}] {os.path.basename(name)}\n\n")
        f.write(txt if txt else "(无可识别文字)")
        f.write("\n")

print("written slides_ocr.md")
