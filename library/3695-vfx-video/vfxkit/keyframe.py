"""Keyframes & animated properties — the heart of the AE-style timeline.

A :class:`Track` is one animatable property (a number, a 2D vector like
position, or an RGBA color). You drop keyframes on it with ``.key(time, value,
easing)`` and read the interpolated value at any time with ``.value(t)``.

Scalars and vectors are handled uniformly via numpy; a scalar track returns a
Python ``float``, a vector track returns an ``np.ndarray``.
"""
from __future__ import annotations

from typing import List, Sequence, Union

import numpy as np

from .easing import EaseLike, get as get_easing

Number = Union[float, int]
Value = Union[Number, Sequence[float], np.ndarray]


class _Key:
    __slots__ = ("t", "value", "ease")

    def __init__(self, t: float, value: np.ndarray, ease):
        self.t = float(t)
        self.value = value
        self.ease = ease


class Track:
    """An animated property defined by keyframes.

    Example::

        opacity = Track(0.0)           # default/constant value
        opacity.key(0.0, 0.0)          # at t=0  -> 0
        opacity.key(0.5, 1.0, "ease_out_cubic")  # fade in by t=0.5

        pos = Track([960, 540])        # vector track (x, y)
        pos.key(0, [0, 540]).key(2, [960, 540], "ease_out_back")
    """

    def __init__(self, default: Value = 0.0, explicit: bool = False):
        arr = np.asarray(default, dtype=float)
        self._scalar = arr.ndim == 0
        self._default = arr
        self._keys: List[_Key] = []
        # True once the user gives this track a concrete value (key/const/ctor).
        # Layers use it to tell "I was told where to go" from "auto-center me".
        self._explicit = explicit

    def key(self, t: float, value: Value, easing: EaseLike = "ease_in_out_cubic") -> "Track":
        """Add a keyframe. ``easing`` controls the curve of the segment that
        *ends* at this keyframe. Returns ``self`` for chaining."""
        arr = np.asarray(value, dtype=float)
        # a vector keyframe makes the whole track a vector track
        self._scalar = self._scalar and (arr.ndim == 0)
        self._keys.append(_Key(t, arr, get_easing(easing)))
        self._keys.sort(key=lambda k: k.t)
        self._explicit = True
        return self

    def value(self, t: float):
        keys = self._keys
        if not keys:
            return float(self._default) if self._scalar else self._default.copy()
        if t <= keys[0].t:
            v = keys[0].value
            return float(v) if self._scalar else v.copy()
        if t >= keys[-1].t:
            v = keys[-1].value
            return float(v) if self._scalar else v.copy()
        # locate the segment [k0, k1] containing t
        lo, hi = 0, len(keys) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if keys[mid].t <= t:
                lo = mid
            else:
                hi = mid
        k0, k1 = keys[lo], keys[hi]
        span = k1.t - k0.t
        p = 0.0 if span <= 0 else (t - k0.t) / span
        e = k1.ease(max(0.0, min(1.0, p)))
        v = k0.value + (k1.value - k0.value) * e
        return float(v) if self._scalar else v

    # convenience -------------------------------------------------------
    def const(self, value: Value) -> "Track":
        """Reset to a constant (no animation)."""
        self._keys.clear()
        arr = np.asarray(value, dtype=float)
        self._scalar = arr.ndim == 0
        self._default = arr
        self._explicit = True
        return self

    @property
    def is_animated(self) -> bool:
        return len(self._keys) >= 2

    def __call__(self, t: float):
        return self.value(t)


def as_track(value: Union[Track, Value], default: Value = 0.0) -> Track:
    """Coerce a raw value or an existing Track into a Track."""
    if isinstance(value, Track):
        return value
    if value is None:
        return Track(default, explicit=False)
    return Track(value, explicit=True)
