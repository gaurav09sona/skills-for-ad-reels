"""
Manim Reels — Scene Templates
Production-ready vertical (9:16) scene classes for short-form content.

Usage:
    from templates.scene_templates import HookScene, ValueScene, CTA
    # Then subclass or instantiate in your reel script
"""

from manim import *
import numpy as np

# ============================================
# VERTICAL CONFIG (1080x1920)
# ============================================
config.frame_width = 9
config.frame_height = 16
config.pixel_height = 1920
config.pixel_width = 1080

# ============================================
# COLOR PALETTES
# ============================================
class Palette:
    NEON_TECH = {
        "bg": "#0A0A0A",
        "primary": "#00F5FF",
        "secondary": "#FF00FF",
        "accent": "#39FF14",
        "text": "#FFFFFF",
        "muted": "#888888"
    }
    WARM_CREATOR = {
        "bg": "#1A1423",
        "primary": "#FF6B6B",
        "secondary": "#FFD93D",
        "accent": "#6BCB77",
        "text": "#FFFFFF",
        "muted": "#AAAAAA"
    }
    CORPORATE = {
        "bg": "#0F172A",
        "primary": "#3B82F6",
        "secondary": "#E2E8F0",
        "accent": "#F59E0B",
        "text": "#F8FAFC",
        "muted": "#64748B"
    }
    HIGH_CONTRAST = {
        "bg": "#000000",
        "primary": "#FFFFFF",
        "secondary": "#FF0050",
        "accent": "#00FF85",
        "text": "#FFFFFF",
        "muted": "#666666"
    }


# ============================================
# BASE SCENE (handles vertical setup)
# ============================================
class VerticalScene(Scene):
    def setup_vertical(self, palette):
        self.camera.background_color = palette["bg"]
        self.palette = palette


# ============================================
# HOOK SCENE — Bold opening (0-3 seconds)
# ============================================
class HookScene(VerticalScene):
    """
    Use for the first 1.5–3 seconds.
    Pattern interrupt + core claim.
    """

    def construct(self, hook_text, sub_text=None, palette=None):
        palette = palette or Palette.NEON_TECH
        self.setup_vertical(palette)

        # Big bold text
        hook = Text(
            hook_text,
            font_size=72,
            color=palette["primary"],
            weight=BOLD,
            font="Arial Black"
        )
        hook.move_to(ORIGIN)

        # Optional subtext
        if sub_text:
            sub = Text(
                sub_text,
                font_size=36,
                color=palette["text"],
                font="Arial"
            )
            sub.next_to(hook, DOWN, buff=0.8)
            self.play(Write(hook), run_time=0.8)
            self.play(FadeIn(sub), run_time=0.5)
            self.wait(1.2)
        else:
            self.play(Write(hook), run_time=0.8)
            self.wait(1.5)

        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)


# ============================================
# VALUE SCENE — Icon + short point (2-4 seconds)
# ============================================
class ValueScene(VerticalScene):
    """
    Single value proposition with visual metaphor.
    """

    def construct(self, icon, headline, body, palette=None):
        palette = palette or Palette.NEON_TECH
        self.setup_vertical(palette)

        # Icon (can be Text emoji or SVGMobject)
        icon_mob = Text(icon, font_size=120, color=palette["accent"])
        icon_mob.move_to(UP * 3)

        headline_mob = Text(
            headline,
            font_size=48,
            color=palette["primary"],
            weight=BOLD
        )
        headline_mob.next_to(icon_mob, DOWN, buff=1.2)

        body_mob = Text(
            body,
            font_size=32,
            color=palette["text"]
        )
        body_mob.next_to(headline_mob, DOWN, buff=0.6)

        self.play(
            GrowFromCenter(icon_mob),
            run_time=0.6
        )
        self.play(Write(headline_mob), run_time=0.5)
        self.play(FadeIn(body_mob), run_time=0.4)
        self.wait(1.8)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.3)


# ============================================
# TRANSFORMATION SCENE — Before → After
# ============================================
class TransformationScene(VerticalScene):
    """
    Show change or contrast.
    """

    def construct(self, before_text, after_text, arrow_text="→", palette=None):
        palette = palette or Palette.NEON_TECH
        self.setup_vertical(palette)

        before = Text(before_text, font_size=42, color=palette["muted"])
        before.move_to(UP * 2)

        arrow = Text(arrow_text, font_size=64, color=palette["accent"])
        arrow.move_to(ORIGIN)

        after = Text(after_text, font_size=42, color=palette["primary"], weight=BOLD)
        after.move_to(DOWN * 2)

        self.play(Write(before), run_time=0.5)
        self.wait(0.8)
        self.play(Write(arrow), run_time=0.4)
        self.play(Write(after), run_time=0.6)
        self.wait(1.5)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.3)


# ============================================
# LIST SCENE — Numbered points
# ============================================
class ListScene(VerticalScene):
    """
    3–5 points with staggered animation.
    """

    def construct(self, title, items, palette=None):
        palette = palette or Palette.NEON_TECH
        self.setup_vertical(palette)

        title_mob = Text(title, font_size=44, color=palette["primary"], weight=BOLD)
        title_mob.to_edge(UP, buff=1)

        self.play(Write(title_mob), run_time=0.5)

        item_mobs = []
        for i, item in enumerate(items):
            num = Text(f"{i+1}.", font_size=36, color=palette["accent"], weight=BOLD)
            text = Text(item, font_size=32, color=palette["text"])

            group = VGroup(num, text).arrange(RIGHT, buff=0.4)
            if i == 0:
                group.next_to(title_mob, DOWN, buff=1.5)
            else:
                group.next_to(item_mobs[-1], DOWN, buff=0.6)

            item_mobs.append(group)
            self.play(FadeIn(group), run_time=0.4)

        self.wait(2.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.3)


# ============================================
# QUOTE SCENE — Large centered quote
# ============================================
class QuoteScene(VerticalScene):
    """
    Powerful quote with attribution.
    """

    def construct(self, quote, attribution=None, palette=None):
        palette = palette or Palette.NEON_TECH
        self.setup_vertical(palette)

        quote_mob = Text(
            f'"{quote}"',
            font_size=38,
            color=palette["text"],
            slant=ITALIC
        )
        quote_mob.move_to(ORIGIN)

        if attribution:
            attr_mob = Text(
                f"— {attribution}",
                font_size=28,
                color=palette["accent"]
            )
            attr_mob.next_to(quote_mob, DOWN, buff=1.2)
            self.play(Write(quote_mob), run_time=1.2)
            self.play(FadeIn(attr_mob), run_time=0.5)
            self.wait(2.5)
        else:
            self.play(Write(quote_mob), run_time=1.2)
            self.wait(2.5)

        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)


# ============================================
# PROOF / STAT SCENE — Big number
# ============================================
class StatScene(VerticalScene):
    """
    Big number with context.
    """

    def construct(self, number, label, palette=None):
        palette = palette or Palette.NEON_TECH
        self.setup_vertical(palette)

        num_mob = Text(number, font_size=120, color=palette["primary"], weight=BOLD)
        num_mob.move_to(UP * 1)

        label_mob = Text(label, font_size=36, color=palette["text"])
        label_mob.next_to(num_mob, DOWN, buff=0.8)

        self.play(CountInFrom(num_mob, 0), run_time=1.2)
        self.play(Write(label_mob), run_time=0.5)
        self.wait(2.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.3)


# ============================================
# CTA SCENE — Final frame
# ============================================
class CTAScene(VerticalScene):
    """
    Call to action + branding.
    """

    def construct(self, cta_text, handle, palette=None):
        palette = palette or Palette.NEON_TECH
        self.setup_vertical(palette)

        cta = Text(cta_text, font_size=48, color=palette["accent"], weight=BOLD)
        cta.move_to(UP * 2)

        handle_mob = Text(handle, font_size=36, color=palette["primary"])
        handle_mob.move_to(ORIGIN)

        self.play(Write(cta), run_time=0.6)
        self.play(Write(handle_mob), run_time=0.5)
        self.wait(2.5)


# ============================================
# QUICK TEST
# ============================================
if __name__ == "__main__":
    # Quick test render
    scene = HookScene()
    scene.construct("Most AI agents fail.", "Here's why.", palette=Palette.NEON_TECH)