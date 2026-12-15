# sdanim API

```python
from manim import *      # manim CE first
from sdanim import *     # then sdanim (re-exports theme colours, Node, Connector, …)
```

## Theme (`sdanim.theme`)
Colours: `BG PANEL PANEL_EDGE EDGE TEXT MUTED CYAN TEAL AMBER PINK PURPLE GREEN RED`, `ACCENTS`, `ROLE_COLOR[role]`.
Sizes: `STROKE` (2.5), `THIN` (1.6), `CARD_FILL_OPACITY`, `CORNER`.
Fonts (resolved at import): `HEAD_FONT`, `SCRIPT_FONT`, `MONO_FONT`.

| Function | Returns |
|---|---|
| `heading(text, color=CYAN, size=40, caps=True)` | marker caps `Text` |
| `label(text, color=TEXT, size=18, caps=True)` | small caps `Text` |
| `script(text, color=TEXT, size=40)` | handwriting `Text` |
| `mono(text, color=TEXT, size=20)` | monospace `Text` |
| `two_tone(first, second, c1=TEXT, c2=CYAN, size=76)` | "System **Design**" VGroup |
| `tint(color, amount=0.85)` | colour mixed toward BG |
| `glow(mob, color=None, layers=3, width=8, opacity=0.1)` | `VGroup(halo, mob)` neon glow |

## Icons (`sdanim.icons`, also `ICONS[name]`)
All `f(color=<family default>, size=1.0, ...) -> VGroup`, ~1 unit tall, centred at origin.

`server(units=2)` · `container` · `worker(teeth=8)` (gear) · `function` (λ) · `database(bands=1)` ·
`shards(n=2)` · `cache` (⚡) · `queue(cells=3, filled=1)` · `bucket` · `globe` (aliases `cdn`,
`internet`) · `load_balancer(fan=3)` (alias `lb`) · `gateway` (API hexagon) · `firewall` ·
`user` · `users(n=3)` · `phone` · `browser` · `laptop` · `envelope` · `document` · `lock` ·
`check_badge()` · `cross_badge()`

### `Node(kind, text=None, color=None, card=False, size=0.85, label_size=18, label_color=None, card_w=None, card_h=None, **icon_kw)`
Icon + caps label (+ tinted card). `kind` is an icon name or any VGroup you built.
Attributes `.icon .text .card .role_color`. `.with_badges(ok=True, bad=True)` adds ✓✗.
```python
db  = Node("database", "Orders DB")
lb  = Node("lb", "Load balancer", card=True)
q   = Node("queue", "Kafka", filled=2)          # icon kwargs pass through
mine = Node(VGroup(icons.server(), icons.lock().scale(.4).shift(UR*.4)), "Secure API", color=CYAN)
```

## Connectors & motion (`sdanim.flow`)

### `Connector(a, b, color=TEAL, curve=0, tip=True, both=False, dashed=False, width=THIN, gap=0.12, text=None, text_color=None, start=None, end=None)`
Arrow between two mobjects' facing edges. `curve` is the arc angle in radians (±0.3–0.6
reads well; sign flips the bulge). `.path` is the tip-less track packets ride on.
`start=`/`end=` override the endpoints with explicit points.

| Animation | Notes |
|---|---|
| `draw(conn, run_time=0.8)` | stroke the connector on |
| `draw_in(node_or_group, run_time=1.2)` | line-art entrance: card fades, icon strokes, label writes |
| `draw_all(*mobs, lag=0.2)` | `draw_in`/`draw` for each, staggered: the usual way to build a diagram |
| `send_packet(conn, color=AMBER, run_time=1, reverse=False, kind="dot"\|"envelope"\|"square", trail=True)` | packet travels with comet trail; removed on arrival |
| `round_trip(conn, request=AMBER, response=GREEN, run_time=1)` | out and back |
| `stream(conn, n=3, color=AMBER, lag=0.3)` | burst of packets |
| `fan_out(conns, color=AMBER, lag=0.15)` | one packet per connector (broadcast, replication, LB) |
| `flash_edge(conn, color=AMBER)` | light the whole path once |
| `pulse(node, color=None, scale=1.25)` | ripple ring: "processing" |
| `dim(mob, opacity=0.3)` | fade a node/connector, outlines stay outlines; `Restore(mob)` undoes. `dimmed(mob, o)` returns the faded copy |
| `fail(node)` → `(anim, badge)` | dims node, pops red ✗: `anim, x = fail(srv); self.play(anim)` |
| `ok(node)` → `(anim, badge)` | green ✓ |
| `edge_point(mob, toward, gap)` | helper: point on bbox facing `toward` |

Combine freely: `self.play(send_packet(c, AMBER), pulse(server))`.

## Layout (`sdanim.layout`)
| Function | |
|---|---|
| `tiers(*cols, x_buff=2.2, y_buff=0.55, y=-0.3)` | left→right architecture; each arg a mobject or list stacked vertically. Auto-fits. |
| `row(*mobs, buff=1.2, y=0)` / `column(*mobs, buff=0.6, x=0)` | simple arrange |
| `grid(mobs, cols, buff=(1, .7))` | grid |
| `side_by_side(left, right, gap=1.5)` | comparisons |
| `fit(mob)` | shrink to the safe area under the heading |
| `under_title(mob, title)` | centre in the space under a heading |

Positioning tip: when `tiers` would route arrows through cards, place nodes by hand with
`.move_to([x, y, 0])`. The frame is 14.2 × 8, origin at centre, heading occupies y > 2.9.

## Scene (`SystemDesignScene`)
| Method | |
|---|---|
| `title_card(first, second, tag=None, hold=1.5)` | opener: two-tone script title + pill |
| `show_title(text, color=CYAN, size=40)` | heading; morphs from previous one |
| `dim_title()` | heading → grey |
| `caption(text, color=TEXT)` / `clear_caption()` | bottom handwriting subtitle (replaces previous) |
| `quote(text, color=AMBER, at=None)` | takeaway in outlined box |
| `step(n, total)` | "STEP n / total" top-right |
| `pros_cons(pros, cons)` | ✓ / ✗ lists |
| `panel(w=12.4, h=5.8)` | faint stage rectangle |
| `people(left="Interviewer", right="You")` | two small people in bottom corners |
| `beat(t=0.6)` | pause |
| `predict(question, hold=2.5)` | "pause and predict": question + filling timer ring in the caption slot; narrate the question just before, answer just after |
| `checkpoint(items, header="so far")` / `clear_checkpoint()` | running summary card, top-left; call again with a longer list and only new rows animate in |
| `roll_call([(node, job), ...], hold=1.0)` | assembly recap: each node pulses with its one-line job as caption, the others dim |
| `wipe(keep=())` | fade everything but `keep` + heading |
| `wipe_all()` | fade everything, reset heading/caption/step |

`self.title_mob`, `self.caption_mob`, `self.step_mob`, `self.checkpoint_mob` hold the current furniture.

## Narration (`sdanim.voice`)
`class X(NarratedScene)`: everything in `SystemDesignScene` plus:

| | |
|---|---|
| `with self.say(text) as t:` | speak while the block animates; waits for speech to finish. `t.duration`, `t.get_remaining_duration()` |
| `<bookmark mark='k'/>` in text + `self.wait_until_bookmark('k')` | start the next animation on that word |
| `self.narrate(text)` | speak over the current frame, nothing animating |
| class attrs `tts`, `voice`, `rate` | engine (`edge`/`gtts`/`pyttsx3`/`silent`), Edge voice name (default `en-US-BrianMultilingualNeural`), speed (`"+0%"`) |
| class attrs `pronounce`, `clean_audio` | extra word -> spoken-form fixes for this scene; ffmpeg clarity pass on/off |
| `speakable(text, extra=None)` | the text the voice actually reads (acronyms spelled, names/units fixed); handy to check a line |
| `PRONOUNCE`, `SAY_AS_WORD` | global dicts/sets in `sdanim/pronounce.py` to extend |
| `make_service(kind, **kw)` | build a speech service yourself (`EdgeTTSService`, `SilentService`) |

Timing idioms:
```python
with self.say("Six requests arrive, one after another.") as t:
    for i in range(6):
        self.play(send_packet(c, run_time=t.duration / 6), run_time=t.duration / 6)
```

## Gotchas
- Inside a `say` block, don't add long `self.wait()`s: the block already waits for the speech.
  If the animations outlast the speech, the next line starts late (silence gap). Keep total
  run_time ≤ `t.duration` or speed animations up.
- **Never `mob.animate.set_opacity(x)` on icons or connectors**: manim also sets fill opacity, so outlines become solid blobs and curved arrows become filled lenses. Use `dim(mob, x)`.
- `draw_in` puts a node's *parts* in the scene, not the node. `wipe(keep=[node])` handles
  this; for your own `self.remove(node)` use `self.remove(*node.get_family())` or `FadeOut(node)`.
- `node.animate.…` on a node drawn by `draw_in` works (manim re-adds it).
- `Connector` endpoints are computed when it's created. If you move nodes afterwards,
  build a new connector (or `Transform(old, Connector(a, b))`).
- No `Tex`/`MathTex`.

## Visual experiments

Import these helpers from `sdanim`. See `examples/cache_aside_narrated.py`.

- `Readout(title, value, color=CYAN, width=3.4)` displays a short value or count.
  Move the card before calling `self.play(card.change(value, color=None))`.
- `TraceRow(title, count, width=0.85)` reserves one box per event. Align rows
  using `row.cells.get_center()`. Position first, then reveal each zero-based
  index once with `self.play(row.reveal(index, value, color=AMBER))`.
- `cache_trace(keys)` yields `(key, hit, cumulative_database_reads)` for each
  sequential request. Each call starts empty. Keys must be hashable. This model
  has no expiry, eviction, concurrent misses or writes.

```python
reads = Readout("Database reads", 0).shift(UP)
events = TraceRow("Photo", 4).shift(DOWN)
self.play(FadeIn(reads), FadeIn(events))
for i, (key, hit, total) in enumerate(cache_trace("AABA")):
    self.play(events.reveal(i, key, GREEN if hit else AMBER), reads.change(total))
```
