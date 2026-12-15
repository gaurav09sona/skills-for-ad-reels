# Style: type, colour, worlds, sound

## Type system (three voices, never more)

| Voice | `font` | Used for | Size at 1920 wide | Motion |
|---|---|---|---|---|
| quiet | `'thin'` (default) | filler words: "You didn't film", "per frame." | 60 to 90 | each word blurs up softly at its spoken time |
| loud | `'key'` | the one keyword of the sentence: "NO CAMERA.", "DIRECT IT." | 170 to 280 | letters punch up one by one with overshoot |
| machine | `'mono'` | code, terminals, system text | 40 to 60 | types on with a cursor |

- Loud words are ALL CAPS in Anton, which ships in `assets/fonts/` (SIL Open Font License, licence
  file beside it) and is loaded at the top of `film.js`. Impact is the fallback if the file is missing.
- Tilt loud words 2 to 3 degrees, alternating direction, and move them around the frame: bottom
  left, top right, bottom centre. The eye should travel.
- A negated idea gets a strike-through in the accent colour (`strike: time`), then leaves.
- Quiet words sit near the loud word they belong to, never in a separate corner.
- At most about 6 words on screen at once. Reading time: 0.3 s per word plus 0.5 s.
- White or warm off-white (`#f6efe6`) text. Colour only on the keyword.
- Use `row(film, base, items)` to put words on one line with each word on its own spoken time.
  Use `widthOf(film, caption)` to place a word right after another.

## Colour

- One accent for the whole film (the template uses coral `#ff5a4d`). Pick it from the brand or the
  reference.
- Worlds alternate in value: dark warm room, dark cool screen, full accent colour, light paper.
  The payoff line usually lands on a full-accent background.
- Keep the vignette (0.35 to 0.45) and grain (0.04 to 0.06). They glue 2D and 3D together.

## Worlds that work

- **Desk at night** (3D): desk, laptop, monitor, bookshelf, warm cone of light, shallow depth of
  field. Good opening world: real, calm, with screens to dive into.
- **Inside the screen** (2D): dark gradient, large typed code or a terminal window, a highlight bar
  on the line being talked about.
- **Colour field** (2D + one 3D object): flat accent gradient, one object assembling from blocks,
  one huge line of type. Good for the payoff.
- **Board of evidence** (2D cards): many small cards (comments, screenshots, thumbnails) at slight
  angles with shadows; the camera drifts across; one card is circled or stamped.
- **Grid wall**: hundreds of thumbnails shrinking behind one centred object, with a counter rolling up.
- **Object on black** under a spotlight, slowly turning: for the product or the "thing itself".

Build 3D with `kit` for the clean studio-render look: `kit.rbox` and `kit.slab` (everything
bevelled), `kit.phone`, `kit.router`, `kit.cable` + `kit.pulses`, `kit.swarm`, `kit.serverAisle`,
`kit.terrain`, `kit.rock`, `kit.cyclorama`, lit with `kit.studioLight` on
`new Stage({ env: 0.85, ao: true, dof: {...} })`. The older block props (`box`, `voxels`, `device`,
`bookshelf`) are for deliberately stylised scenes only. Model new props the same way: rounded
primitives, physical materials, 24+ segments on anything round.

Light and dark worlds need different settings. Light studio: `env` 0.8+, `ao`, exposure about 0.9,
no bloom, dark ink captions with `shadow: false`. Dark world: `env` 0.2 to 0.3, `bloom` 0.5 to 0.8
with `bloomThreshold` 0.55 to 0.7, emissive `kit.glow` details, exposure 1.1 to 1.7 (dark scenes
render murkier than you expect: check a still and raise it).

## Screens run software

Never put a still picture on a screen. `apps.timeline` (video editor: moving sliders, keyframe
graph with a travelling dot, sweeping playhead, a clip being nudged, a clicking cursor) and
`apps.ide` (code editor: file tree, tabs, typing code, streaming terminal log, progress bar and
preview that follow the real frame number, filmstrip that fills) draw into any rectangle from
time alone. Use them on 3D devices, as full-frame scenes, and on picture-in-picture cards. Write a
new app in the same style when the story needs a different one (chat, dashboard, browser, phone).
`apps.cursor` gives any mock-up a living pointer.

Atmosphere: `ui.dust(g, W, H, t, {...})` over a lit 3D scene or a flat colour keeps held shots alive.

## Camera

- Every scene has a camera path with at least two keys. Slow push (2 to 5 percent over the scene)
  is the default.
- Add handheld life: `camera.position.x += drift(t, 1, 0.6) * 0.012`.
- Focus follows the subject: `stage.focus = camera.position.distanceTo(look)`.
- The last key before a cut accelerates (`ease: 'inCubic'`); the first move after a cut decelerates.

## Sound

Cue names (files in `assets/sfx/`, synthesised by `tools/sfx.py`, replace with better samples of
the same name at any time): `whoosh`, `whoosh_in`, `swish`, `impact`, `sub`, `tick`, `pop`, `riser`.

- Keyword lands: `sfx: 'impact'`, gain 0.45 to 0.6.
- Small accent word or card: `sfx: 'pop'`.
- Strike-through: `swish` is added automatically.
- Final line: `sfx: 'sub'`.
- Sources without a library: in `sfxmap.json` a cue can be `"earshot": "<design id>"` (rendered in
  code, offline, MIT; `earshot make "words" -o t.wav` shows the pick) or `"openverse": "<words>"`
  (first CC0 recording, credit in `assets/sfx/CREDITS.md`). The user's own library uses `"file"`
  and `--lib`. Anything sent to other people (a partner pack, an example project) uses only
  earshot or CC0 sounds: library licences cover only the buyer.
- A folder of the user's own sounds: write `sfxmap.json` (cue name -> file, see
  `template/sfxmap.json`) and run `python tools/sfxlib.py "<folder>" sfxmap.json`. It keeps the
  first sound of each file and shifts whooshes so their peak sits 0.45 s in, which is where a
  transition's swap lands. Long files become beds (`"bed": true`), `"out": "assets/music.wav"` for
  the music layer. For religious or quiet subjects use a drone as the bed and soft, deep hits.
- Library sounds: any `assets/sfx/<cue name>.wav` or `.mp3` replaces the synthesised one. If an
  Epidemic Sound connector is available, search it (`SearchSoundEffects`, filter by duration) and
  download with `DownloadSoundEffect`; a FORBIDDEN error means the account has no download rights,
  so say so and keep the synthesised kit. Never use the low-quality preview URLs as a substitute.
- Music: drop `assets/music.mp3`; it is mixed low under the voice. Without music the film still
  works but feels drier; tell the user.
- The mix is normalised to -14 LUFS automatically.

## Recipes seen in the references

- **"Nobody X this. No A. No B. No C."**: quiet words scatter in, then three loud negations in
  different corners, each struck out as the next lands.
- **Screen within screen**: the monitor in shot shows the next scene; push in until it is the scene.
- **Typed code becomes the object**: code types, then the thing it describes assembles from blocks.
- **Comment wall then stamp**: cards pile up asking the same question, a big stamped card answers.
- **Counter while the wall grows**: a number rolls up as the background fills with thumbnails.
- **Frames of itself**: cards showing real frames of this same film (`film.still`) pop out of the
  code or the timeline when the script says "frame", "video" or "this". Cheap and very convincing.
- **Label then word**: a tiny mono label ("01 / SCRIPT") top left, the content in the centre, for
  list sections; each item slides in from the same side.
