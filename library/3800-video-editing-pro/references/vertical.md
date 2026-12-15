# Vertical (9:16) and multi-format delivery

Every style in this skill exists in both 16:9 and 9:16 from **one job** (`"formats": ["16x9", "9x16"]` +
`byFormat`). A vertical is a different composition, not a shrunken 16:9.

## Lessons from a vertical that failed review (keep them)

| What went wrong | Rule now | Tooling |
|---|---|---|
| Labels at mid-height, no backing, over the website's own text | Text is **anchored** (top / lower-third / bottom) inside the safe zone and gets a **plate** on busy footage | event `anchor` + `plate`; titles track styles have plates; `ffbuild` warns on safe-zone invasion and on text-over-text |
| Labels not centred | Centre on the **frame**, never on an asymmetric safe zone; limit the width symmetrically instead | captions/titles/anchors do this; contact sheet draws a centre guide |
| Web capture cut at the sides (16:9 recording cropped to 9:16) | **Vertical material is recorded or framed for vertical**: websites in a mobile viewport (e.g. 390×844 CSS px, `scale` 2.77 → 1080 px wide), footage native vertical or reframed with `focus` from a ≥ 4K source, scope/16:9 talking heads in a `box` window | `reframe.py`, `focus`, `box`; QC warns on bars/pillarbox |
| Double image with text during fades | Never crossfade two shots that both carry text; fade text out, cut, fade the next in | `ffbuild` warns on crossfades between text/graphic events |
| A fixed band with the logo wasting space | No permanent bands on verticals: logo only on the end card (or a small corner bug ≤ 6 % of the width, outside the UI zones) | — |
| Shorts/verticals in a different style than the long version (the long one was liked more) | **Master → derivatives** (below) | `extends`, `byFormat` |

## Master → derivatives

1. **Approve the master first** (usually the long 16:9): typography, colours, caption preset, title styles,
   look, music, tone of voice. Write those decisions into the job (or a `templates/` base it `extends`).
2. Derivatives (shorts, 9:16, 1:1, 4:5, other languages) **inherit** all of it. They may change only:
   - **duration** (pick the strongest 15–60 s; hook in the first second),
   - **framing** (`focus`, `punch`, `box`, native vertical B-roll via `byFormat`),
   - **rhythm** (shorter shots, earlier payoff).
   Anything else that differs is a bug — unless the brief says so.
3. Build all formats from the same job (`python scripts/vep.py build job.json` renders every format), review
   each one, fix in the shared part first.

## Safe zones (1080×1920)

Universal zone used by default: top 290 px, bottom 680 px, left 65 px, right 195 px → usable ≈ 820×950 px (red box on
the QC contact sheet with `--safe universal`). Per platform: `scripts/safezones.py` and `craft.md`.

- Captions: centre ~0.585 of the height (above the bottom UI, below faces), max width symmetric around the centre.
- Hooks: top of the safe zone (0.20–0.28 of the height), ≤ 6 words, 2 balanced lines.
- Lower thirds on verticals: top of the safe zone (the bottom belongs to captions + UI).
- Progress bar: just above the safe zone top (the platform's own bar is at the very bottom, under the UI).
- Faces/products in the upper-middle third; nothing important in the right 195 px (buttons) or bottom 680 px.

## Reframing options (best first)

1. **Shoot/record vertical** (phone vertical, website at a mobile viewport, screen recordings of the mobile layout).
2. **Native vertical B-roll** for the 9:16 version (`byFormat: {"9x16": {"file": ...}}`).
3. **Crop a ≥ 4K source** with `focus` (static or keyframed; `reframe.py` suggests keyframes from motion/detail):
   a 3840×2160 source gives a sharp 1215×2160 crop.
4. **Window layout** (`box`): a 1:1 or 4:5 window over a blurred, darkened copy of the same shot — for 16:9/scope
   sources that must not be upscaled. Captions and titles go above/below or inside the window.
5. Letterbox on black only when the shot is already on black (product on black, the clock in `examples/short-story`).
Never: a 1080p 16:9 shot cropped to 9:16 (×1.78 upscale) unless it is a short insert under heavy grain.

## Review a vertical on a phone

- The QC contact sheet (`qc.py --sheet --safe universal`) shows 12 frames at real size per tile with the safe
  zone and a centre line: look at **every** frame: centring, overlaps, text over faces, bars, cut-off edges.
- Then watch the file on a phone, once with sound and once muted, before saying "done" (`checklist.md`).

## Gameplay (16:9 game capture -> 9:16)
- Failed vertical (gaming test): a 1.25x zoom on a centred 9:16 crop cut the game HUD (hotbar + hearts) in half at
  the bottom edge. Rule: the HUD is **whole or gone**. `"hud": "keep"` crops it out of the action and lays it as a
  steady band (punches/zooms/shakes never move it); `"hud": "drop"` crops above it (`center: true` keeps the
  crosshair centred, at the cost of more magnification). Measure the region with `vep.py hud clip.mp4 --preview p.png`.
- A 9:16 crop of a 1080p 16:9 frame magnifies ~1.8x before any punch: nametags and chat at the crop edges get sliced
  or blown up - check them in the 1:1 crops of the QC.
- Alternatives: `backdrop` (the whole 16:9 shot letterboxed over a blurred copy), or a `box` split with a second angle.
- Progress bars: optional, off in montages; full width on the very top or bottom edge.
