# Style guide: cinematic

Example: [`examples/cinematic`](../examples/cinematic/job.json) — 33 s mood piece cut to the structure of the
music; 16:9 with 2.39:1 bars, 9:16 full bleed with native vertical shots. Template: `templates/cinematic.json`.

The full craft (structure, grade, speed, cuts, titles, sound design, VEGAS equivalents) is in
[`references/cinematic.md`](../references/cinematic.md). Quick map:

| Want | Job |
|---|---|
| Grade + texture + bars | `"look": "cinematic"` (or `film`, `noir`, `night`, `bleach`; tweak `lutStrength`, `grain`, `vignette`, `halation`, `letterbox`) |
| Your own LUT | `"look": {"preset": "cinematic", "lut": "path/to/look.cube", "lutStrength": 0.6}`; `scripts/lut.py` makes variants |
| Title on the music hit | titles item `style: "cinematic"`, `start` = hit time (find it with an ebur128 loudness profile) |
| Speed ramp | `speedRamp: [{src, rate}, ...]` + `rampInterp: "blend"` |
| Whip pan / zoom-through / flash | `transitionIn: {plugin: "Whip"|"Zoom"|"Flash", length}` on the incoming event (hard cut, no overlap) |
| Light leak | `generator: "lightLeak"` events on a `blend: "screen"` track at 0.6–0.8 opacity |
| Sound design | audio events `{"sfx": "riser"|"impact"|"whoosh"|"swish"|"hit"|"downer"}` |
| Smash to black | leave a gap between picture events; QC accepts gaps that come from the job |
| J / L cuts | separate audio and video events with different start/length |
| Wide-dynamic score on phones | music track `ffmpegAf: "acompressor=threshold=-40dB:ratio=3:attack=60:release=800:makeup=8dB"` |

Vertical version: no letterbox (automatic), same grade and title style, title a little larger at 0.40 H,
native vertical shots via `byFormat` or `focus` crops from ≥ 4K sources.

## Recipe: epic trailer

Example: [`examples/epic-trailer`](../examples/epic-trailer/job.json) (16:9 with bars + 9:16), music "Epical Drums 02".

1. **Read the music first**: beat grid (`beats.py`, here 80.4 BPM → 0.747 s) and a loudness profile
   (`ffmpeg -af ebur128=framelog=verbose`) to find the hits and the silences. Trailer tracks are often used in two
   pieces: the intro/drop and the section that ends in a break — join them **on a beat** with a 0.1–0.2 s crossfade
   (two audio events).
2. **Structure**: tension (slow shots, `sfx: "drone"`, a card on black) → riser into the **drop** (impact + white
   flash + `shake`) → cuts on 1–2 beats with speed ramps, a whip, a zoom-through, flashes on accents → second build
   with cards on black every 2 beats → the music's **silence on black** (1–2 s, nothing on screen) → **final hit**
   (`sfx: "boom"` + impact + flash + shake) with the big tracked title (`style: "cinematic"`, `scale` 1.3–1.5) →
   "coming soon" and the music tail.
3. **Flashes**: white `color` events on an `aboveLook` track, 0.12–0.3 s with a fade-out of the same length; only on
   the accents (4–6 in 40 s).
4. **Speed**: ramps that land slow on a hit or accelerate into a cut, with `interpolate: "mci"` so the slow part is
   optical-flow slow motion instead of repeated frames.
5. **Look**: one grade for every shot (`cinematic` + `lift` 0.05–0.08 so storms and smoke keep detail in the
   shadows); replace or darken shots that break the mood (a sunny beach in a storm trailer) — the QC warns on shots
   much brighter or warmer/cooler than the rest and on pieces that are mostly near-black.
6. **Titles**: tracked capitals readable for at least half their time (fades are proportional to the duration),
   cards on pure black, the final title 1.3–1.5× larger.
7. **Deliver** at `quality: "high"` or `max` (dark gradients, smoke and grain fall apart below ~16 Mbps at 1080p).
