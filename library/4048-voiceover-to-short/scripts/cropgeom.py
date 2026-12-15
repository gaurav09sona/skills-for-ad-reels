"""Shared crop geometry so evidence frames and the render use identical windows."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FG_W, FG_H = 1080, 608
ASPECT = FG_W / FG_H

# Some sources sit inside a decorative in-game letterbox. Set "letterboxBand":
# true on a cut to crop within the measured content band instead of the full
# frame. Re-measure these two numbers per source before trusting them.
BAND_TOP = 0.130
BAND_H = 0.739


def load():
    manifest = json.loads((ROOT / "work" / "source_manifest.json").read_text(encoding="utf-8"))
    # source-rights-and-research.md specifies "sourceId" for the rights manifest
    # while these tools were written against "id". Accept either rather than
    # making the manifest carry both, and skip entries with no local file: a
    # blocked or quarantined source legitimately has no path to crop from.
    sources = {}
    for s in manifest["sources"]:
        key = s.get("id") or s.get("sourceId")
        if key and (s.get("path") or s.get("localPath")):
            s.setdefault("path", s.get("localPath"))
            sources[key] = s
    cuts = json.loads((ROOT / "work" / "semantic_visual_map.json").read_text(encoding="utf-8"))
    return sources, cuts


def crop_window(source, cut):
    """Return (cw, ch, cx, cy) in source pixels for this cut's foreground."""
    width, height = source["width"], source["height"]
    if cut.get("letterboxBand"):
        band_y = round(height * BAND_TOP)
        band_h = round(height * BAND_H)
    else:
        band_y, band_h = 0, height

    zoom = float(cut.get("zoom", 1.0))
    # Largest output-aspect box inside the usable band, then zoomed in.
    cw = min(width, band_h * ASPECT) / zoom
    ch = cw / ASPECT
    cw, ch = round(cw), round(ch)

    cx = round(width * cut.get("focusX", 50) / 100 - cw / 2)
    cy = band_y + round(band_h * cut.get("focusY", 50) / 100 - ch / 2)
    cx = max(0, min(cx, width - cw))
    cy = max(band_y, min(cy, band_y + band_h - ch))
    return cw, ch, cx, cy
