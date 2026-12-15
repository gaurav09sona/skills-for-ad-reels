# Sketchbook style (optional)

An optional render style: **coloured pencil on warm paper**, like a page from a hand-drawn notebook. Plain Canvas 2D,
no images and no libraries. Shapes are filled with layered pencil hatching, outlined twice in dark brown, and sit on
paper that still shows faint construction marks: compass circles, dashed guides, ruler ticks. Characters re-hatch
("boil") at 8 fps while everything else holds still. Everything else in tastyvideo still applies (treatment, stills
gate, sound, QA). Pick it for gentle stories, fables, science and nature explainers, journal and notebook looks.

Trigger words: sketchbook, colored pencil, coloured pencil, pencil sketch, hand-drawn notebook.

Starter (our own work, Oct 2026; the look was studied from reference material for style only, never its
characters, story or text):
- Self-contained starter: [../../templates/sketchbook/](../../templates/sketchbook/) (`sketch-core.js` kit +
  `chars.js` demo cast + 3 s `scene.js` + `page.html` + `render.mjs`, Kalam font bundled under `fonts/`).

## Examples

Stills from a short film made in this style, using the approach in this guide and `templates/sketchbook/`.

![Summer hillside](examples/sketchbook-01.jpg)
*Summer hillside: warm paper, yellow wash, pencil sun with compass rings, dashed slope guide.*

![Snowy night](examples/sketchbook-02.jpg)
*Snowy night: navy page with light grain, hatched snow, one warm doorway as the focal point.*

![Warm interior](examples/sketchbook-03.jpg)
*Warm interior: umber burrow walls in heavy hatching, a hanging lamp glow, round characters.*

![Contact sheet](examples/sketchbook-contact.jpg)
*Contact sheet: eight stills across seasons; the paper, line and hatching stay the same while the washes change.*

## 1. Stack and cost

- One 1920x1080 canvas, Canvas 2D, a seeded RNG (`seed()` / `rnd()`), value noise for the paper. No WebGL.
- Every frame is a pure function of the frame index. Static pages (paper, washes, ground, props that do not move)
  are drawn once with `bake()` into offscreen canvases; a frame is "draw the baked page, draw the characters,
  draw the grain overlay, captions".
- Cost is all in the characters: each `shape()` lays down a few hundred short strokes. A two-character frame with
  a baked background costs about 85 ms on a desktop CPU.

## 2. Paper, palette and mood washes

- **Paper:** warm off-white `#ebe8df`, mottled with low-frequency noise (rendered at 240x135 and scaled up at 55%
  alpha), fine tooth (+-4.5 per pixel), about 240 faint fibres and 300 dark specks. Never flat white.
- **Night pages:** a radial gradient `#26345e` -> `#0b1024` centred high, plus tooth. **Warm interiors:** radial
  `#a8683a` -> `#3a1c0c` with the walls hatched in umber. **Autumn:** a vertical peach gradient.
- **Mood washes:** big soft radial gradients composited with `multiply`: summer yellow `#f7d77c` at 0.55 near the
  sun, meadow green `#cfe39a` at 0.35 in the opposite corner. Dusk = a full-frame mauve multiply
  `rgba(190,120,150,.32)` faded in. Limit a page to one or two washes; the colour lives in the pencil fills.
- **Overlay:** diagonal grain streaks over the whole frame at about -60 degrees (dark streaks on paper, light streaks
  on dark pages) plus a vignette (0.1 on paper, 0.3 on dark pages). Bake both overlays once.
- Fills use palette triplets `[base, dark, light]`, for example orange body `['#e8a54a','#6b3e12','#fbe0b0']`, leaf
  `['#7fae4a','#2c4f17','#dff0bd']`, snow `['#e9eef6','#7d8db0','#ffffff']`. Saturated but not neon.

## 3. Pencil shading (`pencilFill`)

- Fill the shape flat with `base`, clip to it, then hatch with `dark`:
  1. an even layer at about -0.95 rad, gaps about 2.8 px, strokes 20-70 px long with a slight bend;
  2. a cross layer at +0.45 rad from that, only on the shadow side;
  3. a second cross layer at -0.85 rad, shadow side only, shorter strokes.
- Light comes from the upper left, so the shadow test is `(x-cx)/rx*.55 + (y-cy)/ry*.85 > 0` (lower right).
- Finish with a few long `light` glints on the lit side (upper left).
- `dens` scales stroke spacing: 0.6 for snow and big ground areas, 1.0-1.15 for bodies and heads.
- Ground shadows are hatched ovals, never a blurred blob.

## 4. Outline weight

- Every shape gets a dark brown outline (`#2b1c18`, never pure black): one firm pass (4.5-5 px for bodies, 3-4 px
  for props and limbs, 2-2.6 px for small parts), then a thin 1.3 px pass at 55% alpha over a random 35-60% of the
  loop, offset by about 1 px. That second partial pass is what makes it read as drawn by hand.
- Open strokes (stems, antennae, grass) are tapered: thin at both ends, full width in the middle.
- On snow, outline with deep navy `#1b2340` instead of brown.

## 5. Construction marks (the signature)

- Faint compass circles around the subject or the sun (guide grey `#7a746b` at 0.15-0.35 alpha, 1 px, some dashed
  `[3,6]`), a dashed guide line parallel to the ground or slope `[6,8]`, a row of ruler ticks with every 5th tick
  longer, an occasional crosshair, and a thin ground line at 0.5 alpha.
- On dark pages use pale blue `#9fb4dc` at 0.1-0.18.
- Two or three marks per page, always behind the characters. They can animate (a dashed line drawing out toward
  what a character points at) but they never become the subject.

## 6. Characters and rigs

- Round, simple bodies built from lumpy ovals (`oval(cx,cy,rx,ry,tilt,wobble)`): never a perfect circle. Limbs are
  capsules (`limb()` over joint lists) with their own fill and outline. The origin is the ground point under the
  body; characters face right and flip with a negative x scale.
- **Eyes:** tall dark pills with one cream highlight that shifts with `look`; happy eyes are upturned arcs; a blink
  closes the pill to a line for about 0.13 s every 3-4.5 s, offset per character. Soft pink blush ovals under the eyes.
- **Mouths:** a short smile stroke, a flat line, an open mouth with a tongue, a small "o" for talking.
- **Thick legs, not stilts.** Thin lower legs read as stilts at 1080p. Keep legs at least a quarter of the body
  width, with a visible foot.
- **Arms at the sides.** On a character with a big head over a small body, a raised arm crosses the face. Attach
  arms to the sides of the body, and keep them forward, out or down; when an arm must go up, angle it away from
  the face.
- Small characters get lost on a wide page: scale them up (about 1.4x) and push the camera in rather than leaving
  them tiny.
- Props a character carries are drawn with `still()` so they do not boil with the character.

## 7. Motion

- **Smooth 24 fps for movement** (walks, camera, falling leaves, snow); **8 fps boil for characters only**.
  `BV = floor(frame/3) % 3` picks one of three variants; inside `boil(id, BV, fn)` every `shape()` reseeds from
  (character id, variant, part number), so a character re-hatches identically for a given variant no matter what
  else is on screen. Backgrounds never boil.
- **Walk cycles:** a phase `walkPhase(t, t0, hz)` with hz 1.1-1.6. Each foot swings `sin(phase)*20 px` and lifts
  `max(0, cos(phase))*14 px`, opposite feet half a cycle apart; the body bobs `abs(cos(phase))*4-6 px`.
- Pops use a back-out ease over 0.2-0.3 s. Little effect marks (shiver lines, laugh ticks, sweat drops) alternate
  on and off every 2-3 frames, like flip-book doodles.
- Reaches and knocks: two-bone IK from the shoulder to a target, then three short knocks with the door shaking
  2-3 px and small arcs on each hit.
- Camera: slow push-ins (1.0 -> 1.07, up to 1.22 for a key moment), clamped to the page edges.

## 8. Transitions

- **Page turn** for chapter or season changes: the new page is revealed right to left under a curling sheet with a
  soft shadow, centred on the cut (+-0.22 s). Sync it to a paper-flip sound. Hard cuts within a chapter.
- **Pencil-circle open and close:** the film opens from blank paper inside a growing inked circle (0.6-0.7 s, ease
  out) with a dashed guide ring beside the rim, and closes the same way onto the character in the last 0.6-1.1 s.
- Do not let the curl sweep across a close-up face; cut to a wider shot first or move the cut.

## 9. Captions

- Kalam Bold 50 px (bundled, SIL OFL), dark brown `#2b1c18`, centred near the bottom (y about 996) on a cream
  `#f7f1e1` label with a sketchy 2.6 px outline, a soft drop shadow and a strip of masking tape on the top-left
  corner. Each caption pops in over 0.2 s with a tiny random tilt.
- Proper case, one line, about 40 characters at most. Split cues at phrase breaks and write every cue so it reads
  on its own; a cue that starts mid-sentence in lowercase looks like a mistake on a label.

## 10. Light

- Warm light is the main storytelling tool on dark pages: a blurred doorway or lamp glow composited with
  `lighter`, a radial warm `screen` gradient over the character it reaches, and a 2-frame flicker.
- **Light spill on snow must be multiplied.** `screen` on near-white snow changes nothing, so a screened spill
  reads as no spill at all. Multiply an amber fan onto the snow from the door toward the character, then add the
  glow on top.
- After filling a lit doorway, re-stroke its outline so the door shape survives the glow.
- An opening door panel is drawn in front of whoever is inside until it has swung clear, then behind them; check
  the frames mid-swing so the panel never cuts across a character's legs.

## 11. Render notes

- Defaults: CPU rasteriser (`--disable-gpu --disable-accelerated-2d-canvas`). For this style the CPU was faster
  than the GPU (about 85 vs 150 ms per frame at 1080p on a desktop with a discrete GPU): thousands of tiny strokes
  favour the software path. `render.mjs --gpu` lets you compare.
- Several workers scale well on the CPU path (6 workers rendered a 65 s film, 1566 frames, in about 40 s).
- Frames as JPEG (quality 0.93), resumable; encode with x264 CRF 17, `-tune animation`, yuv420p.
- `bake()` everything that does not move; bake grain overlays and glow sprites too.
- Fonts: wait for `document.fonts.load('700 50px Kalam')` before baking or rendering, or the first captions fall
  back to a system font. Chrome needs `--allow-file-access-from-files` to load the bundled font from `file://`.

## 12. Pitfalls we hit

- Thin, stilt-like lower legs on a tall character. Fix: thicker shins and feet (section 6).
- Upward arms crossing the face on a big-headed character. Fix: arms forward, out or down (section 6).
- A doorway light spill so subtle it read as nothing on snow. Fix: multiply, not screen (section 10).
- An opening door panel crossing the character's legs mid-swing. Fix: draw order by swing progress (section 10).
- A prop strapped to a back reading as ambiguous (is it held or worn?). Fix: a visible strap with a buckle across
  the chest.
- Snow drift edges with a hard straight seam. Fix: wavy top edge (two sines) with a navy outline.
- The page curl passing over a close-up face (section 8).
- Captions continuing a sentence in lowercase (section 9).
- Boil on the background makes the whole page swim. Only characters boil.

## 13. QA additions for this style

- Contact sheet at the boil rate (three consecutive variants) for each character: the line must wiggle, the
  silhouette must not jump.
- Check every page has paper texture, grain overlay and at least one construction mark, and that no mark sits on
  top of a character.
- Check night pages: the warm light must visibly reach the character.
- Check caption labels against the bottom safe area (portrait crops lose the edges first).
