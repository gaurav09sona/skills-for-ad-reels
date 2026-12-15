# Story films (9:16, 30-60 s) with this kit

Use this file for a film with characters that act, several places, camera moves, cuts, subtitles and sound. It works with any coding agent (Claude Code, Codex, Cursor or another). It only needs files, a terminal, Node and ffmpeg.

The kit already holds the cast, the places, the camera and the cuts. You write a **shot list** and nothing else.

## Steps

1. **Write the story in 5 beats** before you write any code: hook (0-2 s: an action already under way that states the premise), build, turn, emotional payoff, ending beat. Keep one hero and one through-line. Every beat must cause the next one.
2. **Write the shot list** as a plain table: one row per shot, 1-2.5 s each (a new picture every 2 s at most), 30-60 s in total. Each row names:
   - the **place** and time of day
   - **who** is in the shot and **what they do** (an act)
   - the **emotion** on their face
   - the **shot size**
   - the **camera move**
   - the **cut** into the shot
   - the **words** said in that shot
3. **Check every row** and fix any row that fails:
   - it names a place, an action, an emotion, a size and a move
   - no two shots in a row share the same place and size
   - `wide`, `mws` or `ots` shots fill at least 70% of the film
   - `close` + `ecu` shots fill at most 20% of the film, as 1-2 s beats, never two in a row
   - the film uses at least 4 places
4. **Build it:** copy `templates/story.html` to `index.html` and `templates/story-v.js` to `film.js`. Replace the `SHOTS` array in `film.js` with your shot list, one object per row. The props at the top of `film.js` (`kite()`, `paperRoll()`) are examples: draw your own the same way with `shape()`, `poly()`, `ell()`, `rect()` and `blob()` in the kit inks (`STYLE.md` Palette). Set `data-duration` in `index.html` to the sum of the shot lengths.
5. **Look before you render:** `node tools/layout-check.mjs .` prints every framing, edge and label problem with its time. Fix each one by moving actors inward or changing the size.
6. **Voice and subtitles (optional):** record or generate the narration as `audio/voice.wav` (the shared `RENDER.md`, section 4, covers Kokoro and ElevenLabs). Get the word times with `npx hyperframes transcribe audio/voice.wav --json > words.json`, or download the alignment JSON from ElevenLabs. Then run `node tools/timings.mjs words.json > audio/timings.js`. The subtitles then follow the voice word by word, with the spoken word in red. Without a timings file, each shot's `sub` is spread over that shot.
7. **Sound:** list one cue per visible event (cut, burst, fall, hug) in `cues.json` and build it with `node ../../tools/sfx.mjs cues.json audio/sfx.wav --length <DUR>`. Mix voice + music + SFX as in `RENDER.md` section 4, then paste this line inside `#root` in `index.html` (set `data-duration` to your length):
   `<audio id="mix" class="clip" data-start="0" data-duration="35" data-track-index="0" src="audio/mix.wav" data-volume="1"></audio>`
   Music: CC0 only (the demo uses Komiku, "Together we are stronger", CC0).
8. **Render:** run `bash tools/render.sh`. It renders and runs `tools/vcheck.sh`, and the film becomes `out.mp4` only when every check passes. Make a contact sheet with `ffmpeg -i out.mp4 -vf fps=1,scale=180:320,tile=9x4 -frames:v 1 sheet.jpg` and look at it. Check that every face is whole, that the place shows around the cast, and that the subtitles are readable.

## One shot

```js
{ d: 2, place: 'park', tod: 'dusk', size: 'wide', move: 'truck', cut: 'whip', sub: 'At sunset they ran.',
  cast: [{ who: 'man', x: [180, 420], ease: 'lin', act: 'run', emo: 'happy' },
         { who: 'kid', x: [380, 640], ease: 'lin', acts: [[0, 'run'], [1.2, 'cheer']], emos: [[0, 'happy'], [1.2, 'laughing']] }],
  fx: (t, lt, A) => kite(A[1].x + 160, A[1].y - 800, 10, 1) }
```

World units: the set is 1080 x 1920, the ground is the place's `g` (about 1560-1600), and actors stand at x 150-930. Times inside a shot (`acts`, `emos`, `span`) count from the start of that shot.

## Cast (`characters/cast.js`)

The cast is drawn like inked pop-comic figures: heavy black outlines (9-10 px on body and head), big heads (1.4x for adults, 1.9x for the child), chunky mitten fists, a halftone shade on the back of the head and body, and broad acting shapes.

| Who | Design (fixed: never restyle) | Height at s 1 |
|---|---|---|
| `kid` | Mia, about 8: yellow tee with a magenta heart badge, red dress, black pigtails with pink bows | ~210 |
| `woman` | Rosa: green top, blue trousers, orange bob, gold earring | ~276 |
| `man` | Sam: cyan shirt, navy trousers, brown hair, stubble, wide shoulders | ~293 |
| `elder` | Grandpa Jo: purple cardigan, grey trousers, white side hair, moustache, round glasses, slight stoop | ~271 |
| `hero()` / `robot()` | the courier and the brute from `STYLE.md` (still there for action films) | 278 / 380 |

The story engine draws every actor at `s` 2.3. A shot of a child alone uses `s: 3`, so she carries the frame at the same shot size.

| Acting (`act`, or `acts: [[t, act], ...]`) | What it does |
|---|---|
| `idle` | breathing, blinks, slight weight shift (every act breathes and blinks) |
| `walk`, `run` | legs follow the distance moved (no sliding feet), arms swing opposite, body bobs; `run` leans in |
| `sit` | sits at hip height 50 (`seat: true` draws a crate) |
| `fall` | stumbles from `at` (the act's start), lands on hands and knees with a bounce |
| `kneel` | kneels upright with hands to the face, sobbing |
| `getup` | from knees to standing, with overshoot |
| `talk` | mouth shapes A/E/O/M, hand beats, nods (`talk: true` adds the mouth to any act) |
| `point` | arm points ahead (`up: true` points at the sky), eased with overshoot |
| `wave`, `cheer` | `cheer` adds jumps |
| `hug` | both arms wrap forward; put two actors 130-160 apart, facing each other |
| `hold` | `hold: i` on an actor aims its hand at actor i's hand (2-bone IK); `arm: 'back'` uses the back arm |
| `cry`, `laugh`, `scared`, `angry`, `think`, `carry`, `reach` | `cry`: hands to face, sobs. `laugh`: leans back, bounces. `scared`: cowers, shivers. `angry`: fists, stamps. `think`: hand at chin. `carry`: arms out front. `reach`: arm high |
| `prop: () => {...}` | draws a prop in the front hand (`propHand: 'back'`) |

Changing act blends over 0.28 s. The arms follow 0.05 s late and the head 0.09 s late, both overshooting, so moves have overlap and follow-through.

| Faces (`emo`, or `emos: [[t, emo], ...]`) | |
|---|---|
| `neutral`, `happy` | `happy` adds pink cheeks |
| `sad` | head drops, tears run and drops fall, sobbing shoulders |
| `angry` | slanted brows, gritted teeth, red cheeks |
| `surprised` | big eyes, raised brows, O mouth |
| `scared` | small pupils, wavy mouth, sweat drop |
| `laughing` | eyes shut, open mouth that bounces |

## Places (`sets/places.js`)

Every place has 3 or more depth layers that move at their own speed when the camera moves (parallax), and a near layer drawn over the cast. Set the light with `tod: 'day' | 'dusk' | 'night'`. At night the lamps light up, the windows glow, and the actors get a warm halftone rim.

| Place | Layers | Options (`set: {...}`) |
|---|---|---|
| `home` | wall + window to the sky of the hour + frames + clock · shelf, sofa, floor lamp · floor, rug, table · near: plant | `table` x |
| `street` | sky · skyline · BAKERY / BOOKS shop row with awnings · sidewalk, road, lamp · near: hydrant | `lampX`, `hydrantX` |
| `park` | sky · hills · trees, pond (lamp at dusk/night) · grass, bench · near: bushes and flowers | `bench`, `lampX` |
| `school` | wall, chalkboard, windows, clock · desks · floor · near: a desk corner | |
| `night` | stars and moon · skyline · house with lit windows and porch light · street lamp with a light pool · near: picket fence | `houseX`, `lampX` |
| `bus` | the city scrolling past the windows · bus body, swinging straps · seats · floor, yellow pole · near: seat back | |

`layer(f, fn)` adds your own depth layer: `f` 0.2 is far, 1 is the cast's depth, 1.3 is near.

## Camera and cuts (`engine/story.js`, one word per shot)

| `size` | Tallest tracked actor as a share of the frame | Use |
|---|---|---|
| `wide` | 33%, feet at y 1640 | the default: establishes the place, carries the film |
| `mws` | 39% | two people talking or hugging |
| `ots` | 39%; an actor with `near: true` is drawn from behind in the foreground, anchored on screen (`nearX` 0.27 = its centre as a share of the width, `nearH` 0.42 = its height), whole and inside the side edges, feet below the frame | a reaction |
| `medium` | 42% | a quick action beat |
| `close` | 43%, still head to feet (never over 55%: the hero stays small enough to show the place) | emotion beats of 1-2 s |
| `ecu` | the lead's face fills the frame | a 1 s shock; at most 2 per film |

`feet: y` moves the ground line on screen; use 1500-1560 for actors who kneel or fall.

| `move` (join with `+`) | Camera |
|---|---|
| `push` / `pull` | push in / pull out by 8-10% |
| `pan` / `panl` | pan right / left by `pan` px |
| `tilt` / `tiltup` | tilt down onto the cast / up after something (`tilt` px, 120-150 keeps feet in frame) |
| `truck` | follows the lead sideways; the layers slide at their own depth (parallax) |
| `hand` | handheld drift and roll |
| `shake` | an impact shake that dies away |
| `focus` | background blurred, cast sharp (`blur` px) |
| `still` | a 2% drift (never a dead hold) |

| `cut` (into the shot) | Transition |
|---|---|
| `hard` | plain cut |
| `match` | the lead lands where the last shot's lead stood on screen |
| `whip` | whip-pan: a 0.2 s fast pan out and in, with speed lines |
| `smash` | hard cut + slam + shake (pair it with a `burst()` sound word) |
| `flash` | 2 frames of yellow ink |
| `dip` | dips through an ink colour (`dip: 'm'`, `'c'` or `'y'`) in 0.24 s |
| `card` | time-jump card: `card: 'THAT NIGHT...'` on a sunburst with a spinning clock, 1 s |

Every shot of 1.5 s or more has a **beat**: at its middle the camera reframes to a second panel of the same moment (wide becomes medium-wide and back, the other side, a higher or lower horizon, a 2.5° dutch roll) with a small slam. So no two 1-s stills look alike. `beat: false` turns it off; `beat: { size, dx, feet, roll }` sets it by hand.

| Shot key | Comic device |
|---|---|
| `hit: 1.1` (or a list) | impact frame: 3 frames of a red ray panel behind the cast, then radial speed lines and a shake. Pair it with a `burst()` sound word at the same time |
| `say: i` | the shot's words go in a white speech balloon with a tail to actor i's head (dialogue) instead of the caption box |
| `shout: true` | with `say`, a jagged shout balloon |
| (none) | narration: a yellow Bangers caption box with a thick ink border and a drop shadow |

Lettering: 82 px Bangers (never under 64 px) in the label band (y 300-500, x 108-918, above every head), word by word, the spoken word in red. Runners and falls get comic motion lines by themselves; faces carry comic signs (emanata): pop lines and a red `!` for surprised, a red vein and steam for angry, shiver lines for scared, bounce lines for laughing, gloom lines for sad (`marks: false` turns them off for one actor).

The end card plays over the last 2 s, so make the last shot an ending beat that keeps moving.

## Pitfalls

- An actor near x < 150 or x > 930 in a close shot puts its face outside x 65-940. Move it inward.
- Kids alone need `s: 3`. At 2.3, a wide shot zooms the set in.
- Give a new picture every 2 s: a new place, size, side or act. Two neighbouring 1-s stills that look alike fail `vcheck`.
- Keep props big (a key prop at least 15% of the width), held in a hand or standing on the ground, never floating with nobody near.
