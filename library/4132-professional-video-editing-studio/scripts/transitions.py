"""
Professional Video Editing Studio - Transition Library
"""

import subprocess
from dataclasses import dataclass
from typing import Dict, Any, Optional, List
from enum import Enum


class TransitionType(Enum):
    CROSSFADE = "crossfade"
    FADE_IN = "fade_in"
    FADE_OUT = "fade_out"
    FADE_TO_BLACK = "fade_to_black"
    FADE_TO_WHITE = "fade_to_white"
    WIPE_LEFT = "wipe_left"
    WIPE_RIGHT = "wipe_right"
    WIPE_UP = "wipe_up"
    WIPE_DOWN = "wipe_down"
    PUSH_LEFT = "push_left"
    PUSH_RIGHT = "push_right"
    PUSH_UP = "push_up"
    PUSH_DOWN = "push_down"
    SLIDE_LEFT = "slide_left"
    SLIDE_RIGHT = "slide_right"
    SLIDE_UP = "slide_up"
    SLIDE_DOWN = "slide_down"
    ZOOM_IN = "zoom_in"
    ZOOM_OUT = "zoom_out"
    ZOOM_BLUR = "zoom_blur"
    GLITCH = "glitch"
    MORPH = "morph"
    FLIP = "flip"
    SPIN = "spin"
    CIRCLE_OPEN = "circle_open"
    CIRCLE_CLOSE = "circle_close"
    HEART = "heart"
    DIAMOND = "diamond"


@dataclass
class Transition:
    """Transition configuration."""
    type: TransitionType
    duration: float = 1.0
    easing: str = "ease_in_out"
    params: Dict[str, Any] = None


class TransitionLibrary:
    """Library of video transitions."""

    def __init__(self, ffmpeg_path: str = "ffmpeg"):
        self.ffmpeg_path = ffmpeg_path
        self.transitions = self._build_transitions()

    def _build_transitions(self) -> Dict[TransitionType, str]:
        """Build FFmpeg filter strings for each transition type."""
        return {
            TransitionType.CROSSFADE: "xfade=transition=fade:duration={duration}:offset={offset}",
            TransitionType.FADE_IN: "fade=type=in:duration={duration}:start_time={offset}",
            TransitionType.FADE_OUT: "fade=type=out:duration={duration}:start_time={offset}",
            TransitionType.FADE_TO_BLACK: "fade=type=out:duration={duration}:start_time={offset}:color=black",
            TransitionType.FADE_TO_WHITE: "fade=type=out:duration={duration}:start_time={offset}:color=white",
            TransitionType.WIPE_LEFT: "xfade=transition=wipeleft:duration={duration}:offset={offset}",
            TransitionType.WIPE_RIGHT: "xfade=transition=wiperight:duration={duration}:offset={offset}",
            TransitionType.WIPE_UP: "xfade=transition=wipeup:duration={duration}:offset={offset}",
            TransitionType.WIPE_DOWN: "xfade=transition=wipedown:duration={duration}:offset={offset}",
            TransitionType.PUSH_LEFT: "xfade=transition=pushleft:duration={duration}:offset={offset}",
            TransitionType.PUSH_RIGHT: "xfade=transition=pushright:duration={duration}:offset={offset}",
            TransitionType.PUSH_UP: "xfade=transition=pushup:duration={duration}:offset={offset}",
            TransitionType.PUSH_DOWN: "xfade=transition=pushdown:duration={duration}:offset={offset}",
            TransitionType.SLIDE_LEFT: "xfade=transition=slideleft:duration={duration}:offset={offset}",
            TransitionType.SLIDE_RIGHT: "xfade=transition=slideright:duration={duration}:offset={offset}",
            TransitionType.SLIDE_UP: "xfade=transition=slideup:duration={duration}:offset={offset}",
            TransitionType.SLIDE_DOWN: "xfade=transition=slidedown:duration={duration}:offset={offset}",
            TransitionType.ZOOM_IN: "xfade=transition=zoomin:duration={duration}:offset={offset}",
            TransitionType.ZOOM_OUT: "xfade=transition=zoomout:duration={duration}:offset={offset}",
            TransitionType.ZOOM_BLUR: "xfade=transition=zoomin:duration={duration}:offset={offset}",
            TransitionType.GLITCH: "xfade=transition=glitch:duration={duration}:offset={offset}",
            TransitionType.MORPH: "xfade=transition=morph:duration={duration}:offset={offset}",
            TransitionType.FLIP: "xfade=transition=flip:duration={duration}:offset={offset}",
        }

    def get_transition_filter(self, transition_type: TransitionType, duration: float, offset: float) -> str:
        """Get FFmpeg filter string for transition."""
        template = self.transitions.get(transition_type)
        if not template:
            return ""
        return template.format(duration=duration, offset=offset)

    def apply_transition(self, input1: str, input2: str, output: str,
                         transition_type: TransitionType, duration: float = 1.0) -> bool:
        """Apply transition between two videos."""
        filter_str = self.get_transition_filter(transition_type, duration, 0)
        if not filter_str:
            return False

        cmd = [
            "ffmpeg", "-y",
            "-i", input1,
            "-i", input2,
            "-filter_complex", f"[0:v][1:v]{filter_str}[v]",
            "-map", "[v]",
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "20",
            "-c:a", "aac",
            "-b:a", "128k",
            output
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            return False

    def list_transitions(self) -> List[Dict[str, Any]]:
        """List all available transitions."""
        return [
            {
                "name": t.value,
                "type": t.name,
                "description": self._get_description(t)
            }
            for t in TransitionType
        ]

    def _get_description(self, t: TransitionType) -> str:
        """Get description for transition type."""
        descriptions = {
            TransitionType.CROSSFADE: "Classic crossfade between clips",
            TransitionType.FADE_IN: "Fade in from black",
            TransitionType.FADE_OUT: "Fade out to black",
            TransitionType.FADE_TO_BLACK: "Fade to black between clips",
            TransitionType.FADE_TO_WHITE: "Fade to white between clips",
            TransitionType.WIPE_LEFT: "Wipe from left to right",
            TransitionType.WIPE_RIGHT: "Wipe from right to left",
            TransitionType.WIPE_UP: "Wipe from bottom to top",
            TransitionType.WIPE_DOWN: "Wipe from top to bottom",
            TransitionType.PUSH_LEFT: "Push current clip left, reveal next",
            TransitionType.PUSH_RIGHT: "Push current clip right, reveal next",
            TransitionType.PUSH_UP: "Push current clip up, reveal next",
            TransitionType.PUSH_DOWN: "Push current clip down, reveal next",
            TransitionType.SLIDE_LEFT: "Slide current clip left",
            TransitionType.SLIDE_RIGHT: "Slide current clip right",
            TransitionType.SLIDE_UP: "Slide current clip up",
            TransitionType.SLIDE_DOWN: "Slide current clip down",
            TransitionType.ZOOM_IN: "Zoom in transition",
            TransitionType.ZOOM_OUT: "Zoom out transition",
            TransitionType.ZOOM_BLUR: "Zoom with motion blur",
            TransitionType.GLITCH: "Digital glitch effect",
            TransitionType.MORPH: "Morph between clips",
            TransitionType.FLIP: "Flip transition",
        }
        return descriptions.get(t, "Transition effect")


# Predefined transition presets
TRANSITION_PRESETS = {
    "smooth": {"type": TransitionType.CROSSFADE, "duration": 1.0},
    "fast_cut": {"type": TransitionType.CROSSFADE, "duration": 0.2},
    "dramatic": {"type": TransitionType.FADE_TO_BLACK, "duration": 2.0},
    "energetic": {"type": TransitionType.PUSH_LEFT, "duration": 0.5},
    "dreamy": {"type": TransitionType.ZOOM_BLUR, "duration": 1.5},
    "tech": {"type": TransitionType.GLITCH, "duration": 0.8},
    "elegant": {"type": TransitionType.WIPE_LEFT, "duration": 1.2},
}