"""Cache-aside (lazy loading): miss → DB → populate cache → hit next time."""
from manim import *
from sdanim import *


class CacheAside(SystemDesignScene):
    def construct(self):
        self.show_title("Cache-aside pattern", AMBER)
        app = Node("server", "App")
        cache = Node("cache", "Cache")
        db = Node("database", "Database")
        app.move_to(LEFT * 4 + DOWN * 0.3)
        cache.move_to(RIGHT * 2 + UP * 1.4)
        db.move_to(RIGHT * 2 + DOWN * 2.0)
        to_cache = Connector(app, cache, curve=-0.3, both=True, text="get / set")
        to_db = Connector(app, db, curve=0.3, both=True, text="query")
        self.play(draw_all(app, cache, db, to_cache, to_db))
        self.step(1, 3)

        # miss
        self.caption("1. Ask the cache first. Miss.")
        self.play(send_packet(to_cache, AMBER))
        self.play(send_packet(to_cache, RED, reverse=True))
        self.step(2, 3)
        self.caption("2. Fall back to the database (slow)")
        self.play(send_packet(to_db, AMBER, 1.4))
        self.play(pulse(db))
        self.play(send_packet(to_db, GREEN, 1.4, reverse=True))
        self.step(3, 3)
        self.caption("3. Write the result into the cache")
        self.play(send_packet(to_cache, GREEN, kind="envelope"))
        self.play(pulse(cache))

        # hit
        self.wipe(keep=[app, cache, db, to_cache, to_db])
        self.caption("Next read: cache hit, the database is never touched", GREEN)
        self.play(round_trip(to_cache, AMBER, GREEN, 0.6))
        self.play(dim(db, 0.35), dim(to_db, 0.15))
        self.play(round_trip(to_cache, AMBER, GREEN, 0.5))
        self.beat(1)
        self.wipe()
        self.pros_cons(["Only caches what is read", "Hits save database reads"],
                       ["First read is slow", "Data can go stale"])
        self.beat(2)
