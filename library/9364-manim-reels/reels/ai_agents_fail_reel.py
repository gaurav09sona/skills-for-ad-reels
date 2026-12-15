"""
REEL: Why Most AI Agents Fail in Production
Target: Indie hackers & AI builders
Duration: ~32 seconds
Style: Neon Tech (high contrast, dark)
Voice: "Direct Founder" persona

This is a production-ready reel.
"""

from manim import *

# Vertical 9:16 production settings
config.frame_width = 9
config.frame_height = 16
config.pixel_height = 1920
config.pixel_width = 1080
config.frame_rate = 30

# Neon Tech Palette
BG = "#0A0A0A"
PRIMARY = "#00F5FF"
SECONDARY = "#FF00FF"
ACCENT = "#39FF14"
TEXT = "#FFFFFF"
MUTED = "#888888"

class Scene01_Hook(Scene):
    """0-3s: Pattern interrupt hook"""
    def construct(self):
        self.camera.background_color = BG
        
        hook = Text("Most AI agents fail.", font_size=72, color=PRIMARY, weight=BOLD)
        hook.move_to(ORIGIN)
        
        sub = Text("Here's why.", font_size=42, color=TEXT)
        sub.next_to(hook, DOWN, buff=0.8)
        
        self.play(Write(hook), run_time=0.7)
        self.play(FadeIn(sub), run_time=0.5)
        self.wait(1.3)
        self.play(FadeOut(Group(hook, sub)), run_time=0.4)


class Scene02_Value1(Scene):
    """3-8s: First failure mode"""
    def construct(self):
        self.camera.background_color = BG
        
        icon = Text("🤯", font_size=100)
        icon.move_to(UP * 3)
        
        headline = Text("They hallucinate plans", font_size=48, color=PRIMARY, weight=BOLD)
        headline.next_to(icon, DOWN, buff=1.0)
        
        body = Text("Perfect on paper.\nUseless in reality.", font_size=32, color=TEXT)
        body.next_to(headline, DOWN, buff=0.8)
        
        self.play(GrowFromCenter(icon), run_time=0.5)
        self.play(Write(headline), run_time=0.5)
        self.play(Write(body), run_time=0.6)
        self.wait(2.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.3)


class Scene03_Value2(Scene):
    """8-14s: Second failure mode"""
    def construct(self):
        self.camera.background_color = BG
        
        icon = Text("💥", font_size=100)
        icon.move_to(UP * 3)
        
        headline = Text("One failure = total collapse", font_size=44, color=PRIMARY, weight=BOLD)
        headline.next_to(icon, DOWN, buff=1.0)
        
        body = Text("No retry. No recovery.\nJust dead.", font_size=32, color=TEXT)
        body.next_to(headline, DOWN, buff=0.8)
        
        self.play(GrowFromCenter(icon), run_time=0.5)
        self.play(Write(headline), run_time=0.5)
        self.play(Write(body), run_time=0.6)
        self.wait(2.2)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.3)


class Scene04_Value3(Scene):
    """14-22s: What actually works"""
    def construct(self):
        self.camera.background_color = BG
        
        title = Text("What actually works:", font_size=44, color=PRIMARY, weight=BOLD)
        title.to_edge(UP, buff=1.2)
        
        items = [
            ("1", "Memory across steps"),
            ("2", "Error handling"),
            ("3", "Automatic retries"),
            ("4", "State validation")
        ]
        
        self.play(Write(title), run_time=0.5)
        
        mobs = []
        for i, (num, text) in enumerate(items):
            num_mob = Text(num, font_size=36, color=ACCENT, weight=BOLD)
            text_mob = Text(text, font_size=32, color=TEXT)
            group = VGroup(num_mob, text_mob).arrange(RIGHT, buff=0.4)
            
            if i == 0:
                group.next_to(title, DOWN, buff=1.2)
            else:
                group.next_to(mobs[-1], DOWN, buff=0.5)
            
            mobs.append(group)
            self.play(FadeIn(group), run_time=0.35)
        
        self.wait(2.5)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.3)


class Scene05_Transformation(Scene):
    """22-27s: The shift"""
    def construct(self):
        self.camera.background_color = BG
        
        before = Text("Prompting in a loop", font_size=40, color=MUTED)
        before.move_to(UP * 2)
        
        arrow = Text("→", font_size=64, color=ACCENT)
        arrow.move_to(ORIGIN)
        
        after = Text("Building real systems", font_size=40, color=PRIMARY, weight=BOLD)
        after.move_to(DOWN * 2)
        
        self.play(Write(before), run_time=0.5)
        self.wait(0.6)
        self.play(Write(arrow), run_time=0.4)
        self.play(Write(after), run_time=0.6)
        self.wait(1.8)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.3)


class Scene06_CTA(Scene):
    """27-32s: Call to action"""
    def construct(self):
        self.camera.background_color = BG
        
        cta = Text("Build agents like systems.", font_size=44, color=ACCENT, weight=BOLD)
        cta.move_to(UP * 2)
        
        handle = Text("@yourhandle", font_size=36, color=PRIMARY)
        handle.move_to(ORIGIN)
        
        sub = Text("Not like demos.", font_size=28, color=MUTED)
        sub.next_to(handle, DOWN, buff=0.6)
        
        self.play(Write(cta), run_time=0.6)
        self.play(Write(handle), run_time=0.5)
        self.play(FadeIn(sub), run_time=0.4)
        self.wait(2.2)


# Render all scenes
if __name__ == "__main__":
    # This file is designed to be rendered with:
    # manim -qh ai_agents_fail_reel.py Scene01_Hook Scene02_Value1 Scene03_Value2 Scene04_Value3 Scene05_Transformation Scene06_CTA
    pass