"""build(spec, out): the one entry point. A spec is a dict (JSON or YAML file).

    {"kind": "thumbnail", "theme": "explainer", "words": "Stop doing this", "highlight": "stop", "photo": "me.jpg"}
    {"kind": "carousel", "theme": "data-story", "pdf": true, "slides": [{"kind": "cover", ...}, {"kind": "point", ...}]}

Relative photo/audio/video paths resolve against `base` (the spec file's folder).
"""
from __future__ import annotations

import json
from pathlib import Path

from . import brand as brandkit
from . import stills, video
from .themes import theme

MEDIA_KEYS = ("photo", "photos", "audio", "video", "top", "bottom", "main", "inset")


def load(path: str | Path) -> dict:
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    if p.suffix.lower() in (".yml", ".yaml"):
        try:
            import yaml
        except ImportError as e:
            raise SystemExit("YAML specs need PyYAML (pip install pyyaml), or write the spec as JSON") from e
        return yaml.safe_load(text)
    return json.loads(text)


def _resolve(spec: dict, base: Path) -> dict:
    out = dict(spec)
    for k in MEDIA_KEYS:
        v = out.get(k)
        if isinstance(v, str) and not Path(v).is_absolute():
            out[k] = str(base / v)
        elif isinstance(v, list):
            out[k] = [str(base / x) if isinstance(x, str) and not Path(x).is_absolute() else x for x in v]
        elif isinstance(v, dict):
            out[k] = _resolve(v, base)
    for k in ("left", "right"):
        if isinstance(out.get(k), dict):
            out[k] = _resolve(out[k], base)
    return out


def _theme(spec):
    return theme(spec.get("theme", "explainer"), **spec.get("colors", {}), **spec.get("fonts", {}))


def build(spec: dict, out: str | Path, base: str | Path = ".", preview: bool = False) -> list[Path]:
    """Render spec to out. Stills: out is a .png/.jpg file (or a folder for carousels). Video: an .mp4 path."""
    if spec.get("brand"):
        spec = brandkit.apply({k: v for k, v in spec.items() if k != "brand"}, brandkit.load(spec["brand"], Path(base)))
    spec = _resolve(spec, Path(base))
    out = Path(out)
    kind = spec.get("kind")
    t = _theme(spec)
    if kind == "carousel":
        out.mkdir(parents=True, exist_ok=True)
        slides = spec["slides"]
        shared = {k: v for k, v in spec.items() if k in ("size", "handle", "logo", "logo_position", "logo_size")}
        imgs, paths = [], []
        for i, s in enumerate(slides, 1):
            s = {**shared, **_resolve(s, Path(base)), "_index": i, "_total": len(slides)}
            st = _theme({**spec, **{k: s[k] for k in ("theme", "colors", "fonts") if k in s}})
            img = brandkit.stamp(fill_frame(stills.KINDS[s["kind"]](s, st), s), s)
            imgs.append(img.convert("RGB"))
            paths.append(_save(img, out / f"{i:02d}.png", preview))
        if spec.get("pdf"):
            pdf = out / "carousel.pdf"
            imgs[0].save(pdf, save_all=True, append_images=imgs[1:], resolution=144)
            paths.append(pdf)
        return paths
    if kind in stills.KINDS:
        return [_save(brandkit.stamp(fill_frame(stills.KINDS[kind](spec, t), spec), spec), out, preview)]
    if kind in video.KINDS:
        out.parent.mkdir(parents=True, exist_ok=True)
        res = video.KINDS[kind]({**spec, "preview": preview or spec.get("preview", False)}, t, out)
        if spec.get("logo"):
            video.overlay_logo(res, spec)
        return [res]
    raise KeyError(f"unknown kind {kind!r}; run `medialab kinds`")


def fill_frame(img, spec):
    """Composition pass for flat-background stills: if the layout leaves one empty block of 30%+ of the height
    (playbook/composition.md), enlarge the content block (up to 1.5x) and centre it, keeping corner counters and handles
    in place. Photo backgrounds and layouts that already fill the frame are returned unchanged. "fill": false opts out."""
    from PIL import Image, ImageChops
    from .check import empty_band
    if spec.get("photo") or spec.get("fill") is False or empty_band(img.convert("RGB")).status == "PASS":
        return img
    rgb = img.convert("RGB")
    W, H = rgb.size
    corner = rgb.crop((4, H // 2 - 10, 24, H // 2 + 10)).resize((1, 1), Image.BOX).getpixel((0, 0))
    edge = 150  # keep the moved block clear of the corner counter and the bottom handle
    diff = ImageChops.difference(rgb, Image.new("RGB", (W, H), corner)).convert("L").point(lambda v: 255 if v > 48 else 0)
    diff.paste(0, (W - 320, 0, W, 150))   # slide counter / logo corner
    diff.paste(0, (0, H - 120, W, H))     # handle line
    box = diff.getbbox()
    if not box:
        return img
    x0, y0, x1, y1 = box
    block = img.crop((x0, y0, x1, y1))
    s = min((W - 2 * 96) / max(1, x1 - x0), (H - 2 * edge - 40) / max(1, y1 - y0), 1.5)
    s = max(1.0, s)
    if s > 1.0:
        block = block.resize((round(block.width * s), round(block.height * s)), Image.LANCZOS)
    out = img.copy()
    blank = Image.new(img.mode, (x1 - x0 + 2, y1 - y0 + 2), corner if img.mode == "RGB" else corner + (255,))
    out.paste(blank, (x0 - 1, y0 - 1))
    nx = min(x0, W - 96 - block.width) if s > 1 else x0
    nx = max(96 if x0 >= 96 else x0, nx)
    ny = round((H - block.height) * 0.46)
    out.paste(block, (nx, max(edge, ny)))
    return out


def _save(img, out: Path, preview: bool) -> Path:
    from .core import save, save_jpg
    return save_jpg(img, out, 540 if img.width <= 1100 else 640) if preview else save(img, out)
