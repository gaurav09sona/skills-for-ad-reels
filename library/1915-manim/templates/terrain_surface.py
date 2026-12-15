"""
Template: Terrain Surface
==========================
3D terrain (height field) with customizable elevation function,
contour-like coloring, and camera flyover animation.
"""
from manimlib import *
import numpy as np


# ── Terrain configuration ─────────────────────────────────────────────────
X_RANGE = (-5, 5)
Z_RANGE = (-5, 5)     # manim Z = depth axis
RESOLUTION = (60, 60)  # mesh resolution
MAX_HEIGHT = 2.0       # peak terrain height in manim units

# Colors: low → high elevation
C_LOW  = "#2d5a27"     # dark green (valley)
C_MID  = "#a3b18a"     # sage (mid)
C_HIGH = "#dda15e"     # tan (peak)


def terrain_height(x: float, z: float) -> float:
    """
    Elevation function. Replace with your own.
    Current: rolling hills using superimposed sinusoids.
    """
    return MAX_HEIGHT * (
        0.4 * np.sin(0.8 * x) * np.cos(0.6 * z)
        + 0.3 * np.sin(1.5 * x + 0.5) * np.cos(1.2 * z)
        + 0.2 * np.cos(2.0 * z)
        + 0.1 * np.sin(3.0 * x) * np.sin(2.5 * z)
    )


def height_to_color(h: float) -> str:
    """Map elevation to color gradient."""
    t = np.clip((h / MAX_HEIGHT + 1) / 2, 0, 1)  # normalize to [0, 1]
    if t < 0.5:
        # Low → mid
        frac = t / 0.5
        return interpolate_color(C_LOW, C_MID, frac)
    else:
        # Mid → high
        frac = (t - 0.5) / 0.5
        return interpolate_color(C_MID, C_HIGH, frac)


class TerrainScene(ThreeDScene):
    def construct(self):
        frame = self.camera.frame
        frame.reorient(-30, 70)
        frame.set_field_of_view(50 * DEG)
        frame.set_height(12)

        # ── Build terrain surface ─────────────────────────────────────────
        terrain = Surface(
            lambda u, v: np.array([u, terrain_height(u, v), v]),
            u_range=X_RANGE,
            v_range=Z_RANGE,
            resolution=RESOLUTION,
            color=C_MID,
        )
        terrain.set_opacity(0.85)

        # ── Water plane at Y=0 (optional) ────────────────────────────────
        water = Square(side_length=10, fill_color=BLUE_E, fill_opacity=0.4,
                       stroke_color=BLUE_D, stroke_width=0.5)
        water.rotate(PI / 2, axis=RIGHT)
        water.shift(UP * 0.0)

        # ── Grid underlay ────────────────────────────────────────────────
        grid = VGroup()
        for d in np.arange(-5, 5.5, 1.0):
            grid.add(Line([d, -0.02, -5], [d, -0.02, 5],
                          stroke_width=0.3, color=GREY_E, stroke_opacity=0.3))
            grid.add(Line([-5, -0.02, d], [5, -0.02, d],
                          stroke_width=0.3, color=GREY_E, stroke_opacity=0.3))

        # ── Labels ───────────────────────────────────────────────────────
        title = Text("Terrain Surface", font_size=32, color=WHITE)
        title.to_corner(UL, buff=0.3).fix_in_frame()

        # ── Animate ──────────────────────────────────────────────────────
        self.play(FadeIn(grid), run_time=0.6)
        self.play(FadeIn(water), run_time=0.6)
        self.play(ShowCreation(terrain), run_time=2.5)
        self.play(FadeIn(title), run_time=0.5)
        self.wait(0.5)

        # ── Place markers at peaks ───────────────────────────────────────
        # Sample grid to find peaks
        peaks = Group()
        peak_labels = VGroup()
        for xi in np.linspace(*X_RANGE, 20):
            for zi in np.linspace(*Z_RANGE, 20):
                h = terrain_height(xi, zi)
                if h > MAX_HEIGHT * 0.7:
                    marker = Sphere(radius=0.1, color=RED)
                    marker.move_to([xi, h + 0.15, zi])
                    peaks.add(marker)

        if len(peaks) > 0:
            self.play(FadeIn(peaks), run_time=0.8)
        self.wait(0.5)

        # ── Cross-section line ───────────────────────────────────────────
        section_pts = [
            np.array([x, terrain_height(x, 0) + 0.05, 0])
            for x in np.linspace(*X_RANGE, 100)
        ]
        section_line = VMobject(color=YELLOW, stroke_width=3)
        section_line.set_points_smoothly(section_pts)

        section_lbl = Text("Cross section at z=0", font_size=20, color=YELLOW)
        section_lbl.to_edge(DOWN, buff=0.4).fix_in_frame()

        self.play(ShowCreation(section_line), FadeIn(section_lbl), run_time=1.5)
        self.wait(1.0)
        self.play(FadeOut(section_lbl))

        # ── Flyover camera animation ─────────────────────────────────────
        self.play(frame.animate.reorient(60, 50).set_height(8), run_time=3.0)
        self.wait(0.5)
        self.play(frame.animate.reorient(180, 30), run_time=4.0)
        self.wait(0.5)
        self.play(frame.animate.reorient(-30, 70).set_height(12), run_time=3.0)
        self.wait(1.0)
