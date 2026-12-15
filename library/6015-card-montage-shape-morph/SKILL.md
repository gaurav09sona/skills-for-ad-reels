---
name: card-montage-shape-morph
description: Make a 10-15 second square brand montage in the widget-commercial idiom, where one shape is continuous across the whole piece. Covers baseline-rise letter reveals, a card constellation with orbit and camera push, a two-body collision, a signed-distance-field metaball merge, a superellipse capsule turning into a circle, isotropic contraction to a dot, the dot morphing into a UI card, card scenes with counters and rings, one perspective tilt, a pixel-mosaic logo build with a tonal soundtrack, locked-master beat editing and frame-level checks. Use when a piece needs real shape morphs and cards rather than crossfades, pops and zooms.
---

# Card montage with shape morphs

A technique record for a finite brand montage where one object changes shape across the whole piece. Every value below rendered a finished piece and was then checked on decoded frames. Frame numbers are at 60 fps, so seconds = frame / 60. Anything set by eye is called approximate.

The two techniques the piece is built around are the **word merge** and the **dot to card morph**. Both are the same idea: define the shape as a signed distance field, then move the field parameters over time so the silhouette itself changes. Nothing is crossfaded, scaled up, or popped in.

The complete 24-technique original, with per-technique values and failure modes, is `references/samsung-techniques-full.md`. Use this file to build; open the reference when you need a specific technique's numbers or its failure mode.

## Global rules

- **Canvas and rate:** 1:1 at 1080×1080, 60 fps constant.
- **Seams:** none by construction. The piece is one continuous render and the beats overlap, so a scene is never spliced to the next.
- **Motion:** every move uses a named easing curve from this piece's six-curve library, never a bare linear tween. The six curves (OUT, INOUT, SOFT, smoothstep, smootherstep, monotone cubic) are this skill's own set and sit outside the house 21-curve library, so flag them wherever they are used in a build that follows the 21-curve rule.
- **The end:** no fade, no dim, no dark end. The logo and field stay bright to the last frame.
- **Arabic:** text animates per word, never per letter. Per-letter movement is Latin-only.
- **Audio:** nothing loud; sound effects stay clearly audible under the music.

## 1. What it builds

One square spot, eight beats, one continuous flow:

1. A word arrives letter by letter on a white field with a blue glow along the bottom edge.
2. Eight product cards fly in from outside the frame and settle into a ring around a wordmark, then orbit it.
3. A second word wipes in beside the wordmark so the lockup reads as one line.
4. The cards burst out of frame. The two words travel toward each other and collide at the exact centre.
5. They melt into one black mass, the mass rounds off and contracts into a small dot.
6. The dot morphs into a dark card. The card is the next scene, not a new element.
7. The card lives: counters run, rings draw, the card widens, then reshapes into a music card that tilts in perspective, then collapses.
8. The card clears, a blue line reveals itself, and a pixel mosaic assembles the logo.

The structure is one object changing shape. That is why it holds attention without cuts: the viewer follows one thing, not eight shots.

## 2. Hand-off rules

1. Give the agent the brief: product, length, frame shape, mood, and what the brand's real colours, font, copy and music are.
2. Say which beats you keep and which you drop. "Keep the collision and the dot-to-card morph, drop the card ring, keep the pixel logo" is enough.
3. Ask for one still frame per beat before the full render. Fix the look while it is cheap.
4. **Re-derive the timings.** Do not copy 12.633 s. A 30 s piece, a vertical frame or a slower brand needs its own contact frame, morph windows and holds — measured, then checked on decoded frames.
5. Keep every beat's duration tied to its sound. If the merge runs 14 frames instead of 13, the collapse ticks and the glide move with it; otherwise picture and track drift and the piece feels dubbed.
6. Sound follows the picture: each cue sits on the frame of its event, not on a music grid.

The agent should arrive at the same feel with new content, not at a copy of the original.

## 3. The eight beats

| Time (s) | Frames | Beat |
|---|---|---|
| 0.00–1.30 | 0–77 | Headline rises letter by letter on a white field with a blue bottom glow |
| 0.70–2.80 | 42–168 | Eight cards fly in, form a ring, orbit; wordmark + second word lock up |
| 2.80–3.20 | 168–192 | Cards burst out, both words travel, collide at centre |
| 3.20–3.53 | 192–212 | Melt to one black mass, round off, contract to the dot, dot starts becoming the card |
| 3.50–6.50 | 210–390 | Activity card: counters, three progress rings, particle burst, widen, colour blobs |
| 6.20–9.90 | 372–594 | Card reshapes into a music card, content enters, perspective tilt, collapse, background goes dark |
| 9.95–11.17 | 597–670 | Blue line reveal |
| 11.20–12.63 | 672–757 | Pixel mosaic builds the logo |

Beats overlap on purpose. The card starts growing out of the dot while the dot is still on screen; the music card's content starts entering while the reshape is still running. Overlap is what makes it read as one object rather than a sequence of cuts. One idea per beat — a beat doing two things reads as two beats and the piece loses its pulse.

## 4. Output spec and the render loop

| Item | Value |
|---|---|
| Frame, rate | 1080×1080, 60 fps constant, 758 frames, 12.633 s |
| Video | H.264 High, yuv420p, x264 `-crf 14 -preset medium`, bframes 3, b_pyramid 2, ref 3, keyint 250, closed GOP |
| Audio | AAC stereo 48 kHz, `-b:a 192k`, peak under -1.0 dBFS |
| Container | mp4 with `+faststart` |
| Supersample | draw at 2160×2160, downsample to 1080 with Lanczos |

At 60 fps with hairline strokes and 1 px card edges, drawing at final size gives crawling edges on every slow move. Supersampling by 2 costs render time and nothing else.

**Timeline as data, not as code.** Drive the piece from one paused timeline. For each frame call `tl.seek(i/60, false)` and dump every animated value to a JSON row; the renderer reads row `i` and never evaluates an easing itself. Every parameter is then inspectable per frame, and the drawing code has no timing logic, so a beat can be retimed without touching geometry.

**Easing library.** This piece uses its own six curves and never improvises another. They sit outside the house 21-curve library, so flag them wherever they are used in a build that follows the 21-curve rule:

| Name | Definition | Use |
|---|---|---|
| OUT | `bez(.16, 1, .3, 1)` | entrances, wipes, exits from rest |
| INOUT | `bez(.65, 0, .35, 1)` | reshaping, camera, slow-starting exits |
| SOFT | `bez(.22, 1, .36, 1)` | small settles |
| smoothstep | `t²(3-2t)` | morph progress, thresholds |
| smootherstep | `t³(t(6t-15)+10)` | wash and mask transitions |
| monotone cubic | through measured points | any ease copied from a reference |

Failure modes: 30 fps (slow moves step), a hard-coded easing per element (drifts between scenes), drawing at 1080 (edge crawl).

## 5. The look

**Palette** (one accent per card, on near-black or white; no candy colours, no coloured shadows):

| Use | RGB / hex |
|---|---|
| Page | 247,247,247 / #F7F7F7 |
| Bottom glow | 96,170,250 / #60AAFA |
| Ink | about #0A0A0D |
| Accent red (dot) | 253,43,69 / #FD2B45 |
| Accent red (particles/glow) | #FF2E47 |
| Dark card top / bottom | #2B2B30 / #161618 |
| Ring red / green / blue | #FF5C4D / #7AE047 / #40A6FF |
| Blue line | #0A85FF |
| Logo final | #F5F5F7 |
| Mosaic | #233CFF / #00E1FF / #7846FF / #00AAFF |

**Type.** Measure every word glyph by glyph including tracking; a font-wide width estimate is 2–4% off and that breaks a centred lockup.

| Element | Size (1080 units) | Weight | Tracking |
|---|---|---|---|
| Hero word | 112 | Bold | -1.1 px/glyph |
| Wordmark in the ring | 70 | Bold | 0.14 × size |
| Wordmark in the end logo | 96 | Bold | 0.14 × size |
| Blue line | fitted to 737 px wide | Bold | -0.01 × size |
| Card titles | 34–38 | Bold | 0 |
| Card numbers | 0.12 × card height | Bold | -0.5 |

**Lockup maths.** `G = wordmarkWidth + 34 + secondWordWidth`; wordmark centre x = `540 - G/2 + wordmarkWidth/2`; second word left = `540 - G/2 + wordmarkWidth + 34`; row centre y = 534. The 34-unit gap is the only spacing value; everything else is measured text width.

## 6. The core morph chain (the part that must be exact)

### 6.1 Word merge (metaball fusion in a signed distance field)

Rasterise the union of both words, **fill the letter counters**, build a signed distance field (inside positive):

```python
sdf = ndi.distance_transform_edt(~b) - ndi.distance_transform_edt(b)
```

Then inflate and smooth the field over the fusion window (4 frames in the original):

```python
u  = (f - 185) / 4
d  = 3.0 + 17.0 * u**1.6        # dilation px
sg = 1.5 + 19.0 * u**1.5        # gaussian smoothing of the field
F  = gaussian_filter(sdf - d, sg, mode="nearest")
mask = clip(0.5 - F, 0, 1)      # 1 px anti-aliased edge
```

Blend the field into the next shape with per-frame weights (0.12, 0.40, 0.70, 0.92) so the mass does not jump when fusion ends. Frame 186: letters rounded and thickened but readable, gaps closing. 187: one mass with a wavy outline. 188: bumps mostly gone. 189: smooth wide oval.

Failures: ramping blur over live glyphs (ghost of the old words), a one-frame swap to the capsule (pop), two frames of fusion (still a pop), filling holes after building the field (dark specks).

### 6.2 Capsule to circle (superellipse, not naive scaling)

Naive width/height interpolation passes through a lens, and a lens has two points — the tell that a shape was stretched rather than grown. Use a superellipse whose exponent falls to 2:

```python
def sup_sd(cx, cy, a, b, n):
    X = abs(gx - cx) + 1e-6; Y = abs(gy - cy) + 1e-6
    r = ((X/a)**n + (Y/b)**n) ** (1/n)
    dX = r**(1-n) * X**(n-1) / a**n
    dY = r**(1-n) * Y**(n-1) / b**n
    return (r - 1) / (hypot(dX, dY) + 1e-9)

CAPA, CAPB = 425.0, 57.0
Req2 = sqrt(4 * CAPA * CAPB * 0.93 / pi)   # equal-area circle radius, about 169
q  = smoothstep((f - 187) / 5)
a  = exp(log(CAPA) * (1 - q) + log(Req2) * q)
b  = exp(log(CAPB) * (1 - q) + log(Req2) * q)
n  = 2.0 + 2.5 * (1 - q) ** 2               # 4.5 -> 2.0
cx = 547.0 * (1 - q) + 539.5 * q
cy = 543.5 * (1 - q) + 539.5 * q
```

Interpolate the axes in log space: linear interpolation on a 425→169 range crawls through the ugly middle. Failures: a lens/spindle, a rounded square at the end (exponent never reaching 2), a seam from blending two fields with mismatched distance scales.

### 6.3 Isotropic contraction to a dot

```python
u = (f - 192) / 6
R = exp(log(Req2) * (1 - smoothstep(u)) + log(22.0) * smoothstep(u))
a = b = R; n = 2.0
```

Both axes equal, centre fixed. Smoothstep on the **log** radius: starts slow, moves, settles. A linear ramp arrives with velocity and stops dead. 6 frames, 169 → 22 px radius.

### 6.4 Colour and glow handoff

Hold pure black until the silhouette is a circle, then turn red over one frame (`k = smoothstep((p - 0.88)/0.12)`, `p = (f-185)/13`): first red at frame 197 (about 3% of the dot area, dark red), full red at 198. The glow rises over 196–198 (`smoothstep((p-0.78)/0.22)`) and is sampled from an existing frame of the finished dot rather than rebuilt, so its falloff matches. Dot: 44 px diameter.

Colour before the shape is finished reads as a colour fade, which is the exact thing to avoid. A dot that bounces is wrong; this piece is built on settles, not springs.

### 6.5 Dot to card

```python
N = 10; u = (f - 202) / N
size = hermite(u, 44.0, 346.0, 0.0, 36.0 * N)      # slope 0 -> 36 px/frame
prog = (size - 44) / (346 - 44)
q    = smoothstep(prog / 0.55)
r    = min(size/2 * (1 - q) + (64/346) * size * q, size/2)
dx   = abs(xx - 539.5) - (size/2 - r)
dy   = abs(yy - 539.5) - (size/2 - r)
sd   = hypot(max(dx,0), max(dy,0)) + min(max(dx,dy), 0) - r
mask = clip(0.5 - sd, 0, 1)

a_art = smoothstep((prog - 0.65) / (0.874 - 0.65))
base  = RED * (1 - smoothstep((prog - 0.40) / 0.40)) + DARK * smoothstep((prog - 0.40) / 0.40)
fill  = base * (1 - a_art) + CARD_ART * a_art
```

10 frames (202–211), 44 → 346 px, mask sizes 44, 49, 64, 87, 116, 150, 188, 228, 269, 308, then 346. Corner radius goes fully round → 0.185 of the size. Artwork stays at final scale and position inside the mask and fades in late; if it scales with the mask, the eye reads a zoom into a picture.

**The matched end slope matters most:** the Hermite ends at the same 36 px/frame the master timeline continues at, so there is no hesitation at the handover. Failures: magnified artwork (a zoom), a colour crossfade with no silhouette change, artwork in the first frames, a grey placeholder that turns dark later.

## 7. The other techniques, in order

Full parameters and failure modes for each are in `references/samsung-techniques-full.md`. Values below are the ones that shipped.

1. **Bottom glow field.** Blue gradient from the bottom edge, alpha 1.00→0 by 520 px, horizontal falloff `1 - 0.28*((x-0.5)*2)²`, breath `1 + 0.035*br` over 2.8 s. Render at quarter resolution. One directional light at an edge — never a vignette or radial spot behind type.
2. **Baseline-rise letter reveal.** 37 ms stagger, 130 ms rise `power2.out`, offset 0.36 × font size below rest, colour grey 0.60/55% → ink/100%. A mask wipe reads as a transition effect, not type. **Latin-only:** this staggers individual glyphs; on Arabic or any joined script animate the whole word instead, because per-letter movement breaks letter joining.
3. **Card constellation fly-in.** Start at 2.6× the final offset from centre, `power4.out` over 1.05 s, scale 0.92→1.00, 2-frame stagger, non-spatial entrance order (3,0,4,1,5,2,6,7). Card 0.215 of frame, radius 0.21 of card, very wide low-opacity shadow. Cards arriving at final size with a fade look placed, not thrown.
4. **Ring orbit with camera push.** Orbit 105° over 2.1 s `sine.inOut`; camera `1 + 1.05*cam` over 1.3 s `power3.inOut`; radius 379; 8 slots at 45°; keep 45 px clear of the border; cards stay upright (a self-rotating ring reads as a turntable).
5. **Wordmark lockup and soft-edge wipe.** Wordmark `expo.out` 0.6 s from scale 0.90; lockup shift `power2.inOut` 0.65 s; second word masked by a 110 px linear gradient at its leading edge. A hard-edge wipe shows a travelling bar; both words arriving at once loses the brand beat.
6. **Radial burst exit.** `cam += 4*cam2` over 0.14 s `power3.in`, so every card leaves radially. Never a fade. Check the melt's first frame: no card edge inside the frame.
7. **Two-body collision.** Both words travel 12 frames and their inner edges meet at x = 540 on the **same** frame (frame 185). Ease `u^2.6`, accelerating into the hit. Distances differ (+29 px, -197 px) because the words rest at different distances; what matches is the contact frame, duration and curve. Verify ink edges on decoded frames, not in the timeline.
8. **Counter run.** Monotone cubic through measured points `(-.05,0)(0,.044)(.1,.186)(.2,.436)(.3,.627)(.4,.745)(.5,.828)(.6,.887)(.7,.926)(.8,.956)(.9,.975)(1.0,.99)(1.1,1)`, 1.15 s. Linear counts look mechanical; a stock ease-out crawls.
9. **Progress rings and particle burst.** Radii 1.00/0.74/0.48 × R, `R = 0.16 × card height`, stroke 0.22 R, track 22%, arcs from -90°, progress 0.73/0.67/0.70. Particles: 130, 70–520 px/s, 1.6–5.2 px, life 0.3–0.85 s, distance `sp(1-e^{-5s})/5`. Linear-velocity particles read as dust.
10. **Card widen.** 0.4 s `expo.out` to 842×367, 48 bars per column, six blurred colour blobs (3 green, 3 blue) drifting behind. Clear old content first, then widen, then bring content in — never both in one move.
11. **Card reshape.** Change height/width/corner radius (0.4 s `power2.out`, 367→883 tall); clear content 0.22 s before. Cross-fading two card sprites makes the edge jump.
12. **Staggered content entrance.** 70–90 ms offsets, each element 0.5–0.6 s `power3.out`, whole entrance inside 0.7 s.
13. **Perspective tilt.** One tilt, one settle: rotateZ 0→6→-36→0, rotateY 0→-14→0, rotateX 0→8→0, perspective 3200, `expo.out` 0.6 s. Below ~2000 the edges splay. No second wobble.
14. **Collapse and dark wash.** 0.38 s `power3.inOut`, 520→378 px. Wash through measured points to 15/255; ramp it, never switch it (a one-frame vanish of surrounding cards was caught on a frame check).
15. **Blue line reveal.** Glyphs rise 0.16 × size; glow = gaussian blur 26 on the text alpha at 55% opacity, #0066FF; line fitted to 737 px. A blurred full-opacity copy reads as a drop shadow.
16. **Pixel mosaic logo.** 14 px blocks, per-block random threshold, palette colours blending to #F5F5F7, `u*2.3 - 0.1` threshold, blocks all filled from u = 0.75. Scan-order reveal reads as a printer.
17. **Tonal sound only.** Sine/partial stacks with fast decays, no noise whooshes (filtered noise moving across the field reads as suction). Music duck 2 dB, not 5. Peak under -1.0 dBFS. Effects stay clearly audible under the music, and nothing is loud. These bans belong to this piece's tonal style. The SaaS promo skill uses synthesised whooshes and risers by design, and the two cue vocabularies are not mixed inside one video.
18. **Locked-master editing.** Composite one changed beat over the approved file: copy clean packets for the head, render only the window, encode the segment with identical x264 settings, join with the mp4 concat demuxer, mux original audio by copy, then prove with `framemd5` that only the window differs. Never raw-concatenate H.264 pieces.

## 8. Checks that catch a bad frame

Run these on frames decoded from the encoded file. A render graph, a diff number or an intention is not evidence.

| Check | Pass condition |
|---|---|
| Spec | 1080×1080, 60 fps, 758 frames, 12.633 s, H.264 High, AAC stereo |
| Identity | framemd5 differs only inside the edit window; audio md5 equal |
| Both words move | leftmost dark column of word one and rightmost of word two change every frame of the travel |
| Contact | both inner edges at x = 540 on the same frame |
| Shape | every merge frame is one connected shape; every pixel row crosses it in one run (no concavity) |
| Colour | pure black through the last circle frame; red only in the last two |
| Pops | no frame-to-frame mean change above ~2× its neighbours; no unchanged run longer than 3 frames |
| Cards | every card complete, ≥45 px from the border, ring circular |
| Audio | peak under -1.0 dBFS, no clipping, length equals video |

The mean-change series through the merge beat was 5.03, 5.91, 3.50, 4.63, 7.89, 8.10, 6.04, 2.51: the two larger steps are the capsule-to-circle frames, where the shape genuinely changes more per frame. Nothing spikes.

## 9. Parameter sheet

The full one-value-per-row table is the last section of `references/samsung-techniques-full.md`. Treat every row as a knob, not a law: the table in the reference's section 2 maps each effect to the row to touch.
