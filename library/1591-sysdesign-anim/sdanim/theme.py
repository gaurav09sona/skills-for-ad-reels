"""Palette, fonts and text helpers for the neon line-art system-design look.

Colours were sampled from frames of dark-background system-design explainers:
near-black canvas, thin neon outlines, each component family has one hue,
cards are the same hue at ~10% opacity.
"""
from __future__ import annotations

from pathlib import Path

import manimpango
from manim import (
    BOLD,
    NORMAL,
    ManimColor,
    Text,
    VGroup,
    config,
    interpolate_color,
)

# ── Palette ──────────────────────────────────────────────────────────────
BG = ManimColor("#0A0A0A")        # canvas
PANEL = ManimColor("#121212")     # large framed panels
PANEL_EDGE = ManimColor("#242424")
EDGE = ManimColor("#3C3C3C")      # thin grey connectors between cards
TEXT = ManimColor("#ECECEC")      # primary text
MUTED = ManimColor("#6E6E6E")     # secondary / faded titles

CYAN = ManimColor("#5FBED0")      # clients, servers, primary headings
TEAL = ManimColor("#74D3C3")      # request arrows, databases
AMBER = ManimColor("#F2C14E")     # cache, queues, warnings, emphasis
PINK = ManimColor("#F27BA4")      # load balancers, shards, "you"
PURPLE = ManimColor("#A99BEF")    # CDN, internet, external services
GREEN = ManimColor("#4FC08D")     # success / check
RED = ManimColor("#E5676B")       # failure / cross / latency

ACCENTS = [CYAN, AMBER, PINK, PURPLE, TEAL, GREEN, RED]

# Which hue each component family uses by default.
ROLE_COLOR = {
    "client": CYAN,
    "server": CYAN,
    "database": TEAL,
    "cache": AMBER,
    "queue": AMBER,
    "lb": PINK,
    "shard": PINK,
    "cdn": PURPLE,
    "internet": PURPLE,
    "gateway": PURPLE,
    "worker": TEAL,
    "user": CYAN,
}

STROKE = 2.5          # default icon stroke width
THIN = 1.6            # connectors
CARD_FILL_OPACITY = 0.10
CORNER = 0.14


def tint(color, amount: float = 0.85):
    """Mix a colour toward the background: the dim card fill colour."""
    return interpolate_color(ManimColor(color), BG, amount)


# ── Fonts ────────────────────────────────────────────────────────────────
# Preferred (free, OFL, Google Fonts) → Windows built-ins → generic fallback.
# Drop .ttf files into sdanim/fonts/ and they are registered automatically.
_FONT_DIR = Path(__file__).parent / "fonts"
if _FONT_DIR.exists():
    for f in list(_FONT_DIR.glob("*.ttf")) + list(_FONT_DIR.glob("*.otf")):
        manimpango.register_font(str(f))

_AVAILABLE = set(manimpango.list_fonts())


def _pick(*names: str) -> str:
    for n in names:
        if n in _AVAILABLE:
            return n
    return "sans-serif"


# Marker-style capitals for titles and labels.
HEAD_FONT = _pick("Permanent Marker", "Rock Salt", "Ink Free", "Segoe Print", "Comic Sans MS")
# Loose handwriting for quotes and the big script titles.
SCRIPT_FONT = _pick("Caveat", "Kalam", "Segoe Print", "Ink Free", "Segoe Script")
# Clean font for anything that must be read exactly (code, numbers, URLs).
MONO_FONT = _pick("JetBrains Mono", "Cascadia Code", "Consolas", "monospace")


# ── Text helpers ─────────────────────────────────────────────────────────
def heading(text: str, color=CYAN, size: float = 40, caps: bool = True) -> Text:
    """Hand-lettered capital title, e.g. the top-of-screen section title."""
    return Text(text.upper() if caps else text, font=HEAD_FONT, color=color,
                font_size=size, weight=BOLD)


def label(text: str, color=TEXT, size: float = 18, caps: bool = True) -> Text:
    """Small caps label under an icon ("LOAD BALANCER")."""
    return Text(text.upper() if caps else text, font=HEAD_FONT, color=color,
                font_size=size, weight=BOLD)


def script(text: str, color=TEXT, size: float = 40) -> Text:
    """Handwritten sentence: quotes, asides, the big 'System Design' title."""
    return Text(text, font=SCRIPT_FONT, color=color, font_size=size, weight=NORMAL)


def mono(text: str, color=TEXT, size: float = 20) -> Text:
    return Text(text, font=MONO_FONT, color=color, font_size=size)


def two_tone(first: str, second: str, c1=TEXT, c2=CYAN, size: float = 76) -> VGroup:
    """'System  Design' style title: two words, second in an accent colour."""
    a = script(first, c1, size)
    b = script(second, c2, size)
    return VGroup(a, b).arrange(buff=0.25, aligned_edge=a.get_bottom())


def glow(mob, color=None, layers: int = 3, width: float = 8, opacity: float = 0.10):
    """Cheap neon glow: widened, faint copies of the stroke behind the mobject."""
    color = color or mob.get_stroke_color()
    halo = VGroup()
    for i in range(layers, 0, -1):
        c = mob.copy().set_fill(opacity=0)
        c.set_stroke(color, width=STROKE + width * i / layers, opacity=opacity)
        halo.add(c)
    return VGroup(halo, mob)


def apply_theme() -> None:
    """Call once (the base scene does it) to set the canvas colour."""
    config.background_color = BG
