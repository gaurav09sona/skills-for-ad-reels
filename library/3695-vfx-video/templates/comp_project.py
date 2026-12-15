"""TEMPLATE: text + shape special-effects video.

Copy this into your working folder, edit build(), then render:

  python <skill>/scripts/render.py my_video.py --still 1.5   # eyeball a frame
  python <skill>/scripts/render.py my_video.py out.mp4        # full render

build() MUST return a vfxkit.Composition. The runner puts vfxkit on the path.
"""
import os
import sys

# Make `import vfxkit` work whether run via scripts/render.py or directly.
# Fallback assumes this file sits next to the `vfx-video/` skill folder.
sys.path.insert(0, os.environ.get("VFXKIT_HOME",
                os.path.join(os.path.dirname(__file__), "vfx-video")))
import numpy as np
import vfxkit as vk

W, H, FPS, DUR = 1920, 1080, 30, 6.0


def build() -> vk.Composition:
    comp = vk.Composition(W, H, fps=FPS, duration=DUR, bg=(0.04, 0.04, 0.07, 1))

    # 1) background — a generated gradient (swap for vk.ImageLayer("bg.jpg"))
    comp.add(vk.Layer(vk.linear_gradient(W, H, (0.10, 0.06, 0.20), (0.02, 0.03, 0.08), 120)))

    # 2) a decorative animated shape layer (drawn fresh each frame)
    def draw(t, cv):
        cx, cy = W / 2, H / 2
        for i in range(6):
            ang = t * 0.8 + i * np.pi / 3
            r = 220 + 30 * np.sin(t * 2 + i)
            x, y = cx + r * np.cos(ang), cy + r * np.sin(ang)
            cv.disc(x, y, 10, (0.4, 0.8, 1.0, 0.9))
    comp.add(vk.ShapeLayer(draw).fx(vk.fx.glow(0.3, 18, 1.0)))

    # 3) hero title — animate opacity + scale + position with eased keyframes
    title = vk.TextLayer("特效视频", size=200, color=(1, 1, 1), cjk=True,
                         stroke_width=2, stroke_color=(0, 0, 0))
    title.position.const([W / 2, H / 2])
    title.opacity.key(0.3, 0).key(1.1, 1, "ease_out_cubic")
    title.scale.key(0.3, 0.7).key(1.1, 1.0, "ease_out_back")
    title.fx(vk.fx.glow(0.6, 22, 0.7), vk.fx.drop_shadow(0, 14, 18, 0.5))
    comp.add(title)

    # 4) subtitle slides up and fades
    sub = vk.TextLayer("compute → keyframe → composite", size=46, color=(0.7, 0.85, 1.0), cjk=True)
    sub.position.key(1.4, [W / 2, H / 2 + 180]).key(2.0, [W / 2, H / 2 + 150], "ease_out_quart")
    sub.opacity.key(1.4, 0).key(2.0, 1, "ease_out_cubic").key(DUR - 0.6, 1).key(DUR, 0)
    comp.add(sub)

    # 5) comp-wide grade
    comp.fx(vk.fx.vignette(0.5, 0.4), vk.fx.chromatic_aberration(2.5), vk.fx.grain(0.02, seed=3))
    return comp


if __name__ == "__main__":
    build().render_video(os.path.splitext(__file__)[0] + ".mp4", preset="medium")
