# Cel anime 80s: style guide

_Plugin edition: files named under engine/, characters/, sets/, tools/ and fonts/ are not included, and shell checks such as render.sh and vcheck.sh do not exist here.
Write the helper you need, write out the starter files from TEMPLATES.md, render with the shared RENDER.md steps and check stills with REVIEW.md._

**Story films (30-60 s, a cast of four that acts, 6 places with parallax, camera moves, cuts, word subtitles, sound): read [STORY.md](STORY.md)** and start from `templates/story.html` + `templates/story-v.js`.

## Essence

Hand-painted late-80s TV/OVA animation, replayed from a videotape. Four layers, and the contrast between them is the look:

1. **Painted background**: airbrushed gradients, lit windows, wet ground. Painted once at load, then only slid sideways.
2. **Cel** (people, vehicles, props): flat fills, a **hard-edged** shadow crescent, a hard highlight crescent, a thin neon rim, a **coloured** outline (never pure black). Stepped on twos (12 fps).
3. **Light**: signs, headlamps, tail lights and title letters glow *through* the picture (additive), with bloom and halation.
4. **Tape**: chroma bleed, scanlines, vignette, noise, an occasional tracking-noise burst. On a phone the faint 16:9 grade vanishes: vertical story films set `Object.assign(TAPE, TAPE_STRONG)` (engine/post.js: heavier scanlines, colour smear, line wobble, head-switching band).
   Subtitles sit on top of the grade.

If it looks like a modern digital anime, a layer is missing. It is not moe (huge round irises), not vector clip-art (uniform black lines, gradients inside shapes), not film (no scratches or gate weave: this is tape).

## Materials

- **Story cast** (`characters/cast.js`): child Kai, woman Rei (the courier, coral jacket), man Goro (noodle cook), elder Grandma Fumi; every face is the 80s design below, with acting and faces in `ACT` / `FACE` (STORY.md).
- **Cel** = `cel(path, {fill, sh, hi, rim, line})` in `engine/cel.js`. Shading is automatic: clip to the shape, fill (shape minus the shape nudged toward the light). No gradients inside a cel shape. One exception: eye irises (a painted gradient with a reflection).
- **Outlines** 2.5-4 px at 1080p, a dark version of the fill (skin: warm brown, hair: deep indigo, coat: wine).
- **People**: long egg face, almond eye with a thick upper lash line and a short outward flick, tall layered iris with two highlights, thin brows, one faint blush, hair in overlapping locks with sharp uneven tips and an "angel ring" highlight. Hair and scarf are ribbons driven by a travelling sine.
- **Backgrounds**: airbrushed building plates from `paintBuilding()` (sets/places.js: gradient body, side face, sky rim, haze, irregular lit windows, roof tanks), never flat blocks with a square window grid; wet ground mirrors the row above it.
  In the 16:9 city: three plates (far skyline, mid shopfronts, wet road) that slide at three speeds. The road is the mid plate flipped, blurred and streaked, plus live sign spill and ripples.
- **Light**: every sign is a dark plate + neon tube + backlit letters with a flicker; headlight and tail-light are additive.

## Palette

| Role | Hex |
|---|---|
| night / ink | `#0b0820` `#14102e` `#241552` |
| violet / plum | `#5b2bb8` `#3a1a6e` |
| neon magenta / pink | `#ff2e93` `#ff8fc0` |
| neon cyan / ice | `#32e6ff` `#c9f6ff` |
| window gold / cream | `#ffc65a` `#fff1d6` |
| hero accent: coral jacket | `#ff5a4e` (shadow `#c42e4f`, line `#6e1236`) |
| skin | `#f4b899` (shadow `#d98a82`) |
| hair | `#1f1a52` (shadow `#120e38`, ring `#6e5cf0`) |

The hero keeps one accent (coral) that pops in every lighting set. Skin gets its own colour per lighting; never tint daylight skin.

## Type

Archivo Black (OFL, in `fonts/`). Neon sign words: 64 px. Title: 160 px italic (skewed) with a chrome gradient (sky, white horizon line, indigo, pink, gold), dark outline and magenta glow, light sweep. Tape subtitles: 56 px cream with a dark outline, ~100 px above the bottom, one line at a time.
**Nothing on screen is under 28 px** (`fitText()` has a hard floor and fits to its box; neon plates are sized from the measured text so a word is never clipped).

## Motion grammar

- Characters on twos (12 fps), blinks and eye changes on threes (8 fps). Camera, light sweeps, rain, flares on ones.
- Move light, not drawings: coloured bands sweeping across a held cel.
- Cycles: wheel spokes, hair and scarf ribbons, bounce of a few px on twos.
- Nothing rests: every shot has a camera push or sway, a sliding plate or drifting reflection, flickering signs, rain.
- Impact beat: white flash + tracking burst at a cut.

## Camera / shot grammar

Side tracking with 3 plates (journey), extreme close-up on the eyes (resolve), held title over a drifting skyline, insert with bokeh and a sliding highlight, rear view down a street, slow pan over a painted still (awe), truck-in through a screen.
Cut on beats; transitions are cuts, white flashes and tracking noise, never dissolves or wipes.

## Sound palette

City-pop / synth funk: FM electric piano, slap bass, gated snare, arpeggiated synth, sax lead; rain, tyre hiss, engine hum, neon buzz, cassette clicks. Silent is valid. A recipe is in `RENDER.md`.

## Native moves (pick what the story needs)

- Small flat hero in a huge painted world (arrival, first day).
- Stillness as drama: held close-up while only light and hair move.
- Backlit light: lanterns, a screen full of code, stage lights.
- Speed grammar: looping plates, streaks, an impact frame.
- Light-band sweep on a held cel: a train, a scanner, a heartbeat.
- A song as an object (radio, tape deck).
- Tape artefacts as punctuation: a rewind to the past, an interrupted broadcast.
- Colour-model change: the same street at another hour.

## Variation space

Time of day (dusk, neon night, dawn), weather (rain, clear, fog: lower `rain()` n), hero accent colour, sign words (any generic words), hero speed, chroma amount, 4:3 pillarbox for an OVA feel (16:9 films only; a vertical film uses the whole 9:16 frame).

## Pitfalls

- White cels bloom pink: keep bloom thresholded (the post pass already does); keep big flat areas out of pure white.
- Skin gets bloomed yellow if it is too bright: the close-up skin plate is deliberately deeper than the profile skin.
- Front views are the hardest drawing: use the eyes-only crop, a visor or backlight.
- Canvas falls back to a serif if the font is not loaded: `mountFilm` waits for it, keep the `fonts/` folder.
- Neon text bleeding: keep sign plates opaque dark behind the letters.

## Kit details that are easy to miss

- **Dead holds**: a fixed camera on a still plate fails QA. Every shot function must be given a `cam(t)` that moves, plus something that animates (rain, signs, ribbons). Run the freezedetect line in `RENDER.md` and fix every hit.
- **Text size**: all text goes through `fitText()` (min 28 px, fit-to-box, warns if a box is too small). Neon signs size their plate from the text. Do not call `ctx.fillText` directly with a smaller font.
- **Clipping**: keep captions inside the frame; the subtitle fit uses frame width minus 260 px. Keep the lower 220 px free of important action.
- **One focal point per shot, at most 3 study elements**: the rider, or the eyes, or the title. Signs are backdrop: darken them if they compete.
- **Shots must tile** 0..DUR with no gap (a warning appears in the console).
- Plates are painted at load with seeded RNG; do not call `Math.random`.
- `data-duration` in `index.html` must equal `DUR` in `film.js`.
- The hero is drawn in code; to change her colours edit `PAL` in `engine/cel.js` (coat) and `characters/courier.js`.

## Vertical 9:16 (Shorts, Reels, TikTok)

A vertical Short is its own film composed for 1080 x 1920, never the 16:9 film scaled or letterboxed into the middle. Start from `templates/vertical.html` + `templates/film-v.js` (same engine, set and courier; the engine takes its size from the canvas).

**Safe area (same in every kit):** Shorts/Reels/TikTok cover the top 250 px, the bottom 450 px and the right 140 px with UI. All text, captions, numbers and faces stay inside x 90-940, y 250-1470; centred captions at most 800 px wide (x 140-940).
Backgrounds, sets and motion still fill the full frame edge to edge. Text >= 44 px at 1080 wide, max about 4 words per line. `SUBBOX` (in `engine/runtime.js`) moves the tape subtitle: the sample sets x 540, y 1435, maxW 800, 56 px.

**Framing (owner 2026-12-11, replaces the 10-19 60% rule):** wide shots carry the film: the whole character at 25-45% of the frame height with the place visible around them (sky, ground, the room) on at least 70% of the film; close-ups (character over 60% of the height) are short beats, at most 20% of the film.
Feet on visible ground, faces and text inside the safe area. Frame 0 is mid-action: something is already moving in the first frame.

**Layout rules**
- **Bands, not a letterbox.** Stack the plates: far skyline and sky on top (`farPlate` drawn at scale 1.4), shopfronts and signs in the middle (`midPlate`/`signs` at scale 1.25), wet road in the bottom third (`slide(ROAD, ...)` at scale about 2.1, blurred 5 px).
  The sample's `vcity()` does this; reuse it.
- **Wide first (owner 2026-12-11, replaces the 10-25 "big and low-centre" 63% numbers).** The whole character at 25-45% of the frame height, feet on the visible ground, the place around it; story films get this from `SIZES` in `engine/story.js` (wide 30%, full 35%, two 33%, medium 41%, close/ecu only as short beats).
  In `film-v.js` the rider is MED scale 1.4 (ground y 1790, ~45%) and BIG 1.8 for a medium-wide beat. Close-ups: one eye at scale 1.9, or the tape, watch or deck as the key object (>= 384 px tall), at most 20% of the film.
- **Camera uses the height.** A slow push (zoom 1.0 to 1.05) with a small tilt (cy 960 to 945) per 2 s picture; tilt from the cheek up to the eye on the close-up. Keep `cy + 960 / zoom <= 1920` and `cy - 960 / zoom >= 0` so the view never leaves the painted world (a black band appears otherwise).
- **Fill the height with light, not empty colour.** Searchlight beams (`searchlight()`), long wobbling sign reflections and lane dashes on the road, rain with about twice the 16:9 drop count, a rain drop and a hard shadow plane on the cheek, hair ring highlights above the headset.
- **Type.** Subtitles (`sub()`) are 72 px (`SUBBOX.size`) on a dark tape plate, placed above the rider's head by the engine (`labelY`, x 108-918): keep them at about 3 words. A title card belongs in a close-up shot with a key object, never alone (every frame needs a tracked hero or key object).
- **One focal point per shot:** the rider, the eye, or the title. Signs stay backdrop.

**Pitfalls**
- A horizontal `courierEyes` pair is about 1570 px wide at scale 1.9: show one eye per shot and move the camera, do not shrink it to fit both.
- In vertical the subtitle ignores `SUBBOX` and lands above the tracked head (`sub(t0, t1, text, { free: true })` keeps the old place); keep the head top at y >= 520 so it has room.
- Plates are painted for 1080 px of height; scaling them past about 2.1 turns the road reflection into blocks, so blur it and add streaks and dashes.
- Do not draw text with `ctx.fillText`; use `fitText()` (floor 28 px; vertical text should be 44 px or more).
- Every element moves: the bottom third needs dashes, ripples and reflections, the top needs rain and a beam.


## Vertical pitfalls (machine-checked, 2026-10-25)
The defects strict editors found in Shorts from the first guarded kits (rubber-hose, papercut-red, doodle-film), prevented here the same way; `tools/vcheck.sh out.mp4` finds the rest with exact times. Run it before you deliver and fix every line it prints.
- **Hero too small / empty bands:** `courierRide()` calls `track('hero')` (rider + ground; the bike ends may bleed off) and `track('face')`; the layout check fails a film where the hero is over 60% of the frame on more than 20% of it (use smaller scales than the MED/BIG numbers above on the wides).
  Close-ups: `courierEyes()` tracks the left eye as the key object, `tape()`/`watch()` in film-v.js track theirs; any shot with neither fails ("nothing tracked").
- **Subtitles over faces or busy signs:** in vertical `sub()` lands above the tracked head on a dark plate, inside x 108-918 (the right edge holds the like/comment buttons), complete from its first frame. Keep the head top at y >= 520 so it has room.
- **Same picture three seconds running (10-24, the proven rival format):** a contact sheet shows 1 frame per second; sliding plates and rain in the same framing do not count.
  Cut to a new picture at least every 2 s (film-v.js: 2 s slots, a set shot is followed by a close-up or another set; or `keys(t0, 2.0, [shotA, shotB])`). vcheck flags 3 neighbouring 1-s frames with blurred SSIM >= 0.75.
- **End card on an empty screen or held still:** `endCard(DUR - 2, DUR)` dims the payoff shot (keep it running to DUR) and puts two centred lines over it.
- **Edges:** key props and faces at least 65 px inside the frame; the main object (tracked with the main-object kind, see the header of `engine/safe.js`) >= 20% of the frame height.
- **Transitions seen as glitches:** a flash or tear on a whole second is what the contact sheet shows. Start `glitch()` just after the cut (t + 0.04), no `flash()` on whole seconds.
- **Weak hook:** frame 0 must already move (vcheck compares 0 s with 0.5 s); open mid-ride, plates sliding, never on a title.
- Kit lessons from real builds: `LESSONS.md` (newest last).
