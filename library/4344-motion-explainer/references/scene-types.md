# Scene types: every field of scenes.json

`scenes.json` is the whole film as data. `node build.mjs` turns it into `index.html`. Unknown keys are ignored (so
`"_note"` fields are fine). Every scene is timed in **beats** on the grid (120 BPM, a beat is 0.5s, unless the music
sets another tempo). Local times below are seconds from the scene's downbeat.

## The top level

```json
{
  "format": "9:16",              // "9:16" (1080 x 1920) or "16:9" (1920 x 1080); node build.mjs --format 16:9 overrides it
  "length": 30,                  // the target in seconds: the build tells you how many beats to add or remove
  "fps": 30,
  "look": "poster-bold",         // poster-bold | neon-night | cream-editorial | mono-swiss | signal-dark | brand
  "useBrandAccent": false,       // true: the brand accent replaces the look's accent (not in Poster Bold)
  "brandMotion": null,           // the Brand look borrows this look's motion ("neon-night", "mono-swiss", ...)
  "brand": {
    "name": "Product", "url": "product.com", "logo": "assets/brand/logo.svg",
    "colors": { "bg": "#F4F1EA", "ink": "#111111", "accent": "#2D5BFF", "alarm": "#E5484D" },
    "font": { "display": "Space Grotesk" }     // Brand look only, after node tools/fetch-font.mjs "Space Grotesk"
  },
  "tempo": { "bpm": 120, "beat0": 0, "lock": false },   // lock: true ignores the music's beat file
  "audio": {
    "music": "assets/music/track.mp3", "musicStart": 0, "musicVolume": 0.85,
    "sfx": true, "sfxVolume": 1,
    "narration": { "voice": "af_heart", "speed": 1, "volume": 1 }   // or null
  },
  "captions": false,             // true (with narration): word-lit captions in the caption band
  "hud": null,                   // { "title": "..." }: a showreel HUD overlay (never with captions)
  "scenes": [ ... ]
}
```

(JSON has no comments: the `//` notes above are for reading only.)

## Fields every scene takes

| field | meaning |
|---|---|
| `type` | one of the types below |
| `beats` | length in beats (a default per type: the build warns when the words do not fit) |
| `in` | the transition INTO this scene: `cut`, `whip` (whip-up on 9:16, whip-left on 16:9), `whip-left`, `whip-right`, `whip-up`, `whip-down`, `push` (up), `flash`, `iris`, `truchet`, `dive`, `morph`. Default: chosen by the look and the story (transitions.md) |
| `bg` | a theme name of the look (`ink`, `cream`, `blue`, ... see looks.md) to override the scene's background |
| `kicker` | a small mono label that scramble-decodes above the content |
| `say` | the line a narrator says over this scene (narrated films) |
| `sfx` | `false` mutes this scene's sound effects |
| `push` | the camera push-in through the hold (1.025) |

## headline

Kinetic lines. Words land one per half beat (or on their spoken syllable), with the look's physics, then the whole
headline leaves by its own physics before the next cut.

| field | default | meaning |
|---|---|---|
| `lines` | required | one string per line: `["Still doing it", "the !slow! way?"]`. `*word*` = accent colour, `!word!` = problem colour |
| `strike` | false | true: a red X slashes through the headline one beat before the end, with a crash (flash, ring, rays, specks, shake); pressure hits come faster and harder until it lands. The next scene then opens with the look's "turn" transition from the X centre |
| `field` | none | a word repeated in an outline wall behind it (pressure behind a problem, ambience otherwise) |
| `tone` | auto | `"problem"` gives problem physics (slams, no bounce) without a strike |
| `mode` / `emph` | from the look | entry physics for plain / accent words: `slam`, `elastic`, `drop`, `squash`, `punch`, `rise`, `pop`, `whipL`, `whipR` |
| `exit` | from the look | `scatter`, `whip`, `drop`, `pop`, `none` (a whip or push into the next scene moves the scene instead, so no exit) |
| `exitDir` | from the look | `up`, `down`, `left`, `right` for a whip exit |
| `size` | 128 / 150 | line size in px (9:16 / 16:9); the painter shrinks the block to fit the safe area anyway |
| `grow` | 1.45 / 1.2 | how far the painter may enlarge the block to fill the safe width (9:16 / 16:9). A narrow brand font (Anton, Bebas) otherwise leaves a 9:16 headline half the width it should be. `1` turns it off. The band height still caps it |
| `step` | 0.5 | beats between words |
| `align` | center | `center` or `left` |

Keep it to 2 to 4 short lines, 8 words or fewer. Default length: `ceil(words x 0.5 + 2.5)` beats (+2 with a strike).

## type-wall

`{ "type": "type-wall", "word": "NOW" }`. The word drops letter by letter (constant fall speed, one bounce, a
chromatic split while fast), then cuts to an outline wall of the same word scrolling at speed. A hard open: frame 0
already has the word falling. 4 beats. One short word (2 to 8 letters).

## beat-cuts

`{ "type": "beat-cuts", "words": ["Plan", "Build", "Ship."], "labels": ["", "", ""], "step": 1 }`. One word per
`step` beats, each on a hard background colour cut, each entering with its own physics (slam, accel, rise, decel:
the look decides the panel colours and order). A full stop dot rides the last word on accel and decel panels
(`"dot": false` removes it). 2 to 5 words; `labels` puts a small mono label on a panel. Default length: words x step + 1.

## whip-word

`{ "type": "whip-word", "word": "NOW", "dot": true }`. One big word whips in from the side with an overshoot and a
red full stop, drifts, then whips out. If the next scene's transition is `dive` (the default after a whip-word with
a dot), the camera dives into the full stop until its colour floods the frame and the next scene opens out of that
colour. 3 beats. `drift` sets the hold drift in px/s (-30).

## title

`{ "type": "title", "lines": ["Three plans", "One app"], "kicker": "pricing" }`. A section title (1 or 2 lines,
uppercase) that slams in from 2.5x and breathes on Archivo's width axis while the line never changes width. Before a
cover transition its letters collapse into dots (`"collapse": false` stops it). `mode`: `impact` (default), `travel`
(a travelling width wave: good for a slogan), `squeeze`. 4 beats.

## burst

`{ "type": "burst", "ring": "Brand · brand.com" }`. A dot, a ring, twelve rays, the ring text orbiting, a whip spin,
then everything collapses into one dot, and the next scene pops out of it (an iris from the centre). An opener or a
chapter sting. 4 beats (the burst speeds up to fit).

## race

`{ "type": "race", "title": "Same distance. Same time.", "labels": ["the old way", "with Product"], "meta": "" }`.
Dots race A to B over the same distance and time, each on its own ease, stretching and smearing with speed. For a
"faster / smoother" idea without inventing a number. 2 to 6 labels (the eases are chosen for you, `eases` overrides
with GSAP ease names). On 9:16 it races upward. 5 beats.

## morph

`{ "type": "morph", "words": ["Idea", "Plan", "Build", "Ship"], "shapes": ["circle", "triangle", "star", "square"] }`.
One shape morphs through up to four shapes with a particle ring and echoes; one word per shape swaps under it.
Before a `morph` transition (the default next) the last shape grows past the frame and its colour becomes the next
scene's opening flood (`"fill": false` stops it). 4 beats.

## screen

The product itself: real captures in a browser window (16:9) or a phone (9:16), in a colour world (a saturated
field with a drifting dot grid and outline words in bands).

```json
{ "type": "screen", "title": "Three plans. One app.", "chip": "PRICING",
  "shots": [
    { "shot": "hero", "highlight": "cta-2", "tap": "cta-2" },
    { "shot": "three-plans-one-app", "zoom": "h2-1", "beats": 3 }
  ] }
```

| field | meaning |
|---|---|
| `shots` | in order. `shot` names a capture in `captures/shots.json` (the file name without .png). 9:16 uses the phone capture of that name, 16:9 the desktop one. `zoom` pushes the camera in on a measured target (`h1`, `h2-1`, `cta-1`, `img-1`...), a rectangle `[x, y, w, h]` or a camera `[S, cx, cy]` (CSS px of the capture); `highlight` draws a stroke round a target (or `[x, y, w, h]`) with a ray burst; `tap` (phone) or `click` (desktop: a cursor glides in and clicks) on a target (or `[x, y]`); `beats` sets the shot's length; `push: "up"` pushes the next still up instead of sideways. A different still pushes in; the same still with a new zoom pans or pushes in |
| `title` | a header in the site's words, with a chip (`chip`, or `"step": 2` for STEP 2) |
| `band` | the outline word in the colour bands (default the brand name) |
| `world` | the colour (default: the look's world colours in turn) |
| `device` | `phone` or `desktop` to override which captures a format uses; `frame`: `browser`, `phone`, `plain` |
| `img` + `base` + `targets` | use any screenshot instead of a capture: `{ "img": "assets/app.png", "base": { "w": 1440, "h": 900 }, "targets": { "save": { "x": 100, "y": 200, "w": 120, "h": 44 } } }` (CSS px of the screenshot) |

Read the capture PNG before you pick a target; the target names and rectangles are in `captures/shots.json`.
Default length: 3 beats per shot (at least 5). The highlight lands 0.4 to 0.55s into each shot, after the push.

## versus

```json
{ "type": "versus", "left": "Spreadsheets", "right": "Product",
  "rows": [ { "old": "By hand", "new": "Automatic" }, { "old": "Scattered", "new": "One place" } ] }
```

The divider draws out of a VS badge that squash-slams; the old side's header decodes in the problem colour while its
rows slide in jittering; on each beat a chip pops out of its dot in the new column and strikes out its old row; on
the win beat the old column blurs back and the chips fill with the accent. 2 to 4 rows of 1 to 3 words each side.
Default length: 3 + rows beats (longer leaves a static hold after the glint).

## stat

```json
{ "type": "stat", "value": 40, "prefix": "", "suffix": "+", "decimals": 0, "label": "integrations",
  "source": "product.com, integrations page" }
```

The number counts up (expo.out), lands with a width punch and a shockwave ring, the label types on, and a small
`SOURCE:` line appears at the foot. **`source` is required and must say where the site publishes the number.** One
figure per scene. 4 beats.

## cta

```json
{ "type": "cta", "lines": ["Start your", "*free trial.*"], "button": "Start free trial", "url": "product.com" }
```

The headline lands word by word, the button (the site's own CTA words, verbatim) pops, a cursor glides in and clicks
it on a beat (`"click": false` for no cursor), rays and a ring fire from the click, the URL types on, a ring pulses
out of the button on every beat to the end. Default length: at least 6 beats. `grow` works as in `headline`
(defaults 1.3 / 1.15).

## lockup

```json
{ "type": "lockup", "name": "Product", "tagline": "The site's own promise.", "url": "product.com", "button": null,
  "logo": "assets/brand/logo.svg" }
```

A 12-ray starburst spins in with a shockwave and confetti, shrinks into the mark slot (where the brand's own logo
takes over when `logo` or `brand.logo` is set), the name reveals right to left with its tracking tightening, the
tagline rises through a mask, a rule draws, the URL types on, an optional button pops. The end card; 6 beats.
The painter measures the rendered name: with a narrow brand font it grows the whole card (up to 1.5x in 9:16,
1.25x in 16:9) until the name fills the width, and sets a long tagline smaller so the name stays the biggest thing.

## Lengths that work (120 BPM)

| scene | beats |
|---|---|
| type-wall, title, burst, stat, morph | 4 |
| whip-word | 3 |
| headline | 4 to 7 (problem with strike 6 to 8) |
| beat-cuts | words + 1 |
| screen | 5 to 9 |
| versus | 5 to 7 |
| race | 5 |
| cta | 6 to 7 |
| lockup | 5 to 6 |
