# Doodle film: STORY films (30-60 s, characters that act, places, camera, cuts, sound)

The story pack turns one SHOT LIST into a 9:16 film with acting characters, 7 places, real camera moves and cuts, word-by-word subtitles and a sound track, all in this kit's look: one pen, loose markers, cream paper, one light, a grade per mood. It is plain JavaScript and works the same in Claude Code, Codex, Cursor or by hand. No tool of any one agent is needed.

Demo: `templates/story-v.js`, "Where is Dot?" (35 s, 5 characters, 6 places, 6 feelings, 8 camera moves, 7 cut types).

## Steps (follow them in this order)

1. **Write the story in 5 beats** before any code: hook (0-2 s, the action already under way on frame 0), build (the try, the obstacle), turn (the low point and what changes it), payoff (the big visible win), ending beat (one short smile or twist). One hero, one object that runs through every beat (the demo: the LOST CAT poster).
2. **Write the shot list** as a table, one row per shot of 1.4-2.2 s (a new picture every 2 s or less): `set · time · cast (who, act, feeling) · size · move · cut · sub`. For 35 s that is 17-20 rows.
3. **Check every row**: it names a set, an action (`act`), a feeling (`ex`) and a camera move (`move`). Wides carry the film: at least 70% of the time `establish`, `wide`, `full`, `medium` or `ots`; `close` and `xclose` are 1-3 short beats (20% at most). Use 4+ places, 3+ feelings, 4+ moves and 3+ cut types. Never repeat a beat or go back to an earlier set for no reason.
4. **Build**: copy `templates/story.html` to `index.html` and `templates/story-v.js` to `film.js` in the kit folder. Replace `SHOTLIST` with your rows. Keep `DUR` equal to the total of the `len` values and to `data-duration` in `index.html` (root and every `<audio>`).
5. **Sound**: `bash tools/story-score.sh` builds `audio/story.wav` (music bed + effects on the cuts). Re-time its CUES lines to your shot starts. Your own voice: see "Sound" below.
6. **Render**: `bash tools/render.sh`. It lints, runs the layout check BEFORE rendering (each problem with its time and the fix), renders, then runs `tools/vcheck.sh`. `out.mp4` exists only when everything passes. Fix `film.js`, run it again.
7. **Look**: `ffmpeg -i out.mp4 -vf fps=1,scale=180:320,tile=9x4 -frames:v 1 sheet.jpg` and look at it: every tile a new picture, whole figures, faces clear of the caption, the place readable around them.

## One shot

```js
{ len: 1.8, set: 'park', time: 'dusk', mood: 'cold', size: 'wide', move: 'truck', cut: 'dip', dip: PAL.lilac,
  sub: 'He looked until the sun went down.', mark: 'question',
  cast: [{ who: 'pip', x: -420, to: -40, act: 'walk', ex: 'sad', talk: true, hold: 'sign:LOST CAT' }] }
```

- `cast[0]` is the MAIN character. The camera frames it and the layout guard checks it as the hero. Others are extras and must stay whole in the frame, so keep a group within about 550 world px (the camera zooms out to fit it, but never below 26% hero height).
- A body on the floor (`fall`, `lying`) is under 25% of the frame. Make the character who watches it `cast[0]`.
- `x` / `to` are feet positions from the place centre (world px, about -450..450). A walk or run goes from `x` to `to` over the shot, and the steps are timed from the distance, so the feet never slide.
- `under(P)` / `over(P)` draw your own story objects behind or in front of the cast. `P.u` = seconds into the shot, `P.x(dx)` = place x, `P.F` = floor y, `P.at('pip').hand` = a hand in world px. Wrap a story prop in `figure('prop', () => ..., 'name')` so it is checked whole (the demo's `breadBasket`).

## Cast (`characters/actors.js`, `actor(a, t)`)

| who | design (fixed: change it once in `DESIGNS`, never per shot) |
|---|---|
| `pip` | the child: round head, hair tuft, coral jumper, mustard scarf that trails (the kit's original hero) |
| `june` | the woman: brown bob, teal dress |
| `otto` | the man: beard, mustard jumper, white apron, blue trousers |
| `nana` | the elder: grey bun, glasses, lilac dress, coral shawl |
| `dot` | the cat: white, ink tail that never stops; acts `sit`, `walk`, `run`, `jump` (`jt` start, `jd` length, `jh` height: squash and stretch), `sleep` (curled, breathing, a z rising) |

| act (`act`) | what the body does |
|---|---|
| `idle` | breathing, a slow head sway, blinks (always on under every act) |
| `walk` · `run` | legs, arm swing opposite to the legs, lean, a bounce from the legs (run: bent elbows, lift, squash) |
| `sit` | on a stool drawn under the seat; combine: `sit+talk`, `sit+cry`, `sit+wave` |
| `fall` · `lying` · `getup` | a stumble forward (anticipation), the fall back with arms flailing, a small bounce; lying breathes; getting up overshoots and settles |
| `talk` | a hand gesture, a nod, mouth shapes cycling (closed, A, O, E); `talk: true` or `talk: [from, to]` makes any act talk |
| `point` | winds back, then springs out with a finger |
| `wave` · `cheer` · `reach` | arm up waving at the elbow · both arms up with hops · up on the toes, reaching high (holding a sign up) |
| `hug` | arms wrap, lean in, head tilts: two actors facing each other about 100-130 px apart, `partner: index` |
| `hand` | holds hands with `partner`: `walk+hand` walks hand in hand |
| `cry` · `laugh` · `scared` · `stomp` · `startle` · `jump` | hunched sobbing with hands to the face · leaning back, shaking · crouched, hands up, trembling · angry stomping · a jump-scare hop · a crouch-and-leap jump |

A list changes the act inside a shot: `act: [[0, 'run'], [0.8, 'fall']]`. Every change blends in 0.3 s with a springy overshoot; the arms follow 0.06 s after the body (overlap); hair, scarf and skirt trail the motion (follow-through).

| face (`ex`) | |
|---|---|
| `happy` · `content` | smile · closed happy eyes |
| `sad` | frown, brows up in the middle, **tears** running and dropping |
| `angry` | V brows, gritted teeth, red flush, a throbbing anger mark |
| `surprised` · `scared` | big eyes, O mouth · tiny pupils, wavy mouth, a sweat drop |
| `laugh` · `neutral` | open laugh, squeezed eyes · flat |

Faces also take a list: `ex: [[0, 'sad'], [0.9, 'content']]`. `look: [x, y]` (-1..1) points the pupils.

`hold`: `'sign:LOST CAT'` (one or two big words on a sheet held at its corner, never over the face) · `'lantern'` (glows) · `'cat'` · `'cane'` · `'bag'` · `'cup'` · `'flower'` · `'balloon'` · or your own `(face, t) => { ... }` drawn at the hand.

## Places (`sets/places.js`, `PLACES[name](cx, o)`)

| set | layers | light |
|---|---|---|
| `home` | wall with window, pictures, shelves, clock, garland · sofa, plant · floor boards, rug, floor lamp, ceiling lamp | the floor lamp |
| `street` | sky, clouds, birds, sun, far towers · houses, bunting, wires · pavement, kerb, road, lamp post, post box | sun / lamp post at dusk |
| `park` | sky, sun or moon, far hills and trees · big trees, fences · grass, tufts, flowers, bench, pond with ripples (fireflies at dusk) | sun / moon |
| `school` | classroom wall, tall windows, blackboard, noticeboard, clock, garland, bunting · desks, plant | the windows |
| `night` | stars, moon, lit towers · houses with lit windows, garland · pavement, lamp post with a pool of light, fireflies | the lamp post |
| `shop` | bakery: bread shelves, awning, BAKERY sign, pendant lamps · tiled floor, counter with till | the lamps |
| `bus` | city sliding past the windows · bus wall, seats, poles, hand straps | the windows |

Every place fills the 9:16 frame to the top (no empty band) and has a far layer, a mid layer and a near foreground that moves faster (parallax). `time`: `morning` (dawn), `day`, `dusk`, `night`; `mood` overrides it: `cold` (the low point), `warm` (lamp-lit), `gold` (the payoff), `tense`.

Light order (12-13): the place's light (bloom, beams, falloff, key light) is drawn on the SET before the cast (`lightPass()` in engine/look.js, called by engine/story.js), and only the time-of-day colour tints the cast, so every figure stays solid at dusk and by a lantern. Never draw your own glow or white wash over a character in `over(P)`; put it in `under(P)`. Keep set furniture in colours no cast member wears (the home curtains are mint, Nana is lilac), and keep heads clear of windows and curtains.

## Camera and cuts (`engine/story.js`, one word each in the shot)

| size | the main character | use |
|---|---|---|
| `establish` | 27% of the frame height, the place all around | openings, new places, walks |
| `wide` (default) | 31% | most of the film |
| `full` · `medium` | 36% · 41% | talk, small actions |
| `ots` | over the shoulder: `cast[1]` from behind at the lower left (its real head: skin, ears, hair strands, never a black dome; low enough that `cast[0]`'s held sign stays readable), `cast[0]` at 34% on the right | questions, answers |
| `close` · `xclose` | the face 400 / 540 px | 1-3 short emotional beats only |

| move | | cut (into the shot) | |
|---|---|---|---|
| `still` | a slow drift, never frozen | `hard` | straight cut |
| `push` · `pull` | in 12% · out from 115% | `match` | keeps the main character's screen spot and size from the shot before |
| `pan` · `panl` | slides right · left | `whip` | a 0.22 s whip-pan arriving from the side |
| `tilt` · `tiltdown` | up from the floor · down from the sky | `smash` | hard cut + zoom kick + shake |
| `truck` | rides beside a walk (far layers slower, foreground faster) | `flash` | a 0.15 s white flash |
| `shake` | handheld | `dip` | dips through a colour (`dip: PAL.night`) |
| `focus` | rack focus: the far layers come into focus behind the cast | `card` | a time-jump card in the caption band (`card: 'NEXT MORNING'`) |

Also: `frame: 'L' | 'C' | 'R'` (where the main character stands), `zoom` (x the size), `at` (camera centre from the place centre), `keep: [dx0, dx1]` (a floor prop that must stay in frame), `mark` (a doodle beside the head: `heart`, `bang`, `question`, `anger`, `spark`, `zzz`, `music`).

Framing defaults (owner 12-11: "on 9:16 the character is always zoomed too much"): wides carry the film with the whole character at 25-45% of the frame height and the place around them on at least 70% of the film. Close-ups (over 60%) are 20% at most. `tools/layout-check.mjs` fails a film that breaks this.

## Subtitles

The `sub` of each shot is shown on a paper plate in the caption band (y 270-500), in one fixed place above every head, complete from its first frame. The spoken word turns coral on a mustard marker swipe. With a real voice, time them to it: get word timings from Whisper (`--word_timestamps True`, JSON) or ElevenLabs (with-timestamps alignment), then `node tools/words.mjs timings.json > words.js`, uncomment the `words.js` line in `index.html`. `story-v.js` reads `WORDS` (`[{ word, start, end }]`).

## Sound

- Music and effects without any download: `bash tools/story-score.sh` → `audio/story.wav` (already wired in `templates/story.html`).
- Your own tracks: put `audio/voice.wav` (the narration), `audio/music.wav` (any licensed or CC0 track) and `audio/sfx.wav` (effects laid on the cut times) next to the film, and replace the `story.wav` line in `index.html` with these three (every `data-duration` = DUR; one track index each, or the lint fails on overlapping audio). HyperFrames mixes them in the render.

```html
<audio id="voice" class="clip" data-start="0" data-duration="35" data-track-index="0" src="audio/voice.wav" data-volume="1"></audio>
<audio id="music" class="clip" data-start="0" data-duration="35" data-track-index="1" src="audio/music.wav" data-volume="0.18"></audio>
<audio id="sfx" class="clip" data-start="0" data-duration="35" data-track-index="2" src="audio/sfx.wav" data-volume="0.7"></audio>
```

## Files

`characters/actors.js` (cast + acting + faces + held props) · `sets/places.js` (7 places) · `engine/story.js` (shot list → shots, camera, cuts, subtitles) · `engine/look.js` (grades, light, parallax layers, rack focus) · `templates/story.html` + `templates/story-v.js` (the template) · `tools/story-score.sh` (sound) · `tools/words.mjs` (voice timings).
