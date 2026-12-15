"""Every icon on one screen. Render a still:  manim -ql -s examples/gallery.py Gallery"""
from manim import *
from sdanim import *


class Gallery(SystemDesignScene):
    def construct(self):
        self.show_title("Component gallery")
        kinds = ["user", "users", "phone", "browser", "laptop", "globe",
                 "load_balancer", "gateway", "firewall", "server", "container", "worker",
                 "function", "cache", "queue", "database", "shards", "bucket",
                 "document", "lock", "envelope"]
        nodes = [Node(k, k.replace("_", " "), size=0.7, label_size=14) for k in kinds]
        g = grid(nodes, cols=7, buff=(0.7, 0.45))
        g.scale_to_fit_height(4.1).next_to(self.title_mob, DOWN, buff=0.45)
        self.play(draw_all(*nodes, lag=0.05))
        cards = VGroup(
            Node("lb", "Load balancer", card=True).with_badges(),
            Node("cache", "Cache", card=True).with_badges(),
            Node("database", "Database", card=True).with_badges(),
            Node("globe", "CDN", card=True).with_badges(),
        ).arrange(RIGHT, buff=0.5).scale(0.62).to_edge(DOWN, buff=0.25)
        self.play(FadeIn(cards, shift=UP))
        self.wait()
