# Visual themes: 101 ready-to-adapt looks

Source: the theme catalog from the saas-motion-kit v1.4 repository (MIT license, copyright 2026 "saas-motion-kit contributors"), files `docs/themes/data/*.json`. Translated and condensed; values (durations, easing curves, sizes, offsets) are kept exactly as published. Theme names stay in English so you can find them in the source.

## What a theme is for

A theme is a complete visual stance: a material, colors assigned by role, signature components, a motion grammar, and a staging of the film's four moments. It is the moodboard for the "Research and inspiration" step.

It combines with the analyzed reference video (REFERENCE.md: rhythm, breakdown, shot lengths) and the brand guidelines (BRAND.md). The brand guidelines always win over the theme for colors, fonts and logo. The theme brings the staging, the material and the motion; you repaint its roles with the brand (teal → primary color, coral → alert or accent color, ink → text). If a theme only works with its original colors (034 all in red, 038 in black and white), say so and suggest another one rather than betray the brand.

Method from the source: shortlist 2 or 3 themes, redraw each one's proof frame with the brand and the real content, choose from those redrawn frames, and note the chosen number and its deviations in the brief. Avoid the themes used in the last five films.

## How to read a catalog entry

- **Shared demo.** All 101 themes tell the same demo for a fictional brand, "Acme Pulse" (an agent that watches metrics). A = hook: too many dashboards (38); R = reveal: the logo lands on the drop; P = proof: the agent finds the anomaly (checkout conversion −18% since 09:42, after deploy #2231) and a human decides with "Roll back" or "Acknowledge"; C = call to action: tagline ("You ship. Pulse watches.", "Every metric. Every minute.", "Caught before customers noticed.") and a "Start free" button. "The anomaly", "Roll back", "logo" and "CTA" refer to these elements; replace them with the real message.
- **Reference tempo.** 120 BPM: beat = 0.5 s, bar = 2 s, eighth note = 0.25 s, sixteenth note = 0.125 s. Drop at 0:08. Square 1:1 format.
- **Role colors.** Teal = brand and watching; coral = anomaly and action; amber = markers; ink = text.
- **Entry structure.** Title: number, name, source category, L = legibility and C = confidence (1 to 3), E = production effort. Then the idea, the 4 key frames (A, R, P, C), the components, the motion with its durations, the risk and its fix.
- **Easing curves.** power2.out, expo.inOut, back.out(1.4), elastic.out(1, .5), sine.inOut, steps(n): GSAP names kept as is.

## Quick-pick index

1. **Data and visualization**: 005, 010, 017, 035, 053, 063, 064, 065, 066, 067, 068, 069, 070, 071, 072.
2. **Screen and product UI**: 001 to 009, 051, 054, 055, 056, 059, 082, 091.
3. **3D and depth**: 010, 022, 023, 024, 026, 027, 052, 057, 093, 098, 100.
4. **Paper, material and craft**: 012, 015, 021, 022, 023, 028, 029, 030, 032, 050, 058, 087, 099.
5. **Typography and editorial**: 011, 013, 014, 016, 017, 018, 019, 020, 041, 053, 083, 084.
6. **Light, optics and signal**: 024, 031, 033, 034, 035, 036, 037, 039, 040, 046, 101.
7. **Cinema and camera**: 034, 038, 061, 093, 094, 095, 096, 097, 098, 100.
8. **Trade and instrument metaphors**: 028, 036, 041 to 050.
9. **Characters and mascots**: 062, 073 to 082.
10. **Eras and graphic movements**: 038, 075, 078, 083 to 092.
11. **Pop and social media tone**: 015, 029, 060, 076, 089, 090, 092, 096.
12. **Understated, premium, keynote**: 020, 024, 051, 053, 061, 084, 086, 100, 101.

Top legibility and confidence (L3 C3): 003, 010, 011, 016, 020, 023, 024, 028, 036, 037, 040, 041, 048, 050, 051, 053, 055, 063, 066, 082, 084, 094, 097, 099, 101.

## Recommended picks

### a) Engineering and technical integration (services company)
Technical credibility, precision, restraint, no clichés; the expertise has to show.
- **014 Blueprint Drawing**: the construction drawing and the dimension line, the language of project owners.
- **057 Isometric World**: a whole installation (control room, venue, signal flow) in one readable shot.
- **056 Workflow Canvas**: the cabling and signal flow diagram, as is.
- **031 Vector-Phosphor Oscilloscope**: the measuring instrument as the set.
- **101 Noise Cancelling**: acoustics and sound treatment, shown directly.
- **053 Editorial Data**: report-grade rigor for references, lead times, installed base.
- **084 Swiss Grid**: institutional seriousness without coldness.
- **052 Depth / 3D**: the layers of a system architecture (network, control, use).

### b) TV opener and on-air branding
Short loops, strong identity, reusable transitions, readable at a glance.
- **087 Cut-Paper Title Sequence**: the very grammar of the title sequence.
- **094 Match Cut**: a rhyming shape that ties a whole family of idents together.
- **011 Split-Flap Board**: program schedule or results, with the clatter.
- **013 LED Dot-Matrix Ticker**: news ticker, scores, scrolling headlines.
- **096 Whip Pan**: bumpers and transitions between segments.
- **086 Art Deco Marquee**: gala, premiere, event show.
- **061 Dark Keynote**: dark set for a magazine or debate show.
- **070 Hex Tile Cartogram**: election night, results by region.

### c) Music video
Motion locked to the music, strong material, one idea carried all the way through.
- **067 Pulsar Ridgeline**: ridges that breathe with the sound.
- **088 Op Art Illusion**: patterns that vibrate in steps on the eighth note.
- **039 Long-Exposure Light Trails**: one light trail per beat.
- **032 Risograph Two-Drum Print**: two inks at 12 fps, album-cover energy.
- **078 Rubber-Hose Gloves**: cycling characters, one cycle per beat.
- **097 Speed Ramp**: fast-forwards and slow motion on the track's breaks.
- **090 Memphis Milano**: colorful maximalism, drops on the eighth note.
- **029 Stop-Motion Paper Collage**: jittery collage, hard cuts on the hits.

### d) Radio and TV broadcast software
Show the real software: rundown, on air, live. Screens with the application's real values.
- **008 Calendar Timeline Scrub**: the rundown is already a timeline; the playhead becomes the live point.
- **044 Air-Traffic Control**: the strip rack as the on-air rundown in master control.
- **005 Light-Mode Data HUD**: monitoring wall, focus on a single indicator.
- **056 Workflow Canvas**: routing sources to outputs.
- **031 Vector-Phosphor Oscilloscope**: audio levels and waveform in the spotlight.
- **006 OS Window Choreography**: the software's modules arranging themselves.
- **002 ⌘K Keyboard Symphony**: the operator drives everything from the keyboard.
- **051 Clean Product Film**: an understated base for a first launch film.

## Catalog of the 101 themes

### 001 Spreadsheet Cinema · product UI · L2 C3 E medium
A living spreadsheet: the selection is the camera, the formula bar is the subtitles.
- Frames: A TOTAL cell at 38 / R cell-pixels draw the logo / P the dotted selection stops on the anomaly, Roll back note / C coral cell.
- Components: formula bar, selection (the human), dotted selection (the agent), error triangle, cell lettering.
- Motion: selection expo.inOut 0.35 s; fill-down staggered by 0.015 s; logo in pixels over 0.6 s, last one on the drop.
- Risk: grid gets noisy at small sizes; frame 6 to 8 columns.

### 002 ⌘K Keyboard Symphony · product UI · L3 C2 E low
A giant command palette over a blurred app; the query is the title, 3D keys strike on the kick drum.
- Frames: A ⌘K lists 38 dashboards / R "pulse" + Enter unfolds the logo / P anomaly row, the human hits ⌥R / C CTA row, coral Enter.
- Components: palette, 3D keys, match highlighting, scope chip, shortcut result.
- Motion: one letter per eighth note, cursor at 530 ms; FLIP re-sort 0.25 s power3.out; key pressed 10 px in 80 ms, elastic return.
- Risk: feels developer-only; use plain language.

### 003 Multiplayer Cursors · product UI · L3 C3 E medium
A shared canvas where the agent's cursor inspects every chart and the on-call human comes in to decide.
- Frames: A a lone cursor drifts away / R cursor dragging the logo / P follow mode, pin on the anomaly, Roll back / C cursors near the CTA.
- Components: named cursors, frame with handles, avatar stack, comment thread, follow-mode frame.
- Motion: Bézier drags 0.6 to 0.9 s sine.inOut, landing on the beat; selection 1.06 → 1 in 0.18 s; follow camera with a 0.2 s lag.
- Risk: beyond 2 or 3 cursors, chaos.

### 004 Code Review Diff · product UI · L2 C3 E low
The story as a pull request: the agent is the check that keeps running after the merge and proposes a rollback.
- Frames: A Friday PR, all green / R the diff adds the product / P failing check, agent comment, Roll back / C Merge turned into the CTA.
- Components: PR header, checks, diff block, agent comment, suggested change.
- Motion: block opens in 0.4 s power2.out; line struck through in 0.3 s; checks 0.5 s apart, failure on the snare.
- Risk: unreadable for non-developers; 2 or 3 simple lines.

### 005 Light-Mode Data HUD · product UI · L1 C3 E medium
A near-white cockpit of sixteen micro-panels; a scan line passes, brackets close in on the one wrong number.
- Frames: A 16 panels "all green, almost" / R scan, logo in the center / P sharp failing panel, coral brackets, Roll back or Acknowledge / C the grid fades out.
- Components: micro-panels, status bar, scan line, corner brackets, hero panel.
- Motion: counters steps(10) 0.6 s, ending power4.out; 960 px scan in 1.2 s linear; others blur from 0 to 6 px, camera 1.1x in 0.8 s.
- Risk: unreadable at small sizes; only one panel large per beat.

### 006 OS Window Choreography · product UI · L2 C2 E medium
The windows are the actors: they stack, spread out Exposé-style, then fly to the dock; the agent stays on top.
- Frames: A cascading windows / R grid, agent window in the center / P coral thread from the deploy to the drop, Roll back / C the logo remains.
- Components: branded chrome, always-on-top window, Exposé grid, thread between windows, click ring.
- Motion: FLIP spread 0.6 s expo.out, 0.04 s stagger; 1.8x zoom on each click, 0.7 s power2.inOut; genie effect in 12 strips.
- Risk: too literal an operating system; restyle the chrome and background.

### 007 Inbox Choreography · product UI · L3 C2 E low
A flooded inbox sorts itself in rhythm down to the agent's one calm email, then inbox zero.
- Frames: A the badge climbs to 147 / R the agent's row snaps in, the others archive / P a single email, one anomaly, click Roll back / C empty-inbox illustration.
- Components: mail row, badge 147 → 0, auto labels, archive swipe, summary email.
- Motion: rows collapse in 0.22 s power2.in on the sixteenth note; swipe in 0.25 s power3.in; counter expo.out over 2 bars.
- Risk: notification cliché; stay typographic and slow on the proof.

### 008 Calendar Timeline Scrub · product UI · L2 C3 E medium
The week as an editing timeline: the agent is a per-minute track, Friday's incident fades out when Tuesday's detection arrives.
- Frames: A Friday, "found 3 days too late" / R back to Tuesday, the agent's track / P coral flag at 09:42, Roll back at 09:48 / C CTA clip.
- Components: days/minutes ruler, playhead, clip blocks, agent track, ghost event, duration bracket.
- Motion: variable-speed scrub with blur; blocks 0.3 s back.out(1.4) on the kick; ghost at 35% in 1 s.
- Risk: the counterfactual must read instantly; three tracks at most.

### 009 Form-Field Macro · product UI · L3 C2 E low
Form controls shot in macro like a product; a giant field shakes, the agent is a toggle switch.
- Frames: A giant dropdown "1 / 38" / R toggle, logo / P field shaking in coral, Roll back selector / C giant button.
- Components: floating-label field, focus ring, list with depth of field, toggle, selector.
- Motion: ring 0 → 14 px with a spring in 0.25 s; 5 px shake, 3 cycles, 0.3 s; 1.2 s dolly sine.inOut, neighbors blurred from 0 to 5 px.
- Risk: looks like a UI-kit demo; the lighting has to carry it.

### 010 Powers-of-Ten Zoom · product UI · L3 C3 E high
One continuous dive into an infinite canvas, from 38 scatter plots down to the one wrong point, then back out.
- Frames: A zoom at 3%, one coral point / R pulse line / P dive to the 09:42 point, Roll back / C pull back, teal ripple.
- Components: point field, nested frames, macro point, minimap, breadcrumb.
- Motion: logarithmic zoom 4 to 6 s, sine.inOut; detail fades in 0.2 s; expo.out pull-back 1.6 s with a distance-based ripple.
- Risk: blurry at very large scales; swap layers at the thresholds.

### 011 Split-Flap Board · typography · L3 C3 E medium
Each metric is a row on a split-flap departures board; one row turns coral and waits for the human decision.
- Frames: A "38 OPEN / 3 READ" / R cascade down to the name / P ON TIME rows, one locks in coral, ROLL BACK / C tagline row by row.
- Components: hinged flap, metric · value · status row, ON TIME / HELD statuses, hero row, action flaps.
- Motion: top rotateX 0 → −90° power2.in 60 ms, bottom power2.out 60 ms; 30 ms per cell, 120 ms between rows; 4° bounce back.out(3) 120 ms.
- Risk: has to feel mechanical even with the sound off.

### 012 Thermal Receipt · typography · L2 C3 E low
The agent prints one continuous receipt; the paper stops on the wrong line, a coral circle goes around it.
- Frames: A receipt full of SKIPPED / R header with a dithered logo / P anomaly in coral, pause, circle, ROLL BACK / C torn receipt.
- Components: paper strip, lines of 32 to 34 characters, black/coral print head, 1-bit header, marker circle.
- Motion: one line per sixteenth note, steps(1), 70 ms; line revealed in 90 ms; one-bar pause, tear at −4° in 400 ms power3.out.
- Risk: tall strip versus square format; about 12 lines.

### 013 LED Dot-Matrix Ticker · typography · L3 C2 E medium
An LED sign scrolls the metrics until one freezes and inverts into an alert block.
- Frames: A amber ticker "38 OPEN TABS" / R diagonal wavefront lights up the name / P inverted coral block with −18%, lit ROLL BACK button / C CTA frame that traces itself.
- Components: 80-column grid on a 12 px pitch, 5×7 font, ticker, inverted block, pixel sparkline, arcade buttons.
- Motion: 12 px steps, 8 per beat; diagonal light-up at 8 ms per LED; 3 blinks of 150 ms then hold.
- Risk: retro gimmick; short copy, strict palette.

### 014 Blueprint Drawing · typography · L2 C3 E medium
The product drawn like a machined part; the out-of-tolerance metric gets a revision cloud.
- Frames: A title block "INSPECTED 3 / 38" / R the logo being constructed / P out-of-tolerance curve, −18% dimension, ROLL BACK box / C CTA box.
- Components: drafting grid 30 / 150 px, isometric exploded view, dimensions, callout balloons, tolerance band, title block.
- Motion: lines in 400 to 700 ms power1.inOut, staggered by an eighth note; explode expo.out 900 ms; dimensions in 200 ms power3.out.
- Risk: thin lines flicker; 2 px minimum.

### 015 Rubber Stamp & Riso Ink · typography · L3 C2 E low
Two riso inks, two stamps: WATCHED on every healthy card, coral HOLD on the anomaly.
- Frames: A "FOUND TOO LATE" / R name in two passes, seal / P WATCHED everywhere, HOLD on the anomaly, ROLL BACK / C CTA stamp.
- Components: misregistered plates, halftone disc, worn stamp, round seal, inspection card, grainy paper.
- Motion: stamp 1.4 → 1 in 120 ms power4.in + 3 px shake, always on a hit; plate drifting 1 to 3 px; impression at 40% in 300 ms.
- Risk: the zine spirit undermines precision; rigid layout.

### 016 Proofreader's Redline · typography · L3 C3 E medium
The metrics as a printer's proof: the agent strikes out the wrong number in pen, writes the right one, the human initials it.
- Frames: A the pen corrects "check" to "open", note "38 open, 3 read" / R name set in place, double underline / P 3.1% struck out, 2.5% written in, margin note, initials on Roll back / C "before" circled.
- Components: page with numbered lines, strike-through and correction, circle, margin note, mono table, boxed initials.
- Motion: stroke 250 to 500 ms power2.out, one per beat; correction rises in 200 ms; note placed back.out 300 ms.
- Risk: three marks per shot at most.

### 017 Variable-Font Data Morph · typography · L2 C2 E medium
The font weight is the data: a wave sweeps across a grid of numbers, the one that stays bold is the anomaly.
- Frames: A numbers all the same weight / R diagonal wave, name in 800 and 200 / P one number stays at 800 in coral and becomes "−18%" / C tagline in a weight ramp.
- Components: 12-column grid in a variable font 200 to 800, wavefront, haloed number, axis legend, 170 px hero number.
- Motion: weight 200 → 800 → 200, 60 ms per column, one bar to cross; anomaly pulsing 800 ↔ 700; scale-up 1 → 3.6 in 800 ms expo.out.
- Risk: subtle weights lost in compression; use steps of 200, 500, 800.

### 018 Typographic Window Reveal · typography · L3 C2 E low
Giant numbers act as windows onto the product; you change scenes by diving into the counter of a letter.
- Frames: A giant "38" filled with dashboards / R dive, giant "Pulse" / P the curve inside a giant "−18%" turns coral / C the product inside a giant "0".
- Components: glyph mask 340 to 900 px, inner scene, counter as portal, outline offset 3 px, mono captions.
- Motion: mask 1 → 40 power4.in 700 ms, cut on the drop; inner parallax 0.3x; number wipe in 250 ms.
- Risk: every fact must also appear in a caption.

### 019 Guilloche Banknote Engraving · typography · L2 C3 E medium
Every frame printed like a banknote; a UV sweep breaks a ring of the rosette and reveals the hidden context.
- Frames: A "38 DASHBOARDS" banknote, serial no. 000038 / R rosettes, watermark showing the logo / P broken ring in coral, UV band over the context, Roll back plate / C guilloche CTA plate.
- Components: guilloche rosette, microtext, hatched engraved number, watermark, serial number, UV band.
- Motion: rosette on a 4 s loop; UV band 600 ms power2.inOut; serial number on the sixteenth note, locked on the downbeat.
- Risk: aliasing; lines of about 2 px.

### 020 Museum Specimen Labels · typography · L3 C3 E low
Each anomaly becomes a museum piece, pinned under glass with a crisp wall label.
- Frames: A wall of dashboards, label "Untitled (38 Dashboards)" / R spotlight on the embossed name / P chart in a display case, coral pin, label no. PL-2231, Roll back / C exit wall.
- Components: specimen under glass, wall label, mono catalog code, coral pin, display case and plinth, signage.
- Motion: labels slide 40 px power3.out 500 ms; spotlight 800 ms sine.inOut; dolly one piece per bar.
- Risk: slow pacing; everything lands on the beat.

### 021 Clay Studio · material · L3 C2 E low
Slabs of matte modeling clay on a felt table; the agent's sculpting tool pokes the one lumpy coral tile.
- Frames: A pile of tiles, slab "38 open" / R the logo squashes onto a plinth / P the tool pokes the coral slab, Roll back gets pressed / C coral clay pill.
- Components: slab with 42 px radius, fingerprint grain (feTurbulence), clay numbers, rolled-coil curve, sculpting tool, button that sinks 6 px.
- Motion: scaleY 0.82 → 1.06 → 1 elastic.out(1, .5) 0.5 s; ±1 px boil in steps(12); press 0.12 s power2.out.
- Risk: childish if the palette drifts to pastel.

### 022 Pop-up Book · material · L2 C3 E medium
A pop-up book where the metrics rise from the spine; the anomaly springs up with a pull tab.
- Frames: A supports rising / R page turn, logo medallion / P short coral bar, pennant, the human pulls Roll back / C book closed.
- Components: CSS 3D spread, V-fold support, fold shadow, cut-out sun, pennant, coral pull tab.
- Motion: page rotateY 0 → −180° power2.inOut 0.9 s started 0.9 s early; supports back.out(1.4) 0.45 s, staggered by 0.12 s; the pull tab drives the pennant with no easing.
- Risk: tilted text shrinks.

### 023 Origami · material · L3 C3 E medium
A single sheet folds throughout the film; the anomaly is printed inside a half-open fold.
- Frames: A accordion of dashboards / R four flaps around the logo / P fold half-open at 30° on the coral face, Roll back label / C sealed envelope.
- Components: fold panel, telegraphed crease line, facet shading, coral inner face, dog-eared button.
- Motion: unfold power3.inOut 0.45 s, 0.25 s stagger; crease telegraphed 4 frames ahead; fold 0 → 30° expo.out 0.3 s, held 1 s.
- Risk: diagonal folds are tricky in CSS 3D.

### 024 Glass Loupe & Refraction · material · L3 C3 E high
An optical loupe glides over a calm dashboard and reveals the anomaly, invisible outside the glass.
- Frames: A loupe over 38 calm thumbnails / R logo magnified and dispersed / P 3.1% refracts into "−18%", hanging tag / C loupe at rest.
- Components: lens (or a magnified DOM copy), metal rim, red/cyan dispersion, Fresnel edge, hidden ink.
- Motion: glide sine.inOut 3 s; magnification 1 → 1.8 expo.out 0.3 s; dispersion 0 → 8 px → 0 over 3 frames.
- Risk: true refraction needs WebGL; DOM fallback aligned to the pixel.

### 025 Liquid Metaball · material · L2 C2 E medium
The metrics flow as glossy droplets toward a calm pool; the anomaly is a bead that refuses to merge.
- Frames: A scattered droplets, one escapes / R merge, the logo emerges / P the coral bead refuses, Roll back card / C CTA droplet.
- Components: "goo" filter, droplet with highlight, channel, pool, bead with ripples, labels outside the filter.
- Motion: droplets power1.in, 0.06 s stagger; merge elastic.out(1, .4) 0.6 s; rejection ±8% as a damped sine over 0.5 s.
- Risk: the filter blurs text; keep text outside the filter.

### 026 Pixel-to-Voxel · material · L2 C2 E high
Flat pixel dashboards extrude into a voxel city; the anomalous tower ejects a coral cube.
- Frames: A flat mosaic / R the ground ripples into 3D, logo tower / P voxel ejection, ghost cubes, Roll back / C stack of voxels.
- Components: pixel grid, extrusion wave, towers (height = value), rogue voxel, ghost cubes, block button.
- Motion: extrusion staggered by distance × 0.015 s, back.out(2) 0.4 s; fall power2.in 0.25 s per eighth note; linear 20° orbit over 8 bars.
- Risk: Three.js and precomputed physics; 5 towers at most.

### 027 Tilt-Shift Diorama · material · L2 C2 E medium
A miniature city under a tilt-shift lens; the focus goes to the sign that dropped.
- Frames: A the sharp band searches across the rooftops / R the agent's van in focus / P the sign on the square, then a tiny operator pressing Roll back / C logo sign.
- Components: scale model (35° camera), focus band, rooftop screens, agent vehicle, miniature operator, bokeh.
- Motion: focus pull power2.inOut 0.8 s (replaces cuts); characters in steps(12); slow linear dolly over 8 bars.
- Risk: text limited to the sharp band.

### 028 Marble-Run Machine · material · L3 C3 E medium
A cardboard marble run; the faulty marble is diverted into an inspection cup.
- Frames: A fallen marbles "Found on Friday" / R hopper under the logo / P successive gates, the flipper diverts the coral marble, Roll back / C finish bell.
- Components: track, glass marble, stenciled gate, flipper, inspection cup, bell.
- Motion: descents power1.in; one gate per beat, each one triggers the next; flipper 0 → 40° in 0.12 s back.out(3).
- Risk: 4 gates and 1 flipper at most.

### 029 Stop-Motion Paper Collage · material · L2 C2 E low
Photocopies and cut-out words, ransom-note style; the wrong value is replaced by a circled clipping.
- Frames: A cut-out words, "38" slapped down / R taped-on logo, misregistered riso / P value cut out, "−18%" pasted in, thumbtack on Roll back / C pinned CTA.
- Components: torn edges with hard shadows, halftone photocopy, cut-out words, flat color fills offset 6 to 8 px, Dymo label.
- Motion: boil at 12 fps ±1 px; entrance in 3 frames with no easing; replacement as a hard cut.
- Risk: raw; numbers must be typeset.

### 030 Stitch & Thread · material · L2 C3 E medium
Metrics embroidered in cross-stitch; a seam ripper undoes the coral stitches of the drop.
- Frames: A hoop of embroidered mini-dashboards / R logo patch / P coral curve unpicked, sewn-in label, Roll back button / C embroidered CTA label.
- Components: linen, cross-stitch, needle and thread (the agent), seam ripper, sewn-in label, four-hole button.
- Motion: stitches in steps at 12 fps, one row per beat; needle 0.15 s on the sixteenth note; thread yanked power2.in 0.3 s.
- Risk: embroidered numbers look noisy; put values on typeset labels.

### 031 Vector-Phosphor Oscilloscope · light · L2 C2 E medium
A single electron beam draws the film; the anomaly is the trace turning coral.
- Frames: A unstable sine waves / R trace locked onto the logo / P drop, cursors "ΔY −18%", Roll back key / C Lissajous.
- Components: 10×8 graticule, glowing beam, persistence of 3 to 5 copies, measurement cursors, front panel with keys.
- Motion: linear trace, one sweep per bar; persistence 0.6 / 0.35 / 0.15 offset by 40 to 80 ms; 6 frames of jitter then lock on the drop.
- Risk: thin lines bleed; 3 px minimum.

### 032 Risograph Two-Drum Print · light · L3 C2 E low
Two riso inks: the first drum prints the dashboards, the second (coral) only strikes where something is wrong.
- Frames: A twelve halftone tiles / R halftone disc, name in two plates / P the coral pass only hits the anomaly, FLAGGED stamp / C misregistered CTA block.
- Components: grainy paper, teal 45° and coral 15° halftones, title offset 3 to 8 px, crop marks, round stamp.
- Motion: coral plate 4 frames after the teal one, everything at 12 fps; 1 to 2 px drift; halftone growing power2.out 0.5 s.
- Risk: light for B2B; numbers in mono.

### 033 ASCII / Dither Resolve · light · L2 C2 E medium
Everything starts as coarse characters and sharpens into a crisp UI, except one coral cluster that refuses.
- Frames: A dashboards in scrambled ASCII / R teal seam, logo sharp / P metrics resolved, the drop stays as characters, card / C characters pushed to the edges.
- Components: character ramp, "RES 32 → 4 px" indicator, seam, coral cluster, resolved chips.
- Motion: cell 32 → 4 px in steps(6), one step per beat; 60 ms per character; wipe expo.inOut 0.6 s on the drop.
- Risk: moiré; cells of at least 8 px.

### 034 Darkroom Development · light · L2 C3 E medium
Under the red safelight, the print develops in the tray, but the coral mark on the problem is already there.
- Frames: A underexposed prints / R lights on, logo / P the curve develops, the coral circle is already there / C "Resolved in 6 min".
- Components: red vignette, rippling tray (feDisplacementMap), latent image, pre-developed mark, drying line.
- Motion: contrast 0.1 → 1 sine.inOut over 4 s; ripples 6 → 0 in 1 s; red → white cut on the drop, 2 overexposed frames.
- Risk: brand color absent until the lights come on.

### 035 Point Cloud · light · L3 C2 E high
Thousands of particles shift from a swarm of dashboards to the pulse line and then to a chart, where three embers refuse to settle.
- Frames: A swirl, "2,418 events/s" / R pulse line / P stacks too short, three embers / C orbiting ring.
- Components: 10,000 to 20,000 points, target shapes, coral embers, expected-level rings, counter.
- Motion: morph power3.inOut 1.6 s from the drop; drift +20% on every kick; camera push expo.out 0.8 s.
- Risk: "AI dust" cliché; always resolve into a readable shape.

### 036 Sonar Sweep · light · L3 C3 E low
A calm screen whose beam rotates endlessly; an echo comes back in coral for a human to decide.
- Frames: A screen off, "nobody is watching" / R beam lights up from the logo / P one coral echo, "Contact 07" card, Roll back / C full-frame screen.
- Components: rings named by metric, conical beam with a trail, fading echoes, ping rings, contact card.
- Motion: linear 360° over 2 bars (the metronome); echo 1 → 0.15 in one rotation; three pings power2.out on three kicks.
- Risk: military connotation; no crosshairs, no targeting.

### 037 X-Ray / Thermal Scanner · light · L3 C3 E medium
On the surface everything says OK; inside the scanner band, the user journey appears as bones and one bone is fractured.
- Frames: A six "OK" cards / R scanner band, logo / P journey bones, fracture, "RISK 0.87", Roll back / C the image cools down.
- Components: surface cards, scanner band, journey skeleton, coral fracture, thermal palette.
- Motion: window at constant speed, one width per bar; thermal switch in 400 ms; hot spot 0.9 → 1.1 on a 1.2 s loop.
- Risk: medical imagery causes anxiety; small fractures, always resolved.

### 038 Noir · light · L2 C2 E medium
A 1940s detective film: the agent reads every file at night, circles the clue in coral, the human decides at dawn.
- Frames: A venetian-blind shadows over files / R light behind a frosted door bearing the logo / P evidence board, coral string to the deploy, memo "Your call, boss." / C the blinds open onto daylight.
- Components: venetian-blind gobo, hard spotlight, case files, frosted door, evidence board, memo.
- Motion: blinds tilting 4° power1.inOut 1.5 s; lamp ±6° over 3 s; 0.5 px gate weave and grain at 24 fps.
- Risk: suggests fraud; talk about an error, end in broad daylight.

### 039 Long-Exposure Light Trails · light · L2 C2 E medium
A long-exposure night photo: the metrics are trails heading to the vanishing point, one leaves its lane.
- Frames: A gantries rushing past, shutter closed / R shutter open, logo sign / P a trail veers off in coral dashes, Roll back / C iris closed, print "caught on record".
- Components: road in perspective, light tubes, gantry signs, deviating trail, shutter readout, white-bordered print.
- Motion: one trail per beat; perspective 1 → 1.4 expo.in before the drop; black iris 0.25 s.
- Risk: synthwave cliché; no pink, no purple.

### 040 Under the Microscope · light · L3 C3 E low
The metrics as samples under an eyepiece; from 4x to 40x, in darkfield only the anomaly fluoresces.
- Frames: A blurry cells at 4x / R switch to 10x, logo sharp / P at 40x the anomaly fluoresces coral, slide label, Roll back / C back to 1x.
- Components: eyepiece mask, 4x → 40x → 1x indicator, numbered cells, fluorescence channel, slide label, scale bar.
- Motion: blur 8 → 0 px power2.out 0.5 s; objective change as a cut with a 3-frame flash; Brownian drift.
- Risk: the biology muddies the meaning; numbered samples.

### 041 The Editor's Pass · metaphor · L3 C3 E low
The metrics summary as a proof; an invisible proofreader marks the wrong number, a human initials it.
- Frames: A proof never read / R caret placing the name / P teal check marks, squiggle and circle on the anomaly, Roll back and initials / C OK TO SHIP stamp.
- Components: numbered proof, wavy underline, circled number, margin query, exact proofreading marks, initials.
- Motion: strokes 0.5 to 0.7 s power2.inOut on the downbeats; linear squiggle 1 s; note typed in steps(18) over one bar.
- Risk: drifts toward highlighter; keep the marks exact.

### 042 Security Belt Scan · metaphor · L3 C2 E medium
Each release rides a conveyor through an X-ray gate; the coral package is diverted to a human.
- Frames: A 38 tiles with no scanner / R the gate lights up at the logo / P the faulty release glows, diverted, monitor, Roll back / C belt of checked packages.
- Components: slatted belt (the metronome), gate, X-ray window, detection frame, diverter arm, monitor.
- Motion: one slat per eighth note, linear; 0.4 s wipe per object; arm 26° back.out(1.6) 0.3 s.
- Risk: suspicion; objects only, never people.

### 043 The Weather Forecast · metaphor · L2 C2 E medium
Product health as a Doppler map; a storm cell grows, a presenter makes the call, clear skies.
- Frames: A Friday turns stormy / R first radar sweep / P coral cell, data block, Roll back / C "FRI · CLEAR".
- Components: 5-day strip, radar (rings = delay, sectors = metrics), conical beam, storm cell, presenter bar.
- Motion: 360° in 3.2 s linear; cells light up as the beam passes, fade 95% → 12% in 1.5 s; dissipation staggered by 0.08 s.
- Risk: five sectors at most, sunny ending.

### 044 Air-Traffic Control · metaphor · L2 C3 E medium
Each metric is a flight on a calm radar console; the one in conflict is put on hold and the controller clears it.
- Frames: A overflowing rack, "UNWATCHED" / R the logo becomes the tower / P coral echo in an amber frame, strip on HOLD, Roll back / C CLEARED stamp.
- Components: flight strip, ACTIVE / HOLD rack, PPI radar, data tag, conflict frame, stamp.
- Motion: strips back.out(1.4) 0.25 s on the hi-hat; echoes at 70 / 45 / 25%; frame at 2 Hz for 1 s.
- Risk: 8 strips and 5 echoes at most.

### 045 The Lighthouse · metaphor · L2 C3 E high
A logo lighthouse sweeps a sea of numbers and reveals a reef; the keeper turns the release around.
- Frames: A lighthouse dark, ship run aground / R the lantern lights up / P coral rock ahead of the release, Roll back, the ship turns / C harbor lights.
- Components: lighthouse, beam (also a mask), waves of numbers, rocks, release ship, keeper card.
- Motion: beam ±40° over 4 s sine.inOut; rocks held at 40%; waves on an 8 s loop.
- Risk: lone AI; always show the keeper.

### 046 Conservator's UV Lamp · metaphor · L2 C3 E medium
The dashboards hung like flawless canvases; a UV lamp reveals the painted-over number.
- Frames: A gallery, "inspection: never" / R UV lamp, fluorescent name / P the real curve appears, loupe on −18%, condition report, Roll back / C warm light on the logo.
- Components: gilt frame, UV pool (the agent), fluorescent layer, 2.5x loupe, condition report, decision.
- Motion: lamp 2.5 s power1.inOut; fluorescence in 0.3 s, afterglow 0.8 s; loupe back.out(1.7) 0.35 s.
- Risk: drifts into sci-fi; keep the museum understated.

### 047 The Safety Net · metaphor · L3 C2 E high
A stylized big top: a metric token slips, a net made of data lines catches it.
- Frames: A "No net?", the token falls / R net unrolled from the logo knot / P the net sags, the ringmaster touches Roll back / C tokens in the air.
- Components: big top, faceless trapeze artists, tokens, data net, catch ripple, decision card.
- Motion: trapeze ±22° over 2 bars; net −40 px then elastic.out(1, 0.35) 0.9 s; relaunch in an arc 0.8 s.
- Risk: seems to blame the team; the fault comes from the deploy.

### 048 GPS Reroute · metaphor · L3 C3 E medium
Going to production is a route; the agent sees the hazard, shows "Rerouting…", the human confirms.
- Frames: A "Arriving Friday, too late" / R tilted map, logo / P hazard pin, "Rerouting…", Roll back / C finish flag.
- Components: map at 48°, route ribbon, navigation banner, "−18%" pin, "customers on time" chip.
- Motion: linear trace over 4 s, camera smoothed at 0.12; 6° rotation; new route 0.35 s expo.out.
- Risk: the AI would seem to act alone; show the human confirmation.

### 049 The Conductor's Score · metaphor · L2 C3 E medium
Each staff is a metric; the checkout note sounds off and climbs back up on the human's cue.
- Frames: A 38-part score, "nobody is conducting" / R baton beam on the drop / P the note drops below the staff, coral circle, Roll back, it climbs back / C double bar line, "fine.".
- Components: named staves, number-notes, baton as playhead, dissonance circle, ghost note, final bar line.
- Motion: notes 1 → 1.15 → 1 as the baton passes; beam 0.6 s power2.out; note ±4° then elastic.out(1, 0.5) 0.6 s.
- Risk: with the sound off, the wrong note must still be visible.

### 050 The Tailor's Fitting · metaphor · L3 C3 E medium
"Measure twice, cut once": the chalk marks the metric that doesn't fit, the scissors wait for human approval.
- Frames: A fabric cut crooked / R tape measure unrolled from the logo tip / P chalk cross, pins, Roll back / C a clean cut.
- Components: tape measure, wool remnant, coral chalk, pins, swing tag, scissors and woven label.
- Motion: tape power3.out 0.6 s on the drop; dotted chalk 0.4 s; cut expo.inOut 0.5 s.
- Risk: off-topic if rustic; stay precise.

### 051 Clean Product Film · signature · L3 C3 E low
The airy baseline: real UI on warm white, soft color clouds, one coral line, one human click.
- Frames: A notification cards / R the tagline becomes the logo / P coral line, cursor on Roll back / C coral pill.
- Components: blurred clouds (never flat fills), r24 card with a double shadow, product window, anomaly line, serif title with one italic word.
- Motion: one word per eighth note, 24 px rise power3.out 0.35 s; cards 60 px back.out(1.2) 0.5 s, one per beat; zoom 0.6 → 1 expo.inOut over one bar.
- Risk: generic; cuts, shadows and typography must be flawless.

### 052 Depth / 3D · signature · L2 C3 E high
Glass plates in perspective: the dashboard on the floor, the agent as an audit layer floating above.
- Frames: A exploded stack / R planes merged into a logo plate / P coral stroke on the anomaly / C depth flattened.
- Components: white glass 74% r22, stack at 120 to 150 px in Z, dotted rails, ghost echoes, audit layer at ~300 px.
- Motion: Z −400 → 0 and 20° → 0° expo.out 0.6 s, one per beat; orbit −34° → −28° sine.inOut over 2 bars; stroke 0.25 s power2.in, ripple 0.4 s.
- Risk: tilted text unreadable on phones.

### 053 Editorial Data · signature · L3 C3 E low
A Swiss financial report come to life: hairline grid, giant mono numbers, a single accent per frame.
- Frames: A counter at ×38 / R name as a publication masthead / P annotated chart, −18% in coral / C colophon.
- Components: 12 × 80 px grid at 7%, header, 230 to 300 px hero number, perforated strip, annotated chart.
- Motion: blocks through a mask power4.out 0.5 s; counter one step per beat in steps(1); trace over one bar, number 1.08 → 1 in 0.2 s.
- Risk: static report; strict rhythm, one accent per frame.

### 054 Agent Chat · signature · L3 C2 E medium
A single chat window: the agent writes first, the anomaly arrives as a tool card.
- Frames: A unanswered team questions / R the agent comes online / P tool card, the user replies "Roll back." / C the CTA is the last bubble.
- Components: human and agent bubbles, typing indicator, tool card (coral banner, big number, bullets), system note, input field.
- Motion: bubble .9 → 1 back.out(1.6) 0.3 s, one per beat; thread power2.out 0.25 s; card unfolds 0.5 s power3.out.
- Risk: generic chatbot demo; the card and the decision are the heroes.

### 055 Bento Grid · signature · L3 C3 E medium
A 6×6 bento of tiles, one message per tile, that collapses into a hero tile on the drop.
- Frames: A pain-point tiles / R logo tile / P −18% tile snaps in / C summary bento.
- Components: 6×6 shell (radius 16, gutter 16, margin 28), anchor tile, number tile 80 to 130 px, anomaly tile.
- Motion: cascade .92 → 1 power2.out 0.4 s, 70 ms stagger; one one-bar loop per tile; collapse expo.in 0.5 s right on the drop.
- Risk: only one anchor per frame.

### 056 Workflow Canvas · signature · L2 C3 E medium
A dark node canvas: packets hop on the beat, a coral branch hands the anomaly to a human.
- Frames: A broken red cables / R teal cables to the logo node / P dotted audit link, coral branch to Roll back / C minimap.
- Components: navy canvas with 36 px dots, r28 nodes, 4-color status ring, cable and packet, audit link, exception branch.
- Motion: one cable per beat power1.inOut; cables straighten in 0.3 s expo.out; camera pans and zooms only.
- Risk: 7 nodes and one exception at most.

### 057 Isometric World · signature · L2 C2 E high
A floating isometric factory: the flow on a conveyor, the agent as a glass layer, one coral cube diverted.
- Frames: A cluttered isometric office / R platform built, small robot / P a cube comes out coral at the gate, Roll back / C miniature view all green.
- Components: three-tone platform (2:1 grid), conveyor with cubes, audit layer, watcher robot, gate, pinned labels.
- Motion: camera on the 30° axes, sine.inOut over 2 bars; rows −40 px back.out(1.4) 0.35 s; arm 35° in 0.12 s.
- Risk: long to produce, labels lost on phones.

### 058 Hand-Drawn Marker · signature · L3 C2 E medium
Marker scribbles for the problem, an eraser on the drop, crisp UI and a coral circle for the proof.
- Frames: A to-do list crossed out, "38 tabs!!" / R eraser, inked logo / P sketch turned into a panel, circle on the anomaly, sticky note "Roll back?" / C one underline.
- Components: dot-grid paper, red circle, strike-through and arrow, amber highlighter at 40%, sketch → real seam, sticky note.
- Motion: strokes 0.3 to 0.5 s with 1 to 2 px of boil; eraser in one beat on the drop; sticky note back.out(2) 0.25 s.
- Risk: childish; numbers must be typeset.

### 059 Mobile Notifications · signature · L2 C3 E medium
The phone as the stage: a lock screen buried in banners, then a live activity that isolates the anomaly.
- Frames: A Friday's banners / R the icon opens / P the island expands, coral segment, Roll back / C the island becomes the CTA.
- Components: cropped device (corners 112 − 14 = 98), island, live activity, frosted banners.
- Motion: banners back.out(1.3) 0.35 s, one per beat; spring island (300 / 22) ≈ 0.45 s; rolling numbers in 0.3 s.
- Risk: tiny in 1:1; frame tight.

### 060 Neo-Brutalist · signature · L3 C2 E low
Hard shadows, thick outlines, stickers and a marquee: loud cards that press down on every beat.
- Frames: A blocks slamming in, "38 tabs" starburst / R the stack slams, the tagline snaps in / P coral card pops back out, ROLL BACK click / C taped logo card.
- Components: card with 5 px outline and 9 px shadow with no blur, block title, stickers and stars, tape, scrolling marquee.
- Motion: entrance in steps(3) at 12 fps, 0.25 s; 9 px press in 0.1 s on every downbeat; marquee at 240 px/s.
- Risk: undermines trust; rigid grid, straight numbers.

### 061 Dark Keynote · signature · L2 C3 E medium
A navy keynote stage: one spotlight per frame, a teal rim light that turns coral when the agent finds something.
- Frames: A spotlight on the question / R rim light on, logo / P the rim light turns coral / C warm glow on the floor.
- Components: #0C1830 background (never pure black), cone of light, conic rim light, tilted glass, depth of field, ~16% grain.
- Motion: spotlight in 2 frames + 0.4 s flicker; rim light on one beat, 360° over 8 bars; focus pull 0.6 s.
- Risk: banding in compression; grain, a single coral moment.

### 062 Mascot Agent · signature · L3 C2 E high
The agent as an understated character born from the logo's dot, pointing at the anomaly with its eyes.
- Frames: A no mascot / R the logo's dot becomes the mascot / P eyes wide on the anomaly / C gaze toward the CTA.
- Components: ellipse body (never a face on the logo), five eye states, ±16% squash and stretch, eyeline, small hands.
- Motion: birth in an arc over 3 beats, back.out(2); eyes in 0.2 s power2.out; blink 0.12 s, −40 px hop in 0.35 s.
- Risk: childish, costly animation.

### 063 Isotype Unit Chart · data · L3 C3 E low
Statistics as Neurath-style pictograms; the anomaly is two missing baskets.
- Frames: A 38 pictograms, one coral / R Isotype arrow toward the logo / P 10 baskets before, 8.2 after, missing ones dotted, Roll back / C builders and logo.
- Components: fixed-quantity pictogram, cut pictogram, dotted ghost, mono FIG. caption, reading key, Isotype arrow.
- Motion: stamps 1.15 → 1 on the sixteenth note, back.out(2); collapse power3.in 0.5 s; ghosts in 0.25 s on the snare.
- Risk: childish without a strict grid.

### 064 Bar Chart Race · data · L3 C2 E medium
A TV-style ranking race; the agent enters in first place, the failing metric tumbles down.
- Frames: A race for attention / R teal bar in the lead / P drop from 1st to 5th place in coral, Roll back / C "Resolved in 6 min".
- Components: race bar, giant ghost clock, ▲/▼ chip, speed lines, falling trail, bubble.
- Motion: rank swap power2.inOut 0.5 s; entrance expo.out 0.4 s on the drop; clock every 0.25 s.
- Risk: beyond 6 moving bars, unreadable.

### 065 Sankey Leak · data · L2 C3 E medium
Minard-style flow ribbons; the anomaly is a coral leak breaking away from a stage.
- Frames: A tangled gray ribbons / R braid toward the logo node / P four stages, coral band leaking, Roll back / C the channel becomes the CTA.
- Components: ribbon (width = volume), stage node, gradient exit, coral leak, bubble, final node = CTA.
- Motion: wipe power1.inOut 0.5 s per stage; braid expo.inOut 0.75 s up to the drop; leak elastic.out(1,0.6) 0.6 s.
- Risk: 4 stages and one leak at most.

### 066 Small Multiples · data · L3 C3 E low
A Tufte-style grid of sparklines, same scale everywhere; a single tile breaks the pattern.
- Frames: A mini-charts on mismatched scales / R 14 tiles aligned to one scale / P a single tile breaks at 09:42, Roll back / C calm strip.
- Components: identical tile, shared baseline, 4 px coral frame, 09:42 marker, 20 px mono label.
- Motion: diagonal cascade 0.03 s, power2.out 0.35 s; rescale expo.inOut 0.5 s; shared trace over 4 beats, break on the 3rd.
- Risk: static; the anomalous tile carries the motion.

### 067 Pulsar Ridgeline · data · L2 C2 E medium
Stacked ridges in the style of Unknown Pleasures; the peaks flatten at the minute of the deploy.
- Frames: A wall of noisy ridges / R the front ridge becomes the pulse line / P coral ridge at 09:42, flatter peaks afterward / C calm field.
- Components: filled ridges that occlude each other, signal ridge, mono time gutter, event ridge, near-black background.
- Motion: one ridge per eighth note, 17 px rise power1.out; morph expo.inOut 0.75 s; flattening scaleY 0.42 sine.inOut 0.5 s.
- Risk: the pop-culture reference overwhelms the product; label the data.

### 068 Rosling Bubble Trails · data · L2 C3 E medium
Gapminder-style bubbles and trails under a watermark clock; one bubble sinks at 09:42.
- Frames: A gray bubbles under "FRI" / R all drawn in by the agent's bubble / P the bubble dives with its trail, Roll back / C it climbs back at 09:48.
- Components: bubble (size = volume), ghost trail, watermark clock, big teal bubble, L-shaped axes, decision strip.
- Motion: linear positions on each beat; copy at 30% every 0.25 s; clock frozen with a 1.03 bump.
- Risk: only label the bubble that matters.

### 069 Trace Waterfall · data · L2 C3 E medium
A tracing tool: a log stream, then a waterfall of spans, including one coral span that explains the drop.
- Frames: A log with an ignored WARN / R "acme.pulse watch()" as the root span / P coral span too long, agent card, Roll back / C green span, 6 min.
- Components: 20 px mono log line, indented span, time ruler, hot span, card with an accent edge, resolved span.
- Motion: −38 px every 0.25 s in steps(1); spans power3.out 0.3 s, children at 0.125 s; card back.out(1.4) 0.4 s.
- Risk: engineers only; the card must dominate.

### 070 Hex Tile Cartogram · data · L3 C2 E medium
A newsroom hexagon map; one tile's drop spreads to its neighbors.
- Frames: A nine random colors / R teal ripples from the logo hexagon / P tile W2 turns coral and spreads, Roll back / C calm cluster.
- Components: hexagon with 4 px gutter, 5-step coral ↔ teal legend, tile code, elbow leader line, ring ripple.
- Motion: 180° rotation power2.inOut 0.25 s; rings staggered by 0.5 s; neighbors at +0.25 and +0.5 s with 1.06.
- Risk: suggests geography; otherwise rename the tiles.

### 071 Nightingale Rose · data · L2 C3 E medium
A Victorian polar area chart; the petals after 09:42 fall short of the norm.
- Frames: A messy sepia rose / R petals evened out around the logo / P short petals in coral, Roll back / C small, regular rose.
- Components: petal (area = value, so radius proportional to the square root of the value), scale rings, dotted norm, time markers, engraved all-caps title.
- Motion: bloom power2.out 0.3 s, 0.125 s stagger; evening out expo.inOut 0.5 s; stop at −20% back.in(1.2) 0.25 s.
- Risk: academic; visible scale, modern title.

### 072 Streamgraph River · data · L2 C2 E medium
A streamgraph river; one layer pinches and turns coral after the deploy.
- Frames: A gray flow, coral thread ignored / R a teal stream carries the logo / P the layer pinches at 09:42, Roll back / C calm river.
- Components: layers with seams, breathing baseline, italic label inside the layer, event marker, pinched segment.
- Motion: linear scroll of one width over 8 s; thicknesses sine.inOut 1 s, peak on the drop; pinch power2.out 0.5 s.
- Risk: imprecise; the exact number goes on the card.

### 073 Living Widgets · character · L3 C2 E medium
The widgets get googly eyes, sleep, then look; the failing card slumps.
- Frames: A 38 widgets sleeping or looking away / R all the pupils turn to the logo / P the card slumps, eyes wide, Roll back / C troupe lined up, smiling eyes.
- Components: widget with eyes, closed eyes (unwatched), hero card with eyebrows, anomaly readout, decision pill.
- Motion: pupils 0.12 s power4.out on the downbeat; slump −3° and 6% back.out(2) 0.4 s; 0.14 s blinks timed to the eighth notes.
- Risk: childish; no mouth, no voice.

### 074 Felt Puppet Show · character · L2 C2 E high
A felt puppet points at the anomaly; only a real human hand presses Roll back.
- Frames: A a grumpy puppet holds up the question / R curtain, the agent pops up / P easel with the drop, real hand on the button / C bow, CTA ticket.
- Components: puppet (coral nose = the logo's dot), grumpy co-star, puppet booth, placard, easel, real hand.
- Motion: pop-up back.out(1.8) 0.25 s; mouth on the eighth note at 12 fps; 0.5 s pendulum, button 1 → 0.8 → 1 in 0.1 s.
- Risk: costly, can undermine credibility; a single gag.

### 075 8-Bit Sidekick · character · L3 C2 E medium
The agent as a pixel-art sidekick; the checkout platform crumbles, Player 1 picks ROLL BACK.
- Frames: A player lost in 38 rooms / R "PLAYER 2 HAS JOINED" / P crumbling platform, red "!", ROLL BACK / C STAGE CLEAR.
- Components: 12×12 sprite with 3 poses, "!" alert, metric platforms, RPG dialog box, counters, Player 1.
- Motion: 12 fps with no interpolation; "!" in steps(2); text at 3 characters per frame.
- Risk: gimmick; mono font rather than bitmap.

### 076 Sticker Cast · character · L3 C2 E low
A world of stickers; a teal eye spots the anomaly, emojis go from tired to happy.
- Frames: A pile of stickers, tired face / R logo sticker / P anomaly card, shocked face, hand on Roll back / C sheet with the CTA.
- Components: white-bordered sticker, the agent's eye, emojis, stuck-on charts, cut-out lettering, die-cut sheet.
- Motion: 1.25 → 1 expo.out 0.12 s + 0.2 s elastic; peeling corner 0.3 s; iris in 0.08 s.
- Risk: turns into a meme; three characters at most.

### 077 Mood Blob · character · L3 C2 E low
A shape whose outline is the system's mood: round when all is well, spiky on the anomaly.
- Frames: A melted gray blobs / R teal blob bouncing / P it bristles toward the card, a hand reaches for Roll back / C it becomes a cushion.
- Components: blob, two-dot face (4 states), gray puddles, floating card, geometric character, pale discs.
- Motion: bounce elastic.out(1, 0.5) 0.5 s; breathing 1 ↔ 1.03 over 2 beats; spikes 0 → 0.22 in 0.3 s.
- Risk: downplays urgency; the tense state must be truly spiky.

### 078 Rubber-Hose Gloves · character · L2 C2 E high
A 1930s cartoon: an alarm clock rings and points at the blackboard, a hand presses the plunger.
- Frames: A gloved hands and a title card / R iris onto a sun, the alarm clock leaps / P blackboard showing the drop, Roll back plunger / C the iris closes.
- Components: alarm-clock mascot, rubber-hose limbs and four-finger gloves, title card, iris, blackboard.
- Motion: 4-drawing cycles, one per beat; iris 0 ↔ 430 px in 0.3 s on the drop; bells ±10 px on the sixteenth note.
- Risk: parody, costly; data in modern typography.

### 079 Shadow Puppet Theatre · character · L2 C3 E medium
Paper silhouettes on a tinted screen; a heron sees the cascade first, a human raises the lantern.
- Frames: A city of dashboard towers / R logo moon, heron / P the river drops, Roll back lantern / C dawn, the heron takes flight.
- Components: watcher heron, tinted backlight (amber, teal, dawn), cut-out towers, metric river, cartouche, coral lantern.
- Motion: 3 poses at 12 fps on the quarter notes; parallax 0.3 / 0.6 / 1.0 over 8 bars; tint over one bar.
- Risk: hides detail; make the cartouche large.

### 080 Pocket Pet · character · L2 C2 E medium
The agent as a keychain virtual pet; "!" when things go wrong, press A to go back.
- Frames: A gray devices beeping / R teal egg hatching / P alert, CHECKOUT −18%, thumb on A / C heart, "FIXED IN 6 MIN".
- Components: shiny egg, 1-bit critter, status icons, segment display, A / B / C buttons.
- Motion: sprites at 4 fps; 60 px drop with a 0.9 squash in 0.1 s; button −6 px in 0.06 s.
- Risk: toy-like, low-contrast LCD; make the LCD large.

### 081 Night Owl · character · L3 C2 E medium
A geometric owl on the metric branch; the branch sags, the owl turns its head, a human acts.
- Frames: A lit windows, two eyes / R the owl lands / P the branch sags, card, a human at their window on Roll back / C dawn, a wink.
- Components: owl (big eyes, amber beak), branch = curve, dashboard windows, eye states, cream card.
- Motion: landing back.out(2) 0.3 s; head 16° in 0.15 s power3.out; blink every 2 bars.
- Risk: off-key for infrastructure; minimal acting.

### 082 Kaomoji Terminal · character · L3 C3 E low
The agent is nothing but a kaomoji in a terminal; the human answers the prompt with one key.
- Frames: A log, (-_-) asleep / R giant (•_•), watch command / P coral line, (°o°;), the human types R / C (^_^)b, "resolved in 6 min".
- Components: kaomoji face with 4 expressions, mono log, hot line, [R] / [A] prompt, input with block cursor.
- Motion: 20 characters/s, one line per eighth note; face as a hard cut with 1.08; cursor 0.25 s / 0.25 s.
- Risk: shuts out non-technical viewers; 5 lines, one face.

### 083 Bauhaus Primer · era · L3 C2 E low
Circle, square, triangle, black bar; the shape that leaves the grid is the anomaly.
- Frames: A 6×3 grid, a square slides / R shapes assembled around the logo / P the square falls in coral, "roll back" block / C lowercase tagline.
- Components: primary shapes, black bar, lowercase Manrope 800, dotted empty slot, fallen square, block button.
- Motion: shapes back.out(2) 0.25 s per eighth note; fall −9° and 40 px power3.in 0.4 s; bar expo.out 0.5 s on beat 1.
- Risk: academic; big numbers.

### 084 Swiss Grid · era · L3 C3 E low
International Typographic Style: visible grid, giant numbers, one coral line that says it all.
- Frames: A ink poster, giant "38" / R name at 230 px locked to the grid / P the line floods with coral, Roll back block / C tagline on teal.
- Components: 12 × 12 grid of 80 px, number 300 to 600 px, flush-left ragged-right title, mono table, 5-module button.
- Motion: rules 0.5 s, 0.03 s stagger; whole-module steps in steps(4); flood power3.inOut 0.5 s.
- Risk: corporate slide; no extra colors.

### 085 Constructivist Agitprop · era · L2 C2 E medium
The 1920s poster: a wedge pierces the circle of blind spots, a megaphone shouts the anomaly.
- Frames: A diagonal slogan, 38 inside a circle / R the wedge pierces, name snaps in / P the megaphone shouts "−18%", ROLL BACK block / C CTA band.
- Components: wedge, bands from −27° to +4°, coral megaphone, slogans tilted −4 to −8°, shards.
- Motion: bands expo.out 0.35 s on the offbeats; wedge power4.in 0.25 s, ±6 px shake; megaphone back.out(1.4) 0.5 s.
- Risk: political connotation, tilted text.

### 086 Art Deco Marquee · era · L2 C3 E medium
A 1930s premiere; an elevator dial whose coral needle drops to −18%.
- Frames: A "38" medallion / R golden sunburst behind the logo / P needle at −18%, gold Roll back plate / C marquee with bulbs.
- Components: golden rays at 7 to 14%, stepped frame, medallion, semicircular dial, notched plate, bulbs.
- Motion: rays expo.out 0.75 s then 2°/s; needle −54° elastic.out(1, .5) 0.9 s; bulbs on the sixteenth note.
- Risk: casino feel; thin capitals too small.

### 087 Cut-Paper Title Sequence · era · L2 C2 E medium
A 1950s-60s title sequence: paper strips, a cut-out zigzag pulse, a torn bar that falls.
- Frames: A strips on a coral background / R the pulse zigzag, "Acme presents … Pulse" / P the bar tears, arrow toward Roll back / C credits line.
- Components: strips with irregular edges, zigzag, words tilted ±2.5°, letter-spaced all-caps caption, torn bar.
- Motion: 12 or 8 fps with 1 to 2 px of boil; strips power2.out 0.3 s per eighth note; fall 24° and 120 px power2.in 0.5 s.
- Risk: pastiche; jittery edges get lost at small sizes.

### 088 Op Art Illusion · era · L2 C2 E medium
Riley- and Vasarely-style optical art: healthy data is a perfect pattern, the anomaly is a distortion.
- Frames: A overwhelming wavy stripes / R teal tunnel toward the logo / P the checkerboard compresses in coral, card / C straightened stripes.
- Components: 52 stripes of 11 px, concentric tunnel, checkerboard, distortion zone, card with an 8 px ink frame.
- Motion: phase +0.35 rad per eighth note, in steps; compression sine.inOut 1 s; tunnel 1 → 1.25 expo.in 0.5 s.
- Risk: moiré, visual discomfort; coarse, slow patterns.

### 089 Pop-Art Ben-Day · era · L3 C1 E medium
Lichtenstein-style comic panels; a ZAP! marks the anomaly.
- Frames: A panel full of screens, speech bubble / R PULSE! burst / P ZAP! on the drop, logo speech bubble, ROLL BACK! / C tagline speech bubble.
- Components: panel with a 10 px border, Ben-Day dots, speech bubble, amber caption box, onomatopoeia, button with a hard shadow.
- Motion: panels back.out(2) 0.25 s per beat; burst 0.3 s + ±8 px shake; dots 5 → 6.5 px per beat.
- Risk: juvenile tone (C1), moiré.

### 090 Memphis Milano · era · L2 C2 E medium
1980s Memphis maximalism: a friendly squiggle breaks into a coral zigzag.
- Frames: A tilted laminate slabs / R logo totem / P the squiggle becomes a zigzag, Roll back / C pill on terrazzo.
- Components: slab with a 14 px shadow, Bacterio pattern, squiggle and zigzag, totem, terrazzo, pill with shadow.
- Motion: drop bounce.out 0.4 s per eighth note; phase offset per beat; zigzag in 0.12 s on the downbeat.
- Risk: the pattern overwhelms the data.

### 091 Beveled '95 Desktop · era · L3 C2 E medium
1990s desktop nostalgia: cascading windows, an alert box, the Start button turned into the CTA.
- Frames: A dashboard_XX.xls windows / R boot screen with the logo / P the agent's dialog box, Roll back as default / C Start menu.
- Components: beveled window #C6C6C6, 34 px cascade, modal dialog, boot screen, taskbar.
- Motion: windows appear instantly per eighth note; minimize power2.in 0.25 s on the drop; cursor in an arc 0.75 s.
- Risk: parody; no real operating-system logo.

### 092 Y2K Liquid Chrome · era · L2 C2 E medium
Year-2000 optimism: liquid chrome, jelly windows, a coral gel capsule for the anomaly.
- Frames: A jelly windows / R chrome blob with the logo / P a coral capsule inflates, Roll back gel button / C gel pill.
- Components: chrome lettering, jelly window, Aqua-style capsule, chrome blob, 3 px stripes, sparkles.
- Motion: inflate elastic.out(1, .6) 0.5 s; highlight sine.inOut 0.6 s on beat 1; jelly ±4% in 0.25 s.
- Risk: smears in compression, kitsch.

### 093 One-Take Oner · camera · L2 C3 E high
A single camera move through a UI set: corridor, reveal room, crane toward the anomaly, exit.
- Frames: A corridor of dashboards / R pillar, logo room / P crane to the card, Roll back / C exit through the window.
- Components: CSS 3D corridor, light portal, pillar that hides the stitch, tilted panel, floor plan.
- Motion: linear dolly, one row per beat; pillar 0.25 s, stitch on the drop; crane power3.inOut, panel 38° → 0°.
- Risk: the most expensive in the kit; the rhythm decides everything.

### 094 Match Cut · camera · L3 C3 E low
A coral circle passes the baton at every cut: clock, logo, anomaly point, period at the end of the tagline.
- Frames: A clock at 17:58 / R cut to the logo in the same circle / P the dot becomes the 09:42 anomaly / C period at the end of the tagline.
- Components: rhyming shape, ghost of the previous shot, alignment marks, A ▸ B strip, anomaly card.
- Motion: 0-frame cut on a downbeat; push 1 → 1.35 power2.in over one bar; landing 1.08 → 1 expo.out 0.5 s.
- Risk: rhymes must be pixel-exact; 3 or 4 cuts.

### 095 Split Screen · camera · L2 C3 E medium
Black gutters split the frame into simultaneous views, then close back up.
- Frames: A six panels / R the gutter snaps, logo panel / P three cameras at 09:42:07, Roll back / C the panels merge.
- Components: 12 px gutters, TAB nn/38 panels, CAM A / B / C labels, amber timecode, decision panel.
- Motion: 0.2 s wipe per eighth note; gutter 50% → 33% in 0.18 s expo.in; closing power2.inOut over one bar.
- Risk: one priority panel, text never straddling a gutter.

### 096 Whip Pan · camera · L2 C2 E medium
A 360° panorama traveled in 0.25 s whip pans that land sharp on every downbeat.
- Frames: A whip across dashboards / R landing on the logo / P sharp card, Roll back / C streaks turned into rules.
- Components: rooms on a 360° strip, horizontal blur, color streaks, text on a fixed layer, panorama strip.
- Motion: −1080 px in 0.25 s power4.inOut, blur 0 → 46 → 0; 14 px overshoot expo.out 0.2 s; streaks 20 → 3 px.
- Risk: five whip pans at most in 45 s.

### 097 Speed Ramp · camera · L3 C3 E low
Time does the editing: 8x across the week, 1x on the drop, ¼x for the decision.
- Frames: A the week at 8x / R back to 1x, logo / P slow motion, cursor toward Roll back / C "Resolved in 6 min".
- Components: speed curve with a coral head, big speed number, echo frames, days MON to FRI, cursor trail.
- Motion: 8x timed to the eighth notes; ramp over 6 frames, Bézier (0.9, 0, 0.1, 1); ¼x held 12 s, steps 1-2-4-2-1.
- Risk: slow motion longer than 8 s drags.

### 098 Dolly Zoom · camera · L2 C2 E high
The Vertigo effect on the proof: the card keeps its size, the wall of dashboards stretches.
- Frames: A flat wall / R push toward the logo / P fixed card, world stretching, Roll back / C calm shot at 50 mm.
- Components: CSS 3D tunnel, locked subject, amber bracket, lens and dolly sliders, field frames.
- Motion: perspective 1400 → 420 px, tunnel −800 px, 2 bars sine.inOut; push 1 → 1.12 in 0.3 s; release power2.out.
- Risk: nauseating; use it only once.

### 099 Overhead Desk · camera · L3 C3 E medium
A desk shot from directly above: a hand sweeps away the printouts, sets down the logo, a finger taps Roll back.
- Frames: A buried desk / R sweep, logo card set down / P the phone buzzes, Roll back / C tidy desk.
- Components: wood, printouts, hands with drop shadows, notification, logo coaster, "90°" label.
- Motion: objects back.out(1.6) 0.35 s per beat; sweep 0.5 s power3.inOut; tap −8 px in 0.08 s, ripple 0.4 s.
- Risk: generic; hands must be very polished.

### 100 Rack Focus · camera · L2 C3 E medium
Shallow depth of field tells the story: 38 tabs, the agent's screen, then the one anomaly in focus.
- Frames: A one tab in focus out of 38 / R focus pull to the logo screen / P only the anomaly is sharp, Roll back / C everything sharp.
- Components: focal planes, teal, coral and amber bokeh, coral focus peaking, distance scale, A / B / C marks.
- Motion: blurs swapped in 0.6 s sine.inOut, started half a beat early; 1.02 breathing; close over one bar.
- Risk: the blur hides the UI; make the sharp plane large enough.

### 101 Noise Cancelling · hardware ad · L3 C3 E medium
The noise-cancelling headphones ad, for software: 38 dashboards hum, the agent opens a zone of silence.
- Frames: A waves, VU meter in the red / R silence, calm zone, flat waves / P Adaptive mode, the anomaly breaks through, Roll back / C the line becomes the logo's pulse.
- Components: 34 waves of 1.4 to 2.6 px, calm zone, logo lit like an object, mode selector, 20-segment VU meter.
- Motion: radius 0 → 230 px expo.out 0.9 s; rings .4 → 1.6 in 1.6 s per beat; at 0:08, 0.6 s of silence and a C5 marimba note, then −18 dB except the line that breaks through.
- Risk: screensaver look; total silence with no reverb.
