"""Primary / read-replica database scaling."""
from manim import *
from sdanim import *


class ReadReplicas(SystemDesignScene):
    def construct(self):
        self.title_card("Read", "Replicas", tag="database scaling")
        self.wipe_all()

        self.show_title("Writes go to one primary", TEAL)
        app = Node("server", "App servers", units=3)
        primary = Node("database", "Primary", card=True, color=TEAL)
        replicas = [Node("database", f"Replica {i}", color=CYAN, size=0.7, label_size=15) for i in (1, 2, 3)]
        # triangle layout: reads (app -> replicas) pass under the primary
        app.move_to([-4.6, -0.9, 0])
        primary.move_to([-0.6, 1.5, 0])
        VGroup(*replicas).arrange(DOWN, buff=0.45).move_to([3.9, -0.4, 0])
        w = Connector(app, primary, text="writes", color=AMBER)
        repl = [Connector(primary, r, color=EDGE, dashed=True) for r in replicas]
        self.play(draw_all(app, primary, w, *replicas, *repl, lag=0.1))

        self.caption("Every write lands on the primary...")
        self.play(send_packet(w, AMBER, kind="envelope"))
        self.play(pulse(primary))
        self.caption("...and is copied to replicas asynchronously")
        self.play(fan_out(repl, TEAL, 1.0, lag=0.25))

        self.show_title("Reads spread across replicas", CYAN)
        reads = [Connector(app, r, color=CYAN) for r in replicas]
        # dim the replication edges so the read paths are the only bright lines
        self.play(*[dim(r, 0.12) for r in repl], dim(w, 0.3))
        self.play(*[draw(r) for r in reads])
        self.caption("Read-heavy apps scale by adding replicas")
        for _ in range(2):
            self.play(fan_out(reads, CYAN, 0.8, lag=0.2))

        self.wipe()
        self.show_title("Where did my like go?")
        main = Readout("Primary", "10 likes").move_to(LEFT * 3 + UP)
        replica = Readout("Replica", "10 likes").move_to(RIGHT * 3 + UP)
        phone = Readout("Maya sees", "10 likes").shift(DOWN * 1.65)
        sync = Connector(main, replica, dashed=True)
        write = Connector(phone, main, both=True)
        read = Connector(phone, replica, both=True)
        self.play(FadeIn(main), FadeIn(replica), FadeIn(phone), draw_all(sync, write, read))
        self.caption("Maya adds a like. The primary confirms it.")
        self.play(send_packet(write))
        self.play(main.change("11 likes", GREEN))
        self.play(send_packet(write, GREEN, reverse=True))
        self.play(phone.change("11 likes", GREEN))
        self.caption("She refreshes before the copy catches up.")
        self.play(send_packet(read))
        self.predict("What will the replica return?")
        self.play(send_packet(read, AMBER, reverse=True))
        self.play(phone.change("10 likes", AMBER))
        self.caption("The write succeeded. This replica still has 10.", AMBER)
        self.beat(1.5)
        self.play(send_packet(sync, CYAN))
        self.play(replica.change("11 likes", GREEN))
        self.caption("That delay is replication lag. Try the same read again.")
        self.play(round_trip(read))
        self.play(phone.change("11 likes", GREEN))
        self.caption("For an immediate confirmation, read from the primary.", GREEN)
        self.beat(2)
