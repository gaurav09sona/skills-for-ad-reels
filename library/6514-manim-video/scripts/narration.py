"""
Narration-as-code for Manim scenes, plus the house style.

    from narration import *

    class MyTopic(NarratedScene):          # or NarratedThreeDScene
        TITLE = "Why the sum of odd numbers is a square"

        def build(self):
            self.chapter = "1 · The pattern"
            with self.say("Add the first few odd numbers.", cue="1 + 3 + 5 appears."):
                self.play(Write(MathTex("1+3+5")))
            self.think(4)                   # silent "pause and think" countdown

Every `with self.say(caption, voice=None, cue="")` block is one line of
voice-over. The block lasts as long as its animations, or as long as the voice
clip plus a breath, whichever is longer, so picture and voice stay in sync.
`voice=` is the spoken form when it differs from the caption (spelled-out
acronyms, a different script such as Devanagari for Hindi). voiceover.py reads
these calls straight from the source, so keep the caption a string literal.

A render writes narration_script.md beside the scene and <Class>.srt plus
<Class>.timing.json beside the video; voiceover.py's `mix` needs the timing.
"""

import inspect
import json
import re
from contextlib import contextmanager
from math import ceil
from pathlib import Path

import numpy as np
from manim import *

# ── House style ──────────────────────────────────────────────────────────────
BG = "#080a14"
CYAN = "#22d3ee"
PINK = "#f472b6"
VIOLET = "#a78bfa"
GOLD = "#fbbf24"  # answers and highlights
RED = "#f87171"  # rejected, wrong
SOFT = "#f1f5f9"  # main text
MUTED = "#94a3b8"  # secondary text
PANEL = "#0f1424"  # fill for badges and cards

config.background_color = BG


def pick_font(candidates=("Avenir Next", "Inter", "Helvetica Neue", "Segoe UI", "Noto Sans", "DejaVu Sans")):
    """The first installed font from a clean sans-serif shortlist."""
    try:
        import manimpango

        installed = set(manimpango.list_fonts())
        return next((f for f in candidates if f in installed), candidates[-1])
    except Exception:
        return candidates[-1]


FONT = pick_font()


# ── Helpers ──────────────────────────────────────────────────────────────────
def label(text, size=0.5, color=SOFT, bold=False, font=None, **kwargs):
    """Plain text in the house font. Keep size >= 0.38 so it reads at 1080p."""
    return Text(text, font=font or FONT, weight=BOLD if bold else NORMAL, color=color, **kwargs).scale(size)


def glow(mob, color=GOLD, layers=10, width=28, opacity=0.035):
    """Soft bloom: stacked translucent strokes behind a mobject."""
    halo = VGroup()
    for i in range(1, layers + 1):
        halo.add(mob.copy().set_fill(opacity=0).set_stroke(color, width=width * i / layers, opacity=opacity))
    return halo


def starfield(n=90, seed=5):
    """Slowly drifting specks of light for background depth."""
    rng = np.random.default_rng(seed)
    colors = [CYAN, PINK, VIOLET, WHITE]
    dots = VGroup()
    for _ in range(n):
        d = Dot(radius=rng.uniform(0.008, 0.025), color=colors[rng.integers(len(colors))])
        d.set_opacity(rng.uniform(0.1, 0.4))
        d.move_to([rng.uniform(-7.3, 7.3), rng.uniform(-4.2, 4.2), 0])
        d.speed = rng.uniform(0.04, 0.16)
        dots.add(d)

    def drift(group, dt):
        for d in group:
            d.shift(UP * d.speed * dt)
            if d.get_y() > 4.25:
                d.set_y(-4.25)

    dots.add_updater(drift)
    return dots


def fit(mob, width=6.0):
    """Shrink (never enlarge) a mobject to a width. The frame is about 14.2 x 8 units."""
    return mob.scale(width / mob.width) if mob.width > width else mob


def cross(point, color=RED, size=0.16):
    """A small X, for striking out a value."""
    return VGroup(
        Line(point + UL * size, point + DR * size, color=color, stroke_width=5),
        Line(point + DL * size, point + UR * size, color=color, stroke_width=5),
    )


def boxed(mob, color=GOLD, buff=0.25):
    """An answer box with a glow: returns (box, glow)."""
    box = SurroundingRectangle(mob, color=color, buff=buff, corner_radius=0.15, stroke_width=3.5)
    return box, glow(box, color, width=32, opacity=0.05)


def caption_chunks(text, max_words=12):
    """Split a narration line into subtitle-sized pieces."""
    chunks = []
    for sentence in re.split(r"(?<=[.!?:।])\s+", text.strip()):
        words = sentence.split()
        while len(words) > max_words:
            mid = len(words) // 2
            commas = [i + 1 for i, w in enumerate(words[:-1]) if w.endswith(",")]
            cut = min(commas, key=lambda i: abs(i - mid)) if commas else mid
            chunks.append(" ".join(words[:cut]))
            words = words[cut:]
        chunks.append(" ".join(words))
    return [c for c in chunks if c]


def timestamp(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


# ── Narration ────────────────────────────────────────────────────────────────
class Narration:
    """Mixin that turns `with self.say(...)` blocks into a timed voice-over script."""

    TITLE = ""  # heading for narration_script.md (defaults to the class name)
    BREATH = 0.8  # pause after each line before the next begins
    WORDS_PER_SECOND = 2.5  # pace assumed for lines that have no clip yet
    THINK_PROMPT = "Pause and think"  # default words on the think badge
    STARS = True

    def construct(self):
        self.beats, self.chapter = [], ""
        self.project_dir = Path(inspect.getfile(type(self))).resolve().parent
        self.voice, measured = self.load_voice()
        self.pace = measured or self.WORDS_PER_SECOND
        self.stars = starfield() if self.STARS else VGroup()
        self.add(self.stars)
        self.wait(0.3)
        self.build()
        self.write_script()

    def build(self):
        raise NotImplementedError("Put the video in build().")

    def load_voice(self):
        """Clip lengths from voiceover/manifest.json, keyed by caption, and the measured pace."""
        try:
            manifest = json.loads((self.project_dir / "voiceover" / "manifest.json").read_text())
        except (OSError, ValueError):
            return {}, None
        return {c["text"]: c["duration"] for c in manifest.get("clips", [])}, manifest.get("words_per_second")

    @contextmanager
    def say(self, text, voice=None, cue=""):
        """One line of narration; the block's animations play while it's spoken."""
        start = self.time
        yield
        words = len(text.split())
        speech = self.voice.get(text, len((voice or text).split()) / self.pace)
        remaining = start + speech + self.BREATH - self.time
        if remaining > 1 / config.frame_rate:
            self.wait(remaining)
        end = self.time
        self.beats.append(dict(chapter=self.chapter, start=start, end=end, text=text, voice=voice or text, cue=cue))

        t = start  # spread the subtitle chunks across the spoken part, by word count
        chunks = caption_chunks(text)
        for i, chunk in enumerate(chunks):
            stop = end if i == len(chunks) - 1 else t + speech * len(chunk.split()) / words
            self.add_subcaption(chunk, duration=stop - t, offset=t - self.time)
            t = stop

    def think(self, seconds=4.0, where=None, prompt=None):
        """A silent hold with a countdown ring: the viewer's cue to pause the video and try."""
        start = self.time
        prompt = prompt or self.THINK_PROMPT
        icon = VGroup(*[
            RoundedRectangle(width=0.11, height=0.36, corner_radius=0.04, fill_color=GOLD, fill_opacity=1, stroke_width=0)
            for _ in range(2)
        ]).arrange(RIGHT, buff=0.1)
        words = label(prompt, 0.46, GOLD, bold=True)
        ring = Circle(radius=0.36, stroke_color=MUTED, stroke_width=6, stroke_opacity=0.3)
        badge = VGroup(icon, words, ring).arrange(RIGHT, buff=0.3)
        pill = RoundedRectangle(width=badge.width + 0.6, height=1.05, corner_radius=0.5,
                                fill_color=PANEL, fill_opacity=0.92, stroke_color=GOLD, stroke_width=2)
        card = VGroup(pill, badge).move_to(where if where is not None else [0, -3.0, 0])
        pill.move_to(badge)

        t = ValueTracker(0)
        arc = always_redraw(lambda: Arc(
            radius=0.36, start_angle=PI / 2, angle=-TAU * max(1 - t.get_value(), 1e-3), stroke_color=GOLD, stroke_width=6,
        ).move_arc_center_to(ring.get_center()))
        count = always_redraw(lambda: label(
            str(max(1, ceil(seconds * (1 - t.get_value()) - 1e-6))), 0.5, SOFT, bold=True
        ).move_to(ring))

        self.play(FadeIn(card, scale=0.92), FadeIn(arc), FadeIn(count), run_time=0.4)
        self.play(t.animate.set_value(1), run_time=seconds, rate_func=linear)
        self.play(FadeOut(card), FadeOut(arc), FadeOut(count), run_time=0.4)
        self.discard(card, arc, count)
        self.beats.append(dict(chapter=self.chapter, start=start, end=self.time, text=None,
                               cue=f"⏸ {seconds:g}-second think pause (“{prompt}”)."))

    # ── Clean-up helpers ─────────────────────────────────────────────────────
    def discard(self, *mobs):
        """Remove mobjects *and* any loose pieces of them.

        Animating part of a group (one row of a matrix, one cell of a table) makes
        Manim split that group into top-level pieces, which a plain remove() misses:
        they would stay on screen for the rest of the video.
        """
        self.remove(*[m for mob in mobs for m in mob.get_family()])

    def keep_only(self, *mobs):
        """Clear everything except the stars and `mobs` (use at chapter boundaries)."""
        self.clear()
        self.add(self.stars, *mobs)

    def clear_out(self, *mobs, run_time=0.7, **kwargs):
        """Fade mobjects out, then discard every piece of them."""
        self.play(FadeOut(VGroup(*mobs), **kwargs), run_time=run_time)
        self.discard(*mobs)

    # ── Outputs ──────────────────────────────────────────────────────────────
    def write_script(self):
        lines = [b for b in self.beats if b["text"]]
        if not lines:
            return
        spoken_differs = any(b["voice"] != b["text"] for b in lines)
        voiced = all(b["text"] in self.voice for b in lines)
        try:
            tts = json.loads((self.project_dir / "video.json").read_text()).get("tts", {})
            engine = f"{tts.get('backend', '?')} / {tts.get('voice') or 'default voice'}"
        except (OSError, ValueError):
            engine = "not configured"
        words = sum(len(b["voice"].split()) for b in lines)
        pace = "timed to the voice clips in `voiceover/`" if voiced else f"paced at about {self.pace:.1f} words/s (no clips yet)"
        out = [
            f"# {self.TITLE or type(self).__name__}: narration script",
            "",
            f"**Runtime {timestamp(self.time)}** · {len(lines)} lines · {words} spoken words · {pace} · voice: {engine}.",
            "",
            "Each line starts at its timestamp and the picture holds until it has been spoken. "
            + ("**Spoken** is the exact text sent to the TTS engine; **Caption** goes into the `.srt`. " if spoken_differs else "")
            + "⏸ rows are silent think pauses. This file is regenerated on every render.",
        ]
        head = "| Time | Caption | Spoken | On screen |" if spoken_differs else "| Time | Narration | On screen |"
        rule = "|---|---|---|---|" if spoken_differs else "|---|---|---|"
        chapter = None
        for b in self.beats:
            if b["chapter"] != chapter:
                chapter = b["chapter"]
                out += ["", f"## {chapter or 'Untitled'}", "", head, rule]
            if b["text"] is None:
                out.append(f"| {timestamp(b['start'])} | ⏸ |{' _(silence)_ |' if spoken_differs else ''} {b['cue']} |")
            elif spoken_differs:
                out.append(f"| {timestamp(b['start'])} | {b['text']} | {b['voice']} | {b['cue']} |")
            else:
                out.append(f"| {timestamp(b['start'])} | {b['text']} | {b['cue']} |")
        out += ["", f"_{timestamp(self.beats[-1]['end'])} – {timestamp(self.time)}: final hold, no narration._", ""]
        (self.project_dir / "narration_script.md").write_text("\n".join(out))

        movie = getattr(self.renderer.file_writer, "movie_file_path", None)
        if movie:  # exact line times for `voiceover.py mix`, beside the video they belong to
            timing = dict(duration=self.time, lines=[dict(start=b["start"], end=b["end"], text=b["text"]) for b in lines])
            Path(movie).with_suffix(".timing.json").write_text(json.dumps(timing, indent=2, ensure_ascii=False))


class NarratedScene(Narration, Scene):
    """A 2D narrated scene: write the video in build()."""


class NarratedThreeDScene(Narration, ThreeDScene):
    """A narrated scene with 3D support. Prefer rotating the world over moving the camera."""
