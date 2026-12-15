---
name: saas-motion-promo
description: Build a continuous 1:1 motion-graphics promo for a SaaS or platform product in 8 scenes, where each scene hand-off is shape-driven rather than a cut. Covers the scene archetypes (type-on, composer, card ring, dot map, notification feed, assistant chat, live room, logo gather), a named easing vocabulary, per-scene parameters, a VO + SFX + music audio chain, product adaptation, seam verification and a pre-send checklist. Use when the brief is a product or platform explainer video built as one continuous timeline.
---

# SaaS promo: a reusable build skeleton

A skeleton for a continuous motion-graphics promo of any SaaS product, extracted from a finished 33.0 s build (one Python renderer: PIL at 2× supersampling + ffmpeg; a separate audio script: numpy + ffmpeg). Every number below was approved in that build. Where a value is a judgment call, it says so. The quality bar is a measured recreation of the Samsung idiom: measured values and real shape morphs, never adjectives.

The complete guide — including every per-scene parameter, the full cue list and the original preference notes — is `references/full-build-guide.md`.

## Global rules

- **Canvas and rate:** 1:1 at 1080×1080, 60 fps constant.
- **Seams:** the last frame of a scene is the first frame of the next, and the seam is verified by pixel-diff on decoded frames.
- **Motion:** every move uses a named easing curve from the 21-curve library below; any curve outside it is flagged where it is used.
- **The end:** no fade, no dim, no dark end. Logo, caption and background stay bright to the last frame.
- **Arabic:** text animates per word, never per letter. Per-letter movement is Latin-only.
- **Audio:** nothing loud; sound effects stay clearly audible under the voice.

## Scene archetypes (the skeleton)

| # | Archetype | What it shows | Generic UI it needs |
|---|---|---|---|
| 1 | Idea type-on | the core action begins as one phrase | headline word typed letter by letter |
| 2 | Composer and publish | the user creates and ships the core object | composer card, avatar, settings row, toolbar icons, primary button, confirmation chip |
| 3 | Product-card ring and tunnel | the product's feature set around the hero | 7 feature cards 204×204 on a ring, hero logo at centre |
| 4 | Reach over a map | where it travels and how far | dot world map, origin dot, destination arcs, usage counter, dot sphere |
| 5 | Notification feed | the activity coming back | bell made of dots, stack of feed cards, badge |
| 6 | In-product assistant chat | the smart helper inside the product | sent bubble, received bubble, typing dots, key-word bloom |
| 7 | Live room and user cluster | people together in real time | circle with audio bars, orbiting user faces |
| 8 | Gather and logo | everything becomes the brand mark | light-line gather, logo, ripple, one logo-only sweep, title card |

## Adapting it to a product

1. Write the one-line promise ("what happens to one thing in this product"). Scene 1 types its first phrase; scene 8's title card states the line.
2. Map the product's features onto the archetypes:
   - Core create-and-ship action (publish a post, send an invoice, start a project) → scene 2's composer and publish button. Keep the fly-out into scene 3.
   - The product's 7 main modules → scene 3's feature cards (one icon, a title, 2–3 skeleton lines each). Put the hero module in the ring's slot 0.
   - A reach or usage metric (users, requests, revenue, messages) → scene 4's counter. No geography? Replace the map with another dot field (a customer-count grid) and keep the dot-sphere morph, but only keep arcs if there are real destinations.
   - Inbound activity (replies, comments, alerts, approvals) → scene 5's feed and bell. Keep the 4-slow-then-20-fast cascade.
   - The AI or help feature → scene 6's chat. If there is none, use a support or search conversation with the same bubble mechanics.
   - Any collaborative surface (call, huddle, live dashboard, shared doc) → scene 7's circle with orbiting faces; keep the beat-driven bars.
   - Scene 8 always uses the product's own logo mark, a single glyph on a dark field.
3. Use real design tokens (colours, type, radii) from the product's public design docs. **Never log in or create accounts to capture UI.** Mark trademarks and logo licences.
4. Keep timings, curves and seams. Change content, not choreography. Re-derive only the numbers tied to content length: VO length, caption timing, counter target.
5. Re-measure what depends on new content: scene start frames if a scene gets longer, VO start times from measured speech, music tempo and phase.

## Canvas, format and the seam rule

- 1:1, 1080×1080, 60 fps, H.264 yuv420p (crf 16), AAC 192k. Render at 2× (2160) and downscale with LANCZOS.
- One continuous timeline, not per-scene renders joined later. A single `render(f)` dispatches by frame.
- **Seam rule:** the last frame of a scene is the first frame of the next. Scene N+1 uses a local clock `u = f - (start - 1)`, so `u = 0` **is** scene N's final frame. No dead frame, no hold, no drift-only end hold, no dropped frame.
- Verify the seam, do not assume it. Decode the final mp4 (`ffmpeg -i x.mp4 -vsync 0 -start_number 0 dec/%04d.png`, file NNNN = frame NNNN) and report the pixel-diff mean/max of each pair `(a, a+1)` around every boundary. A seam must look like normal frame-to-frame motion.
- For identity: `render_next(first_frame)` must equal `render_prev(last_frame)`. Test it at 0/0 before trusting the cut.
- Hand-offs are shape-driven (a shape becomes the next scene's shape). No fade at a hand-off. Internal dissolves inside a scene are fine.
- Chunked rendering: `promo.py chunk S E` writes a raw RGB chunk; encode concatenates chunks in sorted order. Keep each shell call under ~100 s; encode and decode in separate calls. Chunks of 90 frames; re-render only the chunks a change touches.

Scene starts and length in the reference build:

| Scene | Start f | Content |
|---|---|---|
| 1 | 0 | type-on of the core idea |
| 2 | 180 | composer card, publish press, fly-out |
| 3 | 420 | product-card ring and tunnel |
| 4 | 660 | world dot map, reach counter, dot sphere |
| 5 | 960 | notification feed cascade, dot-bell |
| 6 | 1252 | assistant chat |
| 7 | 1470 | live room, orbiting faces, audio bars |
| 8 | 1710 | gather, logo, title card (ends 1979) |

Total 1980 frames = 33.0 s.

## Easing vocabulary

The house **21-curve** library (the old label said "20"; the list has 21 entries, so 21 is the count to use): Linear, Sine In-Out, Quad In/Out/In-Out, Cubic In/Out/In-Out, Quart Out, Quint Out, Expo In/Out, Circ In/Out, Back In/Out/In-Out, Elastic Out, Bounce Out, Spring (Soft), Spring (Bouncy). The renderer implements the ones a build actually uses; for the reference build: `sine_inout`, `quad_in/out/inout`, `cubic_in/out/inout`, `quart_out`, `expo_in/out`, `back_out` (c1 = 1.70158), plus `counter_curve`.

Rules:
- Name the curve on every beat in the report.
- Flag any curve outside the 21. Two fall outside it and must be flagged wherever they are used: the **quartic ramp** (scene 7 orbit speed) and the **inverted Expo Out decay** (scene 7 beat pulse). A third curve, **smootherstep** (`t³(t(6t−15)+10)`), belongs to the card-montage skill's own library and is not used here. If a build borrows it for wash or mask transitions, flag it too.
- `counter_curve` is a measured Samsung monotone cubic (Fritsch–Carlson) and is outside the 21 too. Flag it every time.
- `bump(u)` = Sine In-Out up then down (0→1→0), for glow pulses.

| Beat | Curve | Frames (60 fps) |
|---|---|---|
| S1 headline word settle | Quad Out | 30 |
| S1 push, S2 pullback, S2 reading push | Cubic In-Out | 78 / 40 / 78 |
| S1 word travels stage → field | Cubic In-Out | 36 (f180–216) |
| S2 composer card arrival (scale .92→1, rise 40 px) | Expo Out | 26 |
| S2 piece pops (avatar, icons, publish button, chip) | Back Out | 10, icons 3f stagger |
| S2 settings row | Quad Out | 8 |
| S2 divider draw-on | Quad Out | 16 |
| S2 mouse travel f330–360 | Cubic In-Out | 30, arc |
| S2 publish press / release | Quad Out / Back Out | 6 / 12 |
| S2 mouse dot out | Quad In | 8 |
| S3 ring orbit 105° | Sine In-Out | 126 (f444) |
| S3 camera push 1.05× | Cubic In-Out | 78 (f492) |
| S3 centre logo in | Sine In-Out opacity, Cubic Out scale .90→1 | 24 |
| S3 → S4 ring cards exit radially | Cubic In | 12 |
| S4 logo → origin dot | Cubic In-Out | 20 |
| S4 destination pops / arcs | Back Out / Cubic In-Out | 8 / 16, 2f stagger |
| S4 reach counter | counter_curve (measured) | 70 (f716) |
| S4 dots map → sphere | Cubic In-Out | 46 (f790), 34f per dot, stagger by longitude |
| S4 origin dot shrinks | Cubic In | 14 |
| S4 counter leaves down | Expo In | 18 (label +2f) |
| S5 dot sphere → bell | Cubic In-Out | 34, 12f stagger by longitude |
| S5 feed stack step | Cubic In-Out | 14 per arrival |
| S5 bell glow / badge pop | Sine In-Out / Back Out | 18 / 8 |
| S6 dots bell → assistant spark | Cubic In-Out | 34, 12f stagger |
| S6 assistant avatar pop | Back Out | 10 |
| S6 typing dots | Sine In-Out | bounce, 4f stagger |
| S6 answer words | Quart Out | rise 10f, 2f stagger |
| S7 answer bubble → circle | Cubic In-Out | 30 |
| S7 question bubble → face; avatar → satellite | Cubic In-Out | 28 (avatar +2f) |
| S7 spark dots collapse | Cubic In-Out | 26, 10f stagger |
| S7 beat pulse | inverted Expo Out decay (outside the 21) | 30 per beat |
| S7 orbit speed ramp | quartic ramp (outside the 21) | u150–u230, to ~2.2× |
| S8 gather / logo grows / ripple / sweep / title | Cubic In-Out / Expo Out / Quad Out + Sine In-Out / Quad In-Out / Expo Out | 44 / 34 / 56 / 16 / 18 |

## The techniques, scene by scene

### Background and tokens (all scenes)
- Soft blue glow field pushed dark: base `#0B0E14`, glow `#60AAFA`. Not white, not pink, not flat dark blue. Replace the accent and surface with the new product's tokens.
- Example UI tokens: surface `#16181C`, divider `#2F3336`, secondary `#71767B`, accent `#1D9BF0`, success `#00BA7C`, button text `#0F1419`. Font Inter (Display Bold/SemiBold, Regular, Medium).
- Fixed top-centre product logo from scene 4 (f678) to the end: cy 78, scale 0.42, Expo Out 24f from scale 0.6 and 24 px low, opacity Sine In-Out 10f, then a ~1.2 px/1.5 px drift so it never sits dead. Never remove it; it is not pulled in the scene 8 gather.
- Side ambient layer (whole video): six faint dotted columns, three per side at 34/78/122 px from the edge, dot spacing 36 px, radius 2.0–2.9 px, alpha 0.045–0.12 fading toward content, tint `(150,190,235)`. Slow vertical drift 7–9.5 px/s alternating per column plus a travelling brightness wave. Applied after the scene render as a pure function of `f` so it cannot create a discontinuity. Keep alpha low.
- One perspective tilt in the whole video. One ripple cycle. One light sweep, confined to the logo.

### Scenes 1–2: type-on and the composer
- Type-on: headline lands one letter per 2f from f12, each letter rising 8f (Quad Out), cursor blink. **Latin-only:** per-letter landing breaks the joining of Arabic or any connected script; for Arabic, reveal the whole word at once and never move the letters separately.
- Composer: Expo Out arrival 26f from scale 0.92 and 40 px rise. Pieces assemble in order: avatar pop f188, settings row f194, divider draw-on f200, toolbar icons f206 (3f stagger, 6 icons), primary button f218.
- Press: a dot travels f330–360 in an arc, press f362–368 scales the button to 0.95 (Quad Out), release (Back Out), confirmation chip pops f372, the card flies out f390 (28f to 3.45× full-frame coverage).

### Scene 3: card ring and tunnel
- Ring radius 342, 8 slots at 45° (slot 0 = hero at left; features 225° down to 135°). Feature cards 204×204: icon, title, 2–3 skeleton lines.
- Cards fly in from f444 with 2f stagger by rank, ring orbits 105° (Sine In-Out 126f) with camera push 1.05× (Cubic In-Out 78f from f492). Centre logo fades up from f424.
- Ring cards exit radially (Cubic In 12f) starting on scene 3's last frame — that is the seam into scene 4.

### Scene 4: dot map, dot sphere, counter, arcs
- Dot field on a true equirectangular grid (lat 84 to -58, map 1010×400 at centre y 486), about 3,985 dots carrying map position, unit vector, longitude fraction, distance.
- Logo shrinks into the origin dot (Cubic In-Out 20f); origin pulses once.
- Great-circle arcs draw from the origin to 12 destinations (Cubic In-Out 16f, 2f stagger); destinations pop (Back Out 8f); arcs dissolve as the sphere closes. Real destinations only.
- Counter: odometer columns driven by the measured `counter_curve` over 70f; normalise so the final value lands exactly on the target.
- Dot sphere: dots rotate map → sphere, Cubic In-Out 34f per dot from f790, stagger by longitude. Centre (540,470), radius 268, perspective K 0.18, axis tilt 14°, 300f (5 s) per revolution.

### Scene 5: feed cascade and dot-bell
- Sphere → bell (Cubic In-Out 34f, 12f stagger by longitude). Bell centre (540,278), scale 0.85, pivot (200,64), shake from a decaying sine (9°, `e^-3.4u`, 3 Hz).
- 24 cards arrive in a 3D deck: 4 slow (frame 44 + 7k), then 20 in a tightening cascade (spacing 11f, tightening ~0.25f per card, ending near 6f). Each arrival: stack step 14f, bell glow 18f, badge pop 8f; shake on the first and every third cascade card.
- Counter and label leave downward (Expo In 18f, label +2f).

### Scene 6: assistant chat
- Dots → assistant spark mark (Cubic In-Out 34f, 12f stagger). Sent bubble in the accent colour, received bubble in the divider tone, 150 px side margins.
- Question types at 2.4f per character from u = 40. Avatar pops with the first beat (Back Out 10f); typing dots (Sine In-Out, 4f stagger); answer lines rise word by word (Quart Out 10f, 2f stagger), 4 lines at u 136/154/172/190. One key word gets a soft bloom (accent glow, gaussian blur 24 px). **Latin-only:** typing per character is not safe for Arabic; type the word as a whole instead.
- Use a licensed or self-drawn assistant mark; note trademarks.

### Scene 7: live room, orbiting faces, bars
- Answer bubble morphs into a 330 px circle at (540,570) (Cubic In-Out 30f); question bubble becomes a user-face satellite; assistant avatar becomes a satellite (28f, +2f); spark dots collapse to centre (26f, 10f stagger).
- 10 orbiting satellites on 3 ellipses `(a,b,psi,period)`: (395,105,-14,420f), (330,170,32,-330f), (270,235,-70,520f). Faces 96 px, depth scale 0.82–1.15, depth fog to 0.42. Orbit speed ramps to ~2.2× from u150 to u230 (quartic ramp).
- 9 bars, width 16, gap 11, max height 190, grown from the collapse point (Cubic Out 20f, 3f stagger), dancing on the beat (BEAT = 30f, kick = `1 - expo_out`) from u40.
- The picture beat is 120 BPM (30f). Stretch the music to the picture. Never retime the picture to the music.

### Scene 8: gather and logo
Local clock `u8 = f - 1709`; `u8 = 0` is scene 7's last frame, rendered by scene 7 itself.
- Gather: take the scene-7 frame minus background as a signed delta, pull it toward (540,570) with `s = 1 - cubic_inout(u8/44)`, a 16-sample radial zoom blur peaking mid-travel (`v = 1.6 sin(π u8/44)^1.2`), brightness gain to 2.1×, so elements read as light lines pulled in. Exclude the top 140 px (top logo). Dissolve the gathered light over 16f from u8 30.
- Logo: 300 px glyph, `#E7E9EA`, grows Expo Out 34f from u8 20 at the landing point, blue glow burst (radius 190, blur 70, alpha 150) peaking and decaying by u8 90. Breathe `1 + 0.012 sin`, period 60f, to the last frame.
- Grid ripple: one cycle only. 54 px dot grid, ring radius `30 + 820*quad_out(p)` over 56f from u8 44; dot alpha follows a gaussian ring (width 85 px) with Sine In-Out falloff; dots displace 14 px radially and swell r 1.2→3.8.
- Light sweep: once in the video. 25°, 16f (u8 150–166), Quad In-Out, band ~46 px gaussian, **clipped to the logo's alpha**; dim the mark 16% during the pass so the highlight reads. Do not sweep the frame.
- Final hold is a held composition **with motion**: logo breathe plus top-logo drift. No fade, no dim, no dark end — full brightness to the last frame.
- Title card under the mark: line 1 (brand statement) Display Bold 64 px `(240,242,245)` at y 800, entering with the VO; line 2 (the promise) Regular 34 px `(176,190,205)` at y 868, entering on the VO's second sentence. Both land in the reference at **29.1 s** (f1746) and **30.75 s** (f1845). Expo Out 18f, 14 px rise. No subtitle strip, no box. Re-time both from measured VO.

## Audio chain

### Voice-over
- One voice, calm explainer direction: clear, warm, confident, natural pace, slight smile, no hype, no sales energy.
- One WAV per line (24 kHz mono 16-bit), never one long file. Line lengths: one or two sentences per scene. Get the words approved as text before generating any voice.
- Tone: explanatory about the product — not a "download our app" ad.
- Trim 0.15 s of leading silence, 10 ms fades at both ends, no overlap. Measure speech with `silencedetect` (-40 dB, 0.12 s) before choosing start times.
- Reference-build starts (seconds): 0.30, 3.50, 7.60, 11.30, 16.00, 20.90, 24.80, 29.00 — re-derive from new scene starts and measured lengths.
- Reference lines (one per scene; use for length and tone, write new ones for the new product):
  1. "Every conversation starts with one thought."
  2. "You write it, you publish it, and it is live in seconds."
  3. "From there it spreads through feeds, topics, and communities."
  4. "Within hours, it can reach millions of people, in every country."
  5. "Then the replies start coming in. Real people, answering in real time."
  6. "Ask a question, and the assistant answers it right inside the conversation."
  7. "Step into a live room, and the conversation becomes voices."
  8. "This is <Product>. Whatever is happening, it is happening here."

### Sound effects (synthesised in numpy, no samples)
Cue per frame, `t = f/60`:

| Scene | Cue | Frames |
|---|---|---|
| 1 | soft keystroke ticks (2.3 kHz click + noise), slight pitch variation | 12 + 2i, 12 ticks |
| 2 | avatar pop; icon pops (rising pitch, panned); enable pop; mouse swish; press click; two-note blip; fly-out whoosh | 188; 206 + 3k; 218; 330; 362; 372; 390 |
| 3 | clock ticks (tick/tock), one every 15f, 14 of them | 444–624 |
| 4 | logo impact; capital pops; odometer ticks (34, following the counter curve); sphere sweep + shimmer | 680; 700 + 2i; 716–786; 790; 826 |
| 5 | pop per reply card (alternating pan); bell chime (1318 Hz + inharmonic partials) on each shake | 959 + arrival; 959 + shakes |
| 6 | send tone; receive tone; 29 typing ticks; line pops; bloom shimmer | +72; +128; +40…; +136/154/172/190; +196 |
| 7 | kick every 120 BPM beat (7); offbeat hat from beat 3; face/bar pops; riser into logo | 1509 + 30k; …; +34 + 3j and +24 + 3j; +150 |
| 8 | inward falling whoosh; riser; logo impact; chime; shimmer; sweep shimmer + whoosh | 1709; +12; +40; +42; +46; 1859 (+2f) |

Design notes: whooshes = band-passed noise with a moving centre and sine envelope; impacts = 45–135 Hz sine drop plus low-passed noise; chimes = inharmonic partials; shimmers = ~40 random high sine blips. Effects must be clearly audible, never buried, and **no whoosh where a clock tick reads better** (the scene 3 ring moment: ticks, not an airy swoosh). Whooshes and risers are this skill's sound language. The calm-motion and card-montage skills ban them, so keep one sound language per video.

### Music
- Measure tempo (onset-flux comb) and downbeat phase. The reference track was ~110 BPM; the picture beat is 120 BPM and approved, so the music was stretched with `atempo=1.0909091` (pitch preserved) and offset by 0.34 s so its beats land on scene 7's kick frames (f1509 and every 30f).
- Keep music as a separate swappable stem; fade in 1.5 s, fade out 3.5 s.
- Duck under the voice: `1 - 0.45 * vo_envelope` (envelope smoothed 0.15 s / 0.25 s).

### Mix
- Stems VO / music / SFX summed in float: VO about -21 dBFS RMS, music -34 to -38 dBFS RMS, SFX peaks about -14 dBFS.
- Master: raise 2.4 dB, limit at 0.84 linear. Result about -19.1 LUFS integrated, true peak about -1.9 dBFS.
- Mux `-c:v copy -c:a aac -b:a 192k -shortest`. Audio is built separately, so a cue can be nudged and remuxed without re-rendering frames.

## Pipeline, in order

1. Lock the script and scene start frames. Write per-scene renderer functions with the local-clock rule.
2. Build scene by scene. Show each scene before the next; collect the full note list before changing anything.
3. Test frames (`promo.py test <frames>`) and look at a contact sheet of actual pixels before reporting.
4. Chunk-render, encode, decode, run the seam pixel-diff, report the table.
5. VO lines go for approval as text first; then per-line WAVs; then place.
6. Build SFX cues from frame constants, tempo-match the music, mix, mux.
7. Report with the curve named per beat, measured values, flags, and the file as a real attachment.

## Hard-won rules

1. The quality bar is a measured recreation of the Samsung idiom, not a vibe. Anything that reads flat next to it is rejected. Use measured values and real shape morphs.
2. Priority: camera and word movement first, then background, then card detail.
3. Use the named curve library; name the curve on every beat. Flag any curve outside it.
4. Scene-by-scene approval. Never change approved scene content or transitions; new elements slot in without touching approved beats.
5. When asked for one change, change only that, with the same timing and audio.
6. Seams share boundary frames; no holds; verified by pixel-diff; numbers reported.
7. Hand-offs are shape-driven. Fades at hand-offs are banned. Internal dissolves are fine.
8. One perspective tilt, one ripple cycle, one light sweep (in the last scene, inside the logo).
9. No dim, no fade to black at the end. Logo, caption and background stay at full brightness; keep breathe and drift running so the final frames are never dead still.
10. Nothing loud. The mix stays quiet: voice clear, music low and under the voice, effects clearly audible but never above the voice.
11. Do not create accounts on, or retry sign-ins to, the product's own site to screenshot it. Build from public tokens.
12. Report real checkpoints, measured values, the seam table, immediate flags, and a realistic time estimate before starting.

## Pre-send checklist

- [ ] Frame count and duration right (e.g. 1980 frames, 33.0 s), 1080×1080, 60 fps; audio present and same length.
- [ ] Every seam decoded from the final mp4 and diffed; no seam stands out against normal motion.
- [ ] Approved scenes unchanged except the requested change (diff the centre region against the last approved cut).
- [ ] Every beat has a named curve; curves outside the 21 flagged.
- [ ] One ripple, one sweep confined to the logo, one perspective tilt, top logo fixed.
- [ ] Last frames: full brightness, no fade, breathe and drift still moving (luminance of the last 2 s flat).
- [ ] Caption legible and timed to its VO line.
- [ ] Side ambient layer subtle, not distracting at content margins.
- [ ] VO matches approved text exactly; start times do not overlap; each line lands on its scene.
- [ ] SFX clearly audible, VO clear, music low and ducked; about -19 LUFS integrated, true peak under -1 dBFS.
- [ ] Music tempo-matched to the picture beat, not the picture retimed to the music.
- [ ] File attached as a real attachment; caveats stated (what was judged, what is approximate).
