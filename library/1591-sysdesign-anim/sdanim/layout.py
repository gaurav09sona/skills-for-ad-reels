"""Placement helpers so diagrams stay balanced on the 14.2 x 8 frame."""
from __future__ import annotations

from manim import DOWN, LEFT, RIGHT, UP, VGroup, config

FRAME_W = config.frame_width    # 14.22
FRAME_H = config.frame_height   # 8.0
SAFE_TOP = FRAME_H / 2 - 1.3    # below a top heading
SAFE_BOTTOM = -FRAME_H / 2 + 0.6


def row(*mobs, buff: float = 1.2, y: float = 0.0) -> VGroup:
    g = VGroup(*mobs).arrange(RIGHT, buff=buff)
    g.move_to([0, y, 0])
    return g


def column(*mobs, buff: float = 0.6, x: float = 0.0) -> VGroup:
    g = VGroup(*mobs).arrange(DOWN, buff=buff)
    g.move_to([x, 0, 0])
    return g


def grid(mobs, cols: int, buff=(1.0, 0.7)) -> VGroup:
    g = VGroup(*mobs).arrange_in_grid(cols=cols, buff=buff)
    return g


def tiers(*columns, x_buff: float = 2.2, y_buff: float = 0.55, y: float = -0.3) -> VGroup:
    """Left-to-right architecture: tiers(clients, [lb], [s1, s2, s3], [db]).

    Each argument is a mobject or a list (stacked vertically, centred).
    Returns VGroup of tier VGroups; index them as result[i][j].
    """
    cols = []
    for c in columns:
        items = c if isinstance(c, (list, tuple)) else [c]
        cols.append(VGroup(*items).arrange(DOWN, buff=y_buff))
    g = VGroup(*cols).arrange(RIGHT, buff=x_buff)
    g.move_to([0, y, 0])
    fit(g)
    return g


def fit(mob, max_w: float = FRAME_W - 1.2, max_h: float = SAFE_TOP - SAFE_BOTTOM):
    """Shrink a group so it fits under the heading, never grow it."""
    if mob.width > max_w:
        mob.scale_to_fit_width(max_w)
    if mob.height > max_h:
        mob.scale_to_fit_height(max_h)
    return mob


def under_title(mob, title=None, buff: float = 0.7):
    """Centre `mob` in the space below a heading."""
    top = title.get_bottom()[1] - buff if title is not None else SAFE_TOP
    mob.move_to([0, (top + SAFE_BOTTOM) / 2, 0])
    return mob


def side_by_side(left, right, gap: float = 1.5, y: float = -0.3) -> VGroup:
    """Comparison layout (SQL vs NoSQL, vertical vs horizontal scaling)."""
    g = VGroup(left, right).arrange(RIGHT, buff=gap).move_to([0, y, 0])
    return fit(g)
