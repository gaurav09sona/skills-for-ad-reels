# Storyboard recipes

Each recipe is a list of beats: **heading** · what's on screen · the motion that proves it · caption.
Worked code for the starred ones is in `examples/`.

These are **visual** recipes. They say what to draw, not what to say. Write the explanation
first with `teaching.md` (lesson shape + the topic's row in "Teaching angles"), then hang these
visuals on the script. A recipe beat with no narration reason to exist gets cut.

## Load balancing ★ (`examples/load_balancer.py`)
1. **One server, too many users** · users → server · `stream` of packets, then `fail(server)` · "A single machine has a ceiling"
2. **Add a load balancer** · users → LB card → 3 servers (EDGE arrows) · `draw_all`
3. Round robin · alternating `send_packet` into LB then to server *i*, `pulse(server)`
   Pause after equal counts. Give one request nine seconds of work and the others one each. Replace the counts with work totals.
4. Health checks · `fail(server2)`, its arrow to 0.15 opacity, traffic skips it
5. Takeaway · `quote("Can the work be split?")`
Variants: least-connections (show a counter `mono("3")` above each server), sticky sessions (colour packets per user).

## Caching (`examples/cache_aside_narrated.py`)
Trace a repeated read and let the app save its first answer. Compare both designs
with `TraceRow` and `Readout`. Keep each trial cold and all reads sequential.
Change only the key sequence. Ask for the number of reads before running the
second trial. Then change the database while leaving the saved copy untouched.
Reveal the old value, expire the copy, and replay. For a short silent trace use
`examples/cache_aside.py`.

## Database read replicas (`examples/read_replicas.py`)
Follow one like from 10 to 11. Show the primary, replica and user's screen
as separate values. Read before replication, then repeat after the update.
Leave both database values visible while asking what the phone will display.

## Sharding
1. One DB overflowing (stack of `document` icons growing, DB `fail`)
2. Split by key: `shards(n=1)` × 3 in a row, each labelled `mono("A–H")`, `mono("I–P")`, `mono("Q–Z")`
3. Router in front (gateway or a small `mono("hash(id) % 3")` box); packets labelled by key colour go to their shard
4. Hot shard: one shard gets `stream(n=8)`, pulses RED. Caption: "Pick a key that spreads load"

## Consistent hashing
Ring = `Circle(radius=2.2).set_stroke(EDGE)`; nodes as small `server(size=.35)` placed at angles; keys as AMBER dots on the ring; `Rotate`/`MoveAlongPath` a key clockwise to its owner; add a node → only the arc between neighbours changes colour.

## Message queue / async processing
Start with five waiting jobs. In each tick three arrive and two finish. After
two ticks seven wait. Ask if a third worker will empty the queue. Show three
arrivals and three completions each tick, with seven still waiting. Reduce
arrivals to two per tick to drain it. Use `Readout` for the backlog and show
the oldest job leaving first.

producer (server) → `queue(filled=0)` → consumer workers (gear). Packets fill slots (rebuild queue with `filled=n` and `Transform`), workers `pulse` and drain them. Beat 2: consumer `fail` → messages wait safely in queue. Beat 3: add consumers → drains faster.

## Pub/Sub & fan-out
publisher → topic (queue icon, PURPLE) → 3 subscribers; one packet becomes 3 with `fan_out`.

## CDN
users on the left far from origin server (long arrow, slow `send_packet` run_time=2.5, RED caption "200 ms");
add globe/CDN edge nodes near users (PURPLE cards); first request miss goes to origin, then edge serves (run_time=0.5, GREEN "20 ms").

## API gateway / microservices
client → gateway (PURPLE hex) → services (servers labelled Users / Orders / Payments) each with own DB.
Gateway beats: auth (`lock` pops over gateway), rate limit (third packet bounces back RED), routing (packets coloured by path).

## Rate limiting (token bucket)
bucket = `queue(cells=5, filled=5)` labelled "tokens"; each request consumes a slot (rebuild with fewer filled); empty → request turns RED and bounces (`send_packet(reverse=True, color=RED)`); refill ticks (`step`-like counter or slot fills every beat).

## Vertical vs horizontal scaling
`side_by_side`: left one server grows (`.animate.scale(1.6)`) with ✗ "ceiling, single point of failure"; right copies multiply (`TransformFromCopy`) behind a LB with ✓.

## CAP / replication consistency
two DB nodes with a link; cut the link (link turns RED dashed, `fail` badge on it); a write arrives on the left. Choice A: reject (RED bounce, "Consistency"). Choice B: accept, right node serves stale value (`mono("v1")` vs `mono("v2")`, "Availability").

## Kubernetes basics
cluster `panel()`; nodes = rounded rects labelled "Node 1/2"; pods = `container` icons inside; a pod `fail`s → new pod `draw_in` on another node ("self-healing"); Service = LB icon in front spreading traffic.

## DNS resolution
browser → resolver → root → TLD → authoritative (all `globe`/`server` in a curved chain); `send_packet` hop by hop with a `mono("example.com?")` label moving along, answer `mono("93.184.216.34")` returns GREEN.

## Pile-up, then collapse (multi-part pattern)
Use for anything whose value is "one place instead of many" (Ingress, API gateway, service mesh).
1. **It works** · the simplest setup, one request traced · `round_trip`
2. **Pain → workaround, ×3–5** · each pain gets its local fix *added to the same diagram* (DNS card, proxy, a second LB, a cert badge on each) · `draw_in` each, never `wipe`; let it get busy
3. **Count the cost** · `pulse` every workaround in turn, RED `mono` tally ("3 LBs · 3 bills · certs in 3 places")
4. **"Wouldn't it be nice…"** · `self.predict("What if one thing owned all of this?")`
5. **Collapse** · `ReplacementTransform(VGroup(*workarounds), new_component)`, then replay step 1's trace through it

## Component tour (design-a-system pattern)
1. **Preview** · `draw_all` the finished architecture · hold 2 s · `dim` it all ("here's where we're headed")
2. **Per component** · `Restore` + `draw_in` it · caption the need → naive option `fail` → analogy → its job · end on the question that introduces the next one
3. **Every 2–3 components** · `self.checkpoint([...])`
4. **End** · `self.roll_call([(node, "one job"), ...])`, then `quote` the rule of thumb

## Interview framing (meta)
`people()` in the corners, `panel()`, `quote("will the answer change my design?")`. Good for "requirements → estimates → design" beats.
