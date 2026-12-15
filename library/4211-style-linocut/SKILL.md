---
name: style-linocut
description: Linocut relief print style for video and motion design: bold carved black shapes and white gouge marks,
  V-gouge lines that taper, U-gouge clearings with chatter, hand-pulled ink with salt and squash, one or two colour
  blocks slightly off register, cream Japanese paper. Good for punchy brand films, music, craft, activism, food and
  storytelling with attitude. Use when someone wants a video, shot, animation, title or ad in linocut style, or asks
  for lino print, linoleum block print, relief print, woodcut, block print, carved print or "hand-printed" looks.
---

# 28 Linocut print

> You carve away the light; what you leave standing takes the ink.

## 1. What defines it
- A relief print: the artist draws reversed on linoleum (or wood), cuts away everything that should stay white with
  V- and U-gouges, rolls ink onto the surface with a brayer, lays paper on it and presses (by press, baren or spoon).
  The marks of the cut are the style: every white line is a gouge stroke with a direction and a taper. Colour comes from
  separate blocks (or a reduction block) printed in register. Popular in 20th-century posters, book art and protest
  prints, still a living printmaking craft.
- **The signature trick:** white gouge marks that follow form (arcs around a sun, lines along a hill), cut with
  confident tapered strokes, against solid black that shows the paper's grain through it.
- **It is NOT:** a vector "woodcut" illustration (perfect lines, no salt, no chatter); an engraving (fine black
  lines carved into a metal plate and printed intaglio: thin dense hatching, not bold white cuts); a stamp (no carved
  marks, uniform ink).

## 2. The master's details
1. ★ **Tapered V-gouge cuts.** Each white line swells and tapers (width ∝ sin(πu)), starts and ends with a point, and
   follows the form, often in parallel families.
2. ★ **Salt and squash.** Solids are never flat: paper tooth shows as white specks ("salt", 5–20% coverage), and ink
   squashes to a darker rim at shape edges.
3. ★ **U-gouge clearings with chatter.** Large cleared areas keep stray ridges and stripes of the block that caught
   a little ink, in the direction of the gouge.
4. Strong black/white design: the picture works at thumbnail as a two-value shape.
5. Line language for texture: stipple cuts for grass, wavy parallels for water, concentric arcs for sky, cross-cuts.
6. Second colour block slightly out of register (1–4 px at 1080p), its own ink texture, overprint where it crosses black.
7. Ink: oil-based relief ink with a satin sheen on the solids under a raking light; slightly embossed into the paper.
8. Paper: cream kozo or mulberry paper with long visible fibres, deckle or torn edges, a margin.
9. The block's edge: the printed area has a ragged or slightly rounded rectangle edge, with stray ink near it.
10. Pencil margin notes: edition number ("3 / 20"), a title in pencil, a signature mark (invented), below the image.
11. Reversed reading: any lettering was cut mirrored, so it prints correct; carved letters are blocky and slightly
    irregular.
12. Each pull is different: salt, register and ink coverage change print to print (the basis for "on twelves" boil).
13. Confident cut direction: marks radiate from a light source or flow with the subject, never random.

## 3. Materials, light and palette
- **Materials:** grey battleship linoleum (soft, carved), oil-based relief ink (thick, tacky, satin), cream Japanese
  paper (fibres, slight translucency), a rubber brayer, a glass ink slab.
- **Light:** a window or north light raking across the print to show ink sheen, embossing and paper fibres; for the
  studio context, a warm work lamp over the bench.
- **Palette (starting points):** paper `#F2E8D2` (kozo cream); key black (warm) `#1E1A19`; second block orange
  `#DE6A3A` (or the subject's hue); optional third: indigo `#2D3E66`, ochre `#C89A3E`, red `#B8322A`.
- **Value:** two or three values; the key block carries all the drawing. Mid-tones only by cut density.
- **Type:** carved block letters, a few words at most, invented or given; the pencil edition in a modest hand.

## 4. How to build it
### 4.1 The world
- Plane 1: the bench: the inked block beside the print (grey lino with black ink, carved marks reversed), the brayer
  and ink slab, gouges, lino chips.
- Plane 2: the print on the paper with its margin.
- Plane 3: the print being peeled from the block (a curl of paper with its back showing), or a lamp's light falloff.

### 4.2 The subject made of the medium
- Separate the subject into a key block (outline, eyes, shadow cuts) and a colour block (its identity colour, flat).
- In the key block, carve its form with tapered cuts that wrap its volume (hatch on the shadow side, a white rim on the
  lit side). In the colour block, leave salt and a slight offset.
- Its action is shown by carved motion language: arcs of speed cuts behind a jump, a burst of short cuts at a landing.

### 4.3 Texture and surface
- Cut generator: tapered polylines with width w·sin(πu)^0.6, slight wobble (±0.3 px), ends with points; families laid
  along flow fields (radial for a sun, offset curves for hills).
- Salt: threshold a paper-tooth noise (1–2 px features) against ink density; more salt in the middle of solids than at
  edges (squash).
- Squash rim: dilate shape edges by 1–2 px with +15% ink density.
- Chatter: in cleared areas, a few low-density stripes along the gouge direction.
- Bake each print; for animation, bake 2–4 variants of salt and register and cycle them on twos ("boil").

### 4.4 Light and finish
- Ink sheen: a subtle specular band over solids aligned with the raking light; embossing as a 1 px light/dark edge.
- Paper fibres multiplied through everything; no glow, no bloom.
- Grain 2%; a warm lamp vignette.

### 4.5 Engine notes
- **Canvas 2D:** draw the key block black, then cut white with `destination-out` tapered polygons; multiply with a
  salt mask; second block in its own canvas offset by the register shift; composite `multiply` on paper.
- **three.js / WebGL:** a print shader that takes a block mask, a cut mask and a paper-tooth texture; salt = step(tooth,
  1 − density); register offset per block as a uniform per frame.
- **After Effects:** shape-layer cuts with tapered strokes (Taper settings), a Fractal Noise luma matte for salt,
  "Roughen Edges", two layers offset by expression `wiggle(12, 1.5)` posterised to 12 fps.
- **Blender:** Grease Pencil with tapered strokes for cuts; a paper texture plane; or a 3D lino block with displaced
  carving and an ink shader for the block shot.
- **Generative prompt:** "two-colour linocut print, warm black key block and orange second block slightly off register,
  tapered white V-gouge cuts following the form, salty ink texture, U-gouge chatter, cream kozo paper with fibres,
  pencil edition number in the margin".

## 5. When to use which part
| Moment | Element | How |
|---|---|---|
| Establishing | the whole sheet with margin | pull back to show edition, paper deckle |
| Hero | the subject in carved language | action on twelves, cuts boil |
| Macro | salt and chatter | push to 8–20x into the ink |
| Data / text | carved block numbers | few characters, blocky |
| A product | product carved in two blocks | key outline + flat colour |
| A logo reveal | the print peeled off the block | the mark appears reversed on the block, correct on paper |
| Transition | carved away; peeled; brayer re-inks | |
| 3 s | one action (jump for joy) | |
| 30 s | a sequence of pulls, each a scene; the block carved between | |
| 9:16 | a tall block, sun at the top with radial cuts | |
- Suits: craft, food, music, campaigns, folk tales. Fights: soft gradients, photoreal products, luxury minimalism.

## 6. Motion and camera
- Animate as a run of prints on twelves: each frame a new pull, salt and register changing slightly.
- Carved motion lines appear with the action; rays turn on twos.
- Camera: start on the sheet and push into the ink until salt and gouge chatter fill the frame, then ride back.
- **Hero action:** one bold pose change with carved motion language (crouch, arc, landing burst).
- **Breaks it:** smooth tweens of carved shapes (carving cannot move smoothly), identical frames held still.

**A 3 s beat map (a starting point; retime to the music):**

| Time (s) | What happens |
|---|---|
| 0.0–0.6 | whole sheet with margin; push begins; prints boil on twelves |
| 0.6–1.0 | crouch with compression cuts |
| 1.0–1.5 | the jump: a carved arc of speed cuts |
| 1.5–2.4 | landing burst cuts; push into the salt and chatter, then ride back |
| 2.4–3.0 | the out: cut after cut carves the ink away |

## 7. Transitions
- **Carved away:** cut after cut appears along the carving's flow until no ink is left; the cuts expose the next scene
  (the film's out).
- **Pulled print:** the paper peels off the block with the next scene printed on it.
- **Brayer pass:** a brayer rolls fresh ink across and the newly inked block is the next scene.
- **Reduction:** the block is carved further between colours; each print stage is the next scene's layer.

## 8. Sound
- **Music:** 60s garage rock: fuzz guitar riff, overdriven rhythm, picked bass 8ths, combo organ off-beats, a roomy
  kit and tambourine, ~150–165 bpm. Or a punk-folk stomp if the piece is gentler.
- **Foley:** the brayer rolling tacky ink (a sticky crackle), a gouge stroke (a short hard scrape), the press thump,
  paper peeled off the block (a tacky tear), lino chips.

## 9. The epitome check
- Do white cuts taper at both ends and follow the form?
- Are solids salted, with squash rims?
- Do cleared areas show chatter?
- Is the second colour off register with its own texture?
- Does the picture work as two values at thumbnail?
- Are paper fibres, margin, edition and block edge visible?
- Does each frame boil like a fresh pull?
- At a 480×270 crop: salt, cut tips, fibres?
- Are there ≥3 planes (bench, print, block/brayer)?
- **Failure modes:**
  - *Vector woodcut:* even lines, flat fills. Fix: tapered cuts, salt, squash.
  - *Engraving confusion:* fine black hatching. Fix: bold white cuts on black.
  - *Random marks:* Fix: flow fields from light and form.
  - *Subject as flat shape:* Fix: carve its volume with cuts; a key + colour block split.
- **Level-up moves:** the push into the ink; the block beside the print, reversed; chatter as texture; the boil on
  twelves; a deliberate register shift on the beat.

## 10. Reference implementation
- Film: style 28, scene time 82.5–85.5 s (`TL.linocut`; film-1 time 81–84).
- Code: `scenes/linocut.js` (tapered gouge cuts along polylines, bake of the block, prints on twelves). Frames:
  `frames/linocut/`.
- Worked example: Clawd jumps for joy in the print on twelves: crouch, a carved arc of speed cuts, a landing burst; the
  sun's carved rays turn on twos; the camera pushes from the whole sheet into the salt.
- Transitions: in from sand (blown off); out to manuscript, carved away by ~520 cuts (`CONTRACT-NOTES.md`).
- Sound: `music/NOTES.md` § 28 linocut; `music/styles/linocut.mjs`, `music/sfxgen/linocut.mjs`, `cues/linocut.json`.
- Taste defaults used there: kozo cream paper, warm black `#1E1A19`, orange `#DE6A3A`, edition "3 / 20".
