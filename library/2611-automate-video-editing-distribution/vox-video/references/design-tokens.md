# Vox design tokens — v0.1 (PROPOSAL)

The style contract (§0 "One system") demands fixed specs repeated obsessively, but
names them only loosely ("yellow", "charcoal", "warm off-white"). This file pins
values so the law is executable. **Status: PROPOSED — confirm with your team,
then mark CONFIRMED and mirror into `remotion/vox-theme.ts` (the code is the
source of truth after confirmation).**

## Palette (~4 colours + 1 accent per video, contract §7d)

| Token | Value | Role | Status |
|---|---|---|---|
| `paper` | `#F4ECD8` | Surface warm off-white | PROPOSED (matches demo halftone tests) |
| `paperBright` | `#FBF6EA` | cutout borders, lifted whites | PROPOSED |
| `ink` | `#1C1A17` | text, halftone dots, near-black | PROPOSED (never pure #000) |
| `inkSoft` | `#5A554C` | demoted elements, source lines | PROPOSED |
| `accentYellow` | `#FFD21E` | brand accent, highlighter, pops | PROPOSED |
| `accentRed` | `#D0311E` | **gesture ink** — the default for `MarkerCircle`, `MarkerStroke`, `Callout`. The hand, not the accent | PROPOSED |
| `bgTintBlack` | `#232120` | layered-background lifted blacks (§2b) | PROPOSED |

Rules (from contract): exactly ONE thing in frame wears the accent; yellow type
pops in then settles to charcoal; backgrounds are tinted imagery, never flat solids.

## Type registers (§7d)

| Register | Voice | Face (proposal) | Weight | Tilt |
|---|---|---|---|---|
| `sans` | our voice — statements, stats, labels | Inter / Archivo | 800–900 | never |
| `serif` | quoted voice — quotes, archival | Source Serif 4 — **registers as `Source Serif Four`** | 600 | never |
| `mono` | metadata — dates, file numbers, coords | IBM Plex Mono | 500 | never |

⚠️ Never hand-type a family name into the theme. A name that doesn't match the
registered family does not throw — it silently falls back to a system face.
`remotion/fonts.ts` loads the three registers and reads the family names back off
the loader; `vox-theme.ts` builds `FONTS` from those. Adding a weight to the theme
means loading that weight there too, or it renders synthetically bolded.

~4 words on screen while VO says 20. 1–2 words max get accent. Numbers:
`font-variant-numeric: tabular-nums` mandatory, tiny gray source line beneath.

## Motion timings (contract §5, corrected values)

| Token | Value | Applies to |
|---|---|---|
| `elementIn` | 12–20 frames (0.4–0.7s @30) | type, bars, markup entrances — hard ease-OUT |
| `overshoot` | 2–3%, heavily damped | optional landing; then DEAD STILL |
| `highlighter` | 8–12 frames | swipe draw-on |
| `boilRate` | 12 fps (quantized) | hand-drawn jitter, edge boil |
| `ambientDrift` | 1–2% scale over full hold, LINEAR, never stops | whole comp only |
| `punch` | 0.4–0.6s, ease in AND out, blur at peak velocity | camera zoom emphasis |
| `parallaxBg/Fg` | 100→102% / 100→105% (fg ≈ 2–2.5× bg) | cheap two-plane depth |
| `barStagger` | 2–4 frames | chart bars, from bottom anchor |
| `tiltMax` | 3° | evidence only. Type: 0°, always |
| `weavePeriod` | 10–15 frames | gate weave re-seed. **NOT the 12fps boil clock** — on a 29.97 timeline that re-seeds every ~2.5f and the camera buzzes |
| `weaveAmp` | **1.0–1.2px** | gate weave travel. Was 0.3px when the weave was STEPPED; once it interpolates between re-seeds, sub-0.5px reads as nothing at all. Amplitude and cadence are independent knobs — a weave that buzzes needs its period raised, not its amplitude cut |
| `flickerAmp` | **0.011** | exposure flicker, fraction of brightness |
| `ca` | 0.0020–0.0025 | radial chromatic aberration, fraction of frame. Channels SCALED apart, not translated — clean centre, fringing at the edges |
| `dust` | 0.5 | film dust density, re-seeded on the 12fps boil clock |

## Texture / finish

| Token | Value |
|---|---|
| `surfaceStock` | one per piece. `fibre`/`laid`/`kraft`/`canvas`/`mottle`/`crumple` procedural, or `scan` + a sourced sheet |
| `scanGrade` | `grayscale(1) contrast(0.42) brightness(1.85)` then multiply — desaturate, compress, THEN lift. Order matters; `contrast()` pulls toward mid-grey |
| `scanStrength` | ~0.62 for a graded scan. Set depth here, not by weakening the grade (§2: curves, not opacity) |
| `grainOpacity` | 0.10–0.16, ONE global layer, after everything |
| `paperGrainStrength` | 0.10–0.14 multiply (strength via curves, not opacity, when in AE; in code: luminance-mapped) |
| `halftoneCell` | 4.2px (newsprint) / 4.6px (accent) at 1080p — scale with resolution |
| `halftoneAngle` | 15° (newsprint) / 22° (accent) |
| `halftoneBlend` | **multiply** when screening over a document. Overlay (contract §2) is screen-on-light and does nothing over white, and a news page is mostly white |
| `docTexture` / `docHalftone` | 0.30 / 0.26 — paper fibre and dot screen over an article |
| `roughCoarse` | freq **0.005** / scale **3.5** | Roughen Edges pass 1. Keep it LONG and SHALLOW — at 0.013 it put ~24 undulations round a 300px circle and the shape stopped reading as round |
| `roughFine` | freq **0.09** / scale **1.5** | pass 2, LOWER scale — the paper's tooth. This is the one that makes it crayon |
| `lineBoil` | **off** | do not animate the roughness seed while a gate weave is running (§4) |
| `docRough` | 5px — torn-edge amplitude. Static, seeded: paper is an object, it doesn't boil |
| `shadowEvidence` | `6px 8px 0 rgba(28,26,23,0.18)` — hard, short, no blur |
| `shadowCutout` | soft, offset down-right, low opacity (§7c) |

## Open questions for the team

1. Exact brand accent — keep `#FFD21E` or match your own brand value?
2. Font licensing — Inter/Archivo/Source Serif/IBM Plex are all OFL (safe); confirm
   we don't want a paid face for the sans register.
3. Grid — contract references "the fixed grid" but never defines it. Proposal:
   12-col, 96px margins, 24px gutter @1920. Needs a decision.
4. ~~Two accent tokens vs §7d's "1 accent per video".~~ **Settled: one accent
   plus one gesture ink.** `accentYellow` is the accent — data, highlighter,
   type pops. `accentRed` is the hand — `MarkerCircle`, `MarkerStroke`,
   `Callout` default to it. They are different layers (§0b), not two accents.
   §7d is amended in practice by one rule: **the mark and the accent must never
   signal the same thing at the same time.** Circle the row you haven't
   highlighted. One gesture at a time (§7b). Tested: yellow markup vanishes
   against an accented bar, and ink reads as a diagram rather than a hand.
