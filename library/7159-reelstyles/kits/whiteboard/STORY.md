# Whiteboard explainer: story pack

A 30-60 s vertical story film with people who act, feelings on their faces, places with depth, a camera that moves and cuts, word subtitles and a sound slot. Everything is plain JavaScript in this folder. Any coding agent can follow these steps (Claude Code, Codex, Cursor, a person): no special tools, only files, a terminal and Node.

The look stays the kit's own (`STYLE.md`): marker ink that boils, broad-marker fills with streaks, the floating pen, a grade per mood, one light per place.

**The whiteboard is in every frame** (the engine does it, you get it for free): the glossy board shine slides across the picture, the aluminium tray at the bottom edge holds two markers and the parked felt eraser, every subtitle note is clacked on by a magnet and each word is WRITTEN by the floating marker as it is spoken, the time card is a yellow note a magnet slaps on, and a shot's `mark` (heart, tears, anger scribble...) is drawn live by the marker next to the main character's head and wiped by the felt eraser at the end of the shot (`erase: true`). The credit at the end is a pinned note written live, never a dimmed end card.

## Steps

1. **Write the story in 5 beats** before any code. Hook (0-2 s: action already under way), build, turn, payoff (a visible result), ending beat. Keep one hero, one object that carries the story, and a cause before every result.
2. **Write the shot list** in `film.js` (start from `templates/story-v.js`): one line per shot, 1.4-2.2 s each, 30-60 s in total. Each shot has:
   - `set` (a place) and `time`
   - `cast`: who, where (`x`), what they do (`act`) and what they feel (`ex`)
   - `size`, a camera `move`, the `cut` it comes in with, and the line said (`sub`)
3. **Check the list** before you build. Every shot names a set, an action, a feeling and a move. Wides carry the film, at most 2-3 short close-ups. Every 2 s brings a new picture. You use 4+ places, 3+ feelings, 4+ moves and 3+ cut types. No two neighbouring shots have the same set, size and move.
4. **Build:** `cp templates/story.html index.html` and `cp templates/story-v.js film.js`, then edit the shot list. `DUR` in `film.js` must equal `data-duration` in `index.html` (and on every `<audio>` clip).
5. **Look at stills**, then render. Stills: `npx -y hyperframes@0.8.96 snapshot . --at 1,5,9,13 -o snapshots`, then open the PNGs. Render with `bash tools/render.sh`. It runs the layout check first, then renders, then runs `tools/vcheck.sh`. Fix every line it prints, then render again.
6. **Sound** (below), then a last render.

## The shot list

```js
const SHOTLIST = [   // engine/wb.js owns the name SHOTS: use another name
  { len: 1.8, set: 'park', time: 'day', size: 'establish', frame: 'L', move: 'truck', cut: 'hard', sub: "Lily's kite pulled hard.",
    cast: [{ who: 'lily', x: -320, to: 60, act: 'run', ex: 'happy', hold: 'spool' }],
    over: (g, t, P) => { /* live story objects: a kite on a string from P.hand(0) */ } },
  { len: 1.6, set: 'park', time: 'day', size: 'close', move: 'push', cut: 'smash', sub: 'Then it snapped!',
    cast: [{ who: 'lily', x: 0, act: [[0, 'reach'], [0.45, 'surprised']], ex: [[0, 'happy'], [0.45, 'surprised']] }] },
];
story(SHOTLIST, { words: WORDS, end: ['Made with', 'ReelStyles'] });   // end: optional credit note (two lines, written live, pinned) in the last 2 s
mount(DUR);
```

- `cast[0]` is the shot's main character. The camera frames it, and the layout guard checks it as the hero. The others must stay whole inside the frame.
- `x` is the feet position in board px from the place centre. Keep the cast within ±450.
- `to` walks or runs the actor there during the shot (`move: [u0, u1]` sets when). The stride is locked to the distance, so the feet never slide.
- `act` takes keys over time: `[[0, 'run'], [0.9, 'fall']]`. Each change blends with overlap: the body moves first, the arms 0.05 s later, the head 0.1 s later. Arms and head overshoot, then settle.
- `mark: 'heart'` (or `[kind, dx, dy]`, screen px from the head) draws a marker mark live beside the main character's head: `heart` · `tears` · `bang` · `question` · `anger` · `spark` · `speed` · `shock`. `erase: true` lets the felt eraser wipe it in the shot's last 0.4 s. Give about half the shots a mark: it is the whiteboard's own acting.
- `fx(P)` registers board drawings once, such as an easel sheet the floating marker draws on live. `over(g, t, P)` draws live story objects in front of the cast every frame. `P.hand(i)` and `P.head(i)` give board px, and `P.u` is the seconds into the shot.

## Cast (`characters/actors.js`)

| who | design | height |
|---|---|---|
| `lily` (child) | mustard tee with a stripe, navy shorts, auburn pigtails, a red bow, blush | 0.70 of Max |
| `nora` (woman) | brick-red dress, dark tights, a brown ponytail that swings after her moves | 0.94 |
| `max` (man) | the kit hero: teal shirt, navy trousers, black hair (`characters/cast.js` keeps `hero()` for the explainer films) | 1 |
| `gus` (elder) | olive cardigan with buttons, brown trousers, white side hair, round glasses, moustache, a cane, a slight stoop | 0.91 |

Every design is fixed: the same proportions and colours in every shot. To add a person, copy a `DESIGNS` entry and change its colours and sizes.

| acting (`act`) | what it does |
|---|---|
| `idle` | breathing, a small arm sway and a head drift; blinks every ~3.4 s (always on) |
| `walk`, `run` | stride cycle locked to `to` (no sliding), lean, bob; run has a flight phase |
| `sit` (`seat`: seat height in board px), `sitground` | on a chair or bench (feet may dangle: a child on a bench), or on the floor |
| `fall`, `lying`, `getup` | stumble with flailing arms, topple with gravity, bounce, lie flat; roll up, push, rise |
| `talk` (+ `talk: true` or `[u0, u1]`) | hand gestures; the mouth cycles A/E/O/M shapes about 9 a second |
| `point`, `wave`, `reach` (`target: [x, y]` board px), `give` | point has a wind-up, then an overshoot snap; reach and give aim the hand with a 2-bone arm |
| `cheer`, `jump`, `stomp`, `shrug`, `think`, `slump` | full-body gestures with squash (crouch) and stretch (lift) |
| `cry`, `laugh`, `scared`, `surprised`, `angry` | body language that matches the face: hands to the face and sobbing shoulders; hands on the belly and shaking; cowering and trembling; a jump back; a forward lean |
| `hug` (`partner: i`) | both arms wrap round the partner at the right height (child to adult works both ways) |
| `hand` (`partner: i`) | holds the partner's hand, standing or walking together |
| `'sit+cry'`, `'sit+talk'`, … | the legs and seat of the first act with the arms and head of the second |

| face (`ex`) | marks |
|---|---|
| `happy`, `content` (eyes shut, smile) | blush |
| `sad` | tears that keep running down the cheeks |
| `angry` | V brows, gritted teeth, a pulsing anger mark |
| `surprised` | raised brows, big eyes, an O mouth |
| `scared` | worried brows, tiny pupils, a wavy mouth, a sliding sweat drop and tremble lines |
| `laugh` | eyes shut in ^ shapes, a wide open mouth |
| `neutral`, `firm` | plain faces |

`ex` also takes keys: `[[0, 'happy'], [0.45, 'surprised']]`.

Props in a hand (`hold`): `cane` · `marker` · `bag` · `phone` · `paper` · `spool` · `coin` · `cup`. `back: true` draws a person from behind.

## Places (`sets/places.js`)

Each place is fully drawn before frame 0. It has a far layer (sky, back wall, skyline: parallax 0.55), a mid layer (floor and furniture, where the cast stands), a near layer (a soft foreground piece that bleeds off the bottom: parallax 1.45) and one light. Each place is painted up to 2600 px above the floor, so a wide shot or a tilt never finds empty board.

| `set` | what is in it |
|---|---|
| `home` | living room: striped wallpaper, a window with curtains, a shelf, pictures, a clock, a ceiling lamp, an armchair (seat 198 for an adult at s 0.72), a table lamp, a rug; near: a plant |
| `street` | sky, a ten-building skyline, pavement, a road with lane marks, a street lamp, a bench, a bin, a sign post, a tree; near: a hedge |
| `park` | sky with clouds, the sun or moon, hills, far trees, a big tree, a bench, a path, flowers; near: tall grass |
| `school` | a classroom: a board with a lesson, bunting, a clock, a window, desks, a teacher's table with a globe; near: a desk corner |
| `night` | a back porch at night: the house wall right behind the bench (siding, eave, door, a lit window, a lantern with its light pooled on the deck), stars and the moon over the roof, a garden tree and low neighbour houses (no tall buildings), a bench (seat 133); near: a picket fence; fireflies |
| `shop` | a corner shop: walls of stocked shelves, a SHOP sign on the counter front (never near the caption band or an edge), pendant lamps, a counter with a till, an apple crate; near: a basket |
| `bus` | inside a bus: a row of windows with the town outside, a handrail with straps, blue seats, a yellow pole; near: a seat back |

`time`: `morning` (gold, low sun) · `day` · `dusk` (warm, lamps lit) · `night`. The grade follows the time; a shot's `mood` overrides it (`cold` for the sad beat, `gold` for the payoff, `tense`).

## Camera and cuts (`engine/story.js`)

The camera frames the main character by its STANDING height: a sitting, lying or falling person keeps the scale of their standing self, so a seated pair or a fall is never blown up. Close-ups frame the face.

| `size` | main character | use |
|---|---|---|
| `establish` | 27% of the frame height | the place, a group, a fall |
| `wide` | 31% | **the default: wides carry the film** |
| `full` | 35% | two people |
| `medium` | 40% | one person acting (use rarely) |
| `ots` | 33% at frame right, with `cast[1]` nearer, seen from behind, head and body whole at the left (only the legs leave the bottom) | a conversation |
| `close` | the face 300 px tall | one short feeling beat, at most 2 per film |
| `xclose` | the face 440 px tall | at most once |

Framing rule (owner 12-11): the main character is at most 45% of the frame height on at least 70% of the film, and over 60% on at most 20%. The defaults keep you inside it. `tools/layout-check.mjs` fails a film that zooms in too long. `zoom: 0.9` widens a shot. `frame: 'L' | 'R'` puts the main character on a third. `at: dx` centres the camera on a point in the place.

| `move` | what it does |
|---|---|
| `still` | a slow 3% drift (never a frozen frame) |
| `push`, `pull` | in by 10%; out from 115% |
| `pan`, `panl`, `panr` | slides across the place |
| `tilt`, `tiltdown` | up from the feet to the sky; down from the sky to the cast |
| `truck` | tracks beside a walk or run; the far layer slides slower and the near layer faster (parallax) |
| `shake` | handheld shake with a small roll |
| `focus` | a rack focus: the place sharpens behind the sharp cast |

| `cut` (into the shot) | what it does |
|---|---|
| `hard` | a plain cut |
| `match` | keeps the main character's screen spot and size from the shot before (an action or shape match) |
| `whip` | a 0.3 s whip-pan in (crisp frames: story films never blend sub-frames, so nothing ghosts) |
| `smash` | a hard cut with a zoom kick and a short shake |
| `flash` | a quick white flash (0.12 s) |
| `dip` | dips through a colour across the cut in 0.4 s (`dip: '#2c3a52'`, never black) |
| `card` | a time jump: `card: 'NEXT MORNING'` written on a yellow note in the caption band for 1.3 s; the shot plays under it |

## Subtitles

The words sit in the caption band (y 285-505, x 108-918) in one fixed place, above every head. Each word is written by the floating marker as it is spoken (full dark ink, never grey), the active word gets a highlighter swipe, and a magnet pins the note. A page holds at most 2 lines and changes at a pause, at the end of a sentence or at a cut.

- **No voice yet:** each shot's `sub` is spread over the shot.
- **With a voice:** get word timings (`npx -y hyperframes@0.8.96 transcribe audio/voice.wav --json`, Whisper, or ElevenLabs alignment). Save them as `audio/words.js`, containing `window.WORDS = [{ "word": "Lily's", "start": 0.08, "end": 0.42 }, ...]`. Then uncomment its `<script>` line in `index.html`. Time the shots (`len`) to the voice.

## Sound

`index.html` marks where the sound goes: voice (track 0), music (track 1, volume ~0.14) and sound effects (track 2). Make the files and put them in `audio/`. Then add one line per file inside the `#root` div, next to the canvas. Each `data-duration` equals `DUR`. (The HyperFrames lint fails on an `<audio>` whose file is missing, even inside a comment. Add a line only once its file exists.)

```html
<audio id="voice" class="clip" data-start="0" data-duration="35" data-track-index="0" src="audio/voice.wav" data-volume="1"></audio>
<audio id="music" class="clip" data-start="0" data-duration="35" data-track-index="1" src="audio/music.mp3" data-volume="0.14"></audio>
<audio id="sfx" class="clip" data-start="0" data-duration="35" data-track-index="2" src="audio/sfx.wav" data-volume="0.6"></audio>
```

- **Voice:** use local Kokoro (`npx -y hyperframes@0.8.96 tts script.txt -o audio/voice.wav -v af_heart`), or an ElevenLabs file the user makes in their own account. Never ask for an API key.
- **Sound effects:** use `node ../../tools/sfx.mjs cues.json audio/sfx.wav --length 35` (see `../RENDER.md` section 4). Use one cue per visible event: a `whoosh` on each whip or smash, a `pop` on each card, a `thud` on a fall, a `riser` into the payoff, a `chime` on the win. Keep it to 1 cue a second under the voice. The marker drawing has its own foley: `node tools/foley.mjs film.js audio/foley.wav` (the strokes, the pen).
- **Music:** only tracks you hold a licence for. Keep it 18-22 LU under the voice. Mix it the way `../RENDER.md` section 4 shows.

## Pitfalls

- `cast[0]` must stand, sit or be big enough to measure. A lying hero is too small for the guard, so make the lying person an extra and frame someone standing.
- Keep story objects 65 px inside the frame (a kite, a sheet) and under the caption band: screen y > 520.
- Use `over()` to draw a story object in front of the cast. Board strokes (`draw`, `write`) sit behind the cast.
- One place per shot. A place is built once per `set` + `time` and reused by every shot that names it.
- Run `bash tools/vcheck.sh out.mp4` on every vertical film. It must print `vcheck: pass`.
