"""Connectors and the animations that make data visibly move through a system."""
from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    UP,
    AnimationGroup,
    ArcBetweenPoints,
    Create,
    DashedVMobject,
    Dot,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    Line,
    MoveAlongPath,
    ShowPassingFlash,
    Succession,
    Transform,
    VGroup,
    VMobject,
    Write,
    rate_functions,
)

from .icons import envelope
from .theme import AMBER, EDGE, GREEN, RED, TEAL, THIN, label


def edge_point(mob, toward, gap: float = 0.12):
    """Point on `mob`'s bounding box facing `toward`, pushed out by `gap`."""
    c = mob.get_center()
    d = np.array(toward) - c
    d[2] = 0
    n = np.linalg.norm(d)
    if n < 1e-6:
        return c
    d = d / n
    hw, hh = mob.width / 2, mob.height / 2
    t = min(hw / abs(d[0]) if abs(d[0]) > 1e-6 else 1e9,
            hh / abs(d[1]) if abs(d[1]) > 1e-6 else 1e9)
    return c + d * (t + gap)


class Connector(VGroup):
    """A thin arrow between two mobjects.

        Connector(client, server)                    # straight, teal, arrow head at b
        Connector(a, b, curve=-0.4, color=EDGE)      # curved (radians of arc)
        Connector(a, b, both=True, dashed=True)      # two heads, dashed
        Connector(a, b, text="HTTP")                 # caps label at the midpoint

    `.path` is the tip-less track that packets travel along.
    """

    def __init__(self, a, b, color=TEAL, curve: float = 0.0, tip: bool = True,
                 both: bool = False, dashed: bool = False, width: float = THIN,
                 gap: float = 0.12, text: str | None = None, text_color=None,
                 start=None, end=None, tip_size: float = 0.14):
        p1 = start if start is not None else edge_point(a, b.get_center() if hasattr(b, "get_center") else b, gap)
        p2 = end if end is not None else edge_point(b, a.get_center() if hasattr(a, "get_center") else a, gap)
        if abs(curve) > 1e-3:
            path = ArcBetweenPoints(p1, p2, angle=curve)
        else:
            path = Line(p1, p2)
        path.set_stroke(color, width=width).set_fill(opacity=0)
        track = path.copy()
        line = path
        if tip:
            line.add_tip(tip_length=tip_size, tip_width=tip_size)
            if both:
                line.add_tip(tip_length=tip_size, tip_width=tip_size, at_start=True)
        for t in line.get_tips() if hasattr(line, "get_tips") else []:
            t.set_stroke(color, width=width).set_fill(color, opacity=1)
        parts = [line]
        if dashed:
            body = DashedVMobject(track.copy(), num_dashes=max(8, int(track.get_arc_length() * 6)))
            body.set_stroke(color, width=width)
            tips = VGroup(*line.get_tips()) if tip else VGroup()
            parts = [body, tips]
        txt = None
        if text:
            txt = label(text, color=text_color or color, size=14)
            mid = track.point_from_proportion(0.5)
            normal = np.array([-(p2 - p1)[1], (p2 - p1)[0], 0])
            normal = normal / (np.linalg.norm(normal) + 1e-9)
            if normal[1] < 0:
                normal = -normal
            txt.move_to(mid + normal * 0.25)
            parts.append(txt)
        super().__init__(*parts)
        self.path, self.line, self.text = track, parts[0], txt
        self.start_point, self.end_point = p1, p2


def connect(a, b, **kw) -> Connector:
    return Connector(a, b, **kw)


# ── Animations ───────────────────────────────────────────────────────────
def draw(conn: Connector, run_time: float = 0.8):
    """Draw a connector from its start to its end (label fades in)."""
    anims = [Create(m) for m in conn if m is not conn.text]
    if conn.text is not None:
        anims.append(FadeIn(conn.text, shift=UP * 0.05))
    return AnimationGroup(*anims, run_time=run_time)


def _packet(kind, color):
    if kind == "envelope":
        return envelope(color)
    if kind == "square":
        from manim import Square
        return Square(0.16).set_stroke(color, 2).set_fill(color, 1)
    return Dot(radius=0.07, color=color)


def send_packet(conn: Connector, color=AMBER, run_time: float = 1.0, reverse: bool = False,
                kind: str = "dot", trail: bool = True, rate_func=rate_functions.smooth):
    """A dot (or envelope) travels along the connector with a glowing comet trail.

    The packet is removed when it arrives, so call it as often as you like.
    """
    track = conn.path.copy()
    if reverse:
        track.reverse_points()
    pkt = _packet(kind, color).move_to(track.get_start())
    anims = [MoveAlongPath(pkt, track, rate_func=rate_func, remover=True)]
    if trail:
        flash = track.copy().set_stroke(color, width=5)
        anims.append(ShowPassingFlash(flash, time_width=0.35, rate_func=rate_func))
    return AnimationGroup(*anims, run_time=run_time)


def round_trip(conn: Connector, request=AMBER, response=GREEN, run_time: float = 1.0, kind="dot"):
    """Request out along the arrow, response back."""
    return Succession(
        send_packet(conn, request, run_time, kind=kind),
        send_packet(conn, response, run_time, reverse=True, kind=kind),
    )


def stream(conn: Connector, n: int = 3, color=AMBER, run_time: float = 1.0, lag: float = 0.3):
    """Several packets in a row (traffic, a burst of writes, …)."""
    return AnimationGroup(*[send_packet(conn, color, run_time) for _ in range(n)], lag_ratio=lag)


def fan_out(conns, color=AMBER, run_time: float = 1.0, lag: float = 0.15, kind="dot"):
    """One packet down each connector, slightly staggered (LB, pub/sub, replication)."""
    return AnimationGroup(*[send_packet(c, color, run_time, kind=kind) for c in conns], lag_ratio=lag)


def flash_edge(conn: Connector, color=AMBER, run_time: float = 0.8):
    """Light up the whole path once without a packet."""
    return ShowPassingFlash(conn.path.copy().set_stroke(color, 6), time_width=0.6, run_time=run_time)


def _main_color(mob):
    """Colour of a node/group: its role colour, else the first stroked sub-path."""
    if hasattr(mob, "role_color"):
        return mob.role_color
    for m in mob.get_family():
        if len(m.points) and m.get_stroke_width() > 0:
            return m.get_stroke_color()
    return AMBER


def pulse(mob, color=None, scale: float = 1.25, run_time: float = 0.7):
    """Ripple: an outline copy grows and fades. Good for 'this is handling it'."""
    target = mob.icon if hasattr(mob, "icon") else mob
    color = color or _main_color(mob)
    ring = target.copy().set_fill(opacity=0).set_stroke(color, width=3, opacity=0.9)
    end = ring.copy().scale(scale).set_stroke(opacity=0)
    return Transform(ring, end, run_time=run_time, remover=True)


def dimmed(mob, opacity: float = 0.3):
    """Return a copy of `mob` faded to `opacity`, outlines staying outlines.

    manim's set_opacity() also sets FILL opacity, which turns line-art icons
    and curved arrows into filled blobs. This scales stroke opacity, and fill
    opacity only where a part was already filled (cards, accents, arrow tips).
    """
    t = mob.copy()
    for m in t.get_family():
        if not len(m.points):
            continue
        so = m.get_stroke_opacity()
        m.set_stroke(opacity=so * opacity)
        fo = m.get_fill_opacity()
        if fo > 0:
            m.set_fill(opacity=fo * opacity)
    return t


def dim(mob, opacity: float = 0.3, run_time: float = 0.5):
    """Animate a node/connector to faded. Use instead of .animate.set_opacity().

    Saves state first, so `Restore(mob)` brings it back.
    """
    mob.save_state()
    return Transform(mob, dimmed(mob, opacity), run_time=run_time)


def fail(mob, run_time: float = 0.6):
    """Red cross pops on a node and it dims (server down, cache miss, …)."""
    from .icons import cross_badge
    x = cross_badge(RED, 0.3).move_to(mob.get_corner(UP + np.array([1, 0, 0])))
    return AnimationGroup(dim(mob, 0.3), GrowFromCenter(x), run_time=run_time), x


def ok(mob, run_time: float = 0.5):
    from .icons import check_badge
    c = check_badge(GREEN, 0.3).move_to(mob.get_corner(UP + np.array([1, 0, 0])))
    return GrowFromCenter(c, run_time=run_time), c


def draw_in(mob, run_time: float = 1.2):
    """Line-art 'drawn on' entrance for a Node or any VGroup."""
    if hasattr(mob, "icon"):
        anims = []
        if getattr(mob, "card", None) is not None:
            anims.append(FadeIn(mob.card, scale=0.95))
        anims.append(Create(mob.icon, lag_ratio=0.05))
        if mob.text is not None:
            anims.append(Write(mob.text))
        if hasattr(mob, "badges"):
            anims.append(FadeIn(mob.badges, scale=0.6))
        return AnimationGroup(*anims, lag_ratio=0.25, run_time=run_time)
    return Create(mob, lag_ratio=0.05, run_time=run_time)


def draw_all(*mobs, lag: float = 0.2, run_time: float = 1.2):
    return AnimationGroup(*[draw_in(m, run_time) if not isinstance(m, Connector) else draw(m)
                            for m in mobs], lag_ratio=lag)
