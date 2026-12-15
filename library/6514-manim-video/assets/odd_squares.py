"""
Why the odd numbers add up to squares: a ~40-second demo of the pipeline.

Rendering it end to end proves the toolchain works (Manim, LaTeX, the TTS
engine, ffmpeg) and shows the patterns a real video uses: chapters, say()
blocks timed to the voice, a think pause, colour-coding and a glowing answer.
"""

from narration import *

LAYER_COLORS = [CYAN, PINK, VIOLET, GOLD]
TILE = 0.62


class OddSquares(NarratedScene):
    TITLE = "Why the odd numbers add up to squares"

    def build(self):
        self.chapter = "1 · The pattern"
        sums = VGroup(*[
            MathTex(*[t for k in range(n) for t in ((str(2 * k + 1),) if k == 0 else ("+", str(2 * k + 1)))], "=", str(n * n))
            for n in range(1, 5)
        ]).scale(1.1).arrange(DOWN, buff=0.45)
        for s in sums:  # line the equals signs up
            s.shift(RIGHT * (sums[-1][-2].get_x() - s[-2].get_x()))
        sums.move_to(LEFT * 3.3)
        for s in sums:
            for i, part in enumerate(s[:-2:2]):
                part.set_color(LAYER_COLORS[i])

        with self.say(
            "Add up the first few odd numbers, and watch what comes out.",
            cue="1 = 1, 1 + 3 = 4, 1 + 3 + 5 = 9, 1 + 3 + 5 + 7 = 16, line by line.",
        ):
            for s in sums:
                self.play(Write(s), run_time=0.8)

        results = VGroup(*[s[-1] for s in sums])
        with self.say("One, four, nine, sixteen. Every total is a perfect square.", cue="The totals light up gold."):
            self.play(LaggedStart(*[r.animate.set_color(GOLD).scale(1.25) for r in results], lag_ratio=0.3), run_time=1.6)

        self.think(3, where=[3.3, -2.9, 0], prompt="Why squares?")

        self.chapter = "2 · Why it works"
        tiles = VGroup()
        for layer in range(4):
            ring = VGroup(*[
                Square(TILE, fill_color=LAYER_COLORS[layer], fill_opacity=0.85, stroke_color=BG, stroke_width=3)
                .move_to([j * TILE, -i * TILE, 0])
                for i in range(layer + 1) for j in range(layer + 1) if max(i, j) == layer
            ])
            tiles.add(ring)
        tiles.move_to(RIGHT * 3.3 + UP * 0.2)

        with self.say(
            "Picture each odd number as an L-shaped layer of tiles. One tile, then three, then five, then seven.",
            cue="Tiles build up layer by layer, coloured like the terms on the left.",
        ):
            self.wait(1.6)
            for layer, s in zip(tiles, sums):
                self.play(FadeIn(layer, lag_ratio=0.15, scale=0.8), Indicate(s[-3] if len(s) > 3 else s[0], scale_factor=1.2), run_time=0.8)

        side = Brace(tiles, DOWN, color=MUTED)
        side_lbl = MathTex("n", color=MUTED).next_to(side, DOWN, buff=0.12)
        with self.say(
            "Each layer wraps around the square and makes it one size bigger. "
            "So the first n odd numbers always fill an n by n square.",
            cue="Brace under the square: side n.",
        ):
            self.play(Indicate(tiles[-1], color=GOLD, scale_factor=1.05), run_time=1.0)
            self.wait(1.2)
            self.play(GrowFromCenter(side), FadeIn(side_lbl), run_time=0.8)

        self.chapter = "3 · Takeaway"
        formula = MathTex(r"1+3+5+\cdots+(2n-1)", "=", "n^2").scale(1.25)
        formula[2].set_color(GOLD)
        box, halo = boxed(formula)

        with self.say(
            "One plus three plus five, all the way up to two n minus one, equals n squared.",
            cue="The formula, boxed in gold.",
        ):
            self.clear_out(sums, tiles, side, side_lbl)
            self.keep_only()
            self.play(Write(formula), run_time=1.6)
            self.play(Create(box), FadeIn(halo), run_time=0.8)

        self.wait(2)
