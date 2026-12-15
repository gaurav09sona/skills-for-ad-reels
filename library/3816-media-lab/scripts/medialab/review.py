"""Review artifacts for the "look at every frame" gate.

`medialab review <file-or-folder> -o review/` writes:
  sheet.jpg      every slide (a folder of PNG/JPG) or a frame every ~1.5 s of a video, numbered, on one image
  small-NN.png   each slide/frame (or the first one for a video) at 160 px wide: what a feed or a thumbnail shows
  review.md      a checklist with one line per slide/frame for the agent to fill in by actually looking

It does not judge anything itself. Open sheet.jpg and the small images, then fill review.md.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

from .core import font

IMG_EXT = {".png", ".jpg", ".jpeg", ".webp"}
VID_EXT = {".mp4", ".mov", ".webm", ".mkv", ".m4v"}


def _frames(video: Path, tmp: Path, every: float = 1.5, cap: int = 16) -> list[tuple[str, Path]]:
    dur = float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(video)],
                                          capture_output=True, text=True, check=True).stdout)["format"]["duration"])
    n = max(3, min(cap, int(dur / every) + 1))
    out = []
    for i in range(n):
        t = min(dur - 0.05, i * (dur - 0.05) / (n - 1)) if n > 1 else 0
        p = tmp / f"frame-{i + 1:02d}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1", str(p)], check=True)
        out.append((f"{t:.1f} s", p))
    return out


def _sheet(items: list[tuple[str, Image.Image]], cell_h: int = 480, cols: int = 4) -> Image.Image:
    cells = [(lab, im.convert("RGB").resize((max(1, round(cell_h * im.width / im.height)), cell_h))) for lab, im in items]
    cw = max(c.width for _, c in cells)
    rows = (len(cells) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (cw + 16) + 16, rows * (cell_h + 52) + 16), (60, 60, 60))
    d = ImageDraw.Draw(sheet)
    f = font("sans-bold", 26)
    for i, (lab, c) in enumerate(cells):
        x, y = 16 + (i % cols) * (cw + 16), 16 + (i // cols) * (cell_h + 52)
        sheet.paste(c, (x, y + 36))
        d.text((x, y), f"{i + 1}  {lab}", fill=(255, 255, 255), font=f)
    return sheet


def review(target: str | Path, out: str | Path) -> list[Path]:
    target, out = Path(target), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    if target.is_dir():
        items = [(p.name, Image.open(p)) for p in sorted(target.iterdir()) if p.suffix.lower() in IMG_EXT and not p.name.startswith("small-")]
        kind = "slide"
    elif target.suffix.lower() in VID_EXT:
        items = [(lab, Image.open(p)) for lab, p in _frames(target, out)]
        kind = "frame"
    else:
        items = [(target.name, Image.open(target))]
        kind = "image"
    if not items:
        raise FileNotFoundError(f"no images found in {target}")
    written = []
    sheet = out / "sheet.jpg"
    _sheet(items).save(sheet, quality=88)
    written.append(sheet)
    smalls = items if kind != "frame" else items[:1]
    for i, (_, im) in enumerate(smalls, 1):
        p = out / f"small-{i:02d}.png"
        im.convert("RGB").resize((160, max(1, round(160 * im.height / im.width))), Image.LANCZOS).save(p)
        written.append(p)
    lines = [f"# Review: {target.name}", "", "Open sheet.jpg and every small-NN.png. Fill every line by looking, not from memory.", "",
             "| # | What is on it (hero element) | Empty half? | Text readable at 160 px? | Brief items shown | Defects |",
             "|---|---|---|---|---|---|"]
    lines += [f"| {i} {lab} | | | | | |" for i, (lab, _) in enumerate(items, 1)]
    lines += ["", "Hook on screen in the first frame/slide (quote it):", "",
              "Topic readable at 160 px (which words survive):", "",
              "Captions match the script (`medialab captions`):", "", "Verdict (ship / fix: list):", ""]
    md = out / "review.md"
    md.write_text("\n".join(lines), encoding="utf-8")
    written.append(md)
    for f in out.glob("frame-*.png"):
        f.unlink()
    return written
