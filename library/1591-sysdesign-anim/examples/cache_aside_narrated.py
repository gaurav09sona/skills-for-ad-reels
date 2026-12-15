"""A discovery lesson about reuse and freshness. Render CacheExperiment."""
from manim import *
from sdanim import *


class CacheExperiment(NarratedScene):
    def construct(self):
        app = Node("server", "Photo app").move_to(LEFT * 4)
        db = Node("database", "Database").move_to(RIGHT * 4)
        path = Connector(app, db, both=True)
        reads = Readout("Database reads", 0, AMBER).shift(UP * 1.9)
        original = Readout("Photo A", "10 likes").next_to(db, DOWN)
        with self.say("Maya opens photo A. Her app asks the database for the like count. Ten."):
            self.show_title("Why ask twice?")
            self.play(draw_all(app, db, path), FadeIn(reads))
            self.play(send_packet(path), run_time=0.8)
            self.play(reads.change(1), FadeIn(original))
            self.play(send_packet(path, GREEN, reverse=True))
        with self.say("She refreshes. Same photo, same answer. Why do all that work again?"):
            self.play(round_trip(path), reads.change(2), run_time=1.8)
            self.caption("Two reads for the same answer")

        cache = Node("cache", "Cache").move_to(UP * 1.45)
        lookup = Connector(app, cache, both=True)
        copy = Readout("Photo A", "empty").next_to(cache, RIGHT, buff=0.45)
        with self.say("Let's replay those two visits. What if the app kept a copy nearby? "
                      "That temporary storage is called a cache."):
            self.play(FadeOut(reads))
            self.clear_caption()
            self.play(draw_all(cache, lookup), FadeIn(copy))
        with self.say("First visit. There's no copy yet. That's a miss. "
                      "The app reads the database and saves the answer."):
            self.play(round_trip(lookup, AMBER, RED), run_time=1.4)
            self.caption("Miss   /   fetch and save")
            self.play(round_trip(path), run_time=1.8)
            self.play(send_packet(lookup, GREEN))
            self.play(copy.change("10 likes", GREEN))
        with self.say("Maya refreshes. This time the cache has the answer. That's a hit. "
                      "Watch which line stays quiet."):
            self.play(round_trip(lookup), run_time=1.6)
            self.caption("Hit   /   skip the database", GREEN)
            self.play(dim(path, 0.2))
        self.wipe()
        with self.say("Let's count database reads for ten visits to A. Start with an empty cache. "
                      "Each D B on the screen will stand for one database read."):
            self.show_title("Ten visits to one photo")
            self.rows()
        with self.say("With a cache, the first visit fills it. The next nine reuse that one answer."):
            self.run_trial("AAAAAAAAAA")
            self.caption("Nine hits saved nine reads", GREEN)
        self.beat(2)
        with self.say("Now start empty again. Ten visits, ten different photos. How many database reads?"):
            self.wipe()
            self.show_title("Ten different photos")
            self.rows()
        self.predict("How many reads with a cache?")
        with self.say("All ten. Each photo gets saved, but nobody asks for it again. "
                      "We even paid for ten extra lookups."):
            self.clear_caption()
            self.run_trial("ABCDEFGHIJ")
            self.caption("No repeats means no hits in this run", AMBER)
        self.beat(2)
        self.wipe()

        with self.say("Back to Maya. Her cached copy says ten. Someone else likes the photo. "
                      "The database now says eleven."):
            self.show_title("Can a hit be wrong?")
            path.set_opacity(1)
            self.play(FadeIn(VGroup(app, cache, db, lookup, path, copy, original)))
            self.play(original.change("11 likes", AMBER))
        with self.say("Which number will Maya see if her app still uses that copy?"):
            self.play(send_packet(lookup))
        self.predict("Ten or eleven?")
        with self.say("Ten. The copy is stale. A hit tells us a copy exists. It can still be out of date."):
            self.play(send_packet(lookup, GREEN, reverse=True))
            self.caption("Maya sees 10   /   database holds 11", RED)
        with self.say("One option is to discard the copy after a short time. "
                      "On the next miss, the app fetches eleven and saves it again."):
            self.clear_caption()
            self.play(copy.change("expired", RED))
            self.play(round_trip(lookup, AMBER, RED), run_time=1.4)
            self.play(round_trip(path), run_time=1.6)
            self.play(send_packet(lookup, GREEN))
            self.play(copy.change("11 likes", GREEN))
            self.caption("A fresh copy after the next miss", GREEN)
        with self.say("This pattern is called cache aside. For a profile picture, ask yourself, "
                      "how often will people reuse it, and how long could they tolerate the old one?"):
            self.show_title("Cache aside")
            self.caption("How much reuse?   How fresh must it be?")
        self.beat()

    def rows(self):
        self.traces = []
        for title, y in zip(("Photo", "No cache", "With cache"), (1.8, 0.75, -0.3)):
            row = TraceRow(title, 10)
            row.shift(RIGHT * 1.25 + UP * y - row.cells.get_center())
            self.traces.append(row)
        self.direct = Readout("Reads without cache", 0, AMBER).move_to([-2, -1.9, 0])
        self.cached = Readout("Reads with cache", 0, CYAN).move_to([2, -1.9, 0])
        self.play(*map(FadeIn, self.traces), FadeIn(self.direct), FadeIn(self.cached))

    def run_trial(self, keys):
        photos, direct, cached = self.traces
        for i, (key, hit, reads) in enumerate(cache_trace(keys)):
            self.play(photos.reveal(i, key, CYAN), direct.reveal(i, "DB"),
                      cached.reveal(i, "hit" if hit else "DB", GREEN if hit else AMBER),
                      self.direct.change(i + 1), self.cached.change(reads),
                      run_time=0.8 if i == 0 else 0.4)
