"""Line-art component icons built only from manim primitives.

Every factory returns a VGroup roughly 1 unit tall, centred on the origin,
drawn as thin neon outlines (no fills except small accents). Scale with
`.scale()` or the `size=` argument. Wrap with `Node(...)` to add a label
and an optional tinted card.
"""
from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    PI,
    RIGHT,
    TAU,
    UP,
    Arc,
    Circle,
    Dot,
    Ellipse,
    Line,
    Polygon,
    RegularPolygon,
    RoundedRectangle,
    Square,
    Text,
    VGroup,
    VMobject,
)

from .theme import (
    AMBER,
    BG,
    CARD_FILL_OPACITY,
    CORNER,
    CYAN,
    GREEN,
    HEAD_FONT,
    MONO_FONT,
    PINK,
    PURPLE,
    RED,
    STROKE,
    TEAL,
    TEXT,
    label as _label,
)


def _s(mob: VMobject, color, width=STROKE):
    return mob.set_stroke(color, width=width).set_fill(opacity=0)


def _rrect(w, h, color, r=0.08, width=STROKE):
    return _s(RoundedRectangle(width=w, height=h, corner_radius=r), color, width)


def _sized(g: VGroup, size: float) -> VGroup:
    g.move_to(ORIGIN)
    if size != 1:
        g.scale(size)
    return g


# ── Compute ──────────────────────────────────────────────────────────────
def server(color=CYAN, size=1.0, units=2) -> VGroup:
    """Rack server: stacked rounded slabs with status dots and vent lines."""
    g = VGroup()
    for i in range(units):
        slab = _rrect(1.1, 0.42, color)
        dots = VGroup(*[Dot(radius=0.035, color=color) for _ in range(2)]).arrange(buff=0.09)
        dots.move_to(slab.get_left() + RIGHT * 0.22)
        lines = VGroup(
            _s(Line(LEFT * 0.2, RIGHT * 0.2), color, 2),
            _s(Line(LEFT * 0.2, RIGHT * 0.2), color, 2),
        ).arrange(DOWN, buff=0.1)
        lines.move_to(slab.get_right() + LEFT * 0.33)
        g.add(VGroup(slab, dots, lines).shift(DOWN * i * 0.5))
    return _sized(g, size)


def container(color=TEAL, size=1.0) -> VGroup:
    """Isometric cube outline (container / pod)."""
    s = 0.5
    top = [np.array(p) for p in [(0, s, 0), (s * 0.95, s * 0.45, 0), (0, -0.05 + 0.0, 0), (-s * 0.95, s * 0.45, 0)]]
    face_top = _s(Polygon(*top), color)
    left = _s(Polygon(top[3], top[2], top[2] + DOWN * 0.6, top[3] + DOWN * 0.6), color)
    right = _s(Polygon(top[2], top[1], top[1] + DOWN * 0.6, top[2] + DOWN * 0.6), color)
    return _sized(VGroup(face_top, left, right), size)


def worker(color=TEAL, size=1.0, teeth=8) -> VGroup:
    """Gear: background worker / job processor."""
    pts = []
    n = teeth * 4
    for i in range(n):
        a = TAU * i / n
        r = 0.5 if (i % 4) in (0, 1) else 0.38
        pts.append(np.array([r * np.cos(a), r * np.sin(a), 0]))
    gear = _s(Polygon(*pts), color)
    hole = _s(Circle(radius=0.14), color)
    return _sized(VGroup(gear, hole), size)


def function(color=AMBER, size=1.0) -> VGroup:
    """Serverless function: rounded square with a lambda-ish glyph."""
    box = _rrect(1.0, 1.0, color, r=0.12)
    glyph = Text("λ", font=MONO_FONT, color=color, font_size=54, weight="BOLD").move_to(box)
    return _sized(VGroup(box, glyph), size)


# ── Storage ──────────────────────────────────────────────────────────────
def database(color=TEAL, size=1.0, bands=1) -> VGroup:
    """Cylinder with a band line, the classic DB glyph."""
    w, h, eh = 1.0, 1.05, 0.28
    top = _s(Ellipse(width=w, height=eh), color).shift(UP * h / 2)
    left = _s(Line(top.get_left(), top.get_left() + DOWN * h), color)
    right = _s(Line(top.get_right(), top.get_right() + DOWN * h), color)

    def half(y):
        a = Arc(radius=w / 2, start_angle=PI, angle=PI)
        a.stretch_to_fit_height(eh / 2)
        a.move_to([0, y, 0], aligned_edge=UP)
        return _s(a, color)

    parts = [top, left, right, half(h / 2 - h)]
    for b in range(1, bands + 1):
        parts.append(half(h / 2 - h * b / (bands + 1)).set_stroke(opacity=0.55))
    return _sized(VGroup(*parts), size)


def shards(color=PINK, size=1.0, n=2) -> VGroup:
    g = VGroup(*[database(color, 0.62) for _ in range(n)]).arrange(buff=0.12)
    return _sized(g, size)


def cache(color=AMBER, size=1.0) -> VGroup:
    """Rounded square with a lightning bolt."""
    box = _rrect(1.0, 1.0, color, r=0.12)
    bolt = Polygon(
        [0.08, 0.36, 0], [-0.16, -0.04, 0], [0.0, -0.04, 0],
        [-0.08, -0.36, 0], [0.16, 0.06, 0], [0.0, 0.06, 0],
    ).set_stroke(color, width=1.5).set_fill(color, opacity=1)
    return _sized(VGroup(box, bolt), size)


def queue(color=AMBER, size=1.0, cells=3, filled=1) -> VGroup:
    """Message queue: segmented pill, first `filled` slots occupied."""
    w, h = 1.35, 0.6
    body = _rrect(w, h, color, r=0.1)
    g = VGroup(body)
    cw = w / cells
    for i in range(1, cells):
        x = -w / 2 + i * cw
        g.add(_s(Line([x, h / 2, 0], [x, -h / 2, 0]), color))
    for i in range(filled):
        x = -w / 2 + (i + 0.5) * cw
        g.add(RoundedRectangle(width=cw * 0.55, height=h * 0.55, corner_radius=0.03)
              .set_stroke(width=0).set_fill(color, opacity=0.85).move_to([x, 0, 0]))
    return _sized(g, size)


def bucket(color=TEAL, size=1.0) -> VGroup:
    """Object storage bucket (blob store)."""
    top = _s(Ellipse(width=1.0, height=0.25), color).shift(UP * 0.45)
    body = _s(Polygon([-0.5, 0.45, 0], [-0.38, -0.5, 0], [0.38, -0.5, 0], [0.5, 0.45, 0]), color)
    body.set_stroke(opacity=1)
    return _sized(VGroup(body, top), size)


# ── Network ──────────────────────────────────────────────────────────────
def globe(color=PURPLE, size=1.0) -> VGroup:
    """Wireframe globe: internet / CDN / DNS."""
    r = 0.5
    c = _s(Circle(radius=r), color)
    eq = _s(Line(LEFT * r, RIGHT * r), color, 2)
    lat1 = _s(Line([-r * 0.87, r * 0.5, 0], [r * 0.87, r * 0.5, 0]), color, 2)
    lat2 = _s(Line([-r * 0.87, -r * 0.5, 0], [r * 0.87, -r * 0.5, 0]), color, 2)
    mer = _s(Ellipse(width=r, height=2 * r), color, 2)
    axis = _s(Line(UP * r, DOWN * r), color, 2)
    return _sized(VGroup(c, eq, lat1, lat2, mer, axis), size)


def load_balancer(color=PINK, size=1.0, fan=3) -> VGroup:
    """One node fanning out to `fan` nodes."""
    src = _s(Square(0.2), color).move_to(LEFT * 0.42)
    hub = LEFT * 0.12
    g = VGroup(src, _s(Line(src.get_right(), hub), color, 2))
    for i in range(fan):
        y = (i - (fan - 1) / 2) * 0.32
        dst = _s(Square(0.2), color).move_to([0.42, y, 0])
        g.add(_s(Line(hub, dst.get_left()), color, 2), dst)
    return _sized(g, size)


def gateway(color=PURPLE, size=1.0) -> VGroup:
    """API gateway: hexagon with an 'API' mark."""
    hexa = _s(RegularPolygon(6, start_angle=PI / 6).scale(0.55), color)
    txt = Text("API", font=HEAD_FONT, color=color, font_size=26, weight="BOLD").move_to(hexa)
    return _sized(VGroup(hexa, txt), size)


def firewall(color=RED, size=1.0) -> VGroup:
    """Brick wall."""
    g = VGroup(_rrect(1.1, 0.8, color, r=0.06))
    for i in range(1, 4):
        y = 0.4 - i * 0.2
        g.add(_s(Line([-0.55, y, 0], [0.55, y, 0]), color, 2))
    for row in range(4):
        y0, y1 = 0.4 - row * 0.2, 0.4 - (row + 1) * 0.2
        xs = [-0.18, 0.18] if row % 2 == 0 else [-0.36, 0.0, 0.36]
        for x in xs:
            g.add(_s(Line([x, y0, 0], [x, y1, 0]), color, 2))
    return _sized(g, size)


# ── People & clients ─────────────────────────────────────────────────────
def user(color=CYAN, size=1.0) -> VGroup:
    """Outline person: head + shoulders."""
    head = _s(Circle(radius=0.2), color).shift(UP * 0.25)
    body = Arc(radius=0.34, start_angle=0, angle=PI)
    body = VGroup(_s(body, color), _s(Line(body.get_start(), body.get_end()), color))
    body.next_to(head, DOWN, buff=0.06)
    return _sized(VGroup(head, body), size)


def users(color=CYAN, size=1.0, n=3) -> VGroup:
    g = VGroup(*[user(color, 0.7) for _ in range(n)]).arrange(buff=-0.1)
    for i, u in enumerate(g):
        u.set_stroke(opacity=1 if i == n // 2 else 0.55)
    g[n // 2].set_z_index(1)
    return _sized(g, size)


def phone(color=CYAN, size=1.0, accent=AMBER) -> VGroup:
    """Mobile client with a photo-feed screen."""
    body = _rrect(0.62, 1.15, color, r=0.08)
    avatar = _s(Circle(radius=0.04), color).move_to(body.get_corner(UP + LEFT) + [0.1, -0.1, 0])
    name = _s(Line(ORIGIN, RIGHT * 0.22), color, 2).next_to(avatar, RIGHT, buff=0.05)
    img = _rrect(0.5, 0.36, color, r=0.02, width=1.2).set_stroke(opacity=0.5)
    img.move_to(body.get_top() + DOWN * 0.38)
    mountain = Polygon(img.get_corner(DOWN + LEFT) + [0.03, 0.02, 0], img.get_bottom() + UP * 0.2,
                       img.get_corner(DOWN + RIGHT) + [-0.03, 0.02, 0])
    mountain.set_stroke(width=0).set_fill(color, 0.7)
    sun = Dot(img.get_corner(UP + LEFT) + [0.1, -0.09, 0], radius=0.035, color=accent)
    grid = VGroup(*[_rrect(0.14, 0.12, color, r=0.01, width=1).set_stroke(opacity=0.35)
                    for _ in range(6)]).arrange_in_grid(2, 3, buff=0.03)
    grid.next_to(img, DOWN, buff=0.12)
    bar = _s(Line(LEFT * 0.08, RIGHT * 0.08), color, 2).move_to(body.get_bottom() + UP * 0.05)
    return _sized(VGroup(body, avatar, name, img, mountain, sun, grid, bar), size)


def browser(color=CYAN, size=1.0) -> VGroup:
    """Browser window: web client."""
    win = _rrect(1.3, 0.9, color, r=0.08)
    bar = _s(Line(win.get_corner(UP + LEFT) + DOWN * 0.18, win.get_corner(UP + RIGHT) + DOWN * 0.18), color, 2)
    dots = VGroup(*[Dot(radius=0.025, color=color) for _ in range(3)]).arrange(buff=0.05)
    dots.move_to(win.get_corner(UP + LEFT) + [0.15, -0.09, 0])
    lines = VGroup(*[_s(Line(ORIGIN, RIGHT * w), color, 2).set_stroke(opacity=0.5)
                     for w in (0.9, 0.7, 0.8)]).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
    lines.move_to(win.get_center() + DOWN * 0.08)
    return _sized(VGroup(win, bar, dots, lines), size)


def laptop(color=CYAN, size=1.0) -> VGroup:
    screen = _rrect(1.0, 0.65, color, r=0.05)
    base = _s(Polygon([-0.62, 0, 0], [0.62, 0, 0], [0.55, 0.08, 0], [-0.55, 0.08, 0]), color)
    base.next_to(screen, DOWN, buff=0.02)
    return _sized(VGroup(screen, base), size)


# ── Small glyphs ─────────────────────────────────────────────────────────
def envelope(color=AMBER, size=0.35) -> VGroup:
    """Message / packet glyph, nice as a travelling packet."""
    body = _rrect(1.0, 0.65, color, r=0.06).set_fill(BG, opacity=1)
    flap = _s(VMobject().set_points_as_corners([[-0.5, 0.32, 0], [0, -0.05, 0], [0.5, 0.32, 0]]), color)
    return _sized(VGroup(body, flap), size)


def document(color=TEXT, size=1.0) -> VGroup:
    page = _s(Polygon([-0.35, 0.5, 0], [0.18, 0.5, 0], [0.35, 0.33, 0], [0.35, -0.5, 0], [-0.35, -0.5, 0]), color)
    lines = VGroup(*[_s(Line(LEFT * 0.2, RIGHT * 0.2), color, 2).set_stroke(opacity=0.6) for _ in range(4)])
    lines.arrange(DOWN, buff=0.14).move_to(page).shift(DOWN * 0.05)
    return _sized(VGroup(page, lines), size)


def lock(color=AMBER, size=1.0) -> VGroup:
    body = _rrect(0.7, 0.55, color, r=0.08).shift(DOWN * 0.18)
    shackle = _s(Arc(radius=0.22, start_angle=0, angle=PI), color).next_to(body, UP, buff=0).shift(DOWN * 0.0)
    legs = VGroup(_s(Line(shackle.get_start(), shackle.get_start() + DOWN * 0.08), color),
                  _s(Line(shackle.get_end(), shackle.get_end() + DOWN * 0.08), color))
    hole = Dot(body.get_center(), radius=0.05, color=color)
    return _sized(VGroup(body, shackle, legs, hole), size)


def check_badge(color=GREEN, size=0.22) -> VGroup:
    c = Circle(radius=0.5).set_stroke(width=0).set_fill(color, opacity=0.9)
    tick = VMobject().set_points_as_corners([[-0.22, 0.0, 0], [-0.05, -0.17, 0], [0.24, 0.17, 0]])
    tick.set_stroke(BG, width=5)
    return _sized(VGroup(c, tick), size * 2)


def cross_badge(color=RED, size=0.22) -> VGroup:
    c = Circle(radius=0.5).set_stroke(width=0).set_fill(color, opacity=0.9)
    x = VGroup(Line([-0.17, -0.17, 0], [0.17, 0.17, 0]), Line([-0.17, 0.17, 0], [0.17, -0.17, 0])).set_stroke(BG, width=5)
    return _sized(VGroup(c, x), size * 2)


ICONS = {
    "server": server, "container": container, "worker": worker, "function": function,
    "database": database, "shards": shards, "cache": cache, "queue": queue, "bucket": bucket,
    "globe": globe, "cdn": globe, "internet": globe, "load_balancer": load_balancer, "lb": load_balancer,
    "gateway": gateway, "firewall": firewall, "user": user, "users": users, "phone": phone,
    "browser": browser, "laptop": laptop, "envelope": envelope, "document": document, "lock": lock,
}

DEFAULT_COLOR = {
    "server": CYAN, "container": TEAL, "worker": TEAL, "function": AMBER, "database": TEAL,
    "shards": PINK, "cache": AMBER, "queue": AMBER, "bucket": TEAL, "globe": PURPLE, "cdn": PURPLE,
    "internet": PURPLE, "load_balancer": PINK, "lb": PINK, "gateway": PURPLE, "firewall": RED,
    "user": CYAN, "users": CYAN, "phone": CYAN, "browser": CYAN, "laptop": CYAN, "envelope": AMBER,
    "document": TEXT, "lock": AMBER,
}


class Node(VGroup):
    """An icon with a caps label, optionally sitting on a tinted card.

        db = Node("database", "Primary DB")            # bare icon + label
        lb = Node("lb", "Load Balancer", card=True)    # card style
        n = Node(my_custom_vgroup, "Thing", color=PINK)

    Attributes: .icon, .text, .card (or None), .role_color
    """

    def __init__(self, kind, text: str | None = None, color=None, card: bool = False,
                 size: float = 0.85, label_size: float = 18, label_color=None,
                 card_w: float | None = None, card_h: float | None = None, **icon_kw):
        if isinstance(kind, str):
            color = color or DEFAULT_COLOR.get(kind, CYAN)
            icon = ICONS[kind](color=color, size=1.0, **icon_kw)
        else:
            icon = kind
            color = color or CYAN
        icon.scale_to_fit_height(size) if icon.height > icon.width else icon.scale_to_fit_width(size * 1.15)
        parts = [icon]
        txt = None
        if text:
            txt = _label(text, color=label_color or color, size=label_size)
            txt.next_to(icon, DOWN, buff=0.18)
            parts.append(txt)
        content = VGroup(*parts)
        card_mob = None
        if card:
            w = card_w or max(content.width + 0.6, 1.7)
            h = card_h or content.height + 0.5
            card_mob = (RoundedRectangle(width=w, height=h, corner_radius=0.16)
                         .set_fill(color, opacity=CARD_FILL_OPACITY)
                         .set_stroke(color, width=1, opacity=0.18)
                         .move_to(content))
            super().__init__(card_mob, *parts)
        else:
            super().__init__(*parts)
        self.icon, self.text, self.card, self.role_color = icon, txt, card_mob, color

    def with_badges(self, ok: bool = True, bad: bool = True) -> "Node":
        """Add the little check / cross pair under the label (pros/cons hint)."""
        b = VGroup()
        if ok:
            b.add(check_badge())
        if bad:
            b.add(cross_badge())
        b.arrange(buff=0.1).next_to(self.text or self.icon, DOWN, buff=0.12)
        self.badges = b
        self.add(b)
        if self.card is not None:
            self.card.stretch_to_fit_height(self.card.height + b.height + 0.12)
            self.card.shift(DOWN * (b.height + 0.12) / 2)
        return self
