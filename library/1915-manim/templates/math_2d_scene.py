"""
Template: Math 2D Scene
========================
2D scene with coordinate axes, function graphs, annotations, and transforms.
Good starting point for explanatory math animations.
"""
from manimlib import *
import numpy as np


class Math2DScene(Scene):
    def construct(self):
        # ── Axes ──────────────────────────────────────────────────────────
        axes = Axes(
            x_range=[-4, 4, 1],
            y_range=[-2, 4, 1],
            width=10,
            height=6,
            axis_config={"include_tip": True, "stroke_width": 2},
        )
        x_label = axes.get_x_axis_label("x", direction=RIGHT)
        y_label = axes.get_y_axis_label("y", direction=UP)

        self.play(ShowCreation(axes), FadeIn(x_label), FadeIn(y_label), run_time=1.2)
        self.wait(0.3)

        # ── Function graph ────────────────────────────────────────────────
        graph = axes.get_graph(lambda x: 0.3 * x**2, x_range=[-3.5, 3.5], color=BLUE)
        graph_label = axes.get_graph_label(graph, r"f(x) = 0.3 x^2", x=2.5)

        self.play(ShowCreation(graph), run_time=1.5)
        self.play(Write(graph_label), run_time=0.8)
        self.wait(0.5)

        # ── Highlight a point ─────────────────────────────────────────────
        x_val = 2.0
        y_val = 0.3 * x_val**2
        point = axes.c2p(x_val, y_val)

        dot = Dot(point, radius=0.1, color=YELLOW)
        coord_label = Tex(f"({x_val:.0f},\\, {y_val:.1f})", font_size=28, color=YELLOW)
        coord_label.next_to(dot, UR, buff=0.15)

        # Dashed lines to axes
        h_dash = DashedLine(axes.c2p(0, y_val), point,
                            stroke_width=1.5, color=GREY_C)
        v_dash = DashedLine(axes.c2p(x_val, 0), point,
                            stroke_width=1.5, color=GREY_C)

        self.play(FadeIn(dot), FadeIn(h_dash), FadeIn(v_dash), run_time=0.8)
        self.play(Write(coord_label), run_time=0.6)
        self.wait(0.5)

        # ── Tangent line at the point ─────────────────────────────────────
        slope = 0.6 * x_val  # derivative of 0.3x^2
        tangent = axes.get_graph(
            lambda x: slope * (x - x_val) + y_val,
            x_range=[x_val - 1.5, x_val + 1.5],
            color=RED,
        )
        tang_label = Tex(r"f'(2) = 1.2", font_size=26, color=RED)
        tang_label.next_to(tangent, RIGHT, buff=0.2)

        self.play(ShowCreation(tangent), Write(tang_label), run_time=1.0)
        self.wait(0.5)

        # ── Shaded area under curve ───────────────────────────────────────
        area = axes.get_area(graph, x_range=[-2, 2], color=BLUE, opacity=0.3)
        area_label = Tex(r"\int_{-2}^{2} f(x)\,dx", font_size=28, color=BLUE_B)
        area_label.move_to(axes.c2p(0, 0.5))

        self.play(FadeIn(area), Write(area_label), run_time=1.2)
        self.wait(0.8)

        # ── Transform to a different function ─────────────────────────────
        new_graph = axes.get_graph(lambda x: np.sin(x) + 1, x_range=[-3.5, 3.5],
                                   color=GREEN)
        new_label = axes.get_graph_label(new_graph, r"g(x) = \sin(x) + 1", x=2.8)

        self.play(
            FadeOut(area), FadeOut(area_label),
            FadeOut(tangent), FadeOut(tang_label),
            FadeOut(dot), FadeOut(coord_label),
            FadeOut(h_dash), FadeOut(v_dash),
            run_time=0.6,
        )
        self.play(
            Transform(graph, new_graph),
            Transform(graph_label, new_label),
            run_time=2.0,
        )
        self.wait(1.0)


class ParametricScene(Scene):
    """Bonus: parametric curve animation with a tracing dot."""
    def construct(self):
        axes = Axes(x_range=[-3, 3, 1], y_range=[-3, 3, 1], width=8, height=8)
        self.add(axes)

        t = ValueTracker(0)

        curve = always_redraw(lambda: ParametricCurve(
            lambda s: axes.c2p(2 * np.cos(s), 2 * np.sin(2 * s)),
            t_range=[0, t.get_value()],
            color=TEAL,
            stroke_width=3,
        ))

        dot = always_redraw(lambda: Dot(
            axes.c2p(
                2 * np.cos(t.get_value()),
                2 * np.sin(2 * t.get_value()),
            ),
            color=YELLOW, radius=0.1,
        ))

        label = Text("Lissajous curve", font_size=28, color=TEAL)
        label.to_corner(UL, buff=0.3)

        self.add(curve, dot)
        self.play(FadeIn(label))
        self.play(t.animate.set_value(TAU), run_time=5, rate_func=linear)
        self.wait(1.0)
