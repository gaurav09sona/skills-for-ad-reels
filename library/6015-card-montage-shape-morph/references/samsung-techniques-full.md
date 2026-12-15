---
name: card-montage-shape-morph
description: Make a 10 to 15 second square brand montage in the widget-commercial idiom, the way the Samsung "Widgets" piece does it. Letters rise on a breathing blue glow, eight widget cards fly in and orbit, two words collide and melt into a red dot through a real signed-distance shape morph, the dot morphs into a card, card scenes run counters and a perspective tilt, a pixel mosaic builds the logo, and a designed tonal soundtrack carries it. Use when a piece needs real shape morphs and cards rather than crossfades, pops and zooms.
---

# Card montage with shape morphs

A complete technique record for a 12.6 second square brand montage. Every number here is a value that rendered the finished piece, then was checked on frames decoded from the encoded file. Frame numbers are at 60 fps, so time in seconds is frame / 60. Anything set by eye rather than measured is marked approximate.

The two techniques the piece is built around are the word merge and the dot to card morph. Both are the same idea: define the shape as a signed distance field, then move the field parameters over time so the silhouette itself changes. Nothing is crossfaded, scaled up, or popped in.

---

## 1. What this skill builds

One square spot, eight beats, one continuous flow:

1. A word arrives letter by letter on a white field with a blue glow along the bottom edge.
2. Eight product cards fly in from outside the frame and settle into a ring around a wordmark, then orbit it.
3. A second word wipes in beside the wordmark, so the lockup reads as one line.
4. The cards burst out of frame. The two words travel toward each other and collide at the exact centre.
5. They melt into one black mass, the mass rounds off and contracts into a small red dot.
6. The dot morphs into a dark card. The card is the next scene, not a new element.
7. The card lives: counters run, rings draw, the card widens, then reshapes into a music card that tilts in perspective, then collapses.
8. The card clears, a blue line reveals itself, and a pixel mosaic assembles the logo.

The structure is a single object changing shape across the whole piece. That is why it holds attention without cuts: the viewer is following one thing, not eight shots.

---

## 2. Every value here is a starting point

Nothing in this file is a law. Every number is the value that happened to work for one 12.6 second piece, and all of them can move. Change the type size and the lockup re-centres itself, because the lockup is measured from the words and not from a fixed width. Stretch a morph from 10 frames to 16 and it gets softer, not broken. Change the red and the dot, the particles and the glow re-tone together, because they all read from one value.

What does break is a mismatch between values: a 3 frame morph sitting next to a 12 frame one, a sound cue landing four frames after its picture, a card arriving before the beat it belongs to. The numbers are free. The relationships between them are the craft.

### Handing this file to an agent

1. Give the agent this file and say what you are making: the product, the length, the frame shape, the mood.
2. Say which beats you keep and which you drop. "Keep the collision and the dot to card morph, drop the card ring, keep the pixel logo" is enough to start.
3. Give it what it cannot invent: your colours, your font, your music, your copy.
4. Ask for one still frame per beat before it renders the whole piece. Fix the look while it is cheap.

An agent working from this file should arrive at the same feel with your content. It should not arrive at a copy of this piece.

### Which value to touch

| You want to change | Touch this |
|---|---|
| Beat lengths and the overall rhythm | the master timeline (section 4) and the beat table (section 3) |
| How soft or how fast a morph is | that morph's frame window, then its field thickness range |
| How much the shapes inflate before they fuse | fusion dilation 3 to 20 px, blur 1.5 to 20.5 px |
| The width of the shape that becomes the circle | capsule half extents 425 x 57 |
| How the mass gathers into the dot | the contraction curve and its 6 frames |
| Card size and corner radius | 0.215 of the frame, radius 0.21 of the card |
| Glow strength and colour | the alpha table, the 3.5 percent breath, the glow hex |
| Type size and tracking | the type table in section 5 |
| How hard the camera pushes | the `1 + 1.05 x cam` multiplier |
| Counter speed | the 1.15 s window and the curve points |
| Tilt angle | the rotateX, rotateY, rotateZ peaks and the perspective distance |
| Particle count and energy | 130 particles, 70 to 520 px/s, 0.3 to 0.85 s life |
| Sound levels | music RMS target, mix gain, duck depth, effects peaks |

### What stays fixed if you want the same feel

- The order of the beats: light, cards, lockup, collision, morph, card scenes, line, logo.
- One idea per beat. A beat doing two things reads as two beats and the piece loses its pulse.
- A shape morph instead of a crossfade, every time two forms have to become each other.
- Sound following the picture: each cue sits on the frame of its event, not on a grid.

### The rule for the agent

Re-derive the timings for the new piece. Do not copy these. These frames fit 12.633 seconds at 60 fps. A 30 second piece, a vertical frame or a slower brand needs its own contact frame, its own morph window, its own holds, all measured and then checked on decoded frames. And keep every beat's duration tied to its sound: if the merge runs 14 frames instead of 13, the collapse ticks and the glide move with it. Otherwise the picture and the track drift apart and the piece feels dubbed.

---

## 3. The eight beats

| Time (s) | Frames | Beat |
|---|---|---|
| 0.00 to 1.30 | 0 to 77 | "Introducing" rises letter by letter on a white field with a blue bottom glow |
| 0.70 to 2.80 | 42 to 168 | Eight cards fly in, form a ring, orbit; wordmark and "Widgets" lockup appears |
| 2.80 to 3.20 | 168 to 192 | Cards burst out of frame, both words travel, collide at centre |
| 3.20 to 3.53 | 192 to 212 | Melt to one black mass, round off, contract to the red dot, dot starts becoming the card |
| 3.50 to 6.50 | 210 to 390 | Activity card: counters, three progress rings, particle burst, widen, colour blobs |
| 6.20 to 9.90 | 372 to 594 | Card reshapes into a music card, content enters, perspective tilt, collapse, background goes dark |
| 9.95 to 11.17 | 597 to 670 | Blue line reveal |
| 11.20 to 12.63 | 672 to 757 | Pixel mosaic builds the logo |

Beats overlap on purpose. The card starts growing out of the dot at 3.37 while the dot is still on screen at 3.35, and the music card's content starts entering at 6.74 while the reshape that creates the card is still running to 6.98. Overlap is what makes it read as one object rather than a sequence of cuts.

---

## 4. Output spec and the render loop

| Item | Value |
|---|---|
| Frame | 1080 x 1080 |
| Rate | 60 fps constant, 758 frames, 12.633 s |
| Video | H.264 High, yuv420p, x264 `-crf 14 -preset medium`, bframes 3, b_pyramid 2, ref 3, keyint 250, closed GOP |
| Audio | AAC stereo, 48 kHz, `-b:a 192k`, peak under -1.0 dBFS |
| Container | mp4 with `+faststart` |

Draw every frame at 2160 x 2160 and downsample to 1080 with Lanczos. At 60 fps with hairline strokes and 1 px card edges, drawing at final size gives you crawling edges on every slow move. Supersampling by 2 costs nothing but render time and removes the whole class of problem.

**Timeline as data, not as code.** Drive the whole piece from one paused GSAP timeline in Node. For each frame, `tl.seek(i/60, false)` and dump every animated value to a JSON row. The renderer then reads row `i` and never evaluates an easing itself. Two things follow: every parameter is inspectable as a number per frame, and the drawing code has no timing logic in it, so you can retime a beat without touching geometry.

```js
const tl = gsap.timeline({paused: true});
tl.to(s, {wipe: 1, duration: .34, ease: "expo.out"}, .04)
  .to(s, {by: 567, duration: .46, ease: "sine.out"}, .04)
  ...
for (let i = 0; i < 758; i++) { tl.seek(i/60, false); out.push({...s}); }
```

**Renderer.** Python with pycairo on a 2160 canvas, Pillow and NumPy for sprites and masks, SciPy `ndimage` for distance fields, and ffmpeg fed raw BGRA on stdin:

```python
base = ["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","bgra",
        "-s","2160x2160","-r","60","-i","-"]
enc  = ["-vf","scale=1080:1080:flags=lanczos","-c:v","libx264","-crf","14",
        "-preset","medium","-pix_fmt","yuv420p","-movflags","+faststart"]
```

**Easing library.** Pick six curves and never improvise another one.

| Name | Definition | Used for |
|---|---|---|
| OUT | `bez(.16, 1, .3, 1)` | entrances, wipes, exits from a rest position |
| INOUT | `bez(.65, 0, .35, 1)` | reshaping, camera, exits that need to start slow |
| SOFT | `bez(.22, 1, .36, 1)` | small settles |
| smoothstep | `t*t*(3-2*t)` | morph progress, thresholds |
| smootherstep | `t*t*t*(t*(6*t-15)+10)` | wash and mask transitions |
| monotone cubic | through measured points | any ease copied from a reference |

In the drawing code these are evaluated with a small bezier solver so the renderer can use the same curve names as the timeline.

**Failure modes.** 30 fps (motion looks stepped on slow moves), a hard-coded easing per element (drifts between scenes), and drawing at 1080 (edge crawl on every stroke).

---

## 5. The look

### Palette

| Use | RGB | Hex |
|---|---|---|
| Page | 247, 247, 247 | #F7F7F7 |
| Bottom glow | 96, 170, 250 | #60AAFA |
| Wordmark ink | 0.04, 0.04, 0.05 | about #0A0A0D |
| Second word ink | 0.03, 0.03, 0.035 | about #080809 |
| Red dot | 253, 43, 69 | #FD2B45 |
| Red for particles and glow | 1.0, 0.18, 0.28 | #FF2E47 |
| Dark card top | 0.17, 0.17, 0.19 | #2B2B30 |
| Dark card bottom | 0.085, 0.085, 0.095 | #161618 |
| Ring red / green / blue | 1.0,0.36,0.30 / 0.48,0.88,0.28 / 0.25,0.65,1.0 | #FF5C4D #7AE047 #40A6FF |
| Blue line | 0.04, 0.52, 1.0 | #0A85FF |
| Logo final | 0.96, 0.96, 0.97 | #F5F5F7 |
| Mosaic | 35,60,255 / 0,225,255 / 120,70,255 / 0,170,255 | #233CFF #00E1FF #7846FF #00AAFF |

One accent per card, on a near black or white surface. No candy colours, no coloured shadows, no navy blobs behind the wordmark.

### Type

Inter, and measure every word glyph by glyph with its tracking included. A font-wide width estimate is off by 2 to 4 percent and that is enough to break a centred lockup.

| Element | Size (1080 units) | Weight | Tracking |
|---|---|---|---|
| "Introducing" | 112 | Bold | -1.1 px per glyph |
| "Widgets" | 112 | Bold | -1.1 px per glyph |
| Wordmark in the ring | 70 | Bold | 0.14 x size (9.8 px) |
| Wordmark in the end logo | 96 | Bold | 0.14 x size |
| Blue line | fitted to 737 px wide | Bold | -0.01 x size |
| Card titles | 34 to 38 | Bold | 0 |
| Card numbers | 0.12 x card height | Bold | -0.5 |

### Lockup maths

```
G   = wordmarkWidth + 34 + secondWordWidth
wordmark centre x = 540 - G/2 + wordmarkWidth/2
second word left  = 540 - G/2 + wordmarkWidth + 34
text row centre y = 534
```

The gap of 34 units is the only spacing value in the lockup. Everything else is measured text width, so the pair stays optically centred whatever the words are.

---

## 6. Techniques

Each entry: what it is, why it works, how to build it, the values, the failure mode that makes the naive version look cheap, and a closing line naming the values to change for your own piece.

### 01. Bottom glow field with a slow breath

**What it is.** A soft blue gradient rising from the bottom edge of a white frame, brightest at the edge and gone by 520 units up, with a very slow brightness breath.

**Why it works.** A flat white field makes type look pasted on. A single directional light source low in the frame gives the type something to sit in, and because it is at the edge the centre stays clean for the type.

**How to build it.** Render the field at 270 x 270 and scale it up bilinear. Alpha by distance from the bottom edge:

| Distance (px) | 0 | 10 | 90 | 180 | 270 | 360 | 450 | 520 |
|---|---|---|---|---|---|---|---|---|
| Alpha | 1.00 | 0.97 | 0.80 | 0.55 | 0.25 | 0.12 | 0.03 | 0 |

Horizontal falloff `1 - 0.28 * ((x - 0.5) * 2)^2`. Colour mixes #F7F7F7 to #60AAFA. The breath is `1 + 0.035 * br` where `br` runs 0 to 1 over 1.4 s `sine.inOut`, yoyo once. The whole field fades out with `gl` 1 to 0 over 0.45 s `power2.inOut` from 1.6 s, because the card ring needs a clean field behind it.

**Values.** Breath amplitude 3.5 percent, period 2.8 s. Render at a quarter resolution; the field has no detail, so upscaling costs nothing.

**Failure mode.** A vignette or a radial spot behind the type. It reads as a template. Keep the light at one edge and keep it directional.

**What to change.** The alpha table, the 3.5 percent breath and the glow hex. Keep the light at one edge.

### 02. Baseline-rise letter reveal

**What it is.** Each glyph of a word rises from below the baseline into place, staggered, masked at the baseline so it appears to come out of the line.

**Why it works.** A rise from behind a mask reads as type being set, and the stagger makes the eye travel along the word. A whole-word fade or a left-to-right wipe reads as a slide transition instead, which is a different, cheaper idea.

**How to build it.** Clip each glyph to a horizontal band at the baseline, offset it downward, and tween it up. Colour goes from grey 0.60 at 55 percent opacity to near black at full opacity as it lands, so the letter arrives rather than just moving.

| Parameter | Value |
|---|---|
| Letter start | 0.02 + k x 0.037 s (37 ms stagger) |
| Rise | 0.13 s, `power2.out` |
| Offset | 0.36 x font size below rest |
| Word complete | about 0.50 s |
| Word scale | 1.04 to 1.00 over 0.5 s `power2.out` from 0.30 s |
| Fade out | 1 to 0 over 0.25 s `power1.in` from 1.00 s |
| Baseline path | 640, 628, 616, 598, 585, 567, 537, 448, 344, 215, 60, -120 at t = 0 to 1.1 s, interpolated as a Catmull-Rom through those points |

The baseline path is what makes the word feel like it is being lifted out of frame rather than sliding. It starts almost flat, then accelerates upward after 0.6 s, then the word is gone by 1.12 s.

**Values.** 37 ms stagger over 11 glyphs, 130 ms rise. Below 20 ms the stagger disappears; above 50 ms the word stops reading as one word.

**Failure mode.** A mask wipe left to right. It was the first attempt and it was rejected on sight: it reads as a reveal effect, not as type.

**Arabic guard (house addition, not part of the original Samsung measurements).** This is Latin-only. Staggering individual glyphs breaks the joining of Arabic or any connected script; for Arabic, animate the whole word at once (or stretch it with kashida) and never move the letters separately.

**What to change.** The 37 ms stagger, the 130 ms rise, the font and the copy. Keep the rise from behind a mask.

### 03. Card constellation fly-in

**What it is.** Eight cards enter from outside the frame, all heading for their own place in a ring, staggered by two frames each.

**Why it works.** The cards arrive from beyond the edge, so the frame feels like a window onto a larger field. The two-frame stagger is just enough for the eye to see eight separate objects landing without the entrance becoming a list.

**How to build it.** For each card: start at 2.6 times its final offset from the frame centre, tween to the final offset, scale 0.92 to 1.00 with the move.

| Parameter | Value |
|---|---|
| Start per card | 0.70 + rank x 2/60 s |
| Tween | 1.05 s, `power4.out` |
| Start position | 2.6 x final offset from centre |
| Scale | 0.92 to 1.00 |
| Drift after landing | sin and cos of about 1.4 px and 1.2 px, fading in over 0.6 s |

Cards are drawn once into 880 x 880 sprites with corner radius 0.21 x 880 and a very wide, very low opacity shadow (11 percent alpha, blur 0.075 x card size, offset 0.05 x card size down). Sprite reuse keeps the render fast and the shadow consistent.

Entrance order (rank to card): 3, 0, 4, 1, 5, 2, 6, 7. It is deliberately not spatial order, so the ring fills in from both sides instead of sweeping.

**Values.** Card size 0.215 of the frame (232 px). Ring positions, as fractions of the frame:

| Card | x | y |
|---|---|---|
| Battery | 0.160 | 0.415 |
| Calendar | 0.315 | 0.200 |
| Clock | 0.585 | 0.155 |
| Contact | 0.800 | 0.315 |
| Energy | 0.200 | 0.680 |
| Vitals | 0.415 | 0.840 |
| Walk | 0.685 | 0.800 |
| Weather | 0.840 | 0.585 |

**Failure mode.** Cards that arrive at their final size and position with a fade. They look placed, not thrown. The 2.6x overshoot and the 8 percent scale are what sell the arrival.

**What to change.** The card size 0.215, the 2.6x start offset, the two frame stagger and the number of cards. Keep them arriving from outside the frame.

### 04. Ring orbit with a camera push

**What it is.** The eight cards rotate 105 degrees around the words over 2.1 s while the whole group scales up 5 percent about the frame centre.

**Why it works.** A static ring is a layout. A slow orbit with a matching push is a camera move, and it gives the words time to arrive without the frame going still. The cards themselves stay upright, so the ring reads as a ring and not as a spinning plate.

**How to build it.** Orbit: `ro` 0 to 105 degrees over 2.1 s `sine.inOut` from 0.70 s, rotating positions around the centre only. Camera: `cam` 0 to 1 over 1.3 s `power3.inOut` from 1.50 s, applied as `1 + 1.05 * cam` to positions about the centre and to card size.

| Parameter | Value |
|---|---|
| Orbit | 105 degrees, 2.1 s, `sine.inOut`, from 0.70 s |
| Camera | `1 + 1.05 x cam`, 1.3 s `power3.inOut`, from 1.50 s |
| Ring radius | 379 units |
| Card size | 231 to 232 px |
| Spacing | 45 degrees, 8 cards |
| Minimum card to frame border | 45 px |

**Values.** 105 degrees over 2.1 s is about 0.83 degrees per frame, which at a 379 radius is roughly 5.5 px of travel per frame at the card's position. Slow enough to read as drift, fast enough not to look frozen.

**Failure modes.** Cards that self-rotate with the ring (the content spins, which looks like a turntable). Cards that clip the frame edge (see 06 for the exit, and keep the 45 px margin at every frame). Contracting the ring into rows or a grid to make room for the words (it stops being a ring).

**What to change.** Radius 379, the 105 degree orbit, the 1.05 camera push. Keep the cards upright and 45 px clear of the border.

### 05. Wordmark lockup and soft-edge wipe

**What it is.** The brand word appears first, centred and slightly small, then shifts left as the second word wipes in beside it, with a soft 110 px leading edge.

**Why it works.** The wordmark settles before the second word arrives, so the brand registers. The soft edge is the difference between type being revealed and type being wiped with a hard bar.

**How to build it.** Wordmark: `pa` 0 to 1 over 0.6 s `expo.out` from 1.12 s, scale 0.90 to 1.00. Lockup shift: `sh` 0 to 1 over 0.65 s `power2.inOut` from 1.70 s, moving the wordmark from centred to its lockup position. Second word: `wp` 0 to 1 over 0.6 s `expo.out` from 2.10 s, masked by a linear gradient 110 px wide at the leading edge, alpha 0 to 1.

**Values.** Soft edge 110 px (about 10 percent of the frame). Wordmark 70 units, tracking 9.8 px. Gap 34 units.

**Failure mode.** A hard-edged wipe, or both words arriving at once. The first makes a visible vertical bar travel across the type; the second loses the brand beat.

**What to change.** 70 units, 9.8 px tracking, the 34 unit gap and the 110 px soft edge. Keep the gap as the only spacing value.

### 06. Radial burst exit

**What it is.** On the collision frame the cards leave by flying outward past the frame edge, all in about 8 frames, never by fading.

**Why it works.** A fade says "these are now irrelevant". A burst says "the frame is being cleared by the event". It also hides the cut into the merge, because the eye is at the centre where the collision is.

**How to build it.** `cam2` 0 to 1 over 0.14 s `power3.in` from 2.80 s, added as `cam += 4 * cam2` to the same camera term as technique 04. Because the camera term scales positions about the centre, adding 4 pushes every card radially outward by 4x its own distance from centre.

**Values.** 0.14 s, power3.in, 4x multiplier. Cards are fully out of frame in 8 frames.

**Failure mode.** Cards still in frame during the first frames of the melt. Check the frame that the melt starts on and confirm no card edge is inside the frame. Intro cards left pinned at the frame edges later in the piece is the same defect, caught one scene too late.

**What to change.** The 0.14 s and the 4x multiplier. Keep it a fly-out, never a fade.

### 07. Two-body collision on a matched ease

**What it is.** Both words travel toward the frame centre and their inner edges meet at exactly x = 540 on the same frame.

**Why it works.** When one word moves and the other sits still, the collision reads as a slide into an obstacle. When both move, the meeting point is a fact of the geometry rather than an animation decision, and the eye accepts it.

**How to build it.** Both words are sprites cut from a frame where each is fully visible, never retyped in a font. Alpha comes from luminance: `alpha = clip((246 - luma) / 246, 0, 1)`, with border columns and rows zeroed.

```python
u = (f - 173) / 12
e = u ** 2.6
sam_x = sam_dx_total * e                        # +29 px
wid_x = wid_start + (wid_end - wid_start) * e   # 141.5 to the contact shift
```

| Parameter | Value |
|---|---|
| Travel window | frames 174 to 185, 12 frames (0.200 s) |
| Ease | `u ** 2.6`, accelerating into the collision |
| Wordmark travel | +29 px (right edge 511 to 540) |
| Second word travel | -197 px (left edge 737 to 540) |
| Contact | frame 185 (3.083 s), both inner edges at x = 540 |

The two distances differ because the words rest at different distances from the centre. What is matched is the contact frame, the duration and the curve, which is what the eye reads as a matched collision. If you need equal distances too, move the resting positions, not the contact point.

**Values.** 12 frames is short enough to feel like an impact and long enough that both moves are visible. Under 8 frames it reads as a snap.

**Failure mode.** Different easing per word, or one word reaching the centre two frames early. Check the ink edges on decoded frames, not in the timeline: measure the leftmost and rightmost dark column per frame.

**What to change.** The 12 frames and the u^2.6 exponent. Keep both words moving and both inner edges meeting on one frame.

### 08. Metaball fusion with a distance field

**What it is.** On contact the two words stop being type. Their letterforms thicken, the gaps close, and within four frames they are one solid mass with a smooth outline.

**Why it works.** This is the difference between a merge and a smear. A blur-and-threshold merge loses shape control: it either keeps letter bumps or dissolves into grey. Working on the signed distance field instead lets you dial exactly how much the shapes inflate and how much the outline smooths, frame by frame.

**How to build it.** Rasterise the union of both words, fill the letter counters, build a signed distance field, then subtract a dilation term and blur the field:

```python
_b = union_mask.astype(bool)
sdf = ndi.distance_transform_edt(~_b) - ndi.distance_transform_edt(_b)  # inside positive
sdf = ndi.binary_fill_holes ... # counters filled before the field is built

u  = (f - 185) / 4
d  = 3.0 + 17.0 * u**1.6      # dilation in px
sg = 1.5 + 19.0 * u**1.5      # gaussian smoothing of the field
F  = gaussian_filter(sdf - d, sg, mode="nearest")
mask = clip(0.5 - F, 0, 1)    # 1 px anti-aliased edge
```

Then blend the field into the oval of technique 09 with per-frame weights, so the mass does not jump when the fusion ends:

| Frame | Blend weight to the oval |
|---|---|
| 186 | 0.12 |
| 187 | 0.40 |
| 188 | 0.70 |
| 189 | 0.92 |

Working region: rows 330 to 750, all columns. Nothing outside it is touched.

**Values.** Dilation 3 to 20 px, smoothing 1.5 to 20.5 px, both ease in (exponents 1.6 and 1.5). Four frames total.

What the four frames should look like: 186 letters rounded and thickened, still readable, gaps closing. 187 gaps closed, one mass with a wavy outline. 188 bumps mostly gone. 189 letterforms gone, a smooth wide oval. Letter bumps in 186 to 188 are wanted, because that is what ink does. Sharp fragments, stray bits, steps and points are not.

**Failure modes.** Ramping the blur out over live glyphs (the glyphs reappear and you get a ghost of the old words). A single-frame swap from the hard capsule to the oval (a visible pop). Two frames of fusion (still a pop). Filling holes after the field is built (you get dark specks inside the mass).

**What to change.** The 4 frames, the 3 to 20 px dilation and the 1.5 to 20.5 px blur. Keep the ramp; never swap shapes in one frame.

### 09. Superellipse capsule to circle

**What it is.** The fused mass, which is a wide capsule, becomes a true circle while keeping rounded ends at every intermediate frame.

**Why it works.** A capsule interpolated to a circle by naive width and height scaling passes through a lens, and a lens has two pointed tips. Points are the tell that a shape was stretched rather than grown. A superellipse with an exponent falling to 2 keeps every intermediate convex and rounded.

**How to build it.**

```python
def sup_sd(cx, cy, a, b, n):
    X = abs(gx - cx) + 1e-6; Y = abs(gy - cy) + 1e-6
    r = ((X/a)**n + (Y/b)**n) ** (1/n)
    dX = r**(1-n) * X**(n-1) / a**n
    dY = r**(1-n) * Y**(n-1) / b**n
    return (r - 1) / (hypot(dX, dY) + 1e-9)     # first order signed distance

CAPA, CAPB = 425.0, 57.0                        # half extents of the capsule
Req2 = sqrt(4 * CAPA * CAPB * 0.93 / pi)        # equal area circle radius, about 169
q  = smoothstep((f - 187) / 5)
a  = exp(log(CAPA) * (1 - q) + log(Req2) * q)   # log space, so area changes evenly
b  = exp(log(CAPB) * (1 - q) + log(Req2) * q)
n  = 2.0 + 2.5 * (1 - q) ** 2                   # exponent falls from 4.5 to 2
cx = 547.0 * (1 - q) + 539.5 * q
cy = 543.5 * (1 - q) + 539.5 * q
```

**Values.** Frames 187 to 192. Exponent 4.5 to 2.0. Half extents 425 x 57 to a radius of about 169. Centre drifts from (547, 543.5) to (539.5, 539.5). By frame 192 the shape is a true circle spanning 371 to 708 on both axes.

Interpolate the axes in log space, not linearly: linear interpolation on a 425 to 169 range spends the middle of the move crawling, and the shape sits in the ugly region too long.

**Failure modes.** A lens or a spindle with two points (naive width and height scaling). A rounded square at the end (exponent not reaching 2). A flat lozenge with a seam (blending two fields without matching their distance scale).

**What to change.** The 425 x 57 capsule and the 5 frames. Keep the axes in log space and the exponent reaching 2.

### 10. Isotropic contraction to a dot

**What it is.** The circle shrinks evenly on both axes down to a 44 px dot, dead centre.

**Why it works.** Even contraction reads as the mass gathering itself. Any difference between the axes introduces a bar or a line stage on the way in, and the eye reads that as a squash.

**How to build it.**

```python
u = (f - 192) / 6
R = exp(log(Req2) * (1 - smoothstep(u)) + log(22.0) * smoothstep(u))
a = b = R; n = 2.0
```

**Values.** Frames 193 to 197, radius about 169 to 22, centre fixed at (539.5, 539.5). Extents on decoded frames: 394 to 685, 440 to 639, 479 to 600, 503 to 576, 514 to 565.

**Failure mode.** A linear radius ramp. It arrives with velocity and then stops dead. Smoothstep on the log radius starts slow, moves, and settles, which is what makes the dot look like it is settling rather than stopping.

**What to change.** The 6 frames and the 22 px end radius. Keep both axes equal.

### 11. Colour and glow handoff

**What it is.** The mass stays pure black until the circle is fully formed, then turns red over one frame, and the dot's glow rises under it.

**Why it works.** Colour arriving before the shape is finished makes the merge read as a colour fade, which is the exact thing to avoid. Holding black until the silhouette is a circle means the colour change lands on a shape the eye already accepts.

**How to build it.**

| Item | Rule |
|---|---|
| Fill | pure black through frame 196 (centre pixel 0,0,0) |
| Red in | `k = smoothstep((p - 0.88) / 0.12)`, `p = (f - 185) / 13` |
| First red | frame 197, about 3 percent of the dot area, dark red 73, 12, 19 |
| Full red | frame 198 |
| Glow | radial gradient lifted from the approved dot, `smoothstep((p - 0.78) / 0.22)`, rising over 196 to 198 |
| Dot | 44 px diameter, #FD2B45 |

The glow gradient is sampled from an existing frame of the finished dot rather than rebuilt, so the dot's falloff matches the rest of the piece exactly.

**Failure modes.** Words fading to dark maroon while they shrink (a colour fade, not a merge). A glow that appears with the dot in one frame (reads as a light switching on). A dot that bounces when it lands (the whole piece is built on settles, not springs).

**What to change.** The 0.88 red threshold and the glow ramp. Keep black until the silhouette is a circle.

### 12. Dot to card silhouette morph

**What it is.** The 44 px dot grows into a rounded rectangle whose corner radius shrinks from fully round to the card's radius, while the card artwork fades in late inside the mask.

**Why it works.** This is the same technique as the word merge, applied to a different pair of shapes, which is why the two beats feel like one language. The artwork staying at final scale and final position is the part that matters most: if it scales up with the mask, the viewer reads a zoom into a picture, and the illusion that the card was always there breaks.

**How to build it.**

```python
N = 10; u = (f - 202) / N
size = hermite(u, 44.0, 346.0, 0.0, 36.0 * N)      # start slope 0, end slope 36 px/frame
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
glow  = dot_alpha * (1 - core) * (1 - smoothstep(prog * 4))
```

| Parameter | Value |
|---|---|
| Window | frames 202 to 211, 10 frames (0.167 s) |
| Size | 44 px to 346 px |
| Mask sizes per frame | 44, 49, 64, 87, 116, 150, 188, 228, 269, 308, then 346 on frame 212 |
| Corner radius | fully round to 64/346 = 0.185 of the size |
| Artwork fade | growth progress 0.65 to 0.874 |
| Red to dark | progress 0.40 to 0.80 |

The cubic Hermite with an end slope of 36 px per frame is the detail that makes the join invisible: the next frame of the master already grows the card at that rate, so the morph arrives at the same velocity it continues at. Without it you get a visible hesitation exactly at the handover.

**Values.** 10 frames, 302 px of growth. Corner ratio 0.185 of the card width.

**Failure modes.** Magnified artwork inside a small mask (a zoom). A colour crossfade from dot to card with no silhouette change (not a morph). Artwork that appears in the first frames (the early frames must be a clean red form with little or no art). A grey placeholder card that turns dark later (the card must be dark and fully drawn from its first frame).

**What to change.** 44 to 346 px, the 10 frames, the 0.185 corner ratio, the art fade window. Keep the matched end slope.

### 13. Counter run on a measured ease

**What it is.** Three numbers count up from zero on the activity card, on a curve copied from the reference piece rather than from a stock ease.

**Why it works.** A linear count looks mechanical. A stock ease-out front-loads the number and then crawls. The measured curve covers 44 percent of its distance in the first fifth of a second and spends the rest of the second closing the last few percent, which is what makes a number look like it is settling into place.

**How to build it.** Build a monotone cubic through measured points and sample it per frame:

```
(t, v): (-.05,0) (0,.044) (.1,.186) (.2,.436) (.3,.627) (.4,.745) (.5,.828)
        (.6,.887) (.7,.926) (.8,.956) (.9,.975) (1.0,.99) (1.1,1)
```

| Parameter | Value |
|---|---|
| Window | 3.55 to 4.70 s, 1.15 s |
| Values | 204 / 280 kcal, 20 / 30 min, 7 / 10 K steps |
| Units | 0.52 x the number size, same colour |

**Values.** 1.15 s is long enough that the count is readable as a count and short enough not to block the next beat.

**Failure mode.** `Math.round` on a smooth curve without a monotone interpolator. The number stutters backwards when the curve has a wobble.

**What to change.** The 1.15 s window, the target numbers and the curve points. Keep the curve monotone.

### 14. Progress rings and particle burst

**What it is.** Three concentric arcs draw on as the counters run, and a short burst of small red particles leaves the card.

**Why it works.** The arcs give the counter a second, spatial reading of the same data, so the card feels like a live instrument rather than a stat block. The particles give the dot's energy somewhere to go.

**How to build it.** Rings: radii 1.00, 0.74, 0.48 x R where R = 0.16 x card height, stroke 0.22 x R with round caps, track at 22 percent alpha, arcs starting at -90 degrees, progress 0.73, 0.67, 0.70. Particles: 130 of them, started between 3.50 and 3.58 s, speed 70 to 520 px/s, size 1.6 to 5.2 px, life 0.3 to 0.85 s, distance `sp * (1 - exp(-5s)) / 5` so they decelerate instead of flying off linearly.

**Values.** Ring stroke 0.22 x radius is thick enough to read at 232 px card size. Particle life under 0.85 s keeps the burst inside the beat.

**Failure mode.** Particles with linear velocity and a constant fade. They read as dust. The exponential distance term plus a short life reads as a puff.

**What to change.** The three radii, their progress and the 130 particles. Keep the 22 percent track.

### 15. Card widen with bar meters and colour blobs

**What it is.** The card stretches into a wide panel, its content switches to three bar-meter columns, and six soft colour blobs drift behind it.

**Why it works.** The widen is the piece's one big layout change inside a card, so it reads as the card breathing rather than as a new card. The blobs give the dark surface colour without a gradient that has to animate.

**How to build it.** `ex` 0 to 1 over 0.4 s `expo.out` from 5.05 s: card 842 x 367, content columns with 48 bars each, labels CALORIES, ACTIVE TIME, STEPS, axis 12 AM, 6 AM, 12 PM, 6 PM. Blobs: `bl` 0 to 1 over 1.5 s `power2.out` from 5.00 s, six blurred ellipses (3 green #AFE437, 3 blue #4B96FF) drifting across the card. Rise: `rise` 0 to 1 over 0.45 s `power2.inOut` from 6.10 s, card centre from y 540 to 410.

**Values.** 842 x 367 is the wide size at 1080 frame width. 48 bars per column is dense enough to read as a chart at any scale.

**Failure mode.** Widening and re-laying-out the content in the same move. Clear the old content first, then widen, then bring the new content in.

**What to change.** 842 x 367, the 48 bars, the six blobs. Keep clearing the old content before the widen.

### 16. Card reshape into a second card

**What it is.** The wide activity card becomes a tall now-playing card by changing height, width and corner radius, with the surface dark and continuous the whole way.

**Why it works.** Same silhouette discipline as the dot to card morph: one object changing shape, nothing appearing or disappearing. The viewer's eye stays on one edge the whole time.

**How to build it.** `mh` 0 to 1 over 0.4 s `power2.out` from 6.58 s. Height 367 to 883, width 842 to 820, corner radius 0.19 x 367 to 74. Old content clears first: `cl` 0 to 1 over 0.14 s at 6.36 s.

**Values.** 0.4 s for a 516 px height change is fast enough to feel like a stretch and slow enough to keep the edge readable. Clearing content 0.22 s before the reshape starts is what keeps the old text from smearing.

**Failure mode.** Cross-fading between two card sprites. The corner radius and the edge both jump. Change the rectangle parameters, not the picture.

**What to change.** The 0.4 s and the 367 to 883 height. Keep one continuous surface.

### 17. Staggered content entrance

**What it is.** Twelve elements of the music card enter in a fixed order, each with its own short move.

**Why it works.** A single 90 ms offset between elements is enough for the eye to read a sequence, and short individual moves (0.5 to 0.6 s) keep the whole entrance inside the beat.

**How to build it.** Each element enters with `power3.out` over 0.5 to 0.6 s, staggered by roughly 70 to 90 ms:

| Element | Start (s) |
|---|---|
| Note | 6.74 |
| Album art | 6.78 |
| Title | 6.86 |
| Artist | 6.93 |
| Play button | 7.00 |
| "RECENTLY PLAYED" label | 7.06 |
| Row 1 | 7.12 |
| Row 2 | 7.21 |
| Row 3 | 7.30 |
| Round play buttons | 7.28, 7.37, 7.46 (0.4 s each) |

**Failure mode.** Everything entering together, or a stagger so wide the entrance outlives the beat. 70 to 90 ms per element, all inside 0.7 s.

**What to change.** The 70 to 90 ms stagger and the order. Keep the whole entrance inside 0.7 s.

### 18. Perspective tilt

**What it is.** The music card tilts in three dimensions and settles back, once.

**Why it works.** A single tilt with one settle gives the flat card depth at the moment the viewer has had time to read it. A second wobble would read as a spring, and springs read cheap.

**How to build it.** `zm` from 8.30 to 8.80 s: card scale +9.5 percent, rotateZ 0 to 6 to -36 to 0 degrees, rotateY 0 to -14 to 0, rotateX 0 to 8 to 0, perspective distance 3200, one `expo.out` settle over 0.6 s. Plus a slow push before it: `pz` 1.1 s `power1.inOut` from 7.20 s, card scale +2.5 percent.

**Values.** Perspective 3200 units at a 1080 frame gives a mild, believable tilt. Below about 2000 the edges splay and it looks like a card trick.

**Failure mode.** Overshoot on the return, or a second tilt. One tilt, one settle.

**What to change.** The peak angles and the 3200 perspective. Keep one tilt and one settle.

### 19. Collapse to a compact card and the dark wash

**What it is.** The tall card collapses to a small square, and the white field dims to near black around it.

**Why it works.** The collapse shrinks the object the viewer has been following, which prepares the frame for type. Dimming the field rather than cutting to black keeps the sense of one continuous space.

**How to build it.** Collapse: `cp` 0 to 1 over 0.38 s `power3.inOut` from 8.58 s, compact card 520 to 473 to 378 px. Wash: `dkv` through measured points (9.55,0) (9.60,0) (9.70,.142) (9.80,.328) (9.90,.66) (9.95,.89) (10.0,1), plus a white wash in over 0.36 s smootherstep from 9.70 so surrounding cards clear gradually. Dark end value 15/255.

**Values.** 0.38 s for the collapse. The wash takes 0.45 s and is deliberately not linear: it holds for the first 50 ms, then accelerates.

**Failure mode.** A one-frame vanish of the surrounding cards at 9.82 s. It was caught on a frame check and fixed by ramping the wash instead of switching it.

**What to change.** 520 to 378 px and the wash curve. Keep the wash ramped, never switched.

### 20. Blue line reveal with a glow

**What it is.** A two word line reveals glyph by glyph in blue, with a soft glow behind the letters.

**Why it works.** The glyph rise ties back to the opening, so the piece closes the loop with the same language it opened with. The glow is the same idea as the bottom light in beat one, applied to type.

**How to build it.** Each glyph rises 0.16 x font size with smoothstep alpha. Glow: gaussian blur radius 26 on the text alpha, 55 percent opacity, #0066FF. Position: `tp` 0 to 1 over 0.38 s `power1.out` from 9.95 s; `ts` 0 to 1 over 0.6 s `power3.out` from 10.00 s, scale 1.22 to 1.00, y 655 to 531. Exit: `tshr` scale to 0.92 over 0.15 s from 10.97 s, then `tf` alpha 1 to 0 over 0.1 s from 11.07 s.

**Values.** The line is fitted to 737 px wide rather than set at a fixed size, so it fills the frame the same way at any copy length.

**Failure mode.** A glow drawn as a blurred copy of the text at full opacity. It reads as a drop shadow. Blur the alpha, keep it at about half opacity, and put the colour in the glow, not in the letters.

**What to change.** The 737 px line width, the blur 26 glow, the blue. Keep the glow at about half opacity.

### 21. Pixel mosaic logo build

**What it is.** A grid of small blocks resolves into the wordmark, each block with its own threshold and palette colour, settling to off-white.

**Why it works.** The blocks are a second, coarser reading of the same silhouette, so the logo appears twice: once as blocks and once as a whole word. The random per-block threshold is what keeps it from looking like a wipe.

**How to build it.** `lg` 0 to 1 over 0.4 s linear from 11.20 s. Grid of 14 px blocks. Each block gets a random threshold and a palette colour (#233CFF, #00E1FF, #7846FF, #00AAFF). A block is visible when `threshold < clip(u * 2.3 - 0.1, 0, 1)`. Colour blends from the palette to #F5F5F7 with `smoothstep((u - 0.4) / 0.5)`. From u = 0.75 any remaining blocks are filled, so the wordmark is whole before it holds.

**Values.** 14 px blocks at 1080, so about 77 blocks across. The 2.3 multiplier and the 0.1 offset mean the last third of the reveal is a settle, not a build.

**Failure mode.** Blocks revealed in scan order. It reads as a printer, not a mosaic. Randomise the threshold per block.

**What to change.** The 14 px blocks, the palette and the 2.3 multiplier. Keep the per-block random threshold.

### 22. Sound design: tonal only

**What it is.** A music bed with a small set of designed tonal hits on top. No noise whooshes, sweeps, risers or swishes.

**Why it works.** Filtered noise moving across the stereo field reads as suction or dragging at these durations, which is why it was cut from this piece twice. Tonal sounds (sine and partial stacks with fast decays) sit inside the music instead of across it.

**How to build it.** Synthesise every effect with NumPy at 48 kHz, stereo, normalise each to a peak in dB, pan with a constant power law, then sum.

| Helper | Recipe |
|---|---|
| tick | sine at f plus 0.45 x sine at 2.76 f, exponential decay, 0.6 ms fade in |
| pluck | sine with 2nd and 3rd harmonics, fast decay, high-passed clicked noise at 2.5 kHz, 2 ms fade in |
| pop | tanh-saturated sine with a downward pitch drop |
| shimmer | many short sine grains 3 to 9 kHz, density per second, swell envelope |
| bell | partials at 1, 2.76, 5.4, 1.5 with separate decays |
| granular | 6 to 22 ms grains, 6 level quantised, rising rate |
| glide | exponential pitch glide with a swell envelope |

Music bed: cut from the supplied track at 120.052 s, no pitch or speed change, 12 ms fade in, 0.55 s `cos^2` fade out. Music to -4.5 dBFS RMS, then the whole mix at -7.38 dB, which lands around -12.5 to -14 dBFS RMS. Side-chain duck 2 dB maximum from the effects envelope.

Cues that stay: letter ticks, ring ticks, plucks, shimmers, pops, collapse ticks at 3.175 and 3.285 s, landing click at 3.50 s (sine 1250 to 950 Hz plus a 270 Hz body and a 5.4 kHz top, tanh 1.6), granular logo build, tick and shimmer at 11.565 s.

Master chain: low-pass 11 kHz on the effects bus, `tanh(3.2 x)` soft clip, fixed reference level so adding or removing one effect does not change the others (`sfx / 0.7856 * 0.9`), last 0.3 s fade. Peak under -1.0 dBFS.

**Values.** Duck 2 dB, not 5. A 5 dB duck on a music-led mix pumps audibly at this length.

**Failure modes.** Noise whooshes (heard as suction). A low thump on the transition (heard as a dump). Removing more effects than asked (the mix collapses).

**What to change.** The music, the cue set and the levels. Keep it tonal and keep the peak under -1.0 dBFS.

### 23. Editing one beat over a locked master

**What it is.** When a single beat has to change and the rest is approved, composite the new beat over the master file instead of re-rendering the piece.

**Why it works.** A full re-render re-opens every scene to small differences, and the person who approved it will see them. Packet-level compositing makes the untouched frames bit-identical, and you can prove it.

**How to build it.**

1. Find the edit window by measuring decoded frames (dark column spans, red pixel counts, card bounding boxes), not by guessing.
2. Take every sprite and colour from the approved frames themselves. Words from a frame where each is fully visible, the dot from a frame of the finished dot, the card from a frame of the settled card. Never retype or recolour.
3. Cut at clean packet boundaries. Copying the first c packets in decode order must cover display frames 0 to c-1 exactly. A closed-GOP IDR inside the file is a safe resume point.
4. Render only the window as PNGs and encode the segment with the same x264 settings.
5. Join with the mp4 concat demuxer in stream copy, then mux the original audio by stream copy.

```bash
ffmpeg -y -i $MASTER -map 0:v -c copy -frames:v 173 head.mp4
ffmpeg -y -framerate 60 -start_number 173 -i fr/%04d.png -vf format=yuv420p \
  -c:v libx264 -preset medium -crf 12 -threads 1 -g 250 -bf 3 seg.mp4
ffmpeg -y -ss 3.5333333 -i $MASTER -map 0:v -c copy tail.mp4
printf "file head.mp4\nfile seg.mp4\nfile tail.mp4\n" > list.txt
ffmpeg -y -f concat -safe 0 -i list.txt -c copy v.mp4
ffmpeg -y -i v.mp4 -i $MASTER -map 0:v -map 1:a -c copy -movflags +faststart out.mp4
```

6. Prove it: `framemd5` on both files, compare line by line, and confirm only the window differs. Compare the audio md5 too.

**Values.** A 39 frame window inside 758 frames. Frame 173 is re-encoded from the master's own pixels, so it differs on the hash only.

**Failure modes.** Raw H.264 concatenation (it loses frames at the joins because the pieces have no timestamps; use mp4 pieces and the concat demuxer). `framemd5` without `-y` writing to an existing file (it does not overwrite and you read stale numbers).

**What to change.** The window boundaries. Keep the packet boundary rule and prove it with framemd5.

### 24. The checks that catch a bad frame

Do these on frames decoded from the encoded file. A render graph, a diff number or an intention is not evidence.

| Check | Pass condition |
|---|---|
| Spec | 1080 x 1080, 60 fps, 758 frames, 12.633 s, H.264 High, AAC stereo |
| Identity | framemd5 differs only inside the edit window, audio md5 equal |
| Both words move | leftmost dark column of word one and rightmost of word two both change every frame of the travel |
| Contact | both inner edges at x = 540 on the same frame |
| Shape | every merge frame is one connected shape, and every pixel row crosses it in one run (no concavity) |
| Colour | pure black through the last circle frame, red only in the last two |
| Pops | no frame-to-frame mean change above about 2x the mean of its neighbours, no zero-change run longer than 3 frames |
| Cards | every card complete, 45 px or more from the border, ring circular |
| Audio | peak under -1.0 dBFS, no clipping, length equals the video |

The mean-change series through the merge beat, measured on decoded frames, was: 5.03, 5.91, 3.50, 4.63, 7.89, 8.10, 6.04, 2.51. The two larger steps are the capsule to circle frames, where the shape genuinely changes more per frame. Nothing spikes.

**What to change.** The thresholds. Keep every check on frames decoded from the encoded file.

---

## 7. Parameter sheet

Every value in one place, for a 12.6 s 1080 x 1080 piece. Every row is a knob: the table in section 2 says which row to touch for which effect, and none of it is fixed.

| Name | Value |
|---|---|
| Frame, rate, length | 1080 x 1080, 60 fps, 758 frames, 12.633 s |
| Supersample | draw 2160, downscale Lanczos to 1080 |
| Encode | x264 crf 14, preset medium, yuv420p, bframes 3, keyint 250, closed GOP |
| Audio | AAC 192k, 48 kHz stereo, peak under -1.0 dBFS |
| Background | #F7F7F7 |
| Bottom glow | #60AAFA, alpha 1.0 at the edge to 0 at 520 px, breath 3.5 percent over 2.8 s |
| Letter stagger | 37 ms, rise 130 ms power2.out, offset 0.36 x size |
| Card size | 0.215 of frame (232 px), radius 0.21 of card |
| Card stagger | 2 frames (33 ms), 1.05 s power4.out, 2.6x start offset |
| Ring | radius 379, 8 cards, 45 degrees, orbit 105 degrees over 2.1 s |
| Camera push | 1 + 1.05 x cam, 1.3 s power3.inOut from 1.50 s |
| Burst exit | 0.14 s power3.in from 2.80 s, 4x radial |
| Wordmark | 70 units, tracking 9.8 px, gap to second word 34 |
| Travel | frames 174 to 185, ease u^2.6, +29 px and -197 px |
| Contact | frame 185 (3.083 s) at x = 540 |
| Fusion | frames 186 to 189, dilation 3 + 17u^1.6, blur 1.5 + 19u^1.5 |
| Oval to circle | frames 187 to 192, superellipse exponent 4.5 to 2.0, 425 x 57 to r 169 |
| Contract | frames 193 to 197, radius 169 to 22 |
| Red | first at 197, full at 198, #FD2B45, 44 px dot |
| Dot hold | frames 198 to 201, centre (539.5, 539.5) |
| Dot to card | frames 202 to 211, 44 to 346 px, corner ratio 0.185, art fade at progress 0.65 to 0.874 |
| Card lands | frame 212 (3.533 s) |
| Activity card | 3.50 to 6.50 s, counters 1.15 s, 3 rings, 130 particles |
| Widen | 0.4 s expo.out from 5.05 s, 842 x 367 |
| Music reshape | 0.4 s power2.out from 6.58 s, 367 to 883 tall |
| Content stagger | 70 to 90 ms, 0.5 to 0.6 s power3.out each |
| Tilt | 8.30 to 8.80 s, rotZ 0 to 6 to -36 to 0, perspective 3200 |
| Collapse | 0.38 s power3.inOut from 8.58 s, 520 to 378 px |
| Dark wash | 9.55 to 10.0 s, to 15/255 |
| Blue line | 9.95 to 11.17 s, glow blur 26 at 55 percent, #0066FF |
| Logo mosaic | 11.20 to 12.63 s, 14 px blocks, 4 colours, settle to #F5F5F7 |
