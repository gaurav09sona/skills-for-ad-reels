# Visual recipes proven in production (October 9 and 10, 2026)

Each recipe was built by a HyperFrames subagent, checked on still frames and rendered to MP4 in a 100 s ad. When a previous project already contains the recipe (`compositions/frames/`), use it as a starting point and rename the prefixes.

## 1. Fake-3D map

Requested in production: in the reference ad, "the map with the countries looked 3D". The flat map from v1 was rejected.

- **Data**: `scripts/carte_svg.py` produces a 1920 x 1080 SVG (Natural Earth 50m, public domain), one `<path>` per country (`id="pays-ghana"`…, "pays" meaning country), a class for the subregion, and optionally the position of a city (`--ville NAME LON LAT`, pixel coordinates written into the SVG). No data is loaded at render time.
- **Stage**: container with `perspective: 1500px`, map with `transform-style: preserve-3d`, `rotateX` 45 to 63° and `rotateZ` -3 to -17°, slowly straightening up; a fading grid floor for the vanishing lines.
- **Thickness**: under the top face, a stack of 10 to 18 copies of the outline (defined once, reused via `<use>`), offset in depth, getting darker and darker; a visible edge along the coastlines.
- **Lighting**: gradient on the top faces (from the northwest), light rims along the borders, soft drop shadow (5 transparent copies).
- **Highlighted country**: its own stack (16 to 26 copies); it rises by 20 to 40 px, its edge lengthens and takes on the accent color, its top face fades to the accent, halo, ground shadow that spreads out.
- **3D pins**: stem (cylinder), glowing head with a pulsing halo (fixed number of cycles), elliptical contact ring, smoked-glass label (`backdrop-filter`, accent rule), always facing the camera.
- **Arcs**: in the air between the pin heads, with their trace on the ground, drawn on progressively (length computed, not measured in the DOM).
- **Camera**: a single GSAP clock that recomputes all of the 3D from the time value (accurate frame-by-frame rendering, even out of order).
- **Cost**: about 80 3D layers; slower to render than a flat shot, but acceptable.
- **Rule**: no country rises and no pin lands on a country the user has not confirmed.

## 2. Step timeline shared across several shots

For a story told in steps (study → delivery) split across several shots.
- Centered band, y = 70 px, width 1500 px, 7 evenly spaced steps (x = 210 to 1710, 250 px apart), 22 px dots, Inter 600 22 px labels, 2 px rules.
- States: upcoming (dot and rule in white at 25%, text #6F86A8), active (gold accent with a halo), done (blue #0090D0 with a check mark, text #A9BCDB); the rule leading to a done or active step turns blue.
- Give the exact same spec to every agent: that is what keeps the timeline identical from one shot to the next. Check it on the contact sheet at the cuts.

## 3. Quick photo cards (illustrations)

- Real photos from the source in `assets/`, shown as types of venues or jobs, never as a specific client's installation.
- Rounded card (16 px radius, 1 px white rule at 20%), slow continuous zoom (scale 1 → 1.1), smoked-glass step label.
- A new image roughly every 2 s, entering with a horizontal blur.
- When a UI slides in front, fade out the photo labels (otherwise `check` reports an overlap).

## 4. Animated interfaces

- Measurement: a curve that draws itself, a playhead, the value shown only on arrival ("RT60 measured: 2.0 s"), never any made-up intermediate values.
- Block diagram: chains of blocks linked by arrows, drawn one chain at a time.
- Quote: line items dropping in one by one, amounts masked as "•••" followed by the currency.
- Equalizer: points sliding toward the reference line, a curve that flattens out.
- Gauge: a bar that rises and crosses a sourced marker ("0.60" = the STI threshold cited by the website).
- File: a binder that opens, check marks, a "Delivered to client" stamp that slams down with ripples and a slight bounce.

## 5. Figures and counters

- Rolling counter (01 → 13): stacked digit pairs, flipped with `tl.set` at the moments when the rounded value changes (`onUpdate` callbacks are ignored when rendering by `seek`).
- A giant figure that arrives with a horizontal blur then snaps into focus (animated `feGaussianBlur` SVG filter), confetti with a fixed seed (mulberry32, never `Math.random`).
- "3 weeks" flipping to "3 days": vertical blur, figure in the accent color, bar shrunk by the same ratio.

## 6. Slam words (a problem in 4 beats)

- One giant word per beat (Montserrat 800), the background changes with each word, an object in front of the word shows the failure (feedback as a red zigzag, a screen shutting off in a wave, crossed-out language badges, REC turning into "SIGNAL LOST"), then everything converges into dots toward a white point and the resolution line.

## 7. 3D card carousel around the logo

- Horizontal ring of 8 cards in `preserve-3d`, logo in the center always facing the camera, slow rotation that eases into a symmetrical pose, depth-based shading.
- Double-sided cards with identical faces so they stay readable at the back: back face marked `data-layout-ignore` (otherwise a false overlap at `check`).

## 8. Numbered features "0N / 08"

- Fixed anchor on the left (accent-colored number rolling on springs, title, subtitle, segment bar), a tilted white card on the right whose scale, tilt and corner radius change with each item, mockups crossfading; real screenshots of the software when they exist.

## 9. End screen

- Rays rotating very slowly from the center, logo, rule, tagline word by word (one word in the accent color), an address pill that appears when the voice says it, a glint that sweeps across it once, contact details; the last second is held still.

## 10. Watermarks and ghost words

- Large watermark words behind a card: `data-layout-ignore` and `aria-hidden="true"` (otherwise `check` flags them as unreadable).
