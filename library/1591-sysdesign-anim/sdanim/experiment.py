"""Visual state and deterministic traces for teaching experiments."""
from manim import AnimationGroup, FadeIn, LEFT, RIGHT, RoundedRectangle, Transform, VGroup

from .theme import AMBER, CYAN, PANEL, PANEL_EDGE, TEXT, label, mono


class Readout(VGroup):
    """A fixed-width card for a changing count or short piece of state."""

    def __init__(self, title, value, color=CYAN, width=3.4):
        super().__init__()
        self.frame = RoundedRectangle(width=width, height=1.1, corner_radius=0.14)
        self.frame.set_fill(PANEL, 1).set_stroke(PANEL_EDGE, 1.5)
        name = label(title, TEXT, 15)
        self.content = mono(str(value), color, 23)
        for item in (name, self.content):
            if item.width > width - 0.3:
                item.scale_to_fit_width(width - 0.3)
        name.set_y(0.23)
        self.content.set_y(-0.19)
        self.add(self.frame, name, self.content)

    def change(self, value, color=None):
        """Play with scene.play. Keep the value anchored when the card moves."""
        new = mono(str(value), self.content.get_color() if color is None else color, 23)
        new.scale(self.frame.height / 1.1)
        if new.width > self.frame.width * 0.9:
            new.scale_to_fit_width(self.frame.width * 0.9)
        return Transform(self.content, new.move_to(self.content))


class TraceRow(VGroup):
    """Reveal a sequence of outcomes one cell at a time, left to right."""

    def __init__(self, title, count, width=0.85):
        super().__init__()
        self.cells = VGroup(*[
            RoundedRectangle(width=width, height=0.68, corner_radius=0.1)
            .set_fill(PANEL, 1).set_stroke(PANEL_EDGE, 1.5)
            for _ in range(count)
        ]).arrange(RIGHT, buff=0.1)
        self.add(label(title, TEXT, 16).next_to(self.cells, LEFT, buff=0.3), self.cells)

    def reveal(self, index, value, color=AMBER):
        cell = self.cells[index]
        text = mono(str(value), color, 18)
        text.scale(min(cell.width * 0.82 / text.width, cell.height * 0.46 / text.height, 1))
        return AnimationGroup(cell.animate.set_stroke(color), FadeIn(text.move_to(cell)))


def cache_trace(keys):
    """Yield (key, hit, cumulative database reads) for an empty, unbounded cache."""
    seen = set()
    for key in keys:
        hit = key in seen
        seen.add(key)
        yield key, hit, len(seen)
