# STORY.md: 30-60 s story films with the guess-quiz look

Use this when the film is a story with characters, places and feelings, not a quiz round. The quiz style has no people of its own, so this kit adds a cast in its look: game-show contestants, family and the host, drawn with the candy band colours, a thick plum outline, a rim light and a contact shadow. The quiz items (`sets/items.js`) still act too: silhouette cards in a hand, the ring screen, the colour-wipe reveal, confetti.

Works with any coding agent (Claude Code, Codex, Cursor, others). Plain files, plain JavaScript, one render command. Nothing here needs a Claude-only tool.

## Steps

1. **Set up.** In the kit folder:
   ```sh
   cp templates/story.html index.html && cp templates/story-v.js film.js && cp templates/story-words.js words.js
   ```
2. **Write the story in 5 beats** before any code: hook (0-2 s: an action already under way that says the premise), build (2-3 tries, one fails), turn (the low point), action (the big try), payoff (the win you can see), then an ending beat (a quiet new picture). One hero carries it all. Keep the order of time: cause before result, no flashbacks, no new characters late.
3. **Write the SHOT LIST** in `film.js` (`SHOTS = [...]`). One shot = 1.4-2.0 s. Check every shot before you build:
   - it names a **set** (place), an **action** for every cast member (`act`), an **emotion** (`face`), a **shot size** and a **camera move**, and the **cut** into it;
   - neighbouring shots differ in place, size or angle (a new picture every 2 s or less);
   - wide or medium-wide shots carry at least 70% of the film; close-ups (`close`, `ecu`) are single beats of at most 2 s, 3 per film at most, never two in a row;
   - at least 5 places, 3 emotions, 4 camera moves, 3 kinds of cut for a 30-40 s film.
4. **Write the voice script** from the shot list (one short line per shot, 8-16 words a sentence). Make the voice (step 6), get its word timings and turn them into `words.js`. Without a voice yet, keep `templates/story-words.js` and edit the phrases and times by hand.
5. **Look, then render:**
   ```sh
   npx -y hyperframes@0.8.96 snapshot . --at 0.5,3,6,9,12,15,18,21,24,27,30 -o snapshots   # look at every still
   bash tools/render.sh                                                                         # lint, layout check, render, vcheck
   ```
   `tools/render.sh` stops with the time and the fix of every problem (a hero cut by an edge, a label over a face, too many close-ups). Fix `film.js` and run it again.
6. **Sound** (voice, music, effects): see the section below, then add the `<audio>` line in `index.html` where its comment says (RENDER.md shows it).

## The shot

```js
{ len: 1.8, set: 'park', tod: 'day', size: 'mwide', move: 'pan', cut: 'whip', focus: 0, sx: 360,
  cast: [{ who: 'jo', x: 360, seat: true, act: [[0, 'think'], [0.9, 'shrug']], face: [[0, 'calm'], [0.9, 'surprised']], talk: [[0.85, 1], [1.75, 0]] },
         { who: 'pip', x: 760, act: 'show', face: 'happy', prop: { kind: 'card', item: 'cat', sil: true }, dir: -1 }] }
```

| Key | What it does |
|---|---|
| `len` | shot length in s (1.4-2.0) |
| `set`, `tod` | the place and its light: `day`, `dusk`, `night`, `show` (studio) |
| `cast[]` | `who` (`pip`, `jo`, `sam`, `rosa`), `x` (world px, 1080 wide), `x1` + `dur` + `ease` (walks or runs there; legs follow the distance, no sliding), `y` (default the floor, 1600), `seat: true` (sits on the place's seat), `dir` (1 right, -1 left), `act`, `face`, `talk` (0..1, a value or a timeline), `look` (-1..1 eyes), `prop`, `partner` (x of the hand to hold), `front` (drawn in front), `t0` (offset into the act) |
| `focus` | the cast member the camera frames; the layout check measures it as the hero |
| `size` | `wide`, `mwide`, `medium`, `close`, `ecu`, `ots` (+ `ots: i`, the shoulder figure) |
| `sx` | where the focus stands on screen (540 centre; 320-400 leaves room for a partner on the right) |
| `follow` | the camera follows the focus when it walks |
| `move` | one name or a list: `['push', 'shake']` |
| `cut` | the cut into this shot (+ `card: 'THE NEXT DAY'` for a time-jump card) |
| `band` | the band colours of cuts and the studio (`easy`, `medium`, `hard`, `impossible`) |
| `screen` | studio ring screen: `{ item, band, ring: [L0, L1], reveal: L }` (shot-local seconds; negative = it started in an earlier shot) |
| `confetti` | studio confetti from this shot-local second |
| `fx(L, T)` | your own drawing in the scene layer (world px), after the cast |

Timelines: `act`, `face` and `talk` take a value or `[[time, value], ...]` in shot seconds. An act change blends over 0.25 s with an ease.

## Cast (`characters/people.js`)

| Name | Who | Look |
|---|---|---|
| `pip` | child, 9 | orange hoodie, blue shorts, white sneakers, a brown hair tuft |
| `jo` | elder, Nana Jo | purple cardigan, pink skirt, green scarf, white bun, round glasses, a slight stoop |
| `sam` | man, dad | blue shirt, navy trousers, black hair, beard |
| `rosa` | woman, the quiz host | yellow jacket, pink dress, red ponytail |

Fixed designs: never change colours or proportions inside a film. Add a person: copy a `PEOPLE` entry (height, head, torso, leg, arm, width, colours, hair style).

`person(who, o)` draws one character on the floor point (o.x, o.y), returns its box, and reports it to the layout guard (`o.role`: `hero`, `extra`, or `bg` unchecked).

### Acting (`act`)

| Act | Motion |
|---|---|
| `idle` | breathing, a slow sway, blinks |
| `walk`, `run` | stride locked to the distance moved (feet do not slide), arm swing, bob, lean |
| `sit`, `sleep` | on a seat (`seat: true`); knees bend so the feet find the floor |
| `fall`, `getup` | anticipation, the fall with flailing arms and a bounce; up again through a crouch |
| `talk` | a hand gesture on the beat, head nods (pair with `talk: 1` for the mouth) |
| `point` | wind-up back, then an overshooting point forward |
| `wave` | arm up with a spring, the hand waves |
| `cheer`, `jump` | squash before, stretch in the air, land |
| `hug` | arms forward around the partner, a sway (two characters face each other ~170 px apart) |
| `hands` | holds the partner's hand (`partner: x`), a gentle swing |
| `cry` | hands to the face, shoulders shaking |
| `shrug`, `think`, `show` (prop up high), `scared` (cower, shiver), `laugh`, `bow` | |

Overlap and follow-through are built in: the head lags the torso, the back arm trails by 60 ms, hair, ponytail and scarf swing from the body's speed.

### Faces (`face`)

`calm`, `happy` (blush), `sad` (tears that fall and refill), `angry` (brows down, anger marks), `surprised` (wide eyes, O mouth), `scared` (tiny pupils, wavy mouth, sweat drop, shiver), `laugh` (closed eyes, open mouth, shake). Blinks run on their own. `talk: 1` cycles mouth shapes (visemes) on any face.

### Props (`prop`)

`{ kind: 'card', item: 'cat', sil: true, g: [c0, c1] }` (a quiz card with any `ITEMS` silhouette or colour drawing), `{ kind: 'mic' }`, `{ kind: 'letter' }`, `{ kind: 'trophy' }`. Held in the front hand; drawn and measured with the figure.

### The items act too

The quiz items keep their own acting in `Hero(it, t, o)` (`characters/cast.js`): poses `idle`, `walk`, `reach`, `cheer`, `slump`, moods `calm`, `tense`, `happy`, a spring entrance and the colour wipe. Draw one in a shot with `fx`: `fx: (L) => Hero(ITEMS.cat, L, { cx: 800, foot: 1600, h: 300, pose: 'walk' })`.

## Places (`sets/places.js`)

Each place has 3 depth layers for parallax (far 0.35, mid 1, near 1.5) and is drawn wider than the frame, so pans and pull-outs never show an edge. Floor line y 1600.

| Place | What is in it | Default light |
|---|---|---|
| `home` | living room: striped wall, 2 windows, shelf with photo, TV playing the quiz, floor lamp, sofa (seat), rug | day |
| `street` | candy shop row, city skyline, lamp posts, a BUS stop sign, low wall, tree, bushes in front | day |
| `park` | sky with sun and clouds, hills, trees, a pond with ripples, flower bushes, a path, a bench (seat), a lamp | day |
| `school` | classroom: chalkboard with quiz silhouettes, clock, posters, windows, the teacher's desk with cards, desks in front | day |
| `porch` | night exterior: house front, porch lamp with a warm light pool and moths, moon and stars, a bench (seat), fence in front | night |
| `bus` | city bus inside: the city scrolls past the windows, swinging hand straps, poles, seats (seat), seat backs in front | dusk |
| `studio` | the quiz show: LED arch in the band gradient with the ring screen, marquee bulbs, spotlights, stage disc, footlights, audience in front | show |

Time of day (`tod`): `day`, `dusk`, `night`, `show` change the sky, the window light, the lamps (on at dusk and night with a light cone), the rim light on the cast and the grade. Every place is lit, never a flat vector set (art director 12-11): `light: { x, y, k }` (the key: sun, window or lamp, in world px of layer k) and `wall` (the y of the wall/floor seam) drive `lightBehind()` (a warm pool on the floor under the cast, a soft occlusion band at the seam) and `lightOver()` (light shafts from the key, bloom, the far side in plum shade, haze at the horizon), then `finish()` adds the grade, vignette and grain. A new place: copy one entry, keep a floor, a back, 3 props, a `light` + `wall`, and a near layer; keep boards, windows and vehicles whole inside x 100-980 (they must not run off the sides).

## Camera and cuts (`engine/story.js`)

| Shot size (`size`) | Framing |
|---|---|
| `wide` | the whole place; adults 36%, the child 27% of the height; feet on the floor at y 1700 (default) |
| `mwide` | a little closer: adults 42% |
| `medium` | adults 47%, the child 35% (use on the child, or as a short beat) |
| `close` | head and shoulders, the background soft (counts as a close-up) |
| `ecu` | the face fills the frame (counts as a close-up) |
| `ots` | over the shoulder: cast `ots` big and soft in the lower corner (head whole, inside x 65+), the focus medium-wide behind |

| Move (`move`) | What it does |
|---|---|
| `push` / `pull` | dolly in / out 11-13% over the shot |
| `pan` | turns across the scene (all layers move together) |
| `tilt` | from above down onto the subject |
| `truck` | slides sideways: near layers move more than far ones (parallax) |
| `shake` | handheld: small drift and roll (stack it: `['push', 'shake']`) |
| `focus` | rack focus: the background sharpens from soft, the subject stays sharp |
| `hold` | an almost-still frame with a slow creep (the default) |

| Cut (`cut`) | What it does |
|---|---|
| `hard` | a plain cut (default) |
| `match` | the new shot keeps the old shot's size and screen spot, so one shape replaces another (a held card becomes a pointing hand) |
| `whip` | a fast pan out of the old shot and into the new one |
| `smash` | from quiet into loud: a punch-in and a shake on the first frames |
| `flash` | an accent-colour flash that fades in 0.2 s |
| `dip` | an iris to the band colours and open again on the new place |
| `card` | a time-jump card (`card: 'THE NIGHT BEFORE'`) in the top band over the first second of the new shot |

One-line calls for your own code: `camShot(size, { x, y, h }, { sx })` gives the camera for a size, `MOVES.push(m, L, cam)` changes it, `plx(k, fn, blur)` draws a parallax layer, `storyFilm(SHOTS, { words })` builds the whole film.

## Subtitles

`words.js` holds `WORDS = [{ word, start, end }]` (seconds). The film shows up to 3 words (about 14 letters) at a time in the band above the heads (y 440, 76 px, wraps never, shrinks to fit 800 px), the spoken word on the yellow plate with a pop. Make it from your voice's timings:

```sh
npx -y hyperframes@0.8.96 transcribe audio/voice.wav --json > timings.json   # or Whisper / ElevenLabs "with timestamps"
node tools/words.mjs timings.json > words.js
```

`tools/words.mjs` reads word lists (`[{word,start,end}]`, `{words}`, Whisper `segments[].words`) and ElevenLabs character alignment.

## Sound

Follow `../RENDER.md` step 4 (Sound) for the commands: a voice (Kokoro free, or your own ElevenLabs file), effects from `tools/sfx.mjs` cues, licensed music, one mix at -16 LUFS. Cue list for a story film: a `whoosh` on every `whip`, an `impact` on every `smash`, a `chime` on a `flash` or a reveal, a `riser` into the payoff, `pop` when a card goes up, soft footsteps under walks, room tone or birds per place. Then add the `<audio>` line from `../RENDER.md` (Sound) inside the root element of `index.html`, where its comment says.

## Framing rules (the layout check fails a film that breaks them)

- Wide shots carry the film: the whole figure at 25-45% of the frame height with the place around it on at least 70% of the film. Close-ups (figure over 60%) at most 20%.
- Heads below y 520: the band y 270-500 is for subtitles and cards only. A `card` (time jump) holds 1.25 s and hard-cuts off; subtitles wait until it is gone (never two labels stacked).
- Seated heroes in a wide: add `fy: 1610` (screen y of the feet) so the face stays above y 1470.
- Subtitles are chunky: Inter 900, white with a thick plum outline and drop, the spoken word dark on the yellow plate. The end card (`endCard(DUR - 2, DUR, [a, b])`) is drawn by `engine/story.js` in the kit's look (band-gradient plate, plum outline, confetti).
- The cast is chunky (art director 12-11): thick limbs, big heads (faces readable in wide shots), a 12 px rim on the light side and a plum outline; keep these proportions in new characters (`PEOPLE`: head 0.15-0.20, w 0.20-0.25).
- Every character whole and inside the left, right and top edges; faces inside x 65-940. With two characters, put the focus at `sx` 320-400 and the partner about 350-400 px to the right in world px.
- A seated child is short: frame it `medium` or make an adult the focus.
