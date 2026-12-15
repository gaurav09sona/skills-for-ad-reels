# Kinetic type: the story pack (9:16 story films, 30-60 s)

A story film in this kit is ONE shot list. Cast, acting, places, camera, cuts and word-level subtitles are already code in the
kit, so you never invent people, rooms or camera work from zero. Plain files, plain steps: any agent (Claude Code, Codex,
Cursor) or a person can follow them. Nothing here needs a Claude-only tool.

**Type people.** This style's actors are words, so its people are built from type: the BODY of each person is a giant Archivo
Black glyph of their initial (Pip is a coral P, Maya a violet M, Dan a blue D, Gran a mint G) with an ink outline and a lit top
half, a cream head (the dot of an i), thick rounded strokes for limbs (the stem of an l), a rim from the scene light, contact and
cast shadow. The places are made of type too: towers whose windows are big readable letters (one 3-letter word a tower: INN, TEA, BUS), trees that
ARE a giant green Y, the BAKERY neon, an alphabet strip, book spines with letters, sound words that slam in
(`fx: ['SPLAT!', 0.75]`), time-jump cards of stacked words. The kit's 16:9 word films (STYLE.md) still work as before.

## Steps

1. **Copy the files** into your film folder (the kit root works):
   `cp templates/story.html index.html && cp templates/story-v.js film.js && cp templates/timings.js timings.js`
2. **Write the story first, in 5 beats**: hook (action already under way at frame 0 that states the premise) → build →
   turn (it goes wrong) → emotional payoff → ending beat. One hero, one prop that ties the beats together, cause before result.
3. **Write the shot list** in `film.js` (`FILM = [...]`), one entry per picture, 1-2 s each (a close-up 1-1.5 s, the last shot
   runs on under the end card). 30-60 s in total; `DUR` in film.js = `data-duration` in index.html.
4. **Check every shot before you build** (read it line by line):
   - names a `set` (one of the 6 places, 4+ different ones in a film), a `size`, a `move` and a `cut`;
   - every person in `cast` / `pairs` has an action (`acts`) and an emotion (`emo` / `emos`);
   - `hero` is the person the camera frames; the same hero carries most shots;
   - 70%+ of the film is `wide` or `medium`; `close` + `ecu` together at most 20% (2-3 beats);
   - neighbouring shots differ in set, size or move (a new picture every 2 s);
   - a `sub` line (or the voice timings) for every shot that has words.
5. **Voice and subtitles.** Make the voice (RENDER.md step 4: Kokoro, `npx hyperframes tts`, or the user's ElevenLabs file),
   then word timings: `npx -y hyperframes@0.8.96 transcribe audio/voice.wav --json > words.json` (or ElevenLabs alignment JSON),
   then `node tools/timings.mjs words.json > timings.js`. Set each shot's `d` so the cuts land on the words. Without a voice,
   leave `TIMINGS = null`: each shot's `sub` is spread over the shot. Subtitles sit in the band above every head, 1-3 words a
   line, the spoken word in amber. A cast member with `talk: true` moves the mouth while its shot's words are spoken.
6. **Sound design** (RENDER.md step 4): one cue per visible event, from the shot list: a run or cut `whoosh`, a fall or `fx`
   word `impact` / `thud`, a door or hug `pop` / `chime`, the card `swish`, the payoff `chime`. `node ../../tools/sfx.mjs
   cues.json audio/sfx.wav --length <DUR>`, a CC0 music bed under it at 0.12, mixed into `audio/mix.wav`; uncomment the
   `<audio>` line in index.html. The demo's cues are in `audio/cues.json` (music: Komiku "Tea with Granma", CC0, from the
   ReelStyles music library); its mix: `ffmpeg -i music.ogg -i audio/sfx.wav -filter_complex "[0]atrim=0:36,afade=t=out:st=33.5:d=2.5,volume=0.32[m];[m][1]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-16:TP=-1.5" audio/mix.wav`.
7. **Render and check**: `bash tools/render.sh out.mp4` (lint, layout check before the render, then vcheck). Fix every line it
   prints and run it again. Then look at a contact sheet: `ffmpeg -i out.mp4 -vf fps=1,scale=180:320,tile=9x4 -frames:v 1 sheet.jpg`.

## A shot

```js
{ d: 2, set: 'street', mood: 'dusk', size: 'wide', move: 'follow', cut: 'hard', hero: 'pip', sub: "Pip had one job:",
  cast: [{ id: 'pip', x: 260, z: 0.76, acts: [[0, 'run'], [1.4, 'fall']], emos: [[0, 'happy'], [1.5, 'sad']], hold: 'box', holdUntil: 1.5 }],
  pairs: [{ hug: ['pip', 'maya'], x: 540, z: 0.76, at: 0.2 }],      // or { hands: ['pip', 'dan'], x, z, acts: [[0, 'walk']] }
  props: [['bench', 560, 0.75, seatFor('pip', 'park', 0.76)], ['lamp', 160, 0.3]],
  over: { id: 'maya', side: -1 },          // size 'ots': whose shoulder is in the foreground
  fx: ['SPLAT!', 0.75, 560, 760],           // a sound word slams in at 0.75 s (x, y on screen)
  world: (t, S) => { /* your own drawing in the subject plane: a thrown object, a moving prop */ } }
{ d: 1, card: ['THAT', 'NIGHT'], col: PAL.violet, cut: 'dip' }     // time-jump card
```

Times inside a shot (`acts`, `emos`, `at`, `fx`) are seconds from the shot's start. `x` is in frame pixels (0-1080, the set
is wider for camera moves), `z` the depth 0 (back wall) - 1 (front): 0.6-0.8 for people. `mood` changes the time of day.

## Function table

| Kind | Name | What it does |
|---|---|---|
| Cast (`characters/people.js`) | `pip` child · `maya` woman · `dan` man · `gran` elder | fixed designs in `PEOPLE` (colours, proportions, hair, `tag` = the glyph that is the body); add your own with the same keys |
| | `actor(id, t, o)` | one person standing on the floor at `o.x, o.base`; acts, emotions, talk, hold, reach (IK), role for the layout check |
| | `actorState(id, t, o)` | the same maths without drawing: position, head, box (cameras aim with it) |
| | `hug(a, b, t, o)` / `hugOpts` | two people hug; a tall one bends down to a child (`hugLow`); `walkIn` px/s walks a in first |
| | `holdHands(a, b, t, o)` / `handsOpts` | side by side, hands meet between them (2-bone IK), walking or standing |
| | `ktCake(x, base, w, t, o)` | the demo's prop: cake, `box: true`, `squashed: k`; any prop: `hold: (w, lw, u) => draw` |
| Acting (`ACT`) | `idle` | breathing, weight shift, blinks (every ~3 s, per character) |
| | `walk` · `run` | stride phase follows the distance walked (feet never slide), arms swing opposite, head lags, hair follows |
| | `sit` · `kneel` | seated (give the bench `seatFor(id, set, z)`), one knee down (adult to child height) |
| | `fall` · `lie` · `getup` | stumble with arms flying, tip over faster and faster, land with a bounce; lie breathing; get up through a kneel |
| | `talk` | hand gestures; with `talk: true` the mouth runs A / O / E / M shapes on the spoken words |
| | `point` · `wave` · `cheer` · `jump` · `stomp` | anticipation first (the arm pulls back, the body crouches), spring overshoot after |
| | `hug` · `hugLow` | arms wrap with a squeeze, the pair sways |
| Faces (`EMO`) | `neutral` · `happy` · `sad` · `angry` · `surprised` · `scared` · `laughing` | brows, eyes (whites when wide), mouth; sad = tears running, angry = red face + teeth, scared = tremble + sweat, laughing = closed eyes + bounce; each adds a posture |
| Places (`sets/places.js`) | `home` · `street` · `park` · `school` · `nightext` · `shop` | 4 depth layers each (far p 0.12, mid p 0.45, subject p 1, blurred near p 1.6), one light, air, grade, grain |
| | `mood` | `day` · `dawn` · `dusk` · `night` · `hearth` · `gold` · `cold` · `neon` · `storm` (time of day + light position) |
| | `ktFurniture(kind, ...)` / `props` | `table` (`'bowl'`, `'book'`) · `counter` (sign text) · `bench` · `desk` · `sofa` · `door` (open 0-1 or `(t) => k`) · `oven` · `plant` · `tree` · `cake` · `squashed` · `lamp` · `sign` · `board` · `block` · `plinth` |
| Shot sizes (`engine/story.js`) | `wide` (default) | hero whole at ~30% of the frame height, everyone fits, feet at y ~1670, the place around them |
| | `medium` · `ots` | hero whole at ~40%; `ots` adds `over` as a soft, bigger figure in the foreground, whole and inside the frame (never cut by an edge) |
| | `close` · `ecu` | the whole figure on its floor at ~50% / ~56% (pushes go a little past): short beats only, the face reads, nothing is cropped |
| Camera moves | `push` · `pull` · `pan` · `tilt` · `truck` · `follow` · `shake` · `focus` · `rack` · `drift` | combine with `+` (`'follow+push'`); `truck` = parallax (far layers move less); `focus` / `rack` = background blur |
| Cuts | `hard` · `match` · `whip` · `smash` · `flash` · `dip` · card shot | `match` keeps the hero's screen x; `whip` (`whipDir`) whips the place in behind the hero; `smash` shakes on the `fx` hit; `flash` 0.14 s cream; `dip` 0.3 s from `dipCol` |
| Text | `sub` / `TIMINGS` · `fx` · `card` | word-level subtitles (spoken word amber) · sound words · time-jump cards |
| Grade | `gradeTrack([[t, mood, blend]...])` | the colour turn across the film (cold in the low point, `gold` at the payoff) |

## Framing (owner 12-11) and the checks

- Wide shots carry the film: the whole character at 25-45% of the frame height with the place around them on at least 70% of
  the film; close-ups (character over 60% of the height) at most 20%. `SIZES` in `engine/story.js` defaults to exactly this;
  `tools/layout-check.mjs` fails a film that breaks it.
- Everyone whole and inside the frame, feet on the floor (every size fits the figure with a 150 px side margin; `close` / `ecu`
  frame the hero alone, so leave other people out of those shots). Signs and shop words stand whole inside the frame: put a
  word on a prop (`sign`, `counter`) in the subject plane, never on a strip that runs past the edges.
- Subtitle words keep a half-letter gap (the ink stroke eats the rest); a sound word (`fx`) is hidden under the end card.
- One light per place: a warm pool on the floor where the cast stands, the floor dark around it, a rim on every figure.
- Subtitles stay in the band y 300-470: the camera keeps every head below it.
- Frame 0 is mid-action; a new picture every ≤ 2 s; hard cuts (no long crossfades, no wipes).
