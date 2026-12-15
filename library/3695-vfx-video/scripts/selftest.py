"""Self-test: exercises easing, keyframes, layers, effects, physics and encode.

Run after setup to confirm the engine works end to end:
  python scripts/selftest.py
Writes a PNG + short MP4 to a temp dir and prints OK.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import vfxkit as vk


def main():
    print("vfxkit", vk.__version__)

    tr = vk.Track(0.0).key(0, 0).key(1, 100, "ease_out_back")
    assert abs(tr.value(0)) < 1e-6 and tr.value(1) == 100
    print("ok: keyframe/easing")

    interp, meta = vk.physics.double_pendulum(duration=2.0, fps=30, solve_fps=120)
    assert interp(1.0).shape == (4,)
    print("ok: physics", np.round(interp(1.0), 2))

    out = tempfile.mkdtemp(prefix="vfxkit_selftest_")
    comp = vk.Composition(480, 270, fps=24, duration=1.0, bg=(0.03, 0.03, 0.06, 1))
    comp.add(vk.Layer(vk.linear_gradient(480, 270, (0.05, 0.02, 0.1), (0, 0.1, 0.2), 30)))

    def draw(t, cv):
        cv.disc(240 + 100 * np.sin(t * 6), 135, 30, (1.0, 0.4, 0.2, 1.0))
    comp.add(vk.ShapeLayer(draw).fx(vk.fx.glow(0.4, 10, 1.0)))

    title = vk.TextLayer("VFXKIT", size=48, color=(1, 1, 1), stroke_width=2)
    title.position.const([240, 60])
    title.opacity.key(0, 0).key(0.5, 1, "ease_out_cubic")
    comp.add(title)
    comp.fx(vk.fx.vignette(0.4, 0.4), vk.fx.grain(0.03, seed=1))

    png = os.path.join(out, "frame.png")
    comp.save_frame(0.6, png)
    assert os.path.getsize(png) > 0
    print("ok: still ->", png)

    mp4 = os.path.join(out, "clip.mp4")
    comp.render_video(mp4, crf=23, preset="ultrafast", progress=False)
    assert os.path.getsize(mp4) > 0
    print("ok: video ->", mp4)
    print("ALL OK")


if __name__ == "__main__":
    main()
