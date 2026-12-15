# Story films with this kit (9:16, 30-60 s)

Animated 80s-OVA stories: a cast of four that acts, six painted places with parallax, film camera work, cuts, word-by-word
subtitles and a sound track. Everything is plain JavaScript in this folder, so any coding agent follows these steps the same way
(Claude Code, Codex, Cursor, or you by hand). No special tools, no video model, no Claude-only features.

The demo `templates/story-v.js` ("Lost in the Neon", 35 s) uses every part below. Read it once before you write your own.

## Steps

1. **Set up.** In the kit folder: `cp templates/story.html index.html` and `cp templates/story-v.js film.js`.
2. **Write the story first, in 5 beats**, one line each: **hook** (0-2 s: something already happening that states the topic),
   **build**, **turn**, **payoff** (the emotional moment), **ending beat**. One hero carries it. Strict time order, no flashbacks;
   a jump forward is fine (`cut: 'time'`, `card: 'NEXT MORNING'`).
3. **Write the SHOT LIST** (`SHOT_LIST` in `film.js`): one object per shot, 1.3-2.4 s each (a new picture every 2 s), 30-60 s in
   total. Every shot names:
   - a **set** (`street bridge park home shop school`) and a **time** (`night dusk day dawn`),
   - the **cast**, each with an **act** (what they do) and an **ex** (their face),
   - a **size** and a **move** (the camera),
   - the **cut** into it and its **sub** (the words; 4 show at a time).
4. **Check the list before you build.** Tick every shot: set, act, emotion and move are named; the hook shot moves at frame 0;
   at least 70% of the film is `wide`, `full`, `two`, `medium` or `ots` (the whole figure at 25-45% of the frame height with the
   place around it); `close` and `ecu` are short beats (together at most 20% of the film, `ecu` at most twice); no two shots in a
   row with the same set and size; the payoff has a warm or bright light (`dawn`, `day`, or the lamp-lit `home`).
5. **Build and look.** `data-duration` in `index.html` = the sum of the `dur` values. Look at stills
   (`npx -y hyperframes@0.8.96 snapshot . --at 1,5,9,13 -o snapshots`), fix, repeat. `node tools/layout-check.mjs .` must print
   nothing (edges, faces, labels, framing).
6. **Sound** (silent is valid).
   - Voice: record it, or make it with Kokoro (free, `RENDER.md` section 5), or use your own ElevenLabs file. Word timings:
     `npx -y hyperframes@0.8.96 transcribe audio/voice.wav --json > words.json` (or Whisper, or the ElevenLabs alignment), write
     them as `const WORDS = [{ word, start, end }, ...]` into `words.js`, un-comment `<script src="words.js">` in `index.html`
     and call `storyFilm(SHOT_LIST, { words: WORDS })`. Subtitles and talking mouths (`says: true`) then follow the voice; time
     each shot's `dur` to its line.
   - Music + effects: `node tools/story-audio.mjs .` writes `audio/mix.wav`: a city-pop pad (minor at the turn, major at the
     payoff), rain under wet shots, and one effect per cue (`window.__cues`: whoosh on a whip, impact on a smash, tape click on a
     time cut, steps, falls, stings, the payoff chime; add your own with `sfx: [{ t: 0.4, s: 'thud' }]` on a shot). Pass
     `--voice audio/voice.wav` to mix your voice in on top.
   - Add the clip inside `#root` in `index.html` (AUDIO line):
     `<audio id="mix" class="clip" data-start="0" data-duration="35" data-track-index="0" src="audio/mix.wav" data-volume="1"></audio>`
7. **Render**: `bash tools/render.sh` (layout check, render, `tools/vcheck.sh`). Contact sheet, then look at it:
   `ffmpeg -i out.mp4 -vf fps=1,scale=180:320,tile=9x4 -frames:v 1 sheet.jpg`.

## A shot

```js
{ beat: 'payoff', set: 'street', time: 'night', setOpts: { lamps: [960] }, dur: 2.5, size: 'two', move: 'pull+shake', cut: 'flash',
  cast: [{ who: 'woman', x: 615, dir: -1, act: 'hug', with: 1, ex: [[0, 'cry'], [1.2, 'happy']] },
         { who: 'child', x: 445, dir: 1, act: 'hug', with: 0, ex: [[0, 'cry'], [1.0, 'laugh']] }],
  sub: 'She held him tight' },
```

`cast[0]` is the lead (the camera frames it; `lead: 1` picks another). Positions are world units: the ground is y 1500, a wide
frame shows about x 0-1080, so keep a shot's cast between x 150 and 930 and within about 450 units of each other (the camera
pulls back to fit a group, never crops it).

## The cast (`characters/cast.js`, `person(who, x, groundY, scale, t, o)`)

| who | design (fixed: use as is in every shot) | height |
|---|---|---|
| `child` | Kai, 8: spiky plum-brown hair, teal hoodie (hood, kangaroo pocket, gold zig-zag stripe, drawstrings), red sneakers with a cream sole, big amber eyes | 400 |
| `woman` | Rei, the kit's courier: coral jacket with the cream band, pink scarf, indigo ponytail, cyan headset | 600 |
| `man` | Goro, noodle cook: red headband, striped indigo shirt with rolled sleeves (bare forearms), tan apron with a tie and a hard violet shadow crescent | 640 |
| `elder` | Grandma Fumi: lavender bun, gold round glasses, plum cardigan with a placket and gold buttons, long swaying skirt, cane | 540 |

Every person is drawn to the STYLE.md people spec: egg face with a hard far-cheek shadow plane and the fringe's cast shadow, almond eyes (thick upper lash line + outward flick, layered iris, two highlights), hair as sharp locks with an angel-ring highlight, a shaped torso (shoulders, waist, hem, collar), tapered sleeves and trousers with a knee crease, cuffs, real hands (palm, thumb, fingers: curled at rest, open for wave / give / surprise, index out for point, fist for angry) and shoes; every piece a cel with a hard shadow crescent, a neon rim on the lit side and a coloured outline. Widths come from the design height, so each person keeps one build at any scale.

The bike rider `courierRide()` and the eye close-up `courierEyes()` (`characters/courier.js`) still work for 16:9 and `film-v.js`.

Cast options: `x` (a number, or `[from, to]`: walks or runs, steps follow the distance so feet never slide), `move: [t0, t1]`,
`dir` (1 faces right, -1 left), `act`, `ex`, `at` (act start), `says: true` (mouth talks with the words), `with: index` (hug or
hold hands with that member: the hands meet by two-bone IK), `hold: 'bowl' | 'tape' | 'flower'` (a key prop in the front hand, about 20% of the figure, cel-shaded with a rim), `seat: 150` (sits on a stool that high; legs dangle), `z` (order).

## Acting (`ACT`), faces (`FACE`)

Acts are pure functions of time, stepped on twos (12 fps) like real cels; switching acts eases the body in 0.28 s and the arms
0.06 s later (overlap and follow-through); hair, ponytail, scarf and headband tails are travelling-sine ribbons; blinks on threes.

| act | what it does |
|---|---|
| `idle` | breathing bob, arms sway, head drift, blinks |
| `walk` / `run` | full leg + arm cycle from the distance walked, bob, run leans in with bent arms |
| `sit` | sits on a seat (`seat:` height) or the floor, legs forward |
| `fall` / `getup` | topples over the feet with a bounce on landing / rises back up |
| `kneel` | one knee down |
| `talk` | gesturing hand, head nods (add `says: true` for the mouth) |
| `point` / `pointup` | arm snaps out with an overshoot (back ease) |
| `wave` | arm up, forearm waves |
| `hug` | lean in, both arms wrap round the partner's back by IK (pair with `with`; an adult kneels to a child); keep the pair about 150-200 units apart so both faces show |
| `hands` / `holdhands` | walk / stand holding the partner's hand (`with`) |
| `cry` | head down, hands to the eyes, shoulders shake |
| `laugh` | leans back, bouncing |
| `scared` | leans back, arms up, trembling |
| `surprised` | jump back with a hop, arms up |
| `angry` | leans in, fists down, shaking |
| `cheer` | both arms up, jumping |
| `lookup` / `give` | looks up / holds a prop out in the front hand (a steaming noodle bowl unless `hold:` says otherwise) |

| face | |
|---|---|
| `calm` `happy` `sad` `cry` (tears stream + drops) `angry` `surprised` `scared` (sweat drop) `laugh` (closed happy eyes) `firm` | almond eyes, layered irises, brows, mouth shapes; talking mouths cycle A/E/O |

## Places (`sets/places.js`, `PLACE[name](t, setOpts, subject, TOD[time])`)

| set | layers (far to near) | setOpts |
|---|---|---|
| `street` | airbrushed towers · shopfront row + neon signs · wet road mirroring the row, sign streaks, ripples · lamps · rain | `lamps: [x..]`, `rain: false` |
| `bridge` | towers + searchlights · expressway of car-light rivers · rail · wet deck + lamps · rain | `lamps`, `rain` |
| `park` | skyline across the river · river with its reflection · trees + railing · path, bench, lamp · grass; fireflies at night | `benchX`, `lampX`, `bench: false` |
| `home` | city through the window · wall, tape shelves, clock, poster · CRT TV + floor lamp · sofa, table, waxed floor · curtain | `lamp: 0..1`, `tableX`, `table: false` |
| `shop` | wall of bowls, menu boards, NOODLE neon · red paper lanterns · counter, steaming pot, stools · noren curtain | `stools: [x..]`, `counterX` |
| `school` | hills · school building with clock · fence + gate posts · yard · tree, drifting petals | |

Times: `night` (neon, wet ground, stars), `dusk` (sun disc, pink haze), `day` (clouds), `dawn`. `paintBuilding()` paints any new
city building in the house style (airbrushed body, side face, sky rim, haze, irregular lit windows, roof tanks, antennas).

## Camera and cuts (`engine/story.js`)

| size | the lead | | move | what it does |
|---|---|---|---|---|
| `wide` | 30% of the frame, the place is the picture | | `push` | slow move in |
| `full` | 35%, room around | | `pull` | reveal the place |
| `two` | 33%, frames the pair | | `pan` | sweep onto the subject |
| `medium` | 41%, head to feet | | `tilt` | from the sky down |
| `ots` | 31%, a near character big and soft in a corner | | `truck` | travel with a walker (layers slide: parallax) |
| `close` | upper body + face (1-1.6 s) | | `shake` | handheld |
| `ecu` | face only (at most twice) | | `focus` | rack focus, the world behind goes soft |
| | | | `drift` | never fully still; join any two: `'push+shake'` |

| cut (into the shot) | effect |
|---|---|
| `hard` | plain cut |
| `match` | the lead keeps its screen place from the shot before |
| `whip` | the camera slams sideways in 0.2 s with speed lines |
| `smash` | zoom punch, shake and a tape tear |
| `flash` | a 40% white pop |
| `dip` | dip to indigo and back |
| `time` | VHS on-screen display "▶ PLAY / NEXT MORNING" (`card:`) with a tracking tear |

The tape grade: `Object.assign(TAPE, TAPE_STRONG)` (first line of `story-v.js`) turns up scanlines, chroma bleed and smear, noise,
line wobble and the head-switching band so a phone sees a replayed tape, not a clean digital cartoon.
