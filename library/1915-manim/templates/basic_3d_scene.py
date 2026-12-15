"""
Template: Basic 3D Scene
=========================
Minimal 3D environment with ground plane, grid, objects, and camera setup.
Copy and modify for quick 3D visualizations.
"""
from manimlib import *
import numpy as np


# ── Color palette ─────────────────────────────────────────────────────────
C_GROUND = "#2d5a27"
C_ACCENT = "#06d6a0"
C_LABEL  = GREY_B


class Basic3DScene(ThreeDScene):
    def construct(self):
        frame = self.camera.frame
        frame.reorient(-20, 72)
        frame.set_field_of_view(55 * DEG)
        frame.set_height(10)

        # ── Ground ────────────────────────────────────────────────────────
        # Option A: filled ground plane
        ground = Square(side_length=14, fill_color=C_GROUND, fill_opacity=0.4,
                        stroke_color=GREEN_D, stroke_width=0.4)
        ground.rotate(PI / 2, axis=RIGHT)   # lay flat (XZ plane, Y=0)

        # Option B: grid lines only (uncomment to use instead)
        # GSIZE = 7.0
        # ground = VGroup()
        # for d in np.arange(-GSIZE + 0.5, GSIZE, 1.0):
        #     ground.add(Line([d, 0, -GSIZE], [d, 0, GSIZE],
        #                     stroke_width=0.5, color=GREEN_D, stroke_opacity=0.35))
        #     ground.add(Line([-GSIZE, 0, d], [GSIZE, 0, d],
        #                     stroke_width=0.5, color=GREEN_D, stroke_opacity=0.35))

        # ── 3D axes (optional) ────────────────────────────────────────────
        axes = ThreeDAxes(
            x_range=[-5, 5, 1], y_range=[-1, 5, 1], z_range=[-5, 5, 1],
            width=10, height=6, depth=10,
        )
        x_lbl = Text("X", font_size=22, color=RED).next_to(axes.x_axis.get_end(), RIGHT)
        y_lbl = Text("Y", font_size=22, color=GREEN).next_to(axes.y_axis.get_end(), UP)
        z_lbl = Text("Z", font_size=22, color=BLUE).next_to(axes.z_axis.get_end(), OUT)

        # ── Sample objects ────────────────────────────────────────────────
        sphere = Sphere(radius=0.4, color=BLUE)
        sphere.move_to([2, 0.4, 1])

        cube = Cube(side_length=0.6, color=RED)
        cube.move_to([-1.5, 0.3, -1])

        cylinder = Cylinder(radius=0.3, height=1.5, axis=UP, color=TEAL)
        cylinder.move_to([0, 0.75, 2.5])

        # Vertical line from object to ground (altitude reference)
        drop_line = DashedLine([2, 0.4, 1], [2, 0, 1],
                               dash_length=0.08, color=GREY_C, stroke_width=1.0)

        # ── Build scene ──────────────────────────────────────────────────
        self.play(FadeIn(ground), run_time=0.8)
        self.play(FadeIn(axes), FadeIn(x_lbl), FadeIn(y_lbl), FadeIn(z_lbl),
                  run_time=1.0)
        self.play(
            FadeIn(sphere), FadeIn(cube), FadeIn(cylinder), FadeIn(drop_line),
            run_time=1.2,
        )
        self.wait(0.5)

        # ── HUD label (fixed in frame) ───────────────────────────────────
        title = Text("Basic 3D Scene", font_size=28, color=WHITE)
        title.to_corner(UL, buff=0.3).fix_in_frame()
        self.play(FadeIn(title), run_time=0.6)

        # ── Camera orbit ─────────────────────────────────────────────────
        self.play(frame.animate.reorient(60, 65), run_time=3.0)
        self.wait(0.5)
        self.play(frame.animate.reorient(-20, 72), run_time=2.0)
        self.wait(1.0)
