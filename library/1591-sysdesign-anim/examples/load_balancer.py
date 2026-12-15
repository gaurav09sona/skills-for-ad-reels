"""Load balancing explainer.

    manim -pql examples/load_balancer.py LoadBalancing      # draft preview
    manim -qh  examples/load_balancer.py LoadBalancing      # 1080p final
"""
from manim import *
from sdanim import *


class LoadBalancing(SystemDesignScene):
    def construct(self):
        # 1. Problem: one server, too many users
        self.show_title("One server, too many users")
        clients = Node("users", "Clients", size=0.9)
        srv = Node("server", "Server")
        tiers(clients, srv, x_buff=4)
        c = Connector(clients, srv)
        self.play(draw_all(clients, srv, c))
        self.play(stream(c, n=6, color=AMBER, lag=0.12))
        anim, x = fail(srv)
        self.play(anim)
        self.caption("A single machine has a ceiling")
        self.beat(1)

        # 2. Fix: put a load balancer in front of a pool
        self.wipe()
        self.show_title("Add a load balancer", PINK)
        clients = Node("users", "Clients", size=0.9)
        lb = Node("lb", "Load balancer", card=True)
        pool = [Node("server", f"Server {i}", size=0.7, label_size=15) for i in (1, 2, 3)]
        tiers(clients, lb, pool, x_buff=2.4, y_buff=0.45)
        c_in = Connector(clients, lb)
        c_out = [Connector(lb, s, color=EDGE) for s in pool]
        self.play(draw_all(clients, lb, c_in, *pool, *c_out, lag=0.12))

        # 3. Round robin: each request goes to the next server
        self.caption("Round robin: each request goes to the next server")
        for i in range(6):
            s = i % 3
            self.play(send_packet(c_in, AMBER, 0.5), run_time=0.5)
            self.play(send_packet(c_out[s], AMBER, 0.5), pulse(pool[s]), run_time=0.6)

        # 4. Health checks: a dead server leaves the rotation
        self.caption("Health checks take dead servers out of rotation", RED)
        anim, x = fail(pool[1])
        self.play(anim, dim(c_out[1], 0.15))
        for s in (0, 2, 0, 2):
            self.play(send_packet(c_in, AMBER, 0.4), run_time=0.4)
            self.play(send_packet(c_out[s], AMBER, 0.4), pulse(pool[s]), run_time=0.5)

        # 5. Takeaway
        self.wipe()
        self.quote("Can the work be split?")
        self.beat(1.5)
