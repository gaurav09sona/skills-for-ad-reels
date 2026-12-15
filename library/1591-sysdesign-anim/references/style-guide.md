# Style guide: neon line-art system design

Sampled from dark-background system-design explainers. The look is **a whiteboard drawn
in neon markers on black**: flat, outline-only, generous empty space, one idea at a time.

## Canvas
- Background `BG #0A0A0A` (near-black, not pure black). No gradients, no grid, no texture.
- Optional big content "stage": `self.panel()`, a `#121212` rounded rect with a barely
  visible `#242424` edge. Use it for quotes and text-heavy beats, not for diagrams.
- Lots of negative space. A beat rarely has more than 7 components on screen.

## Palette & meaning

| Name | Hex | Used for |
|---|---|---|
| `CYAN` | #5FBED0 | clients, phones, servers, default headings |
| `TEAL` | #74D3C3 | databases, containers, workers, request arrows |
| `AMBER` | #F2C14E | caches, queues, emphasis, request packets, key quotes |
| `PINK` | #F27BA4 | load balancers, shards, "you" |
| `PURPLE` | #A99BEF | CDN / internet / DNS / gateways / 3rd-party |
| `GREEN` | #4FC08D | success, responses, check badges |
| `RED` | #E5676B | failures, misses, latency, cross badges |
| `TEXT` | #ECECEC | captions and quotes |
| `MUTED` | #6E6E6E | faded/receded titles, de-emphasised items |
| `EDGE` | #3C3C3C | thin grey connectors in overview maps / secondary links |

Rules:
- Each component family keeps its hue for the whole video (`Node` does this by default).
- Headings can take the colour of the beat's subject (`show_title("Caching", AMBER)`).
- Cards = same hue at 10% fill + ~18% opacity hairline (`Node(..., card=True)`).
  Use cards for *the* component of a beat or for an overview map. Leave supporting cast bare.
- De-emphasise by dimming to 0.3–0.4 with `dim(mob)`, never by changing hue and never with `set_opacity` (it fills outlines).

## Icons
- Thin outline (`STROKE = 2.5`), rounded corners, no fills except tiny accents
  (status dots, the lightning bolt, a filled queue slot, the sun in the photo).
- ~1 unit tall in the icon factory, ~0.7–0.9 on screen via `Node(size=...)`.
- Label directly below in caps, same colour as the icon, small (14–18).
- Optional ✓/✗ badge pair under the label (`.with_badges()`) to preview trade-offs.

## Typography
- **Headings**: hand-lettered caps, centred at the top (`show_title`). 36–44 pt. One line.
- **Labels**: same marker face, caps, 13–18 pt.
- **Captions / quotes**: loose handwriting, sentence case, 30–40 pt (`caption`, `quote`).
- **Big opener**: two-word script title, second word in an accent (`title_card("System", "Design")`)
  with a dim pill tag under it.
- Anything that must be read exactly (keys, hashes, URLs, numbers in tables): `mono()`.

## Connectors
- Thin (1.6) arrows with small filled tips. Straight by default. Use gentle curves
  (`curve=±0.3…0.6`) when two paths would overlap, or for "return" paths.
- Request arrows TEAL/CYAN, secondary/overview links EDGE grey, async/replication `dashed=True`.
- Optional tiny caps label at the midpoint (`text="HTTP"`).
- Arrows must not pass through cards. Re-layout or curve instead.

## Motion
- **Entrances are drawn on**: icons are stroked in (`draw_in`/`draw_all`), labels write,
  cards fade in under them. Stagger with `lag≈0.1–0.2`.
- **Data moves**: a packet (dot or envelope) slides along the arrow with a short glowing
  trail (`send_packet`). Request AMBER, response GREEN, error RED.
- **Work happens**: a ripple ring off the component (`pulse`).
- **Failure**: node dims to 30% and a red ✗ pops on its corner (`fail`).
- Headings morph into the next heading (`show_title` does a ReplacementTransform).
- Between beats: quick fade (`wipe`), 0.4–0.5 s. No spins, bounces, zooms or 3D.

## Pacing
- Brisk: most animations 0.4–1.0 s; `beat()` pauses 0.5–1.0 s; hold 1.5–2 s on a takeaway.
- A beat ≈ 6–12 s. A topic video ≈ 45–120 s (5–10 beats).
- Pattern per beat: **title → draw diagram → caption → motion that proves it → beat**.
- End with a takeaway: `quote("…")` or `pros_cons([...], [...])`.
