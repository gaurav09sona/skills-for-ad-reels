---
name: style-graphite
description: Graphite pencil sketch style for video and motion design: a drawing being drawn in a sketchbook, hatching
  and cross-hatching, tortillon-blended tone, kneaded-eraser highlights, construction lines, paper tooth, the gutter
  of the book. Good for origin stories, design process, "from idea to product", intimate or thoughtful pieces. Use
  when someone wants a video, shot, animation, title or ad in pencil-sketch style, or asks for graphite, pencil
  drawing, sketchbook, hand-drawn sketch, concept sketch, life-drawing or "drawn by hand" motion.
---

# 23 Graphite sketch

> Graphite sits only on the peaks of the paper; the light is the paper you left alone.

## 1. What defines it
- Graphite (clay and graphite pressed into grades from 9H, hard and pale, to 9B, soft and black) dragged over toothy
  paper. The tooth catches graphite on its peaks and leaves its valleys white, so tone is a field of tiny specks until
  it is pressed or blended. Artists build form with construction lines, contour lines with weight changes, hatching that
  follows the form, blending with a paper stump (tortillon), and lift highlights with a kneaded eraser.
- **The signature trick:** directional hatching that wraps the form, with the white of the paper doing the lights, and
  the faint construction lines still visible under the finished contour.
- **It is NOT:** charcoal (matte, velvety black, dusty, much darker range; graphite is silvery and has a sheen at dark
  values); ink line art (uniform black, no tonal build); a "pencil filter" on a photo (edge detection with no
  hatching logic and no construction).

## 2. The master's details
1. ★ **Tooth.** At light and mid pressure the tone is broken: specks on the paper's peaks, white in the valleys. A
   100% crop must show it.
2. ★ **Hatching that follows form.** Parallel strokes that curve with the surface, tapered at both ends (the pencil
   lands and lifts), layered at a second angle (cross-hatching, 30–60° apart) for darker values.
3. ★ **Graphite sheen.** Dense 6B–8B areas reflect the light as a grey-silver sheen; under a raking light the darkest
   areas look *lighter* than mid-tones at certain angles.
4. Construction underneath: 2H boxes, ellipses, centre lines, overshooting light lines that the final contour ignores.
5. Contour weight variation: thick and dark on the shadow side and at overlaps, thin or broken on the lit side ("lost
   and found" edges).
6. Smudge-blended cast shadow with a soft edge and a darker core under the object (occlusion where it touches).
7. Kneaded-eraser highlights: soft-edged lifts with a little residual grey, and a crisp lifted catchlight in an eye.
8. Studies around the main drawing: small thumbnails, a value scale (5–9 steps), repeated details (an eye, a hand).
9. Smudges: a side-of-hand smear trailing the drawing direction; fingerprints at the page edge.
10. Eraser crumbs (grey-white rolled fibres) and graphite dust on the paper.
11. The book: gutter shadow, binding stitches, the page curve rising from the gutter, the next page's edge.
12. Pressure dynamics: strokes darken at the middle and fade at both ends; fast strokes are paler and straighter.
13. A coloured pencil underlayer (terracotta, sanguine) for warmth or identity colour, waxier and with its own grain.

## 3. Materials, light and palette
- **Materials:** cartridge paper (cream, medium tooth), graphite grades (2H construction, HB contours, 2B–6B tone),
  a tortillon, a kneaded eraser, a coloured pencil for the identity colour.
- **Light:** a warm desk lamp from the upper left (~2700–3200 K), raking at 20–35°, so the tooth casts micro-shadows and
  the dense graphite shines. Under it, the paper's own cream warmth; the shadows of the pencil and hand fall on the page.
- **Palette (starting points):** paper `#F4EFE3` (244,239,227) to `#FAF4E8`; light graphite `#9A9AA2`; mid
  `#56565C`; dark `#2E2D32`; sheen highlight `#D6DAE2`; terracotta pencil `#DE6236`–`#EC8046`; gutter shadow
  `#C9BFB8`.
- **Value:** full range from paper white to near-black, but the dark areas are small; a sketch is 60–70% paper.
- **Type:** handwritten notes in pencil (a few words, a date, a measurement); keep them invented and short.

## 4. How to build it
### 4.1 The world
- Plane 1: the desk (wood grain, out of focus), a pencil case, a sharpener with shavings, an eraser.
- Plane 2: the open sketchbook, spread across two pages with the gutter, cream paper, the page curve.
- Plane 3: the drawing pencil (with its own shadow on the page), the hand optional; graphite dust in the lamp light.
- Secondary: studies, colour notes, a value scale, crossed-out attempts on the facing page.

### 4.2 The subject made of the medium
- Draw it the way an artist builds it: construction shapes (2H) → contour (HB, weighted) → local colour in a coloured
  pencil → form shadow hatched (2B) following its volume → cross-hatch the core shadow (4B) → blended cast shadow →
  eraser highlights → eye accents in 6B with a lifted catchlight.
- The subject keeps its silhouette and identity colour as a coloured-pencil layer under the graphite.
- It lives on the page: its feet sit on a cast shadow; it can react to the pencil that draws it.

### 4.3 Texture and surface
- Paper tooth map: a baked height field (two octaves of noise, ~3–6 px features at 1080p). A stroke deposits graphite
  where `tooth > 1 - pressure`, so light pressure hits only peaks.
- Stroke model: a polyline with pressure p(u) = sin(πu)^0.7 (tapers both ends), width 1.5–3 px, jittered ±0.4 px,
  alpha from pressure × tooth. Hatching = N strokes offset along the normal, each a few px apart, curved by the form.
- Blending: blur the graphite layer locally (stump) and reduce tooth contrast there.
- Draw-on: reveal strokes in order with the pencil tip at the head of the current stroke; finished strokes stay.
- Bake the finished studies and the paper; animate only the strokes in progress and the pencil.

### 4.4 Light and finish
- Lamp falloff (radial, warm), a raking-light shading of the tooth map (normal from the height field).
- Graphite sheen: in dense areas add a view-dependent lift (+8–15% luminance) that slides as the camera moves.
- Soft shadow of the pencil, offset by its height: it meets the tip exactly at contact (this sells it).
- Shallow depth of field on the desk; the page sharp.

### 4.5 Engine notes
- **Canvas 2D:** a tooth canvas baked once; strokes drawn into a graphite layer with a tooth mask (`destination-in`
  with thresholded tooth) then composited `multiply`; draw only new strokes per frame into a persistent buffer if the
  engine allows, otherwise re-draw from a stroke list with a cache.
- **three.js / WebGL:** a page plane with a normal map from the tooth; a graphite render target updated per stroke;
  sheen as a specular term only where graphite density > 0.6.
- **After Effects:** stroke paths with "Write On" plus a turbulent-displace mask and a tooth texture as a Track Matte
  (luma); "Roughen Edges" for the stroke edges; a pencil layer parented to the stroke end.
- **Blender:** Grease Pencil with a textured pencil brush, stroke "Build" modifier for draw-on, a paper plane with a
  normal map, an area light raking from upper left.
- **Generative prompt:** "graphite pencil drawing in a cream sketchbook, form-following hatching and cross-hatching,
  2H construction lines visible, kneaded eraser highlights, blended cast shadow, paper tooth, gutter shadow, warm desk
  lamp, studies around the main drawing".

## 5. When to use which part
| Moment | Element | How |
|---|---|---|
| Establishing | the spread with studies | pull back to show both pages and the desk |
| Hero | the subject being drawn | pencil hatches its shadow side; it reacts |
| Macro | a cross-hatched core | tooth specks and stroke tapers at 8x |
| Data / text | a value scale, annotations | handwritten numbers, arrows, a ruler line |
| A product | a design sketch with construction | ellipses, perspective lines, then the rendered product |
| A logo reveal | the mark found in its construction | boxes and arcs, then the contour commits |
| Transition | scribble or burnish | graphite coats the page; burnished to a mirror |
| 3 s | one drawing event (the cast shadow is laid; the subject is tickled) | |
| 30 s | from blank page to finished study | draw-on in passes: construction, contour, tone |
| 9:16 | a single page, portrait, gutter on one side | |
- Suits: process, ideas, personal stories, architecture, design. Fights: loud colour, nightlife, high-energy sport.

## 6. Motion and camera
- The drawing grows in the order an artist works; strokes move at hand speed (hatching ~6–10 strokes per second,
  contours slower, ~1–2 s each).
- The drawn subject can boil slightly between drawn poses if it is animated (redrawn poses, not tweens).
- Camera: a push in that follows the pencil tip, then a ramped pull back to show the spread; a slight page-curl parallax.
- **Hero action:** the subject reacts to the pencil (watches it, lifts its feet as the ground line is drawn under it).
- **Breaks it:** uniform-width "SVG line draw" strokes, a line revealed by a mask with no pencil, perfect vector curves.

**A 3 s beat map (a starting point; retime to the music):**

| Time (s) | What happens |
|---|---|
| 0.0–0.9 | pencil hatches the shadow side, camera pushes with the tip |
| 0.9–1.3 | pencil lifts (a breath); the subject watches it |
| 1.3–2.1 | the cast shadow or ground line is laid; the subject reacts |
| 2.1–2.4 | ramped pull back to the spread |
| 2.4–3.0 | the out: a scribble spiral, then burnish to shine |

## 7. Transitions
- **Burnished to a mirror:** a 6B scribble coats the page; the graphite is burnished until it shines (the film's out).
- **Erased:** a kneaded eraser lifts the drawing in soft passes, leaving ghost lines (avoid if another style uses an
  eraser wipe).
- **Hatching density:** hatching thickens until the page is a mid-grey tone, and the next scene emerges as eraser
  lifts.
- **Page turn by the gutter:** the next page drops from the gutter (only if no other style turns a page).
- **Pencil shadow:** the pencil's own shadow sweeps across and the frame behind it is the next scene.

## 8. Sound
- **Music:** intimate solo felt piano, close-miked: high shelf rolled off (−9 dB above ~2.6 kHz), audible hammers and
  key noise, sustain pedal, rubato inside the beat, pp–mp; ~70–85 bpm.
- **Foley:** pencil hatching (short rhythmic scratches), a long contour stroke, a tick on a dot, a scribble, eraser
  rubbing, a sharpener turn, page rustle.

## 9. The epitome check
- At a 100% crop, is tone broken by paper tooth at light pressure?
- Does hatching curve with the form and taper at both ends?
- Are construction lines still faintly visible?
- Do contours change weight (lost and found)?
- Does dense graphite show sheen under the lamp?
- Is there a blended cast shadow with a darker contact core?
- Are there studies, smudges and crumbs around the main drawing?
- Is the gutter or page curve visible, and the desk beyond?
- Does the pencil's shadow meet its tip at contact?
- Is something being drawn in every frame?
- **Failure modes:**
  - *SVG line animation:* uniform lines appearing by mask. Fix: pressure-tapered strokes, tooth, a pencil drawing them.
  - *Photo pencil filter:* edge lines with no hatching logic. Fix: build the drawing in an artist's order.
  - *Charcoal black:* flat velvety darks. Fix: silvery graphite with sheen and visible strokes.
  - *Clean empty page:* Fix: studies, smudges, crumbs, construction, notes.
- **Level-up moves:** the subject reacting to the artist; the pencil shadow converging to the tip; graphite sheen
  shifting with the camera; a mistake corrected (a line drawn, then a better line beside it); the value scale used as
  a palette reference.

## 10. Reference implementation
- Film: style 23, scene time 67.5–70.5 s (`TL.graphite`; film-1 time 66–69).
- Code: `scenes/graphite.js`, `scenes/graphite/bake.js`. Frames: `frames/graphite/`, `frames/graphite-tr/`.
- Worked example: a pencil hatches Clawd's shadow side and lays his cast shadow; he watches the tip and lifts his feet,
  tickled, as a fast ground line is drawn under them; studies (box, hop poses, eye blinks, a value scale) fill the spread.
- Transitions: in from bauhaus (strips); out to chrome, burnished to a mirror (`CONTRACT-NOTES.md`).
- Sound: `music/NOTES.md` § 23 graphite; `music/styles/graphite.mjs`, `cues/graphite.json`.
