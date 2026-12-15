"""sdanim: neon line-art system-design animations on top of Manim CE.

    from manim import *
    from sdanim import *

    class Demo(SystemDesignScene):
        def construct(self):
            self.show_title("Load balancing")
            ...
"""
from .flow import (  # noqa: F401
    Connector,
    connect,
    dim,
    dimmed,
    draw,
    draw_all,
    draw_in,
    edge_point,
    fail,
    fan_out,
    flash_edge,
    ok,
    pulse,
    round_trip,
    send_packet,
    stream,
)
from .icons import ICONS, Node, check_badge, cross_badge  # noqa: F401
from . import icons  # noqa: F401
from .layout import column, fit, grid, row, side_by_side, tiers, under_title  # noqa: F401
from .scene import SystemDesignScene  # noqa: F401

from .pronounce import PRONOUNCE, SAY_AS_WORD, speakable  # noqa: F401
try:  # narration is optional: needs manim-voiceover + edge-tts
    from .voice import EdgeTTSService, NarratedScene, SilentService, make_service  # noqa: F401
except ImportError:  # pragma: no cover
    pass
from .theme import *  # noqa: F401,F403
from .experiment import Readout, TraceRow, cache_trace
