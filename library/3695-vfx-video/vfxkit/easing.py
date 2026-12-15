"""Easing functions — the interpolation curves between keyframes.

These mirror After Effects keyframe interpolation: each function maps a
normalized progress ``p`` in ``[0, 1]`` to an eased progress (usually also in
``[0, 1]``, except the *overshoot* curves which intentionally exceed it).

Use :func:`get` to resolve a name (str) or a callable into a function.
"""
from __future__ import annotations

import math
from typing import Callable, Union

EaseLike = Union[str, Callable[[float], float]]


def linear(p: float) -> float:
    return p


def ease_in_quad(p: float) -> float:
    return p * p


def ease_out_quad(p: float) -> float:
    return 1 - (1 - p) * (1 - p)


def ease_in_out_quad(p: float) -> float:
    return 2 * p * p if p < 0.5 else 1 - (-2 * p + 2) ** 2 / 2


def ease_in_cubic(p: float) -> float:
    return p ** 3


def ease_out_cubic(p: float) -> float:
    return 1 - (1 - p) ** 3


def ease_in_out_cubic(p: float) -> float:
    return 4 * p ** 3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2


def ease_in_quart(p: float) -> float:
    return p ** 4


def ease_out_quart(p: float) -> float:
    return 1 - (1 - p) ** 4


def ease_in_out_quart(p: float) -> float:
    return 8 * p ** 4 if p < 0.5 else 1 - (-2 * p + 2) ** 4 / 2


def ease_in_expo(p: float) -> float:
    return 0.0 if p <= 0 else 2 ** (10 * p - 10)


def ease_out_expo(p: float) -> float:
    return 1.0 if p >= 1 else 1 - 2 ** (-10 * p)


def ease_in_out_expo(p: float) -> float:
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0
    return 2 ** (20 * p - 10) / 2 if p < 0.5 else (2 - 2 ** (-20 * p + 10)) / 2


def ease_in_sine(p: float) -> float:
    return 1 - math.cos((p * math.pi) / 2)


def ease_out_sine(p: float) -> float:
    return math.sin((p * math.pi) / 2)


def ease_in_out_sine(p: float) -> float:
    return -(math.cos(math.pi * p) - 1) / 2


# --- overshoot / physical-feel curves (can exceed [0,1]) ---

def ease_out_back(p: float) -> float:
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def ease_in_back(p: float) -> float:
    c1 = 1.70158
    c3 = c1 + 1
    return c3 * p ** 3 - c1 * p ** 2


def ease_in_out_back(p: float) -> float:
    c1 = 1.70158
    c2 = c1 * 1.525
    if p < 0.5:
        return ((2 * p) ** 2 * ((c2 + 1) * 2 * p - c2)) / 2
    return ((2 * p - 2) ** 2 * ((c2 + 1) * (p * 2 - 2) + c2) + 2) / 2


def ease_out_elastic(p: float) -> float:
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0
    c4 = (2 * math.pi) / 3
    return 2 ** (-10 * p) * math.sin((p * 10 - 0.75) * c4) + 1


def ease_out_bounce(p: float) -> float:
    n1, d1 = 7.5625, 2.75
    if p < 1 / d1:
        return n1 * p * p
    if p < 2 / d1:
        p -= 1.5 / d1
        return n1 * p * p + 0.75
    if p < 2.5 / d1:
        p -= 2.25 / d1
        return n1 * p * p + 0.9375
    p -= 2.625 / d1
    return n1 * p * p + 0.984375


EASINGS = {
    "linear": linear,
    "ease_in": ease_in_cubic,
    "ease_out": ease_out_cubic,
    "ease_in_out": ease_in_out_cubic,
    "ease_in_quad": ease_in_quad,
    "ease_out_quad": ease_out_quad,
    "ease_in_out_quad": ease_in_out_quad,
    "ease_in_cubic": ease_in_cubic,
    "ease_out_cubic": ease_out_cubic,
    "ease_in_out_cubic": ease_in_out_cubic,
    "ease_in_quart": ease_in_quart,
    "ease_out_quart": ease_out_quart,
    "ease_in_out_quart": ease_in_out_quart,
    "ease_in_expo": ease_in_expo,
    "ease_out_expo": ease_out_expo,
    "ease_in_out_expo": ease_in_out_expo,
    "ease_in_sine": ease_in_sine,
    "ease_out_sine": ease_out_sine,
    "ease_in_out_sine": ease_in_out_sine,
    "ease_in_back": ease_in_back,
    "ease_out_back": ease_out_back,
    "ease_in_out_back": ease_in_out_back,
    "ease_out_elastic": ease_out_elastic,
    "ease_out_bounce": ease_out_bounce,
}


def spring(zeta: float = 0.5, omega: float = 8.0) -> Callable[[float], float]:
    """Return a damped-spring easing closure (closed-form, deterministic).

    ``zeta`` is the damping ratio (``<1`` underdamped → overshoot/wobble),
    ``omega`` the angular frequency. Output settles to 1 at ``p=1``-ish.
    """
    def fn(p: float) -> float:
        if p <= 0:
            return 0.0
        if p >= 1:
            return 1.0
        if zeta < 1:
            wd = omega * math.sqrt(1 - zeta * zeta)
            return 1 - math.exp(-zeta * omega * p) * (
                math.cos(wd * p) + (zeta * omega / wd) * math.sin(wd * p)
            )
        return 1 - math.exp(-omega * p) * (1 + omega * p)
    return fn


def get(ease: EaseLike) -> Callable[[float], float]:
    """Resolve a name or callable to an easing function (default: ease_in_out_cubic)."""
    if ease is None:
        return ease_in_out_cubic
    if callable(ease):
        return ease
    fn = EASINGS.get(str(ease))
    if fn is None:
        raise ValueError(
            f"Unknown easing '{ease}'. Available: {', '.join(sorted(EASINGS))} (or pass a callable / spring())."
        )
    return fn
