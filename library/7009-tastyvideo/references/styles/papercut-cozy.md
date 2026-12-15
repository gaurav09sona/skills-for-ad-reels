# Papercut Cozy style (optional)

An optional render style: classic picture-book **cut-paper collage**, drawn in plain Canvas 2D with no images, no
libraries and no system fonts. Everything is a torn paper polygon with a thin white fibre fringe and a soft
drop shadow. Fills are textured. There are no outlines, and motion is stepped and boiling like stop-motion.
Everything else in tastyvideo still applies (treatment, stills gate, sound, QA). Pick it for cozy, warm,
picture-book stories, kids' explainers, scrapbook and "handmade" looks.

Trigger words: papercut cozy, cut paper, torn paper, collage, scrapbook, picture book.

Starter (our own work, Oct 2026; the style was studied from a reference video for look only, never its
characters, story or text):
- Self-contained starter: [../../templates/papercut-cozy/](../../templates/papercut-cozy/) (`collage.js` kit + `chars.js`
  + example `scene.js` + `page.html` + render scripts + `sound.py`; the full source of a 39.3 s six-scene example
  film is in `examples/example-papercut/`).

## Examples

Stills from a short film made in this style, using the approach in this guide and `templates/papercut-cozy/`.

![Summer meadow](examples/papercut-cozy-01.jpg)
*Summer meadow: torn-paper sky and hills, textured fills, white fibre edges.*

![Snowy night](examples/papercut-cozy-02.jpg)
*Snowy night: dark streaked paper sky, a glowing doorway cut into a snow mound.*

![Warm interior](examples/papercut-cozy-03.jpg)
*Warm interior: wood-grain paper walls, round window, rug and candle props.*

![Contact sheet](examples/papercut-cozy-contact.jpg)
*Contact sheet: eight stills across seasons in the same cut-paper kit.*

## 1. Torn paper: `tornShape(pts, fill, o)`

- Build every shape as a polygon (`ellPts`, `rectPts`, `blobPts`, `cloudPts`, `ribbon(polyline,w,taper)`). To tear
  it, `tear()` densifies the polygon to about 3 px steps and pushes each point along its normal with 2-octave value
  noise (amp about 2 px).
- Each shape is drawn in three passes:
  1. **Shadow:** the outer path filled with `shadowBlur` 9, offset (3,5), `rgba(40,20,50,.32)`. Use smaller values
     for small parts, for example `shBlur:3, shY:2`.
  2. **Fringe:** the outer path (torn separately, offset out by `fw` about 2.6 px) filled off-white `#fbf6ea`, plus
     fibre specks along the edge.
  3. **Fill:** the inner torn path filled with a texture. The fringe shows only where the two tears differ, which is
     what makes it look ragged instead of like a stroke.
- **No black outlines, ever.** Separation comes from the fringe, the shadow and value contrast. Line work is only
  crayon or marker detail (eyes, mouths, whiskers, window bars, doodles).
- Small parts get a smaller `amp` and `fw` (1 to 1.6). Big backgrounds get `amp:3`. Backgrounds that fill the
  frame use `paperBG` or `texFill`, which have no fringe.

## 2. Textured fills: `texFill(pts, fill, tex, seed, o)`

- `brush`: rotated translucent ellipse streaks, lighter and darker than the fill, at a slight angle. This is the
  default, and it reads as dry-brushed gouache paper.
- `wash`: brush streaks plus radial watercolour blooms. Use it for skies, glows, liquids and windows.
- `speckle`: crayon/paper speckle for small parts (petals, flags, stars, sugar).
- `knit`: tiny loops for scarves and sleeves.
- `o.lines`: notebook ruling (`{col,w,top,gap,margin}`). `o.scribble` or `scribbleText()`: faint handwriting rows,
  used as a texture on title cards and wallpaper.
- Finish every frame with `grain(1)`, a static paper-grain overlay that shifts a few pixels with the boil.

## 3. Palette (`PAL`, warm and saturated, flat light)

| Name | Hex | Use |
|---|---|---|
| indigo | `#2c2a6b` | night and dusk skies, title-card backgrounds |
| indigo2 | `#3b3a86` | windows at night, stripes |
| teal | `#2f7f86` | roofs, horizon glow |
| teal2 | `#3e9a96` | doors, teapots, cards |
| gold | `#f4c64a` | lit windows, tables, stars, title lettering |
| coral | `#e8735e` | walls, warm backgrounds, red lettering |
| pink | `#f2a7b5` | curtains, cheeks, cards, flowers |
| lilac | `#b9a6e3` | cards, saucers, clouds (`#6d6aa8` on dark skies) |
| green | `#6fb07a` | plants, snail |
| cream | `#f7efdc` | paper, signs, steam, window bars |
| ink | `#3a2a3e` / `#2b2a5e` | eyes, mouths, marker text (never pure black) |
| bear fur | `#b0703f` / light `#d9a26e` / snout `#f0d2a8` / scarf `#e8a93a` | the bear |

Light is flat: no gradients on objects. The only glows are soft radial lamp halos and broken yellow strips of
reflected light on wet streets.

## 4. Characters (`chars.js`)

- Stubby and big-headed: the head is about 45% of the height and the body a lumpy blob, with tiny feet. Mitten hands
  are plain ellipses at the end of a tapered arm quad, with no fingers. Paws get two short crayon lines only when
  gripping.
- Face (`face()`): **dot eyes** with a tiny white highlight, a **curved crayon mouth** (`smile`, `open`, `o`), a small
  dark nose on a cream snout patch, and **pink oval cheeks** (soft radial blush). Closed eyes are `^ ^` arcs for
  blinks and contentment.
- Features are wobbly crayon strokes, slightly different every boil frame. Keep them simple: whiskers are three
  lines, a duck's tuft is four strokes.
- Build parts in the order back-to-front: feet, body, belly patch, arms, ears, head, face, then accessories (the
  scarf goes over the neck *after* the head). Return anchor points (`{head}`) so props can attach.
- Make characters ORIGINAL; borrowing a reference's cast is not allowed.

## 5. Hand-lettering (`hand(text,x,y,size,col,o)`)

- This is a single-stroke marker font made of polylines and arcs in glyph units (x-height 1, baseline 0), smoothed
  with Catmull-Rom. Each letter gets baseline, rotation and scale jitter, and each stroke gets a wobble plus a light
  streak, like a marker running dry.
- Glyphs: `a-i k-p r-y`, plus `f g v x ? ! '` and space. There is **no comma, digits, `j`, `q`, `z` or capitals**.
  Add a glyph to `G` before you write a line that needs one, or reword the line (we wrote "open every rainy day"
  instead of using a comma).
- Text sizes: titles 60-84, labels 30-40, footers 24-28. Use `fitHand()` or `measureHand()` to make a label fit its
  card. Put labels on cream torn strips with tape.
- `o.prog` (0-1) draws the first part of the strokes, partly drawing the current one. That is the write-on effect.

## 6. Motion (from the example film)

- **Stepped at 10 fps, delivered at 30 fps.** `page.html` computes frame `i` at `T=i/10`, and every unique frame is
  written to ffmpeg **3 times** (exact "on 3s"). Never use an `fps=30` filter: it drops the last frame of each
  segment, and the drift adds up (we lost 0.33 s of sync before the fix).
- **3-variant boil:** `BOIL=i%3` re-seeds the tear noise (`seed+BOIL*1013`), the crayon wobble and the grain offset
  on every stepped frame. Fill textures stay put. The boil is subtle (about 2 px edges) and that is right.
- **Pop with overshoot:** `P(t,t0,ax,ay,fn,{d:.3})` uses back-out easing (c=2), which peaks around 110%. Anchor it at
  the object's base or feet. `bounce:1` adds a damped squash and stretch (16%) for characters. `rot` spins an
  object in (cards, stars, the menu page). Stagger groups by 0.07-0.2 s.
- **Hard cuts only** between scenes, with a soft paper swoosh on the cut. Inside a scene, things pop or write on;
  they never fade.
- **Write-on:** `hand(...,{prog:WR(t,t0,t1)})` takes about 0.08 s per stroke (an 8-letter line takes about 0.7 s).
  Doodles use `strokesProg()` in the same rhythm as the text.
- **Loops:** rain falls (`rainDrops(...,t)`, speed by drop size, wrapped in a band), bunting sways, clouds drift,
  puddle rings grow and fade, and characters blink (0.2 s) and bob ±3 px.
- **Budget:** 5-7 s per scene. Every scene is designed as a still first, and the animation must settle to that
  still (`draw(99)` is the still).

## 7. Sound recipe (`sound.py`)

- **Music:** a kalimba melody (sine plus a weak 2nd harmonic and a short inharmonic 5.4x partial, two voices
  detuned about 4 cents, 8 ms attack, 1 s decay) over a soft detuned triangle-ish pad (0.9 s attack, low-passed at
  1.8 kHz). There are low kalimba roots on beats 1 and 3, the progression follows I-vi-IV-V, and it ends on a held
  tonic with a rolled music-box arpeggio. Add a music-box octave in the last scene for sparkle.
- **Foley timed from the animation:** `P()`/`WR()`/`REG()` record events, `node events.mjs` exports them, and
  `sound.py` places them:
  - pops: a pitch-dropping sine bloop plus a 12 ms noise tick (`bigpop` is lower, for characters);
  - swooshes: band-passed noise sweeping from low to high (cards, pages, cuts);
  - marker scratch: 2-7 kHz noise gated in about 9 bursts a second, for every write-on;
  - tape crackle, a two-burst sign flip, and a pouring trickle with bubbles;
  - twinkle chimes: music-box notes.
- **Rain bed:** filtered noise plus droplet ticks, with the level set per shot (`REG('rain',0,{v})`): outdoors 1.0,
  indoors 0.3-0.5, dry 0. When the rain stops, ramp it down over about 1 s.
- Generated-IR reverb on everything (music 0.32 wet, foley 0.14). Master to -14 LUFS with a limiter at -1.5 dBTP.
  An early score was rejected as "synthetic": soft attacks, detune and reverb fixed that. Never use hard sine beeps.

## 8. Lessons learned (example film weak spots and their fixes)

- **No empty gap at the opening.** The first 0.5 s showed a hole in the middle of the town before the shop popped
  in. Frame 0 must already be a complete picture: pop *extra* things onto it, or pop the hero within 0.1-0.2 s.
- **Smaller steam steps.** Steam with `T=t` moved in big jumps at 10 fps and read as jitter. Feed the steam phase a
  slower clock (`t*.5` to `t*.6`) and keep the wave amplitude small. The same goes for any motion where one step is
  more than about 15 px.
- **Thinner star chimes.** Thirty chimes in 2.5 s was busy. Let only every 2nd or 3rd star make a sound
  (`snd:null` on the others); `sound.py --chime-gap .18` enforces a minimum gap.
- **No characters hidden behind tables.** In the cozy interior, duck, bear and cat sank to the shoulders behind the
  table and cups covered their faces. Keep the table edge below the chest, overlap characters with each other
  rather than with furniture, and give one of them a paw on a mug.
- **A more natural wave.** The bear's arm swung up from behind the head and the wave marks flipped side to side. Raise
  the arm out to the side (`arms.r ≈ [95,-95]`), swing the paw ±18 at about 1.6 Hz, start waving after the
  character lands, and draw the wave marks on the outer side only.
- **Small things:**
  - Don't let the reflected-light strips stack evenly, or they read as steps. Randomise width and offset.
  - Keep crops inside their cards (the snail umbrella crossed into the next card).
  - Measure the text before choosing the sign or card size.
  - A thin pour stream reads weakly: use a 20 px ribbon.
- **Read caches by path.** Always render each review iteration to a new filename.

## 9. Pipeline checklist

1. Six still frames with the real code (`render-still.mjs`), three critique rounds each at full size next to the
   reference, then a contact sheet. Stop for approval.
2. Animate each scene as `draw(t)`, then check stepped frames (`--frames`) at full size.
3. Run `events.mjs`, then `sound.py`, then check the levels (-14 LUFS, TP ≤ -1.5) and the spectrogram.
4. Full render on a fast machine (`render-par.mjs`, in the background, poll `RENDER_DONE.txt`). Check that the frame count
   equals unique frames × 3, look for black or frozen frames, and compare frames from every scene with the stills,
   plus the first and last frames.
