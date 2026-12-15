"""TEMPLATE: turn ONE still image into a moving, graded special-effects clip.

AE-style recipe, all keyframe-driven:
  - Ken Burns: slow zoom + pan (with overscan so edges never show)
  - light sweep: a soft bright bar drifts across (screen blend = light leak)
  - dust: deterministic drifting motes (glow)
  - grade: tint + vignette + chromatic aberration + film grain

Set the source image via env var, then render:
  VFX_IMAGE=/path/to/photo.jpg python <skill>/scripts/render.py image_effect.py out.mp4
If VFX_IMAGE is unset it generates a placeholder so the template runs as-is.

For TRUE depth-based 2.5D parallax (foreground vs background moving at
different rates) you need a depth map — see references/image-effects.md.
"""
import os
import sys

# Fallback assumes this file sits next to the `vfx-video/` skill folder.
sys.path.insert(0, os.environ.get("VFXKIT_HOME",
                os.path.join(os.path.dirname(__file__), "vfx-video")))
import numpy as np
from PIL import Image
import vfxkit as vk

W, H, FPS, DUR = 1920, 1080, 30, 7.0


def _placeholder():
    """A colorful generated image so the template runs without an asset."""
    base = vk.linear_gradient(1600, 1000, (0.9, 0.45, 0.2), (0.15, 0.1, 0.35), 35)
    cv = vk.Canvas(1600, 1000)
    for i, (x, y, r, c) in enumerate([(420, 360, 180, (1, 0.9, 0.5)),
                                      (1150, 700, 240, (0.3, 0.7, 1.0)),
                                      (900, 250, 120, (1, 0.4, 0.6))]):
        cv.disc(x, y, r, (*c, 0.85))
    over = cv.array()
    return vk.composite_over(base, over)


def _load_image():
    p = os.environ.get("VFX_IMAGE")
    if p and os.path.exists(p):
        return vk.to_float(Image.open(p).convert("RGBA"))
    return _placeholder()


def _cover_scale(iw, ih, w, h):
    return max(w / iw, h / ih)


def build() -> vk.Composition:
    img = _load_image()
    ih, iw = img.shape[:2]
    cover = _cover_scale(iw, ih, W, H)

    comp = vk.Composition(W, H, fps=FPS, duration=DUR, bg=(0, 0, 0, 1))

    # 1) the photo, with Ken Burns. Keep overscan >= 1.06 so panning never
    #    reveals the frame edge.
    photo = vk.ImageLayer(img)
    photo.position.const([W / 2, H / 2])
    photo.scale.key(0.0, cover * 1.18).key(DUR, cover * 1.06, "ease_in_out_sine")
    margin_x = 0.02 * W
    photo.position.key(0.0, [W / 2 - margin_x, H / 2]).key(DUR, [W / 2 + margin_x, H / 2], "ease_in_out_sine")
    comp.add(photo)

    # 2) light sweep (a soft bright bar drifting left->right, screen-blended)
    def sweep(t, cv):
        x = -0.3 * W + (1.6 * W) * (t / DUR)
        cv.polygon([(x, 0), (x + 160, 0), (x + 160 - 300, H), (x - 300, H)], (1, 1, 1, 0.5))
    comp.add(vk.ShapeLayer(sweep, blend="screen").fx(vk.fx.blur(60)))

    # 3) drifting dust motes
    rng = np.random.default_rng(7)
    motes = rng.uniform([0, 0], [W, H], size=(60, 2))
    sizes = rng.uniform(1.5, 4.0, size=60)
    speeds = rng.uniform(6, 20, size=60)

    def dust(t, cv):
        for (mx, my), s, v in zip(motes, sizes, speeds):
            y = (my - v * t) % H
            cv.disc(mx, y, s, (1.0, 0.95, 0.8, 0.6))
    comp.add(vk.ShapeLayer(dust, blend="screen").fx(vk.fx.glow(0.2, 6, 1.0)))

    # 4) optional title
    title = vk.TextLayer("一帧入景", size=120, color=(1, 1, 1), cjk=True, stroke_width=2)
    title.position.const([W / 2, H * 0.82])
    title.opacity.key(0.6, 0).key(1.6, 1, "ease_out_cubic").key(DUR - 1.0, 1).key(DUR, 0)
    title.fx(vk.fx.drop_shadow(0, 10, 16, 0.6))
    comp.add(title)

    # 5) cinematic grade
    comp.fx(vk.fx.tint((1.0, 0.92, 0.8), 0.12), vk.fx.saturation(1.12),
            vk.fx.vignette(0.55, 0.35), vk.fx.chromatic_aberration(3.0), vk.fx.grain(0.025, seed=11))
    return comp


if __name__ == "__main__":
    build().render_video(os.path.splitext(__file__)[0] + ".mp4", preset="medium")
