---
name: calm-motion-world
description: Build a calm motion-graphics piece in one continuous world where a single character (a dot, letter or symbol) travels between scenes and the camera follows, with no cuts, wipes or transition effects. Covers the world and camera, the character's travel and path trace, cut-out corner elements, small pops, huge type reveals, Arabic kashida stretching instead of glyph scaling, one signature sound per event, and a voice-first timeline. Use for calm vertical explainers, Arabic explainers, product or timeline stories built as one world, and any brief that asks for kashida, a travelling dot with a trail, or "no cuts".
---

# Calm motion in one world

Instead of changing scenes with a cut or a wipe, the character itself moves and the scene changes around it as it goes. Every scene is a region of one big world, and the camera follows the character. The eye tracks one thing, so the result feels calm and connected.

This file is the method. The two files in `references/` are the full-length originals: the Arabic edition, and an approved 60 s build with every beat, voice line and mix value. Read the build file when you need a worked example; read the Arabic file when the piece (or the client notes) are in Arabic.

## Global rules

- **Canvas and rate:** vertical 1080×1920 at 30 fps. Keep type inside a 76 px safe margin; corner elements bleed past the edge on purpose.
- **Seams:** none by construction. One continuous world means a scene is never spliced to the next; the camera slides from cell to cell. Nothing is spliced, but the finished video is still checked: decode the delivered file and pixel-diff consecutive frames across each camera slide, then report the mean and max difference for every pair. A jump, a dead frame or a hold that only drifts is a failure.
- **Motion:** every move uses a named easing curve (`eio`, `eob`, quintic, `easeOut`), never a bare linear tween. Two of the four are already in the house 21: `eio` is a cosine in-out (Sine In-Out) and `easeOut` is `1-(1-x)^3` (Cubic Out). The camera's fifth-power in-out is Quint In-Out. `eob` with a custom overshoot, such as 1.3, falls outside the 21 and must be flagged.
- **The end:** no fade, no dim, no vignette. The picture stays bright to the last frame.
- **Arabic:** text animates per word, never per letter. Per-letter movement is Latin-only.
- **Audio:** nothing loud; sound effects stay clearly audible under the voice.

## Read this first: every value is editable

Every number here is a starting point that happened to work together, not a law. What breaks a piece is a mismatch between values — a camera that finishes before the character, a caption louder than the key word, effects that bury the voice — not the values themselves. Change any number, then check the ones tied to it.

| You want to change | Touch this |
|---|---|
| Beat lengths, total length | The master timeline: beat start = end of the previous phrase + a gap. Voice lengths and gaps drive everything. |
| Character speed, camera feel | Character travel duration, camera duration, camera lag, lead push |
| Line weight | Trace width, head thickness, head relax time |
| Corner element arrival | Slide time constant, ease shape, exit duration, size, blur |
| Pop liveliness | Start scale, duration, count, spacing along the path |
| Type weight and rhythm | Caption and key sizes, ink gap, reveal duration, blur, rise, stagger |
| How far a word stretches | Kashida amount, its duration, which connectors are marked |
| Loudness and presence | Tick level and count, effect peak, dip under speech, pad level |
| Voice/effects balance | Voice level, dip under speech, pad level — measured per phrase |

Keep these fixed or it stops being this style: one continuous world, one idea per scene, the character travelling instead of a transition, the trace linking scenes, one signature sound per event with no pitch movement, the voice on top.

## Style rules

1. Every movement eases in and out. No sudden starts or stops.
2. No cuts, no wipes, no transition effects. The character does the travelling.
3. No rotation on decorative elements. The only allowed tilt is a slight lean on the character while it moves.
4. Decorative elements are transparent cut-outs: no frame, no plate, no paper edge.
5. One signature sound per kind of event, soft and consistent. The voice is always on top.
6. Small palette: two or three main colours, one dark, one light cream. Few colours give you an identity.
7. One idea per scene.
8. Nothing may cover type, labels, or the focal shape.
9. Subjects must be recognisable and carry the scene's meaning.
10. Stand-in content (fake numbers, an AI face) is allowed when the piece is not for a real client, but it must look consistent and must never claim to be a real named customer. Label it as illustrative.
11. Arabic/connected scripts stretch by kashida, never by scaling or pulling glyphs.

## 1. The continuous world

- Frame: 1080×1920 at 30 fps, one cell per scene. Type stays inside a 76 px safe margin; corner elements bleed past the edge on purpose.
- There are no scene seams. Cells are painted one pixel past their boundary and the camera slides across them, so two scenes are never spliced and there is no last-frame/first-frame join to build. Verification still applies to the finished video: decode it and pixel-diff consecutive frames across every camera slide, then report the mean and max difference per pair, with no jump, dead frame or drift-only hold.
- Draw each scene as a flat region the size of one frame; place regions side by side in a chain (down, right, down…) so movement does not repeat. The camera is a window sliding over the world.
- One flat colour per region (or a continuous colour field computed from world x/y — see below). Draw every region one pixel bigger on each side so no hairline seams show.
- Backgrounds should be continuous colour fields, not rectangles: blend regions with `weight = smoothstep((worldX - edge)/band + 0.5)`. A wide band (about 500 px) looks calm; a narrow band (under 250 px) looks like a smudge. Keep type and cut-outs in the flat parts.
- A faint grid (thin lines, about 7% opacity) that drifts with the camera adds depth without pulling the eye.
- A scene that has finished can be baked to a transparent PNG sprite with the character moved off-screen, then placed in the world. It slides out in the next pan instead of being re-rendered. The old trace is baked in; a new trace starts from the character's new spot.

**Why it works:** a colour change caused by the camera uncovering a region reads as a real place. An effect dropped on top reads as an edit.

## 2. The travelling character

Build: a letter or simple symbol inside a rounded square; the square is the opposite colour of the background and the symbol the opposite of the square.

Travel between two scenes (the core technique):

1. Character moves along a gentle curve to its spot in the next scene: about 0.55 s, cosine ease in and out (eio). A cubic bezier with a side bow of 120 px (up to 230 px, alternating sides, on bigger jumps) keeps it from looking like a straight tween.
2. Camera starts a hair later (about 0.03 s) and takes longer (about 0.82 s) with a stronger ease (fifth power: `16x^5` first half, `1-(-2x+2)^5/2` second half).
3. Because the durations differ, the character gets ahead, then the camera catches up and settles. Add a lead push of about 150–200 px in the direction of travel, peaking mid-move and returning to zero.
4. The character ends in its fixed spot in the new scene (for example top centre). Inside a beat it moves linearly with eio between targets, or along a circle.

Lean: tilt the character in its travel direction in proportion to horizontal speed, max about 9 degrees.

**Test you must run:** compute the character's position on every frame. It must stay inside the frame, at least about 30 px from every edge.

**Why it works:** the timing gap between character and camera is what makes it feel like travel instead of a pan.

## 3. The path trace

- Record the character's world position 60 times a second; draw one continuous line through the visited points.
- Constant width (about 10 px at 2× supersample, round joins and caps). The head can be slightly thicker, relaxing to normal in about half a second.
- The line lives in the world, not on the screen, so camera moves reveal it stretching behind the character. That is what ties the scenes together.
- No physics, no wobble, no lag. It is a trail of the path.
- Hide it behind the character's square (mask the square out of the line layer) so it looks like it comes out of the character.
- Never let it cross text: build a mask of this frame's type, dilate it 25–30 px, subtract it from the trace layer.
- Draw order: background → baked old scene → discs/flat shapes → trace (with type hole) → images and cards → corner elements → type → character last.
- To fork the trace (two characters meeting), duplicate the recorded path at the fork time and let each branch continue.

## 4. Cut-out corner elements

- Simple symbols as transparent cut-outs that slide in from outside the frame and settle cropped by the edge (roughly half visible).
- Print texture: outline + calm gradient, then a 45° dot screen (cell about 11 px on a 640 px canvas), alpha only, tinted with a palette colour. On dark scenes invert to cream dots on a dark body with a white border; on light scenes use a light interior under the dots.
- Entry: distance shrinks exponentially along the corner diagonal, `distance = size * e^(-t/0.2)` — fast arrival, hard brake. Leave about 100 ms between elements.
- Exit: reverse along the same diagonal, accelerating out over 1.5–2 s. Start it just before the character leaves so the frame does not crowd.
- Motion blur when speed passes about 250 px/s (average about nine small time samples).
- Soft shadow: copy alpha, push down about 14 px, blur about 6 px, one third opacity, warm dark tint.
- Blur big elements about 2.5 px so they feel closer than the background. No rotation, ever.
- Two or three per scene, opposite corners, different sizes (roughly 280–500 px). Smaller is worse than too small. Bleed 15–25 px off the corner.
- Avoid subjects with hands cut at the frame bottom, long thin bars, or dark frame interiors — they read as slabs. If a label, chip or barcode is in the way, move the label by the sticker width + 20 px; never move the sticker over the type.
- Use only subjects that are recognisable at that size and carry the scene's meaning.

## 5. Small pops

Small elements that sprout from the trace or next to the character: `scale = 0.27 + 0.73 * easeOut(t/0.6)`, `easeOut(x) = 1-(1-x)^3`. No overshoot, no rotation. Exit by shrinking to zero in a third of a second. Three or four at most, spread along the path, timed to words.

## 6. Type

- Structure: a small caption over one huge key word. Fix the ink gap (about 70–90 px), centre the block, make the key word fill most of the frame width. This is vertical video watched on phones: the key word must be huge.
- Reveal: opacity 0→1, blur 14 px→0, rise 34 px→0 over about 0.6 s with ease-out. Key word starts 0.1–0.2 s after the caption. Exit is the reverse, faster (about 0.3 s), drifting up.
- Caption sits a little under full opacity (about 85%) so the key word dominates. Give only the key word a small offset shadow in a palette colour.
- Timing: text appears about 50 ms before its phrase and leaves before the next phrase. If the character is about to move, type leaves slightly earlier so the camera does not drag it.
- Two faces: a bold elegant display for big words, a plain clear face for small lines. Verify the renderer shapes Arabic/connected scripts correctly.
- Two reveals can run on the same frame; pad blurred type by 3× the blur so it is not clipped.

## 7. Kashida stretch (Arabic and other connected scripts)

Never scale or pull glyphs — it ruins the letter design and the stroke weight. Extend the connecting stroke instead.

1. Mark the natural connector zones (tatweel U+0640 inserted where a connector is wanted). Words with no connector get no kashida.
2. Render the word at 4×. For each zone, scan the columns near it and repeat the column whose ink profile is flattest (minimum sum of |profile difference| over ±10 columns). Never repeat the middle column of a zone — it can sit on a curve and leave a seam. Verify at 3×: no seam, notch or double edge.
3. Growth `u = eio((t - t0)/0.5 s)`, then **hold**. Never return. Amplitude `AMP = 0.08` of the type size per connector; at the 4× raster the added width is `AMP × size × 4`.
4. Size loop: reduce the size in 4-unit steps until the stretched row fits the max width (~900 px, a little less on the first beat). Re-centre the word every frame at its current width, so the layout never jumps; letters shift inside it.
5. Letter dots that sit on a glyph follow the glyph's real x (seat x = base x + the sum of zone offsets to its left).
6. Latin equivalent: animate tracking (letter spacing) smoothly. Still never stretch the glyphs.

## 8. Images, discs and stand-in UI (optional layer)

- Subject generation: ask for black-and-white subjects on pure white; cut out by flood fill from the border (white > 238), fill holes, median 5, blur alpha ~1 px, crop. Keep a library of cut-outs.
- Landing image: a flat disc in the accent colour swells from the character (radius about 18 → 500–560, ease-out, 0.75–1.05 s); the cut-out sits on it, overlapping the edge and cropped by the frame. Subject reveal starts 0.2 s after the disc: blur 12→0, 30 px rise over 0.6 s.
- Image swap without a cut: outgoing subject and disc dissolve to a 45° halftone dot screen (pitch 15 px, dot radius 0.78 × pitch × wave) while the next image grows from the same dots; wave is a diagonal sweep from the landing point, outgoing uses `1-wave`, incoming `wave`. About 1 s.
- Halftone sticker print (when you want the collage layer): render at 4×; greyscale blur 1.2 px; stretch between the 3rd and 97th percentile; darkness `(1-g)^0.9 * 1.15 + 0.04`; 45° grid, cell `max(3.0, 0.0092 × long side)`, dot radius `cell × 0.74 × sqrt(darkness)`; per-subject dot gain 0.5–0.95 (dark-bodied objects need 0.72, boxes 0.5–0.7); torn die-cut border = blurred alpha thresholded at 0.10 plus 0.16 noise on an 11 px grid, border 3.2% of height (min 9 px). Shadow: black 42%, offset (8,16), blur 14.
- Stand-in UI cards: 928 wide, radius 28, fill near-white, soft shadow, rise 30 px + fade with eo over 0.6 s. Check badge: accent circle r 40, white check stroke 0.2 r, scale in with `eob(1.3)` over 0.45 s when the character touches the card. Phones 380×680, radius 48, inset screen, two-line headlines. Keep the number text clear of badges.
- Never create accounts on, or retry sign-ins to, a real product's site to capture UI. Build from public design tokens; mark trademarks.

## 9. Sound: one signature sound per kind of event

Principle: each kind of event has its own sound and it stays the same every time. That trains the ear to the rhythm.

- Character tick: a burst of 3.5–10 kHz noise, under 1 ms attack, a faint ping around 2.2 kHz, about 120 ms. On a hop: tick at leave, four softer travel ticks at 12/38/64/90% of the hop (each about 18% quieter), tick on arrival. Longer moves get more ticks, not louder ones.
- Word land: soft wooden tap (low steady pitch + tiny click); caption about 0.5 gain, key word about 0.9.
- Element pop: short fixed-pitch pop for corner elements, cards, badges, halftone dots (0.4–0.8 gain).
- Disc/landing: soft low hit, fixed sine about 50–62 Hz with a quiet second harmonic, 0.7 s decay.
- Path/ring/table ticks spread along the movement; pan small (-0.5 to 0.5).
- Kashida stretch: a calm noise-only sound.
- No sound whose pitch rises or falls, no vibrato, no stock whooshes/risers, no cloth or paper sounds. No separate sound for a scene change — the character's movement is the transition sound. The ban belongs to this calm sound world. The SaaS promo skill uses whooshes and risers on purpose, and the two sets are not mixed inside one video.
- Voice is the anchor: about -16 dBFS RMS per phrase. Effects clear and forward in the gaps, about +3 dB over version one, peak around -8 dBFS. Dip only about 3.5 dB under speech with a smooth ~80 ms fade. Pad about -30 dBFS RMS, dipped another 6 dB under speech.
- Measure the voice RMS against the effects peak per phrase. Save the numbers; do not trust ears alone.
- Music bed: slow fixed sines (a minor-9 pad works), slow amplitude wobble, no pitch movement; dip about 55% for 0.5 s before each change; fade in 1.5 s; stop before the last second with a 1.2 s fade.

## 10. The voice-over

- Calm, clear, warm. No hype, no newsreader tone.
- One phrase per file; read/check the spoken text of each file. Redo a wrong phrase.
- Never speed the voice up to hit a length. The real speech sets the length; communicate the real length.
- Trim about 50 ms before and 80 ms after, level every phrase to the same loudness, and measure each phrase's duration and speech start/end.
- If a line is missing, ask for the line. Do not synthesize a substitute and hope.

**The end of the piece.** Hold the last beat at full brightness: no fade to black, no dim, no vignette closing in, and no picture fade under the music. If the music has to stop, fade the audio only and keep the picture bright to the last frame.

## 11. Procedure, start to finish

1. Write the script in short phrases — one idea per phrase.
2. Record/generate the voice, one phrase per file. Check the text, trim, measure.
3. Spread phrases over scenes; each scene or pair is one region of the world.
4. Compute the timeline from real voice lengths: phrase start = previous end + 0.2–0.4 s gap. Put the travel between phrases so the next phrase starts as the character arrives.
5. Draw the world: regions, colours, faint grid.
6. Build the character and path: fixed spots, moves, delayed camera.
7. Add the trace, then the type-hole mask.
8. Add type on computed timings, then scene-specific blocks (cards, table, timeline, phones).
9. Add corner elements, then small pops.
10. Still-frame test: at least one per beat plus four frames on every move. Look for a trace crossing type, an element covering a word, the character near an edge, a crowded frame, a sticker over a label, safe-margin violations with any zoom applied.
11. Render frames as PNG in resumable chunks (skip existing, write `.tmp` then rename). Start long renders with `setsid nohup`; a plain `&` dies with the shell. Open every PNG before encoding.
12. Build audio: voice, effects, measure balance per phrase.
13. Encode at constant frame rate (for example `-framerate 30 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest`), check exact length and frame count.
14. Add subtitles as a second pass over frames if the brief needs them; mux again.
15. Deliver the video, one still per beat, a contact sheet, and the measured numbers.

## 12. Common mistakes

- Camera glued to the character: looks static. Keep the lag and the longer camera move.
- Constant-speed motion: mechanical. Always ease.
- Small type: phones. The key word must be huge.
- Too many corner elements, or oversized ones covering type.
- A different sound for every move: keep one sound, vary tick count and strength.
- An effect parked on top of the voice: re-measure the balance with numbers.
- Trace over type: subtract the dilated type mask, always.
- Starting the trace before the character drops: leaves a dash when the word stretches.
- Dark mid-grey subjects as stickers: they become black slabs; lower the dot gain.
- Repeating a tatweel zone's middle column: seams; scan for the flattest column.
- Letting a long render run as an ordinary background job (no `setsid nohup`).
- Subtitle pill over a corner sticker: centre it left of centre, not at frame centre.

## 13. Final checklist

- No cut, no wipe anywhere; the character is inside the frame the whole time.
- Every beat: caption + key word, text visible before its phrase, gone before the move, clear of elements.
- Kashida words extend once and hold; no glyph scaling anywhere.
- One accent colour used only by shapes, not by photos.
- Nothing rotates; nothing covers type or the focal disc.
- Voice at the measured level; effects audible, not over speech; music stops before the end.
- Trace never crosses type.
- Real length known, frame count verified, every PNG opens.
- Subtitles legible, off the corner elements, timed to measured speech.

## Reference files

- `references/calm-motion-world-en-original.md` — the original English edition of this guide, with the agent hand-off notes and the "you want to change X, touch this" table.
- `references/calm-motion-world-ar.md` — the same method in Arabic, with Arabic-specific wording and agent hand-off notes.
- `references/approved-60s-build.md` — an approved 60 s, 1080×1920, 30 fps Egyptian-Arabic explainer: 8 beats, exact world coordinates, hop times, kashida zones, sticker sets, VO lines, subtitle values, sound cues and final mix. Use it as a worked example; do not copy its content.
