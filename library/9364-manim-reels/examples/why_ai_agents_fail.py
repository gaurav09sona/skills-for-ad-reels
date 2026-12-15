"""
Example Reel: "Why Most AI Agents Fail in Production"
Target: Indie hackers | Duration: ~35 seconds | Style: Neon Tech

This is a complete, production-ready example.
"""

from manim import *
from templates.scene_templates import (
    Palette, HookScene, ValueScene, ListScene, CTAScene
)

# Vertical 9:16 config
config.frame_width = 9
config.frame_height = 16
config.pixel_height = 1920
config.pixel_width = 1080

# ============================================
# SCRIPT (with timing)
# ============================================
"""
HOOK (0-3s):
"Most AI agents fail in production."

VALUE 1 (3-8s):
"They hallucinate plans that look perfect on paper."

VALUE 2 (8-14s):
"They never recover when one tool call fails."

VALUE 3 (14-22s):
"Real agents need memory, error handling, and retry logic."

VALUE 4 (22-28s):
"Without these, you're just prompting in a loop."

CTA (28-35s):
"Build agents like systems, not demos. @yourhandle"
"""

# ============================================
# SCENES
# ============================================

class Scene01_Hook(HookScene):
    def construct(self):
        super().construct(
            hook_text="Most AI agents fail.",
            sub_text="Here's why.",
            palette=Palette.NEON_TECH
        )


class Scene02_Value1(ValueScene):
    def construct(self):
        super().construct(
            icon="🤯",
            headline="They hallucinate plans",
            body="Perfect on paper. Useless in reality.",
            palette=Palette.NEON_TECH
        )


class Scene03_Value2(ValueScene):
    def construct(self):
        super().construct(
            icon="💥",
            headline="One failure = total collapse",
            body="No retry. No recovery. Just dead.",
            palette=Palette.NEON_TECH
        )


class Scene04_Value3(ListScene):
    def construct(self):
        super().construct(
            title="What actually works:",
            items=[
                "Memory across steps",
                "Error handling",
                "Automatic retries",
                "State validation"
            ],
            palette=Palette.NEON_TECH
        )


class Scene05_Value4(TransformationScene):
    def construct(self):
        super().construct(
            before_text="Prompting in a loop",
            after_text="Building real systems",
            palette=Palette.NEON_TECH
        )


class Scene06_CTA(CTAScene):
    def construct(self):
        super().construct(
            cta_text="Build agents like systems.",
            handle="@yourhandle",
            palette=Palette.NEON_TECH
        )


# ============================================
# RENDER COMMAND
# ============================================
"""
Render with:
manim -qh why_ai_agents_fail.py Scene01_Hook Scene02_Value1 Scene03_Value2 Scene04_Value3 Scene05_Value4 Scene06_CTA

Then mux audio with Qwen TTS output.
"""