---
name: calm-motion-world
description: Complete recipe for a calm 60 s vertical (1080x1920, 30 fps) Arabic motion-graphics explainer built as one continuous world. A single red dot is the spine, with no cuts and no wipes. It covers the world and camera, the dot's travel and trace, halftone die-cut stickers, cut-outs on a red disc, kashida type that extends and holds, stand-in UI cards, sound design, subtitles, and the exact beat-by-beat build of the finished video ("how to market your product right", 8 beats). Every value was used in the final approved cut.
---

# Calm motion in one world: the dot walks you through the video

Final piece: 60.0 s, 1080x1920, 30 fps, 1800 frames, 8 beats, Egyptian Arabic voice-over (Gemini voice "Algieba"), one typeface (Thmanyah Serif Display, Black for big words, Bold for small words and subtitles), palette black / white / greys / ONE red.

All numbers are starting points that worked together. What breaks a piece is a mismatch between values (a camera that finishes before the dot, effects that bury the voice), not the numbers themselves. Change one, then check the ones tied to it.

---
## 1. Rules that define the style (do not break)
1. One continuous world. No cuts, no wipes, no transition effects. The dot does the travelling.
2. Everything eases in and out (cosine ease for the dot, quintic for the camera). No stepping, no sudden starts.
3. No rotation on any element (only a slight lean on the dot is allowed, optional).
4. Palette: black, white, greys, ONE red (224,38,31). Photos are black and white. Red comes ONLY from shapes (the dot, trace, discs, badges, stars, ring dots), never from photos.
5. One typeface. Small light word plus a big bold word per beat.
6. The trace stays behind the dot and never crosses type.
7. Nothing may cover type, labels, or the red disc (stickers, cards, subtitles included).
8. Sound: one soft signature sound per kind of event. No whoosh, no risers, no pitch bends or vibrato. The voice is always on top.
9. Kashida rule (standing, for the whole video): connectors extend, then HOLD extended. Letters never animate on their own. Letters only shift as a consequence of a connector growing. Words with no connector get no kashida. Never scale or pull glyphs.
10. Subjects must be recognisable and carry the scene's meaning.
11. Stand-in content is allowed when the video is not for a real client (fake numbers, AI stand-in face), but it must look consistent and must never claim to be a real named customer. The face card was labelled "صورة وتقييم توضيحيين" (illustrative photo and rating).

---
## 2. Frame, safe area, colours
- 1080x1920. Safe margin about 76 px for type. Corner stickers bleed past the edge on purpose.
- Colours: BLACK (11,11,12), WHITE (244,243,240), PAPER (236,235,231), GREY1 (207,207,203), GREY2 (122,122,120), DARK cell (16,16,17), RED (224,38,31).
- Backgrounds alternate by beat: paper / grey1 / dark / red wipe etc. Beat 4 starts paper, turns black after 24.0 s. Beat 5 grey1, beat 6 paper, beat 7 grey1, beat 8 paper.

---
## 3. The continuous world and the camera
- Each beat is a cell the size of one frame in a big world. Cells are chained; the camera is a window sliding over them.
- World positions (top-left of each cell, y = 2220 for C onward): A (0,0), B (0,2220), C (1380,2220), D (2760,2220), E (4140,2220), F (5520,2220), G (6900,2220), H (8280,2220).
- Backgrounds are continuous colour fields computed from world x (and y), not rectangles. Blend each region with weight = smoothstep((worldX - edge)/band + 0.5). Band width 520 px looked calm (240 looked like a smudge); for the horizontal chain in beats 4-8 the band is 300 px centred 150 px before each cell. Keep type and cut-outs in the flat parts.
- Camera move per hop: dot takes 0.55 s; camera starts 0.03 s later and takes 0.82 s with a quintic ease (16x^5 first half, 1-(-2x+2)^5/2 second half). The dot gets ahead and the camera settles after it.
- Lead push of about 150 to 200 px in the direction of travel, peaking mid-move, returning to zero.
- Test: compute the dot position on every frame. It must stay inside the frame and about 30 px from edges.
- Push-in in beat 1 only: whole-frame zoom z = 1 + 0.04*eio(t/5.25), eased back to 1.0 over 5.25-6.1 s. Check the safe area with the zoom applied.
- Scene that has finished is baked into a sprite (render the scene at rest with the dot moved off-screen, save as a transparent PNG) and placed in the world; it slides out in the first pan. That avoids re-rendering old beats. The old trace is baked in; a new trace continues from the disc centre.

---
## 4. The dot and the trace
- The dot: radius = the font's dot size (DOTR) x 1.25, flat red. At the very end it becomes a diamond (same size) to match the diamond-shaped dots of the typeface.
- Hop between beats: 0.55 s, eio, along a cubic bezier with a side bow of about 120 px (beats 4-8; 230 px, alternating sides, in beats 1-3).
- Inside a beat the dot moves linearly with eio between targets (e.g. along a ruler, down a list of cards), or along a circle (beat 6).
- Trace: record the dot's world position 60 times a second; draw one continuous red line (width 10 px at 2x supersample, round joins, round end caps). It is world-fixed so the camera shows it stretching behind the dot.
- The trace is drawn UNDER images, stickers and type, and ABOVE the background. The dot is drawn last.
- Never cross type: build a mask of the type this frame, dilate it 25 px, and subtract it from the trace layer (beat type is first drawn onto a scratch layer to get the mask).
- Beat 7: the trace forks at 48.5 s into two branches (two dots).

---
## 5. Type
- Structure: a small light word (Bold, size 84-90, GREY2) above a big bold word (Black). Small word at y about 380 in the cell, big word at y about 470-480, centred at x=540, clear of the top-left sticker (sticker bottoms about 325).
- Reveal: opacity 0 to 1 with ease-out, blur 14 px to 0, rise 34 px to 0, over 0.6 s (reveal(t, t0) = eo((t-t0)/0.6)). Big word starts 0.2 s after the small word.
- Small word starts at hop + 0.7 s, the big word at hop + 0.9 s, kashida stretch at hop + 1.5 s.
- Exit not needed: the camera moves the text away with the world.
- Two reveals can run on the same frame; blurred type is padded by 3x blur so it is not clipped.

### Kashida (connector stretch), exact method
- Mark every natural connector (tatweel zone). Words used: "ثوانـي", "دلـيل", "شـخـص", "رسـالـة" (tatweel U+0640 inserted where a connector is wanted). "جرّب", "أول", "تسوق صح" have none or are small words: no kashida.
- Render the word at 4x, find each zone, and pick the column to repeat by scanning the columns near the zone and choosing the one whose ink profile is flattest (sum of |profile difference| over +-10 columns minimal). Never repeat the middle column of the zone (it can sit on a curve and cause seams). Verified at 3x: no seam, notch or double edge.
- Amplitude: AMP = 0.08 of the type size per connector (em = AMP * size * 4 at the 4x raster), growth u = eio((t - t0)/0.5 s), then HOLD. Never return.
- Size loop: reduce the size in steps of 4 until the stretched row fits the max width (900 px; 884 px for the first beat). Word is re-centred every frame at its current width, so the layout never jumps; letters shift inside it.
- A dot that sits on a letter follows the letter's real x (seat x = base x + sum of offsets of zones to its left).
- Beat 1 uses a different stretch timing (u = eio((t-1.8)/0.5)), same hold rule.

---
## 6. Images
### 6.1 Cut-outs on the red disc (main images)
- Generate the subject as B/W on pure white, cut out by flood fill from the border (white > 238), fill holes, median 5, blur alpha ~1 px, crop.
- When the dot lands on an image, a flat red disc swells from the dot (radius 18 to about 500-560, ease-out, 0.75-1.05 s); the cut-out sits on it, overlapping the disc edge and cropped by the frame at rest. Subject reveal starts 0.2 s after the disc, blur 12 to 0, 30 px rise over 0.6 s.
- Disc positions are cropped by the frame edge. Beat 1 disc centre (330,1310) radius 560.
- Image swap without a cut: subject and disc dissolve to halftone dots while the next photo grows in from the same dots (same place). 45-degree grid, pitch 15 px, dot radius = 0.78 x pitch x wave; wave is a diagonal sweep from the landing point, clipped 0..1: outgoing uses (1 - wave), incoming uses wave. Swap lasts 1.0 s.

### 6.2 Halftone die-cut corner stickers (the collage layer)
- Source: the same B/W cut-outs. Render at 4x supersample. Greyscale blurred 1.2 px, stretched between the 3rd and 97th percentile of the subject. Darkness = (1-g)^0.9 * 1.15 + 0.04.
- Dots on a 45-degree grid. Cell = max(3.0, 0.0092 x long side) px (about 4.6 px on a 500 px sticker). Dot radius = cell x 0.74 x sqrt(darkness), sampled at the cell centre.
- Dot gain per subject (below 1 stops mid-grey objects becoming black slabs): box 0.5, shelf 0.7, cart 0.85, hook 0.9, others 0.95, dark-bodied objects 0.72.
- Die-cut border: alpha blurred, thresholded at 0.10 plus noise amplitude 0.16 at an 11 px grid so the cut edge is torn, border = 3.2% of height (min 9 px), white.
- Interior: on light scenes 22% white under the dots; on dark scenes use cream dots (242,238,230) on a (20,20,20) body with a white border, 92% off-white interior.
- Shadow: black 42% alpha, offset (8,16), blur 14, pad 44 px.
- Size: 280 to 430 px tall (smaller for beats 4-7 as listed below), bleeding 15 to 25 px (about 15-20%) off the corner. Too big is worse than too small.
- Placement: top-left and bottom-right of each beat. Sit above the trace, below the dot.
- Entry: slide from the nearest frame edge with eob(c1=1.05) (about 4.5% overshoot) over 0.65 s; top-left starts at hop + 0.85 + 0.95 s, bottom-right 0.25 s later.
- Avoid subjects with hands cut at the bottom, long thin bars, or dark frame interiors (they read as slabs).
- Things that were in the way get moved: labels, chips, barcode shift right of the sticker width + 20 px.
- Sticker sets: beat 1 cart + delivery box; beat 2 shelf with books and plant + wall hook; beat 3 thumbs up + stopwatch; beat 4 scroll (380, dark variant) + hourglass (340, dark); beat 5 stamp (330) + trophy (340); beat 6 dart (300) + magnifier (420); beat 7 flask (360) + seedling (340); beat 8 none.
- Special: "man with alarm-clock head" (a reference the user chose) is the hero image of beat 4 only.

### 6.3 Generating subjects
- The image tool produces B/W subjects on white well. Keep a library of cut-outs: hscroll, portrait (AI stand-in face), stamp, dart, magnifier, flask, seedling, figure (single figurine on a pedestal), clock man, hourglass, trophy.

---
## 7. Stand-in UI (beats 5 and 7)
- Cards: 928 wide, radius 28, fill (250,250,248), soft shadow (blur 14, offset 4/12, alpha 60), rise 30 px, fade in with eo over 0.6 s.
- Check badge: red circle radius 40, white check stroke (width 0.2 r), scale in with eob(1.3) over 0.45 s when the dot touches the card.
- Stars: five red 10-point stars radius 24 (inner radius 0.42).
- Phones: 380x680, radius 48, black frame (24,24,25), inner screen (247,247,245) inset 14, notch bar, black button pill "اطلب الآن". Headline two lines: 58 px Black + 44 px Bold grey (one long line overflows the phone).
- Numbers in the stand-in review beat: "4.9", five stars, "من 5 • 2,314 تقييم"; portrait on a red disc (r 150) with "عميلة راضية" and "صورة وتقييم توضيحيين"; quote «النتيجة ظهرت من أول أسبوع، وفرقت معايا جدًا». Keep name text right edge at x=850 so the check badge (x=930) never covers it.

---
## 8. The finished video, beat by beat
Voice starts (s): 0.30, 6.10, 12.30, 20.5, 28.9, 37.9, 47.0, 53.8. Hop (dot + camera start) times: 5.25, 12.0, 17.05 (beats 1-3 internals), then 19.62, 28.02, 36.92, 46.02, 52.82.

VO lines (Egyptian Arabic):
1. الناس مش بتشتري منتجك. بتشتري اللي هيحصل لها بعده.
2. اللي بيبيع مثقاب، العميل مش عايز مثقاب. عايز رف متعلق في مكانه.
3. ما تقولش المنتج فيه إيه. وريه كان عامل إزاي قبل، وبقى عامل إزاي بعد.
4. أول تلات ثواني بيقرروا الناس هتكمل ولا تعدي. ابدأ بالنتيجة، مش بالتعريف.
5. الوعد كلام. اللي بيقنع هو الدليل: تجربة حقيقية، رقم، أو صورة عميل راضي.
6. اتكلم مع شخص واحد، مش مع الكل. كل ما حددت أكتر، رسالتك بقت أوضح.
7. جرّب رسالة واحدة على ناس قليلة. اللي اتحرك معاها، كمّل عليها.
8. سوّق للنتيجة. وريها. واثبتها. وبعدين زوّد.

**Beat 1 (0-5, "تسوق صح"):** small grey "تسوق", big black "صح" in the same face. The dot sits on a letter dot of "تسوق", then drops and the trace draws behind it. Both words stretch with kashida (one growth, then hold). Whole-frame push-in 4%. Brain cut-out on the red disc swells from the dot. Stickers: cart + box.
**Beat 2 (5-12, drill and shelf):** dot travels to a drill cut-out on the red disc (disc swell 5.8 s, drill in 6.0 s). At 9.4 s drill and disc dissolve into halftone while a hung shelf with a frame grows in the same place. Big word "رف", small "مش مثقاب". Stickers: shelf + hook.
**Beat 3 (12-19, before / after):** two images in one frame, messy desk left and clean desk right, a thin line between them is the trace itself, small captions "قبل" and "بعد". Red disc swells at 17.6 s. Stickers: thumbs up + stopwatch. Dark background.
**Beat 4 (19.6-28, "أول" / 3):** small grey "أول", huge black "3" (size 760, Black). The dot lands on the upper bowl of the 3 (found from the glyph). Red disc grows from the dot 21.4-22.5 s, then a black disc 22.9-24.0 s (both clipped to the cell, grow with ease-out from radius 18 to 1400). The 3 turns white on red then fades (23.0-23.8). A faint giant word "ثوانـي" (size 330, colour (66,66,68), y 130) appears at 23.6 and stretches 24.2. The clock-man cut-out (width 880) rises with a bounce at 23.8. A thin ruler (y 1650, x 160-860, ticks 0-3, digits grey) appears at 24.3; the dot goes to 0 at 24.6, rides to 3 by 27.0 leaving a red trace. Stickers: scroll top-left, hourglass bottom-right.
**Beat 5 (28-36, "دلـيل"):** small "الوعد كلام", big "دلـيل" (kashida stretch 29.4-29.9). Three white cards appear at 30.0 (rating, y 740 h 200), 31.5 (person, y 970 h 360), 33.1 (review, y 1360 h 200). The dot touches each card at x=930 (y 840, 1150, 1460) at 30.4 / 31.9 / 33.5; a red check badge pops 0.55 s later (30.95, 32.45, 34.05). Stickers: stamp + trophy.
**Beat 6 (37-46, "شـخـص"):** small "اتكلم مع", big "شـخـص". A single figure on a pedestal (700 px) in the centre (540,1090). Six small copies dissolve in halftone 40.6-41.8 s (so "one person, not everyone" is seen). The dot rides a full circle (radius 440, centre (540,1090), eio over 2.2 s starting 42.4) and leaves 48 red dots (r 9) as a dotted ring. Stickers: dart + magnifier.
**Beat 7 (46-52, "رسـالـة"):** small "جرّب", big "رسـالـة". Two phones A (x=300) and B (x=780), y 900-1580, headlines "خصم 20٪ / على أول طلب" and "شحن مجاني / لحد الباب", button "اطلب الآن". Phones appear 47.6 / 47.85. The trace forks at 48.5 into two dots which land on the phone headers (GA (300,985), GB (780,985)) at 49.4. Phone A gets a red check badge (50.3), phone B a grey one (50.8); B's dot fades by about 52.5. Stickers: flask + seedling.
**Beat 8 (52.8-60, "تسوق صح" again):** eight miniature cut-outs of earlier beats appear spread across the frame, then shrink to grey dots (54.1-55.4) while the red disc swells at the beat-1 place at 54.0. FINAL CONVERGENCE (v2 change): from 55.3 s the grey dots glide with eio over 0.9 s to the exact centre of the frame (540,960), merge into one dot, which fades out between 56.4 and 56.9 s. The first words return ("تسوق" small grey, "صح" big black, taken from the beat-1 layout), fading in at 54.6 / 54.9. The red dot rises from (540,1500) to the seat on the "تسوق" letter dot (55.2-56.1) and becomes a diamond at 56.1. No stickers. Music stops by 59.5.

---
## 9. Subtitles (added in v2)
- Font: Thmanyah Serif Display Bold, 44 px, off-white (247,246,243) on a dark pill (10,10,11) at 72% alpha (185/255). Single-line pill is fully rounded; two-line pill radius 36. Pill padding 35 px sideways, 15 px top/bottom, line height 64.
- Position: bottom of the frame, text centred at x=390 (not 540) so it stays left of the bottom-right stickers; pill bottom at y=1860; max text width 620 px (wrap by balancing two lines).
- Content: the VO text, split into short phrases at . : ؟ and, for phrases longer than 34 characters, also at the Arabic comma. Trailing punctuation is stripped.
- Timing: for each WAV find speech start and end (|sample| > 0.02), then distribute the phrases over that span in proportion to character count. Phrase fades in 0.15 s before its start and out 0.15 s after its end as a whole (alpha only). No letter animation, no tatweel, kashida rule untouched.
- Known small overlaps: in beat 2 the pill sits over the tiny "DRILL" chip, and in beat 3 near the tiny footer text. Both accepted by the user.
- Applied as a post-process over the finished frames (no re-render of the world).

---
## 10. Sound
**Voice:** one WAV per line, generated separately, checked by reading. Never speed up to hit a length. Trim silence (about 50 ms before, 80 ms after). Level every line to -16 dBFS RMS (measured over samples above 0.01).

**Signature sounds (all at fixed pitch, no bends):**
- Dot tick: a very short digital tick (burst of 3.5-10 kHz noise, under 1 ms attack, a faint ping around 2.2 kHz, about 120 ms). On a hop: tick at leave, four softer travel ticks at 12/38/64/90% of the hop (each 18% quieter than the last), tick on arrival.
- Word land: soft wooden tap, a low steady pitch with a tiny click. Small word about 0.5 gain, big word about 0.9-0.95.
- Element pop: a small fixed-pitch pop for stickers, cards, badges and halftone dots (0.4-0.8 gain; grey badge 0.4).
- Disc grow / landing: a soft low hit, fixed sine 50-62 Hz with a quiet 2nd harmonic, 0.7 s decay (gain 0.5-0.9).
- Ruler / ring / drop ticks: ticks spread along the dot path (ring: 8 ticks 0.28 s apart, slightly panned).
- Stereo pans small (-0.5 to 0.5).
**Mix (final):** SFX normalised to 0.316 peak then x 1.41 (+3 dB, the user asked to "raise the effects a little"); ticks normalised to -11 dBFS peak; SFX peak measured -7.8 dBFS; music bed about -30 dBFS RMS; voice -16 dBFS RMS. Final mix limited to 0.95 peak. The effects sit in the gaps and on beats; do not hide them, but do not park them on top of speech.
**Music bed:** a slow pad of fixed sines (55, 110, 164.8, 220, 261.6, 329.6 Hz, A minor 9) with slow amplitude wobble, no pitch movement. Dip it by 55% for about 0.5 s before each change (before each hop and each swap: 4.9-5.8, 8.8-9.4, 11.6-12.55, 16.6-17.6, 19.0-19.62, 21.0-21.4, 27.5-28.02, 36.4-36.92, 45.5-46.02, 52.3-52.82, 53.6-54.0). Fade in 1.5 s; stop by 59.5 with a 1.2 s fade.

---
## 11. Build procedure
1. Get the voice files first and measure them (duration, speech start/end, pauses). Beat lengths and every event time come from the audio, never the other way round. Ask for new lines if some are missing.
2. Plan the world: cell positions, hop times (about 0.5 s before the next line), camera timing.
3. Build assets: cut-outs, stickers, stand-in UI, type layouts (kashida zones). Check each as a contact sheet.
4. Write the render engine as a pure function render(t) -> image. Order of drawing: background, baked old scene, discs and big flat shapes, trace (with type hole mask), main images and cards, stickers, type, dot(s) last.
5. Test stills: at least one per beat plus the middle of every hop. Look for: trace crossing type, element covering text, dot near an edge, sticker covering a label, safe margins.
6. Render all frames as PNG in resumable chunks (skip existing, write to .tmp then rename). About 3 fps over 4 parallel processes for 1080x1920 with blurred shadows. Start processes with setsid nohup so they survive the end of the command; a plain & dies. Validate that every PNG opens.
7. Build the audio, measure levels, mux: ffmpeg -framerate 30 -i f%04d.png -i audio.wav -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest out.mp4. Check the length (60.000 s) and frame count (1800).
8. Add subtitles as a second pass over the frames, then mux again.
9. Deliver the video plus one still per beat and a contact sheet.

---
## 12. Common mistakes
- Camera glued to the dot: looks like nothing moves; keep the 0.03 s lag and the longer camera duration.
- Constant-speed motion: feels mechanical; always ease.
- Stickers too large or covering type: 280-430 px max, move labels away.
- Dark mid-grey objects as stickers: they become black slabs; lower the dot gain.
- One-line phone headlines: overflow the phone; use two lines.
- A badge or sticker covering text: shift the text, not the badge.
- Repeating the middle column of a tatweel: seams; scan for the flattest column.
- Trace drawn over type: always subtract the dilated type mask.
- Starting the trace before the dot drops: draws a dash when the word stretches.
- Letting an ordinary background process run in the shell without setsid nohup.
- A sound that bends pitch, stock whooshes, paper or cloth sounds.

## 13. Final checklist
- No cut or wipe anywhere; the dot is visible in the frame throughout.
- Every beat: small word + big word, text revealed before its line and clear of stickers.
- Kashida words extend once and hold; no glyph scaling anywhere.
- Red only from shapes; photos black and white.
- Nothing rotates; nothing covers type or the red disc.
- Voice at -16 dBFS RMS, effects +3 dB over the first version, music stops by 59.5 s.
- Subtitles: Thmanyah, pill at the bottom left of centre, off the stickers.
- 60.000 s, 1800 frames, all PNGs valid.
