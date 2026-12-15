"""Dazzling kinetic-typography intro for "Gorden" — built from RECIPES.

This is the SAME result as the hand-tuned version, but assembled from the
high-level recipe API in ~8 lines. This is the recommended way to build videos:
pick a palette, drop in recipes, grade, done. Swap WORD / palette to retheme.

Render:
  python <skill>/scripts/render.py render.py out.mp4
  python <skill>/scripts/render.py render.py --still 2.6 --out p.png
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import vfxkit as vk
from vfxkit import palettes
from vfxkit import recipes as rx

W, H, FPS, DUR = 1920, 1080, 30, 8.5
WORD = "Gorden"
PALETTE = "aurora"          # try: cyber / sunset / gold / ice / neon / magma / mono


def build() -> vk.Composition:
    pal = palettes.get(PALETTE)
    comp = vk.Composition(W, H, fps=FPS, duration=DUR, bg=pal.bg_gradient(W, H))

    rx.rich_background(comp, PALETTE)                       # bokeh + beams + particles
    txt = rx.kinetic_text(comp, WORD, palette=PALETTE, size=300)   # per-letter spring entrance
    rx.particle_burst(comp, t0=txt["settle"] - 0.05)       # spark burst when it lands
    rx.text_shine(comp, txt, t0=txt["settle"] + 0.15)      # sheen sweep masked to letters
    rx.tagline(comp, "C R E A T I V E   ·   D E V E L O P E R")
    rx.cinematic_grade(comp)                               # bloom + chroma + vignette + grain
    return comp


if __name__ == "__main__":
    build().render_video(os.path.join(os.path.dirname(__file__), "out.mp4"), preset="medium")
