"""
Template: Drone Environment
============================
3D drone scene with ground grid, altitude reference, camera frustum,
and ray visualization. Adapted from BayesianFrustrum project patterns.
"""
from manimlib import *
import numpy as np


# ── Configuration ─────────────────────────────────────────────────────────
DRONE_ALT  = 3.0        # drone Y height in manim units
GSIZE      = 8.0        # half-width of ground grid
NEAR_DIST  = 1.2        # frustum near-plane distance
FOV_H_DEG  = 60.0       # horizontal field of view (degrees)
FOV_V_DEG  = 40.0       # vertical field of view (degrees)

# Colors
C_GROUND  = "#2d5a27"
C_FRUSTUM = "#FFD700"    # gold
C_RAY_HIT = "#06d6a0"    # teal
C_RAY_SKY = "#118ab2"    # blue
C_ALT     = "#aaaaaa"    # grey
C_FOOT    = "#4ecdc4"    # cyan


def make_ground_grid(half_size: float = GSIZE, spacing: float = 2.0) -> VGroup:
    """Green ground grid at Y=0."""
    grid = VGroup()
    for d in np.arange(-half_size + 0.5, half_size, spacing):
        grid.add(Line([d, 0, -half_size], [d, 0, half_size],
                       stroke_width=0.5, color=GREEN_D, stroke_opacity=0.35))
        grid.add(Line([-half_size, 0, d], [half_size, 0, d],
                       stroke_width=0.5, color=GREEN_D, stroke_opacity=0.35))
    return grid


def make_drone(pos: np.ndarray, arm_len: float = 0.5) -> Group:
    """Drone body (sphere) with cross arms."""
    body = Sphere(radius=0.25, color=WHITE)
    body.move_to(pos)
    arms = VGroup(
        Line(pos + LEFT * arm_len, pos + RIGHT * arm_len,
             stroke_width=4, color=WHITE),
        Line(pos + IN * arm_len, pos + OUT * arm_len,
             stroke_width=4, color=WHITE),
    )
    return Group(body, arms)


def make_frustum(drone_pos: np.ndarray, pitch_deg: float = -15.0,
                 fov_h: float = FOV_H_DEG, fov_v: float = FOV_V_DEG) -> VGroup:
    """
    Simple camera frustum visualization.
    pitch_deg: negative = looking down. 0 = horizontal.
    """
    half_h = np.radians(fov_h / 2)
    half_v = np.radians(fov_v / 2)
    pitch  = np.radians(pitch_deg)

    # Corner directions in camera frame (Z-forward, X-right, Y-down)
    corners_cam = [
        np.array([np.tan(s_h * half_h), np.tan(s_v * half_v), 1.0])
        for s_h, s_v in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    ]

    # Rotate by pitch around X axis, then convert to manim (Y-up)
    cp, sp = np.cos(pitch), np.sin(pitch)
    R_pitch = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])

    near_pts = []
    for c in corners_cam:
        d = R_pitch @ c
        d /= np.linalg.norm(d)
        # Camera-to-manim: cam_x → manim_x, cam_y → manim_-y, cam_z → manim_-z
        d_manim = np.array([d[0], -d[1], -d[2]])
        near_pts.append(drone_pos + d_manim * NEAR_DIST)

    edges = VGroup()
    for p in near_pts:
        edges.add(Line(drone_pos, p, stroke_width=2.5, color=C_FRUSTUM))
    for i in range(4):
        edges.add(Line(near_pts[i], near_pts[(i + 1) % 4],
                       stroke_width=2.0, color=C_FRUSTUM))
    return edges


def make_ground_rays(drone_pos: np.ndarray, pitch_deg: float = -15.0,
                     n_rays: int = 8, max_range: float = 8.0) -> tuple[VGroup, Group]:
    """
    Fan of rays from drone to ground. Returns (ray_lines, ground_dots).
    """
    pitch = np.radians(pitch_deg)
    rays = VGroup()
    dots = Group()

    for angle_h in np.linspace(-0.4, 0.4, n_rays):
        # Ray direction in manim coords
        dx = np.sin(angle_h)
        dy = np.sin(pitch)
        dz = -np.cos(angle_h) * np.cos(pitch)

        d = np.array([dx, dy, dz])
        d /= np.linalg.norm(d)

        if d[1] < -0.01:  # points downward
            lam = -drone_pos[1] / d[1]  # Y=0 intersection
            tip = drone_pos + d * min(lam, max_range)
            rays.add(Line(drone_pos, tip,
                          stroke_width=2.0, color=C_RAY_HIT, stroke_opacity=0.8))
            dots.add(Sphere(radius=0.08, color=C_RAY_HIT).move_to(tip))
        else:  # sky ray
            tip = drone_pos + d * max_range
            rays.add(DashedLine(drone_pos, tip, dash_length=0.2,
                                stroke_width=1.5, color=C_RAY_SKY, stroke_opacity=0.6))

    return rays, dots


class DroneEnvironment(ThreeDScene):
    def construct(self):
        frame = self.camera.frame
        frame.reorient(160, 125)
        frame.set_field_of_view(60 * DEG)
        frame.set_height(9)
        frame.move_to([-2, 2, 1])

        # ── Environment ──────────────────────────────────────────────────
        grid = make_ground_grid()
        drone_pos = np.array([0.0, DRONE_ALT, 0.0])
        drone = make_drone(drone_pos)

        alt_line = DashedLine(drone_pos, np.array([0.0, 0.0, 0.0]),
                              dash_length=0.12, color=C_ALT, stroke_width=1.5)
        alt_label = Text(f"h = {DRONE_ALT:.0f}", font_size=18, color=C_ALT)
        alt_label.next_to(alt_line, RIGHT, buff=0.1)

        frustum = make_frustum(drone_pos, pitch_deg=-20.0)

        self.play(FadeIn(grid), FadeIn(drone), FadeIn(alt_line),
                  ShowCreation(frustum), run_time=1.5)
        self.wait(0.3)

        # ── Rays ─────────────────────────────────────────────────────────
        rays, dots = make_ground_rays(drone_pos, pitch_deg=-20.0)

        hit_lbl = Text("ground rays", font_size=24, color=C_RAY_HIT)
        hit_lbl.to_edge(DOWN, buff=0.4).fix_in_frame()

        self.play(ShowCreation(rays), FadeIn(dots), FadeIn(hit_lbl), run_time=1.5)
        self.wait(1.0)
        self.play(FadeOut(hit_lbl))

        # ── Ground footprint ─────────────────────────────────────────────
        # Collect ground-hit points for footprint polygon
        ground_pts = [d.get_center() for d in dots]
        if len(ground_pts) >= 3:
            footprint = Polygon(
                *ground_pts,
                fill_color=C_FOOT, fill_opacity=0.25,
                stroke_color=C_FOOT, stroke_width=1.5,
            )
            fp_lbl = Text("ground footprint", font_size=22, color=C_FOOT)
            fp_lbl.to_edge(DOWN, buff=0.4).fix_in_frame()
            self.play(ShowCreation(footprint), FadeIn(fp_lbl), run_time=1.0)
            self.wait(1.0)
            self.play(FadeOut(fp_lbl))

        # ── Camera orbit ─────────────────────────────────────────────────
        self.play(frame.animate.reorient(70, 80), run_time=3.0)
        self.wait(0.5)
        self.play(frame.animate.reorient(160, 125), run_time=2.0)
        self.wait(1.0)
