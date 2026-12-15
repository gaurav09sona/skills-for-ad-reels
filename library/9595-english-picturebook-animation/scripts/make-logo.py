#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Logo 处理：黑底白字 logo -> 透明 PNG（含深色描边，浅色背景也清晰）。
输出 logo_alpha.png（206px 宽，720 宽视频用）。make-video.py 检测到它就自动叠角标。

用法：python scripts/make-logo.py [logo图片路径]
"""
import os
import sys
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(os.environ.get("BOOKS_DIR", Path.cwd()))
OUT_W = 206
GAMMA = 0.72


def main():
    src_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "logo-source.webp"
    src = Image.open(src_path).convert("RGB")
    w, h = src.size

    lum = src.convert("L")
    px = lum.load()
    for y in range(h):
        for x in range(w):
            px[x, y] = int(255 * ((px[x, y] / 255.0) ** GAMMA))

    logo = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    logo.putalpha(lum)

    outline_a = lum.filter(ImageFilter.MaxFilter(7)).point(lambda v: int(v * 0.8))
    base = Image.new("RGBA", (w, h), (50, 50, 55, 0))
    base.putalpha(outline_a)
    branded = Image.alpha_composite(base, logo)

    th = round(h * OUT_W / w)
    branded = branded.resize((OUT_W, th), Image.LANCZOS)
    out = ROOT / "logo_alpha.png"
    branded.save(out)
    print(f"saved {out} {branded.size}")


if __name__ == "__main__":
    main()
