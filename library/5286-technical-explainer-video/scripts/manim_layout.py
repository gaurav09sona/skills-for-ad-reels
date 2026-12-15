"""Reusable geometry assertions for Manim explainer scenes.

Import these helpers from a Manim project and call them after constructing the
maximum-density state of a scene. They intentionally use only the small Mobject
surface needed for bounding-box checks.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

import numpy as np


@dataclass(frozen=True)
class Bounds:
    left: float
    right: float
    bottom: float
    top: float


def bounds(mobject, padding: float = 0.0) -> Bounds:
    return Bounds(
        float(mobject.get_left()[0]) - padding,
        float(mobject.get_right()[0]) + padding,
        float(mobject.get_bottom()[1]) - padding,
        float(mobject.get_top()[1]) + padding,
    )


def overlaps(first, second, padding: float = 0.0) -> bool:
    a = bounds(first, padding)
    b = bounds(second, padding)
    return a.left < b.right and a.right > b.left and a.bottom < b.top and a.top > b.bottom


def gap_between(first, second) -> float:
    """Return the shortest edge-to-edge distance between two bounding boxes."""
    a = bounds(first)
    b = bounds(second)
    horizontal = max(b.left - a.right, a.left - b.right, 0.0)
    vertical = max(b.bottom - a.top, a.bottom - b.top, 0.0)
    return float(np.hypot(horizontal, vertical))


def axis_gap(first, second, *, axis: str) -> float:
    """Return separation along one axis; zero means the projections overlap."""
    a = bounds(first)
    b = bounds(second)
    if axis in {"horizontal", "x"}:
        return max(b.left - a.right, a.left - b.right, 0.0)
    if axis in {"vertical", "y"}:
        return max(b.bottom - a.top, a.bottom - b.top, 0.0)
    raise ValueError("axis must be 'horizontal'/'x' or 'vertical'/'y'")


def assert_min_gap(
    named_mobjects: Sequence[tuple[str, object]],
    *,
    minimum: float = 0.16,
    allowed_pairs: Iterable[frozenset[str]] = (),
) -> None:
    """Fail when unrelated bounding boxes are separate but visually cramped."""
    allowed = set(allowed_pairs)
    failures: list[str] = []
    for index, (name_a, object_a) in enumerate(named_mobjects):
        for name_b, object_b in named_mobjects[index + 1 :]:
            if frozenset((name_a, name_b)) in allowed:
                continue
            actual = gap_between(object_a, object_b)
            if actual < minimum:
                failures.append(f"{name_a} to {name_b} gap {actual:.3f} < {minimum:.3f}")
    if failures:
        raise ValueError("Insufficient optical spacing: " + "; ".join(failures))


def assert_axis_gap(
    name: str,
    first,
    second,
    *,
    axis: str,
    minimum: float,
) -> None:
    """Require a horizontal or vertical gap between two semantic bands."""
    actual = axis_gap(first, second, axis=axis)
    if actual < minimum:
        raise ValueError(
            f"Insufficient {axis} spacing for {name}: {actual:.3f} < {minimum:.3f}"
        )


def assert_semantic_group_budget(
    panel_name: str,
    named_groups: Sequence[tuple[str, object]],
    *,
    maximum: int = 2,
) -> None:
    """Fail when a declared compact-panel state contains too many ideas.

    The caller deliberately groups related mobjects into semantic units. This
    check prevents a scene from retaining several independently explained ideas
    merely because their individual bounding boxes still fit inside a panel.
    """
    if maximum < 1:
        raise ValueError("maximum semantic group count must be positive")
    if len(named_groups) > maximum:
        names = ", ".join(name for name, _ in named_groups)
        raise ValueError(
            f"Semantic density violation in {panel_name}: "
            f"{len(named_groups)} groups > {maximum} ({names})"
        )


def assert_panel_state(
    panel_name: str,
    panel,
    named_groups: Sequence[tuple[str, object]],
    *,
    maximum_groups: int = 2,
    edge_margin: float = 0.18,
    minimum_gap: float = 0.16,
) -> None:
    """Validate one stable panel state, not the union of a whole scene."""
    assert_semantic_group_budget(panel_name, named_groups, maximum=maximum_groups)
    panel_box = bounds(panel)
    failures: list[str] = []
    for group_name, group in named_groups:
        group_box = bounds(group)
        if (
            group_box.left < panel_box.left + edge_margin
            or group_box.right > panel_box.right - edge_margin
            or group_box.bottom < panel_box.bottom + edge_margin
            or group_box.top > panel_box.top - edge_margin
        ):
            failures.append(f"{group_name} violates {edge_margin:.3f} panel-edge margin")
    if failures:
        raise ValueError(f"Unsafe panel state in {panel_name}: " + "; ".join(failures))
    if len(named_groups) > 1:
        assert_min_gap(named_groups, minimum=minimum_gap)


def assert_visibility_budget(
    panel_name: str,
    named_intervals: Sequence[tuple[str, float, float]],
    *,
    maximum: int = 1,
) -> None:
    """Fail when too many independent semantic groups coexist over time."""
    if maximum < 1:
        raise ValueError("maximum visible group count must be positive")
    events: list[tuple[float, int, str]] = []
    for group_name, start, end in named_intervals:
        if start < 0 or end <= start:
            raise ValueError(f"Invalid visibility interval for {group_name}: {start}..{end}")
        events.append((float(start), 1, group_name))
        events.append((float(end), -1, group_name))
    active: set[str] = set()
    for timestamp, delta, group_name in sorted(events, key=lambda event: (event[0], event[1])):
        if delta < 0:
            active.discard(group_name)
        else:
            active.add(group_name)
            if len(active) > maximum:
                names = ", ".join(sorted(active))
                raise ValueError(
                    f"Visibility density violation in {panel_name} at {timestamp:.3f}s: "
                    f"{len(active)} groups > {maximum} ({names})"
                )


def assert_no_overlaps(
    named_mobjects: Sequence[tuple[str, object]],
    *,
    padding: float = 0.04,
    allowed_pairs: Iterable[frozenset[str]] = (),
) -> None:
    allowed = set(allowed_pairs)
    failures: list[str] = []
    for index, (name_a, object_a) in enumerate(named_mobjects):
        for name_b, object_b in named_mobjects[index + 1 :]:
            if frozenset((name_a, name_b)) in allowed:
                continue
            if overlaps(object_a, object_b, padding):
                failures.append(f"{name_a} overlaps {name_b}")
    if failures:
        raise ValueError("Layout collisions: " + "; ".join(failures))


def assert_inside_bounds(
    named_mobjects: Sequence[tuple[str, object]],
    *,
    left: float,
    right: float,
    bottom: float,
    top: float,
    padding: float = 0.0,
) -> None:
    failures: list[str] = []
    for name, mobject in named_mobjects:
        box = bounds(mobject, padding)
        if box.left < left or box.right > right or box.bottom < bottom or box.top > top:
            failures.append(
                f"{name} outside bounds: ({box.left:.2f}, {box.right:.2f}, "
                f"{box.bottom:.2f}, {box.top:.2f})"
            )
    if failures:
        raise ValueError("Unsafe layout: " + "; ".join(failures))


def assert_connector_clear(
    name: str,
    connector,
    obstacles: Sequence[tuple[str, object]],
    *,
    clearance: float = 0.04,
    samples: int = 80,
) -> None:
    """Fail when sampled connector points enter an unrelated bounding box."""
    failures: list[str] = []
    for obstacle_name, obstacle in obstacles:
        box = bounds(obstacle, clearance)
        for proportion in np.linspace(0.04, 0.96, samples):
            point = connector.point_from_proportion(float(proportion))
            if box.left <= point[0] <= box.right and box.bottom <= point[1] <= box.top:
                failures.append(f"{name} crosses {obstacle_name}")
                break
    if failures:
        raise ValueError("Connector collisions: " + "; ".join(failures))


def assert_layer_order(
    below: Sequence[tuple[str, object]],
    above: Sequence[tuple[str, object]],
    *,
    allow_equal: bool = False,
) -> None:
    """Require every item in `below` to render behind every item in `above`."""
    failures: list[str] = []
    for below_name, below_object in below:
        below_z = float(getattr(below_object, "z_index", 0))
        for above_name, above_object in above:
            above_z = float(getattr(above_object, "z_index", 0))
            valid = below_z <= above_z if allow_equal else below_z < above_z
            if not valid:
                failures.append(
                    f"{below_name} (z={below_z:g}) is not behind "
                    f"{above_name} (z={above_z:g})"
                )
    if failures:
        raise ValueError("Layer-order violations: " + "; ".join(failures))
