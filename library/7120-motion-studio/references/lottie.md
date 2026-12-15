# Lottie

A Lottie file is an After Effects animation exported as JSON. In this engine it plays through the Lottie lane (lib/lottie_lane.js), which parks it on the frame seek(t) asks for. So a Lottie follows every engine rule: it is deterministic, gets sub-frame motion blur, sits on the one timeline and is logged as a real source. Recipe 19 in references/recipes.md is the tested example.

## When Lottie beats code

- **Use Lottie** for illustration and character motion that code would take hours to draw: a check that draws itself, an icon set, a hand-drawn flourish, a simple character.
- **Code wins** for everything else:
  - Type stays in the DOM: kinetic type, headlines, captions. capture.py rejects text layers.
  - UI is captured from the real product with `capture.py element`, never a LottieFiles mock-up.
  - Brand marks stay real: the logo is the kit's own file (recipe 9), never a Lottie.
  - Numbers, charts and data stay in code, where they are exact.
- A Lottie supports a moment and never leads it. Stock icons as heroes are a banned look (house-rules.md).

## Finding a file

- The source is the LottieFiles free library (record the choice in taste.md).
- Pick simple flat vector work with few colours, because every colour must map to a brand token.
- Before importing, note the page URL (for `--page`), the animator and the licence as the page states them. Read the page with WebFetch, or with the web-fetch agent where you have no WebFetch tool, or ask the user. Fetch the page as text rather than driving a browser. Free LottieFiles assets usually carry the Lottie Simple License, but log what the page says, not what is usual.
- A file the importer rejects is the wrong file. Find another one before you try to fix it (Rejections, below).
- Downloaded files live in the project's build/ only. Never copy one into the skill folder.

## Import: `capture.py lottie`

Run inside build/. Three runs, from first look to saved asset:

```
python capture.py lottie <url-or-file> --name check
python capture.py lottie <url-or-file> --name check --map auto
python capture.py lottie <url-or-file> --name check --map "#0F172A=ink,#009ACE=accent" --author "<as credited>" --licence "<as stated>"
```

| Flag | What it does |
|---|---|
| `<url-or-file>` | A local `.json` or `.lottie` file, a direct `.json` or `.lottie` URL, or a LottieFiles animation page. A page is best effort: the importer reads it for the file's lottie.host or assets*.lottiefiles.com link. |
| `--name N` | The file name under assets/lottie/ (default: from the source). |
| `--map "#hex=token,..."` | Maps every colour in the file to a token in assets/brand.json `colors`, then saves the recoloured file. |
| `--map auto` | Suggests a map and applies nothing. |
| `--page URL` | The LottieFiles page the file came from. docs/sources.md logs it as `- Page:`, and the next-run command repeats it. Pass it with every downloaded file: from a local file the log otherwise names only the file's path, and the import says so. |
| `--author A` | The animator, as the page credits them. Without it the log says "Author: unknown". |
| `--licence L` | The licence, as the page states it. Without it the log says "licence unknown: confirm before delivery", and qa.py WARNs. |
| `--allow-expressions` | Accepts expression code. The piece must then pass `qa.py determinism` with the Lottie on screen. |

What each run writes:
- **Every run** saves the original as refs/lottie/<name>.json and the colour inventory as docs/lottie_<name>.md. That original is the file after slot resolution and image embedding, not the raw download. The inventory lists each colour, how often the file uses it, a swatch, and the exact command to run next.
- **Without `--map`, or with `--map auto`,** that is all. Nothing goes in assets/ and nothing in docs/sources.md.
- **An explicit map that covers every colour** saves assets/lottie/<name>.json and appends a `### Lottie: <name> (<date>)` section to docs/sources.md: the source URL, author, licence, the saved path and each colour's token.

The importer also resolves slots (dotLottie theming), so the colours and images it inventories are the ones that draw. A `.lottie` is a zip: it takes the first animation and embeds the zip's images. When the zip holds more than one animation, the import names the one it took and how many it skipped.

### Rejections

| Rejected | Why | What to do |
|---|---|---|
| Expressions (a property with an `x` key) | Expression code can call `wiggle()` or `random()`, and the lane's light player doesn't run it | Find a version without them. Or `--allow-expressions`: those properties play their keyframes only, so read a still, and pass `qa.py determinism` with the Lottie on screen. |
| 3D layers (`ddd: 1`) | Always rejected | Find another file. |
| Text layers, fonts or glyphs | Type stays in code: Lottie fonts load on the wall clock, and randomised text animators call `Math.random` | Set the words in the DOM. |
| An external image, or one a `.lottie` doesn't hold | The lane would fetch it from a path the import never copied, or from the network | Use the `.lottie`, or a JSON with its images embedded. |
| Bodymovin files older than 4.1.9 | Their colours are stored 0-255, so recolouring would break them | Find a current export. |
| A segmented Bodymovin export (a top-level `segments`) | The player loads its parts from other files as it plays, and the import never copies them | Re-export it as one file, or find another. |
| An audio asset (the sound an audio layer plays) | The piece's sound comes from score.py, never a Lottie | Find a version without sound. |
| A colour the inventory can't read | It would ship unmapped | Find another file. |
| More than 15 MB (the download, one `.lottie` member, or the JSON once slots expand) | The importer's size cap | Find a smaller file. |

## Recolour

- A raw LottieFiles palette never ships (house-rules.md). Every colour maps to a brand token.
- Read docs/lottie_<name>.md first. It lists every colour with a swatch.
- `--map auto` suggests: the most saturated colour to `accent`, the darkest to `ink` (or `bg`), the lightest to `warm_paper` (or `white`, or `text`), and any other to the nearest brand colour that is not a service accent (`grant`, `seo`, `social`). A grey is never the accent. The suggestion is a starting point, never the answer: check each swatch, then pass the map yourself.
- An explicit map must cover every colour. An unmapped colour, a colour the file doesn't hold, an unknown token or a colour mapped twice stops the import. The original in refs/lottie/ and docs/lottie_<name>.md are still written, but nothing reaches assets/ or docs/sources.md.
- Map to the piece's own palette (its accent, ink and paper). Never borrow a service accent (`grant`, `seo`, `social`) as a generic warm colour.
- Embedded raster images keep their own colours: recolouring reaches vectors only. The import says so. Check them against the brand.
- Check every recoloured Lottie against its surface on a still. `ink` vanishes on a dark canvas.

## The lane

```js
import { lottie } from './lib/lottie_lane.js';
import { boot, el, css, SAFE, U } from './lib/stage.js';
import { cue, spring } from './lib/motion.js';
let BADGE;
boot({
  async setup({ art }) {   // async: boot() waits for it, so READY covers every Lottie
    // The parent moves, and the Lottie draws inside it. It has a position and a size, so safezone reads a real box.
    BADGE = el('div', { class: 'abs badge', 'data-key': 'badge',
      style: { left: SAFE.x + (SAFE.w - 180 * U) / 2, top: SAFE.y + SAFE.h * 0.4, width: 180 * U, height: 180 * U } }, art);
    await lottie(BADGE, 'assets/lottie/check.json', { at: cue('proof') + 0.2, w: 180 * U, h: 180 * U, hold: { before: 'hide' } });
  },
  draw(t) {   // land, then draw: the badge springs in on its cue, and the check starts 0.2 s later
    const s = spring(t - cue('proof'), 'snappy');
    css(BADGE, { visibility: t < cue('proof') ? 'hidden' : 'visible', transform: `translateY(${((1 - s) * 40 * U).toFixed(2)}px) scale(${(0.86 + 0.14 * s).toFixed(4)})` });
  },
});
```

The player loads on the first `lottie()` call, so a scene without one loads no Lottie code. Give the parent a position and a size, as here (`abs` plus left, top, width and height). Without them it is a full-width block, and `qa.py safezone` fails it. `x` and `y` need a positioned parent too.

| Option | Default | What it does |
|---|---|---|
| `at` | 0 | The second the segment starts. Take it from a cue. |
| `speed` | 1 | A multiplier on the file's own frame rate. 2 plays a 2 s file in 1 s. |
| `segment` | `[ip, op]` | `[in, out)` in the file's own frames, half-open like the file's ip/op. One pass shows `in` to `out - 1`. It must sit inside the file's frames. |
| `loop` | false | `true` repeats with a period of `out - in` frames, so a seamless loop never shows one picture twice. A number plays that many passes, then holds `after`. With `after: 'first'`, a seamless loop stops on `in`, the picture its next pass would start on, so it reads as one more step of the loop. |
| `hold` | `{ before: 'first', after: 'last' }` | An object. What shows before `at` and after the last pass: `'first'` parks on `in`, `'last'` on `out - 1`, `'hide'` hides the Lottie. Anything but an object (`hold: 'last'`) fails setup. |
| `w`, `h` | the file's own size | The box in px. The default is the file's own px, and U never scales it, so set both in U (`180 * U`) to keep the size at 16x9-4k. |
| `x`, `y` | none | Absolute px inside the parent. Either one makes the box absolute, and the other defaults to 0. Without both the box sits in the parent's flow. |
| `fit` | `'contain'` | `'contain'` letterboxes the file in its box, `'cover'` fills the box and crops. |

The frame at time t is `in + (t - at) * speed * fr`, where `fr` is the file's frame rate, not the timeline's. docs/lottie_<name>.md gives the file's size, fps, frames and length. Fractional frames are kept, so the player interpolates between keyframes.

Rules:
- `await` every `lottie()` inside setup. An un-awaited call fails `render.py check`.
- Never call `play()`, `goToAndPlay()`, `playSegments()` or `togglePause()`, never `loadAnimation()` or `autoplay: true`, and never give an element the class `lottie` or `bodymovin` (the player scans the page for those and plays them). The lane drives every frame from seek(t). `render.py check` fails a scene where any of these runs, and `qa.py lint` fails them in scene.js.
- Hide a Lottie by hiding a parent, never its own element. The lane writes the visibility of its own box on every seek, and a hidden parent still hides it.
- Move the parent, never the lane's box.
- Mount a Lottie in `art` (or a parent inside it), never in `type`. A `?plate=1` render (finalize.py's text-free background plates) hides `#type` and `#captions`, and a Lottie mounted there disappears with the words.
- To know which frame shows at t, call `frameAt(t, item.opts)`, where `item` is what `lottie()` returned (`import { frameAt }` from the lane; it is pure). Never read `anim.currentFrame`: it counts from the file's ip.
- Errors name the file: a missing file, bad JSON, a segment outside the file's frames, an image that won't decode, or a file the player can't build each fail setup.
- Embedded images are decoded before READY, so the first frame never paints a half-loaded picture.

## Springs outside, Lottie inside

- **Land, then draw.** Spring the parent like any object with mass, and let the file's own motion play inside it. A container move and a Lottie entrance never stack: start the Lottie as its container settles (cue + 0.2 s). Recipe 19 lands each tile on snappy at its cue and starts its Lottie at the cue + 0.2 s (snappy settles in about 0.21 s), with `hold: { before: 'hide' }`, so the tile lands empty and then the icon draws.
- A file with its own entrance (a scale-in, a bounce) fights the scene's springs. Either hold the container still, or cut that entrance off with `segment`.
- Fit the file to the grid with `speed` and `segment`. Recipe 19 plays its dot at `speed: 2`, in rhythm with the other two.
- `'last'` keeps the finished drawing on screen. A Lottie looping in place is not "something new on screen" in an ad.
- **In Meta ads, avoid checkbox imagery.** Meta can reject ads that show checkboxes, so a check never sits in a square box unless intake confirms against Meta's current policy that it is fine (styles.md, Native UI). Use a round badge, as recipe 19 does, or no box.
- Give the parent a `data-key` so `qa.py safezone` keeps it inside the safe rect.

### On an end card

- One Lottie at most, and it sits beside the CTA: a check or a small mark that supports the offer. Never beside the logo, and never two.
- It is one more arrival. Give it its own cue after the CTA lands, in the playbook's end-card order (in a Meta ad, the `accent` beat after `cta`), so it never lands on the same moment as the logo, headline or CTA.
- Keep `hold.after` on `'last'` (the default), so the finished drawing holds through the end card's hold (2.5 s at least, house-rules.md). Never loop it there: a moving Lottie pulls the eye off the CTA.
- Keep it inside the safe band with the CTA (formats.md: the Reels band in 9x16, the centre 1080x1080 in 4x5), with a `data-key` on its parent, and out of the logo's clear space (one bug height, house-rules.md).

## What the spike measured

A spike answered five questions before the lane was built:

| # | Question | Answer |
|---|---|---|
| S1 | Are fractional frames interpolated? | Yes. Frames 10.25, 10.5 and 10.75 of a 512 px dot sit strictly between frames 10 and 11 (mean pixel difference to frame 10: 0.0066, 0.0114, 0.0180, then 0.0235 at frame 11). So a Lottie gets the same sub-frame motion blur as code. |
| S2 | Is it deterministic? | Yes. Each of six sample times rendered identical pixels in forward, reverse, cold-load and shuffled seek orders, for one dot and for a trio. `qa.py determinism` passes, and after 1 s idle nothing moved. |
| S3 | Does a cold first seek need a workaround? | No. The cold frame equals the warm frame in every mode. |
| S4 | Which build? | lottie-web 5.13.0 `lottie_light.min.js` (MIT), vendored in lib/vendor/lottie/: the SVG renderer, with no expression engine. |
| S5 | What does it cost? | Almost nothing. Parking every animation costs about 0.05 ms a seek for one Lottie and 0.1 ms for eight. |

| Scene | Parking all animations (ms) | Seek (ms) | Seek + shot (ms) | Engine frame, 8 sub-frames (ms) |
|---|---|---|---|---|
| No Lottie, static | n/a | 2.5 | 30.7 | 67 |
| No Lottie, 512 px CSS disc scaling | n/a | 2.4-2.7 | 30.6-30.7 | 371-383 |
| 1 dot, 512 px | 0.05 | 2.4-2.9 | 30.4-30.6 | 368-382 |
| 8 dots, 512 px | 0.10 | 2.6-2.9 | 30.4-30.7 | 368-376 |
| 8 mixed icons, 360 px | 0.13 | 2.7-3.0 | 30.3-30.7 | 381-382 |

A moving Lottie frame costs the same as any moving frame. The static row is cheap because the engine skips sub-frames on a frame that doesn't change; the jump to about 370 ms is that, not Lottie.

## Limits

- No expressions by default. With `--allow-expressions`, the light player plays those properties' keyframes and ignores the code, so the file can look different from its LottieFiles preview.
- No 3D layers, ever.
- No text layers or fonts. Type stays in code.
- Images must be embedded, and they keep their own colours.
- Layer effects (drop shadows, blurs, glows), merge paths and layer styles don't draw. The light player has no SVG effects, and lottie-web never draws merge paths or layer styles. The import counts them and prints one note, for example "ignored by the light player: 2 effects (Drop Shadow, Gaussian Blur), 1 merge path: read a still before you use it", and writes the same line into docs/lottie_<name>.md. Read a still before you use the file, or find another one.
- Sub-frame blur works because fractional frames interpolate (S1). It needs nothing extra: the engine's sub-frames blur a Lottie like the rest of the frame.

## QA it gets

- **`render.py check`** fails a scene where a Lottie plays on the wall clock, where an animation was registered outside `lottie()` or by the class scan, where a `lottie()` call was not awaited, or where the lane hits an error.
- **`qa.py lint`** (and `qa.py all`):
  - scene.js: `loadAnimation`, `autoplay: true`, `play()` and the other wall-clock player calls, and the classes `lottie` and `bodymovin` FAIL.
  - Each format, sampled every 1 s: a Lottie found playing after the seek FAILs.
  - The `lint lottie` row WARNs for a file in assets/lottie/ that docs/sources.md doesn't name, or whose newest section there says "licence unknown". With no Lottie files it SKIPs.
- **Licence unknown is a blocker to resolve before delivery, never a note to ship with.** A WARN doesn't fail the exit code, so it is on you. Check the page; if it states no licence, ask the user or pick another file. To clear it, re-run the import with `--licence` (it appends a newer section, and the newest one counts), or fix the licence line in the newest capture section. A row in the Assets table alone doesn't clear it: the capture log sits below the table, so its section is the newer one. List the Lottie in the Assets table as well, like every asset.
- **`qa.py determinism`** must pass with the Lottie on screen when the file came in with `--allow-expressions`. Pass `--t` times inside its window.
