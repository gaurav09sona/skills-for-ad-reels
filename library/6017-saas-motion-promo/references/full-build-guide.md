---
name: saas-skill
description: Build a continuous 1:1 motion-graphics SaaS product promo (1080x1080, 60fps, 8 scenes) with shape-driven scene handoffs, a named easing vocabulary, a VO + SFX + music audio chain, a product-adaptation guide and a pre-send checklist. Use when the brief is a platform or SaaS explainer video built as one continuous timeline, using the house technique vocabulary and the 21-curve easing library.
---

# SaaS promo: reusable build skill

A skeleton for a continuous motion-graphics promo of any SaaS product, extracted from a finished 33.0 s build (one Python renderer: PIL at 2x supersampling, ffmpeg encode; and a separate audio script: numpy + ffmpeg). The first build was for a social platform (the examples below use it, as examples only). Every number here was approved in that build. Where a value is a judgment call, it says so.

The quality bar is a measured recreation of the Samsung idiom: measured values and real shape morphs, never adjectives. Technique names and numbers are expected to match exactly.

## Scene archetypes (the skeleton)

| # | Archetype | What it shows | Generic UI it needs |
|---|---|---|---|
| 1 | Idea type-on | the core action begins as one phrase | headline word typed letter by letter (type-on) |
| 2 | Composer and publish | the user creates and ships the core object | composer card, avatar, settings row, toolbar icons, primary button, confirmation chip |
| 3 | Product-card ring and tunnel | the product's feature set, around the hero | 7 feature cards 204x204 on a ring, hero logo at centre |
| 4 | Reach over a map | where it travels, and how far | dot world map, origin dot, destination arcs, usage counter, dot sphere |
| 5 | Notification feed | the activity coming back | bell made of dots, stack of feed/notification cards, badge |
| 6 | In-product assistant chat | the smart helper inside the product | sent bubble, received bubble, typing dots, key-word bloom |
| 7 | Live room and user cluster | people together, in real time | a circle with audio bars, orbiting user faces |
| 8 | Gather and logo | everything becomes the brand mark | light-line gather, logo, ripple, one logo-only sweep, title card |

## Adapting it to a product (new SaaS, same skeleton)
1. Write the one-line promise ("what happens to one thing in this product"). Scene 1 types its first phrase; scene 8's title card states the line.
2. Map the product's features onto the archetypes:
   - Core create-and-ship action (publish a post, send an invoice, start a project, publish a page) becomes scene 2's composer and publish button. Keep the same fly-out into scene 3.
   - The product's 7 main modules become scene 3's feature cards (one icon, a title, 2-3 skeleton lines each). Pick the hero module for the ring's slot 0.
   - A reach or usage metric (users, requests, revenue, messages delivered) becomes scene 4's counter. If the product has no geography, replace the map with another dot field (a customer-count grid) but keep the dot-sphere morph, the counter curve and the arcs only if there are real destinations.
   - Inbound activity (replies, comments, alerts, approvals) becomes scene 5's feed and bell. Keep the 4-slow then 20-fast cascade rhythm.
   - The AI or help feature becomes scene 6's chat. If there is none, use a support or search conversation with the same bubble mechanics.
   - Any collaborative or real-time surface (call, huddle, live dashboard, shared doc) becomes scene 7's circle with orbiting user faces; keep the beat-driven bars.
   - Scene 8 always uses the product's own logo mark, a single glyph on a dark field.
3. Use real design tokens (colours, type, radii) from the product's public design docs. Never log in or create accounts to capture UI. Mark trademarks and licences of logos used.
4. Keep timings, curves and seams as in the beat table. Change content, not choreography. Re-derive only the numbers tied to content length: VO length, caption timing, counter target.
5. Re-measure what depends on the new content: scene start frames if any scene gets longer, the VO start times from measured speech, and music tempo and phase.

---
## 1. Canvas, format and the seam rule

- Canvas: 1:1, 1080x1080, 60 fps, H.264 yuv420p (crf 16), AAC 192k. Render at SS=2 (2160x2160) and downscale with LANCZOS.
- One continuous timeline. Not per-scene renders joined later. A single `render(f)` dispatches by frame: `if f >= S8 ... elif f >= S7 ...` and so on.
- **Seam rule:** the last frame of a scene is the first frame of the next scene. Scene N+1 is defined with a local clock `u = f - (start - 1)`, so `u = 0` IS scene N's final frame. There is no dead frame, no hold, no drift-only end hold, no frame drop.
- Verify the seam, don't assume it. Decode the final mp4 (`ffmpeg -i x.mp4 -vsync 0 -start_number 0 dec/%04d.png`, file NNNN = frame NNNN) and report the pixel-diff mean/max of each pair `(a, a+1)` around every boundary. A seam must look like normal frame-to-frame motion, not a jump.
- For the scene-to-scene identity: `render_next(first_frame)` must equal `render_prev(last_frame)`; test that at 0/0 before trusting the cut.
- Handoffs are shape-driven (a shape becomes the next scene's shape). No fade at a scene handoff. Internal dissolves inside a scene (e.g. text dissolving as a bubble becomes a circle) are fine.
- Chunked rendering: `python3 promo.py chunk S E` writes a raw rgb chunk; `encode` concatenates all chunks in sorted order. Keep each shell call under about 100 s, and do encode and decode in separate calls. Chunks are 90 frames; re-render only the chunks a change touches.

Scene start frames and length in this build:

| Scene | Start f | Content |
|---|---|---|
| 1 | 0 | type-on of the core idea (one short phrase) |
| 2 | 180 | composer card assembles, publish press, fly-out |
| 3 | 420 | product-card ring (constellation) and tunnel |
| 4 | 660 | world dot map, reach counter, dot sphere |
| 5 | 960 | notification feed cascade, dot-bell |
| 6 | 1252 | in-product assistant chat |
| 7 | 1470 | live room circle, orbiting user faces, audio bars |
| 8 | 1710 | gather and product logo, title card (ends f1979) |

Total: N = 1980 frames = 33.0 s.

---

## 2. Easing vocabulary

The house 21-curve library (the list has 21 entries; the old label said 20): Linear, Sine In-Out, Quad In, Quad Out, Quad In-Out, Cubic In, Cubic Out, Cubic In-Out, Quart Out, Quint Out, Expo In, Expo Out, Circ In, Circ Out, Back In, Back Out, Back In-Out, Elastic Out, Bounce Out, Spring (Soft), Spring (Bouncy). (The library lists these; the renderer implements the ones the build used.)

Implemented in code (all clamp t to 0..1): `sine_inout`, `quad_in`, `quad_out`, `quad_inout`, `cubic_in`, `cubic_out`, `cubic_inout`, `quart_out`, `expo_in`, `expo_out`, `back_out` (c1 = 1.70158), plus `counter_curve` (see 3.6).

Rules:
- Name the curve on every beat in the report. Flag any curve outside the 21. Two fall outside it: the quartic orbit ramp and the inverted Expo Out beat pulse. Smootherstep (`t*t*t*(t*(6*t-15)+10)`) belongs to the card-montage skill's own library and is not used here. If a build borrows it for wash or mask transitions, flag it.
- `counter_curve` is a measured Samsung monotone cubic (Fritsch-Carlson), outside the 21 too. Flag it each time.
- `bump(u)` = Sine In-Out up then down (0 to 1 to 0), used for glow pulses.

Beat table (curve, frames at 60 fps):

| Beat | Curve | Frames |
|---|---|---|
| S1 headline word settle | Quad Out | 30 |
| S1 push, S2 pullback, S2 reading push | Cubic In-Out | 78 / 40 / 78 |
| S1 word travels stage to field | Cubic In-Out | 36 (f180-216) |
| S2 composer card arrival (scale 0.92 to 1, rise 40px) | Expo Out | 26 |
| S2 piece pops (avatar, icons, publish button, confirmation chip) | Back Out (tiny overshoot) | 10, icons 3f stagger |
| S2 settings row (e.g. audience) | Quad Out | 8 |
| S2 divider draw-on | Quad Out | 16 |
| S2 mouse travel f330-360 | Cubic In-Out | 30, arc |
| S2 publish press f362-368 / release f368-380 | Quad Out / Back Out | 6 / 12 |
| S2 mouse dot out | Quad In | 8 |
| S3 ring orbit, 105 deg | Sine In-Out | 126 (f444) |
| S3 camera push 1.05x | Cubic In-Out | 78 (f492) |
| S3 centre product logo in | Sine In-Out (opacity), Cubic Out (scale 0.90 to 1) | 24 |
| S3 to S4 ring cards exit radially | Cubic In | 12 |
| S4 logo to origin dot | Cubic In-Out | 20 |
| S4 destination pops / arcs | Back Out / Cubic In-Out | 8 / 16, 2f stagger |
| S4 reach counter (e.g. 3.2M) | counter_curve (measured) | 70 (f716) |
| S4 dots map to sphere | Cubic In-Out | 46 (f790); 34f per dot, stagger by longitude |
| S4 origin dot shrinks | Cubic In | 14 |
| S4 counter leaves down | Expo In | 18 (views +2f) |
| S5 dot sphere to bell | Cubic In-Out | 34, 12f stagger by longitude |
| S5 feed stack step | Cubic In-Out | 14 per arrival |
| S5 bell glow | Sine In-Out | 18 per notification |
| S5 badge pop | Back Out | 8 |
| S6 dots bell to assistant spark | Cubic In-Out | 34, 12f stagger |
| S6 assistant avatar pop | Back Out | 10 |
| S6 typing dots | Sine In-Out | bounce, 4f stagger |
| S6 answer words | Quart Out | rise 10f, 2f stagger per word |
| S7 answer bubble to circle | Cubic In-Out | 30 |
| S7 question bubble to face; assistant avatar to satellite | Cubic In-Out | 28 (avatar 2f delay) |
| S7 spark dots collapse | Cubic In-Out | 26, 10f stagger |
| S7 beat pulse | Expo Out decay (inverted, outside the 21), 1 - expo_out | 30 per beat |
| S7 orbit speed ramp | Cubic In-style (quartic ramp, outside the 21), u150 to u230 | 80 |
| S8 gather | Cubic In-Out | 44 |
| S8 logo grows | Expo Out | 34 |
| S8 ripple | Quad Out expand, Sine In-Out falloff | 56 |
| S8 sweep | Quad In-Out | 16 |
| S8 title card in | Expo Out | 18 |

---

## 3. Techniques (number, parameters)

### 3.1 Background and tokens
- Background: Samsung card-shot soft blue glow field, pushed darker. BASE `#0B0E14`, glow `#60AAFA`. Not white, not pink (ignore the pink showreel), not a flat dark-blue. Function `bg_frame(t)` returns it. Keep it for any product; take accent colours from the product's own tokens.
- UI tokens (example, taken from the first product's public design docs): surface `#16181C`, divider `#2F3336`, secondary `#71767B`, accent blue `#1D9BF0`, success green `#00BA7C`, button text `#0F1419`. Font: Inter (Display Bold/SemiBold, Regular, Medium). Replace the accent and surface with the new product's tokens.
- Fixed top-centre product logo from scene 4 (f678) to the end: cy = 78, scale 0.42, entrance Expo Out 24f from scale 0.6 and 24 px low, opacity Sine In-Out 10f, then a small Sine drift (about 1.2 px in x, 1.5 px in y) so it never sits dead. Never remove it. It is not pulled in the scene 8 gather.

### 3.2 Scenes 1 and 2: type-on, stagger, tiny overshoot, button press
- Type-on: the headline phrase lands one letter per 2f from f12, each letter rising 8f (Quad Out settle). Cursor blink. **Latin-only:** per-letter landing breaks the joining of Arabic or any connected script; for Arabic, reveal the whole word at once.
- Composer card: Expo Out arrival 26f from scale 0.92, rise 40 px. Pieces assemble in order: avatar pop f188, settings row f194 (e.g. audience), divider draw-on f200, toolbar icons f206 (3f stagger, 6 icons), primary button f218.
- Press: a dot travels f330-360 in an arc (Cubic In-Out), press f362-368 scales the button to 0.95 (Quad Out), release back (Back Out), confirmation chip pops f372, the card flies out f390 (28f, to 3.45x full-frame coverage).
- **One perspective tilt only (a small overshoot that settles), used in scene 3.** Do not add another anywhere.

### 3.3 Scene 3: product-card ring (constellation) and tunnel
- Ring radius 342, 8 slots at 45 degree steps (slot 0 = hero at the left, features at 225 down to 135). Feature cards 204x204 (7 product modules; each: icon, title, 2-3 skeleton lines in the product's tokens).
- Cards fly in from f444 with 2f stagger by rank, then the whole ring orbits 105 degrees (Sine In-Out, 126f), with a camera push 1.05x (Cubic In-Out 78f from f492). The centre logo fades up from f424 (Sine In-Out opacity 24f, Cubic Out scale 0.90 to 1).
- At the end the ring cards exit radially (Cubic In, 12f), starting on scene 3's last frame, which is the seam into scene 4.

### 3.4 Scene 4: dot map, dot sphere, usage counter, arcs
- World as a dot field on a true equirectangular grid (lat 84 to -58, map 1010x400 at centre y 486). 3,985 dots (`DOT_MAP`: map position, unit vector, longitude fraction, distance).
- The logo shrinks into the origin dot (Cubic In-Out 20f; first build: lon 31.24, lat 30.04). Origin dot pulses once.
- Arcs: great-circle draw-on from the origin to 12 destinations (Cubic In-Out 16f, 2f stagger), destinations pop (Back Out 8f), arcs dissolve as the sphere closes. Use real destinations only.
- Counter (e.g. "3.2M"): odometer columns (`odometer_col`) driven by the measured `counter_curve` over 70f from f716. The curve plateaus at 0.99, so normalise so the value lands exactly on the target.
- Dot sphere: dots rotate from map to sphere, Cubic In-Out 34f per dot starting f790, stagger by longitude. Sphere centre (540, 470), radius 268, perspective K 0.18, axis tilt 14 degrees, rotation 300f per revolution (5 s).

### 3.5 Scene 5: notification feed cascade and dot-bell morph
- Dots morph sphere to bell (Cubic In-Out 34f, 12f stagger by longitude). Bell centre (540, 278), scale 0.85, pivot (200, 64), shake from a decaying sine (9 degrees, exp(-3.4u), 3 Hz).
- 24 feed cards arrive in a 3D deck: 4 slow (frame 44 + 7k), then 20 in a tightening cascade (spacing 11f tightening about 0.25f per card, ending near 6f). Each arrival: stack step Cubic In-Out 14f, bell glow Sine In-Out 18f, badge Back Out 8f, a shake on the first and on every third cascade card.
- The counter and its label leave downward (Expo In 18f, label +2f).

### 3.6 Scene 6: in-product assistant chat
- Dots morph bell to the assistant's spark mark (Cubic In-Out 34f, 12f stagger). Sent bubble in the accent colour, received bubble in the divider tone. Chat margins 150 px each side.
- The question types at 2.4f per character from u = 40 (type-on). **Latin-only:** typing per character is not safe for Arabic, where the word must appear as a whole. First build's question: a "why did one thing go this far?" style line.
- Assistant avatar pops with its first beat (Back Out 10f); typing dots (Sine In-Out, 4f stagger); answer lines rise word by word (Quart Out 10f, 2f stagger per word), 4 lines at u 136/154/172/190. One key word gets a soft bloom (accent glow, Gaussian blur 24 px).
- Use a licensed or self-drawn mark for the assistant; note trademarks.

### 3.7 Scene 7: live room circle with orbiting user faces (orbit), bars (self-drawing chart)
- The answer bubble morphs into a 330 px circle at (540, 570) (Cubic In-Out 30f); the question bubble becomes a user-face satellite, the assistant avatar becomes a satellite (Cubic In-Out 28f, 2f delay), the spark dots collapse to the centre (Cubic In-Out 26f, 10f stagger).
- Orbiting satellites (orbit): 10 satellites on 3 ellipses (a, b, psi, period): (395, 105, -14, 420f), (330, 170, 32, -330f), (270, 235, -70, 520f). Faces 96 px, depth scale 0.82 to 1.15, depth fog up to 0.42. Orbit speed ramps to about 2.2x from u150 to u230 (quartic ramp, outside the 21).
- Bars (self-drawing chart): 9 bars, width 16, gap 11, max height 190, grow from the collapse point (Cubic Out 20f, 3f stagger), dance on the beat (BEAT = 30f, kick = 1 - expo_out) from u40.
- The picture beat is 120 BPM (30f). The music is stretched to match it; never retime the picture to the music.

### 3.8 Scene 8: gather and logo (collapse-to-black reversed, grid ripple, light sweep, final hold)
Local clock `u8 = f - 1709`; u8 = 0 is scene 7's last frame, rendered by `render_s7` itself.
- Gather (collapse to black, reversed): take the scene 7 frame minus the background as a signed delta, pull it toward (540, 570) by scale `s = 1 - cubic_inout(u8/44)`, with a 16-sample radial zoom blur whose length peaks mid-travel (`v = 1.6 sin(pi u8/44)^1.2`) and a brightness gain up to 2.1x, so every element reads as light lines pulled in. The top 140 px (top logo) is excluded. The gathered light dissolves over 16f (Sine In-Out from u8 30).
- Logo build: 300 px glyph, colour `#E7E9EA`, grows Expo Out 34f from u8 20 at the landing point, with a blue glow burst (radius 190, blur 70, alpha 150) that peaks and decays by u8 90. Slow breathe: scale 1 + 0.012 sin, period 60f, runs to the last frame.
- Grid ripple: one cycle only. Dot grid at 54 px spacing, ring radius `30 + 820 quad_out(p)` over 56f from u8 44; dot alpha follows a Gaussian ring (width 85 px) with Sine In-Out falloff; dots displace 14 px radially and swell from r 1.2 to 3.8. Never repeat it.
- Light sweep: once in the whole video. 25 degree angle, 16f (u8 150 to 166), Quad In-Out, band width about 46 px Gaussian, **confined to the logo**: the highlight is added only to the glyph's pixels (clipped by its alpha), the mark dims 16% during the pass so the highlight reads, and the surrounding frame is not swept. (The first version swept edge to edge across the frame; the brief asked for it to stay inside the mark.)
- Final hold is a held composition WITH motion: logo breathe plus top-logo drift. No fade, no dim, no dark end (see section 6). Full brightness to the last frame.

### 3.9 Title card (caption under the mark)
- Line 1 (the brand statement, e.g. "This is <Product>."): Inter Display Bold, 64 px, near-white `(240, 242, 245)`, centre x 540, y 800, appears with the VO at f1746 (29.1 s).
- Line 2 (the promise sentence): Inter Regular, 34 px, blue-grey `(176, 190, 205)`, y 868, appears at f1845 (30.75 s), on the second sentence of the VO.
- Entry: Expo Out 18f, 14 px rise from below, fading in with the same curve. No subtitle strip, no box: a clean title card under the mark. Both lines hold at full brightness to the end.
- The caption is the VO line being spoken at that moment. Re-time it from the measured VO.

### 3.10 Side ambient layer (whole video)
- Six faint dotted columns, three at each side, 34, 78 and 122 px from each edge.
- Dot spacing 36 px, radius 2.0 to 2.9 px. Alpha 0.045 to 0.12, fading toward the content (factor `1 - (dist - 34)/120`), tint `(150, 190, 235)` composited with the dot mask.
- Slow vertical drift (7 to 9.5 px/s, alternating direction per column), plus a slow Sine brightness wave travelling up the column (`sin(0.55 t + 0.011 y + 1.3 ci)`).
- A pure function of the frame number, applied after the scene render, so it never creates a discontinuity at any cut. It does not touch content: centre-region difference vs the layer-free cut was mean 0.03 to 0.30, max 51, all re-encode noise. Keep alpha low; if it distracts, lower it.

---

## 4. Audio chain

### 4.1 Voice-over
- One voice only: Achird (male, calm explainer). Generate each line as its own WAV (24 kHz mono 16-bit), never one long file. Direction: calm, clear, warm, confident, natural pace, a slight smile, no hype and no sales energy, neutral English accent.
- Tone rule: explanatory about the product. NOT a "download our app" ad. NOT an ad selling motion-graphics services.
- Reference lines from the first build (an example of length and tone, one sentence or two per scene; write new ones for the new product and have the user approve the words before any voice generation):
  1. "Every conversation starts with one thought."
  2. "You write it, you publish it, and it is live in seconds."
  3. "From there it spreads through feeds, topics, and communities."
  4. "Within hours, it can reach millions of people, in every country."
  5. "Then the replies start coming in. Real people, answering in real time."
  6. "Ask a question, and the assistant answers it right inside the conversation."
  7. "Step into a live room, and the conversation becomes voices."
  8. "This is <Product>. Whatever is happening, it is happening here."
- Placement for the first build (seconds from the start of the video; re-derive from the new scene starts and measured speech lengths): 0.30, 3.50, 7.60, 11.30, 16.00, 20.90, 24.80, 29.00. Trim 0.15 s of leading silence from each WAV, 10 ms fades on each end, no overlap between lines. Measure speech with `silencedetect` (-40 dB, 0.12 s) before choosing the start times.
- The speech tool is main-agent only. A task agent sends the approved lines to main and receives the per-line WAVs as attachments.

### 4.2 Sound effects (synthesised in numpy, no samples)
Each cue is placed by frame: `t = f / 60`.

| Scene | Cue | Frames |
|---|---|---|
| 1 | soft keystroke ticks (2.3 kHz click + noise), slight pitch variation | 12 + 2i, 12 ticks |
| 2 | pop on avatar | 188 |
| 2 | icon pops, rising pitch, panned | 206 + 3k |
| 2 | publish enable pop | 218 |
| 2 | mouse swish | 330 |
| 2 | click on publish press | 362 |
| 2 | confirmation two-note blip | 372 |
| 2 | fly-out whoosh | 390 |
| 3 | clock ticks: tick/tock, even, one every 15f (0.25 s), 14 of them | 444 to 624 |
| 4 | impact on the logo landing | 680 |
| 4 | capital pops | 700 + 2i |
| 4 | odometer ticks, 34, accelerating then decelerating with the counter curve | 716 to 786 |
| 4 | rising sweep as the sphere forms; shimmer | 790; 826 |
| 5 | pop per reply card, panned alternately | 959 + ARR |
| 5 | bell chime (1318 Hz, inharmonic partials) on each shake | 959 + SHAKES |
| 6 | send tone, receive tone, typing ticks (29), line pops, bloom shimmer | 1251 + 72, +128, +40.., +136/154/172/190, +196 |
| 7 | kick on every 120 BPM beat (7), offbeat hat from the third beat | 1509 + 30k |
| 7 | face spawn pops, bar-grow pops, riser into the logo | 1469 + 34 + 3j, + 24 + 3j, + 150 |
| 8 | inward falling whoosh with the gather, riser, impact at the logo, chime, shimmer | 1709, +12, +40, +42, +46 |
| 8 | sweep shimmer + whoosh | 1859 (shimmer +2f) |

Design notes: whooshes are band-passed noise with a moving centre frequency and a sine envelope; impacts are a 45 to 135 Hz sine drop plus low-passed noise; chimes are inharmonic partials; shimmers are about 40 random high sine blips. Sound-effect rules from feedback: clearly audible, never buried, and **no whoosh where a clock tick reads better** (scene 3 ring moment: ticks, not an airy swoosh).

### 4.3 Music
- Track supplied as an mp3 (about 128 s). Measured tempo about 110.0 BPM (onset-flux comb, clear peak, beat period 0.5455 s), downbeat phase 0.534 s.
- The picture's beat is 120 BPM and approved, so the picture is not retimed. Stretch the music with `atempo=1.0909091` (110 to 120 BPM, pitch preserved), skip 0.34 s of the stretched track so its beats land on scene 7's kick frames (f1509 and every 30f), fade in 1.5 s, fade out 3.5 s at the end.
- Keep music as its own swappable stem so a new track can drop in. Duck it under the VO: duck gain `1 - 0.45 * vo_envelope` (VO envelope smoothed over 0.15 s and 0.25 s).

### 4.4 Mix
- Stems: VO, music, SFX; summed in float, VO about -21 dBFS RMS target, music about -34 to -38 dBFS RMS, SFX peaks about -14 dBFS (clearly present).
- Master: raise 2.4 dB and limit at 0.84 linear. Result: integrated -19.1 LUFS, true peak about -1.9 dBFS. Not loud, no clipping.
- Mux: `-c:v copy -c:a aac -b:a 192k -shortest`.
- The audio is built separately from the picture, so a single cue can be nudged and the audio remuxed without re-rendering any frame.

---

## 5. Pipeline recipe (what to run, in order)
1. Lock the script and the scene start frames; write the renderer's per-scene functions with the local-clock rule (section 1).
2. Build scene by scene, one at a time. Show the user each scene before the next. Collect the complete note list before changing anything; notes often arrive as several messages.
3. Test frames: `python3 promo.py test <frames>`; look at a contact sheet of the actual pixels before reporting.
4. Chunk-render, encode, decode, run the seam pixel-diff, report the table.
5. VO lines go to the user for approval as text first, before any voice generation. Then per-line WAVs, then place.
6. Build SFX cues from the frame constants, music tempo-match, mix, mux.
7. Report with the curve named per beat, measured values, flags, and the mp4 attached.

---

## 6. Rules that came out of review notes
1. The quality bar is a measured recreation of the Samsung idiom. Anything that reads flat or simple next to it is rejected. Use measured values and real shape morphs.
2. Priority order: camera motion and word movement first, then background, then card/interface detail.
3. Use the 21-curve library by name; name the curve on every beat.
4. Scene-by-scene approval. Do not change approved scene content. The transitions were approved as built, so do not alter them. New elements slot in without touching approved beats.
5. Never restyle anything outside the request. When asked for one change, change only that, with the same timing and the same audio.
6. Seams: shared boundary frames, no holds, no dead frames, verified by pixel-diff, numbers reported.
7. Handoffs between scenes are shape-driven. Fades are banned at handoffs. Internal dissolves are fine.
8. One perspective tilt in the whole video (scene 3). One ripple cycle. One light sweep in the whole video, in the last scene, confined to the logo.
9. The end: **no dim, no fade to black.** Logo, caption and background stay at full brightness to the last frame. The first ending ("suddenly goes dim") was rejected. Keep the logo breathe and the top mark's drift running to the last frame so it is never a dead still.
10. Scene 8 must not feel flat: it got a caption (title card) under the logo.
11. The frame must not feel empty: a very subtle side ambient layer (3.10).
12. Audio: English VO, explanatory tone, not a "download our app" ad and not a motion-graphics-services ad; professional SFX, clearly audible; nothing loud; music low and under the voice; clock ticks where a whoosh reads wrong.
13. Do not create accounts on, or retry sign-ins to, the product's own site just to screenshot it. Build UI from tokens measured from public design docs.
14. Report style: real checkpoints, measured values, seam table as pixel-diff mean/max, flag slips immediately, and give a realistic time estimate before starting.

---

## 7. Pre-send checklist
- [ ] Frame count and duration right (1980 frames, 33.0 s here), 1080x1080, 60 fps; audio stream present and the same length.
- [ ] Every scene seam decoded from the final mp4 and diffed, table included; no seam stands out against normal motion.
- [ ] Scenes the user already approved are unchanged except for the requested change (diff the centre region against the last approved cut).
- [ ] Every beat has a named curve; any curve outside the 21 is flagged (counter curve, quartic ramp, inverted Expo Out).
- [ ] One ripple, one sweep (confined to the logo), one perspective tilt, top logo fixed.
- [ ] Last frames: full brightness, no fade, breathe and drift still moving (check luminance of the last 2 s is flat).
- [ ] Caption legible and appears with its VO line.
- [ ] Side layer subtle: not distracting at the content margins.
- [ ] VO lines match the approved text exactly; start times do not overlap; each line lands on its scene.
- [ ] SFX clearly audible, VO clear, music low and ducked; integrated about -19 LUFS, true peak below -1 dBFS, no clipping.
- [ ] Music tempo-matched to the picture beat (not the picture to the music).
- [ ] File attached as a real attachment; nothing published; caveats stated (what was judged, what is approximate).
