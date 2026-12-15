# Story films with this kit (9:16, 30-60 s)

Animated stories: a cast that acts, six-plus places, film camera work, cuts, word-by-word subtitles and a sound track. Everything is plain JavaScript in this folder, so any coding agent can follow these steps (Claude Code, Codex, Cursor, or you by hand). No special tools, no video model.

The demo `templates/story-v.js` ("The Lantern", 35 s) uses every part below. Read it once before you write your own.

## Steps

1. **Set up.** In the kit folder: `cp templates/story.html index.html` and `cp templates/story-v.js film.js`.
2. **Write the story first, in 5 beats**, one line each: hook (0-2 s: something already happening that states the topic), build, turn, payoff (the emotional moment), ending beat. One hero carries all of it. Keep strict time order: no flashbacks. A time jump forward is fine (`cut: 'time'`).
3. **Write the SHOT LIST** in `film.js`: one object per shot, 1.6-2.6 s each (a new picture every 2 s), 30-60 s in total. Every shot names:
   - a **set** (`home street park school yard bus shop`) and a **time** (`day dawn dusk evening night sad warm gold`),
   - the **cast**, each with an **act** (what they do) and an **ex** (their face),
   - a **size** and a **move** (the camera),
   - the **cut** into it and its **sub** (the words, at most about 8; they show 4 at a time).
4. **Check the list before you build.** Go through every shot and tick: set, act, emotion and move are all named; the hook shot is already moving at frame 0; at least 70% of the film is `wide`, `full`, `two`, `medium` or `ots` (the figure whole and small, the place around it); `close` and `ecu` are short beats (at most a quarter of the film, `ecu` at most twice); no two shots in a row with the same set and size; the payoff is in a warm grade (`ember` or `gold`).
5. **Build and look.** Set `data-duration` in `index.html` to the sum of the `dur` values (the console warns when they differ). Look at stills (`npx -y hyperframes@0.8.96 snapshot . --at 1,5,9,13 -o snapshots`), fix, repeat. Then `node tools/layout-check.mjs .` must print nothing (edges, faces, labels, framing).
6. **Sound.**
   - Voice (optional): record or generate it (RENDER.md section 4: Kokoro for free, or your own ElevenLabs file). Get word timings (`npx -y hyperframes@0.8.96 transcribe audio/voice.wav --json > words.json`, or Whisper, or the ElevenLabs alignment), then `node tools/words.mjs words.json > words.js`, add `<script src="words.js"></script>` before `film.js`, and call `storyFilm(SHOTS, { words: WORDS })`. Subtitles and mouths (`says: true`) then follow the voice; time each shot's `dur` to its line.
   - Sound effects: `node tools/story-cues.mjs . > audio/cues.json` (one cue per cut, fall, jump, scare and the payoff; add your own with `sfx: [{ t: 0.4, s: 'thud' }]` on a shot), then `node ../../tools/sfx.mjs audio/cues.json audio/sfx.wav --length <film s>`.
   - Music: a track you hold a licence for, or a pad from ffmpeg (the demo: three chords, minor at the turn, warm at the payoff; see the command in the next section).
   - Mix to `audio/mix.wav` (RENDER.md) and un-comment the `<audio>` line in `index.html`.
7. **Render**: `bash tools/render.sh` (layout check, render, then `tools/vcheck.sh`). Pull a contact sheet and look at it: `ffmpeg -i out.mp4 -vf fps=1,scale=180:320,tile=9x4 -frames:v 1 sheet.jpg`.

Demo sound, exactly as made:

```sh
node tools/story-cues.mjs . > audio/cues.json && node ../../tools/sfx.mjs audio/cues.json audio/sfx.wav --length 35
ffmpeg -y -f lavfi -i "aevalsrc='0.16*(if(lt(t,14.6),sin(2*PI*110*t)+0.7*sin(2*PI*164.8*t)+0.5*sin(2*PI*220*t),if(lt(t,25),sin(2*PI*103.8*t)+0.7*sin(2*PI*155.6*t)+0.5*sin(2*PI*207.7*t),sin(2*PI*130.8*t)+0.7*sin(2*PI*196*t)+0.5*sin(2*PI*261.6*t)+0.3*sin(2*PI*329.6*t))))*(0.75+0.25*sin(2*PI*0.25*t))':s=44100:d=35" -af "lowpass=f=900,tremolo=f=0.5:d=0.25,afade=t=in:d=0.3,afade=t=out:st=33:d=2" audio/music.wav
ffmpeg -y -i audio/music.wav -i audio/sfx.wav -filter_complex "[0]volume=0.5[m];[m][1]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-18:TP=-1.5" audio/mix.wav
```

## A shot

```js
{ beat: 'payoff', set: 'home', time: 'ember', setOpts: { lamp: 0, doorX: 850, door: open(0, 0.4), doorLight: open(0, 0.4) },
  dur: 2.0, size: 'two', move: 'drift', cut: 'flash',
  cast: [{ who: 'woman', x: [850, 760], act: 'walk', hold: 'lantern', ex: 'happy' },
         { who: 'elder', x: 604, dir: 1, seat: 58, act: 'idle', ex: [[0, 'sad'], [0.9, 'surprised']] }],
  sub: 'She brought the light back' },
```

`cast[0]` is the lead (the camera frames on it; `lead: 1` picks another). Positions are in the place's logical units: floor at y 800, most furniture between x 150 and 900. At the default sizes a frame shows about 1.6 times the lead's height across, so keep the cast of one shot within about 250 units of each other.

## The cast (`characters/cast.js`)

| who | design | height |
|---|---|---|
| `child` | Mia, about 7: big head, short limbs, small ponytail | 175 |
| `woman` | Mia grown up (or any woman): long ponytail | 253 |
| `man` | Theo: the tallest, a three-spike tuft | 269 |
| `elder` | Grandpa Abe: bent back, glasses, grey moustache, side hair, a cane | 238 |
| `pip` | the classic one-eyed Pip of the metaphor films | 255 |

All of them are the kit's white round-head figure: no outfits, one figure colour. The designs are fixed; use them as they are in every shot.

Cast options: `x` (a number, or `[from, to]` to walk or run; the steps follow the distance, so feet never slide), `move: [t0, t1]` (when they walk), `dir` (1 faces right, -1 left), `act`, `ex`, `at` (when the act starts), `hold: 'lantern' | 'phone'`, `holdHand: 1` (the far hand), `lit: 0..1` (the lantern), `with: index` (hug or hold hands with that cast member), `says: true` (the mouth talks with the words), `seat: 62` (sits on a seat that high; a child's feet dangle and swing), `legs: 'kneel' | 'crouch'` (keeps those legs under any upper-body act), `z` (draw order).

## Acting (`ACT` in `characters/cast.js`)

Every act is a function of time with eased keys. The engine adds overlap and follow-through to all of them: the arms trail the body by 0.06 s, forearms and head by 0.12 s, and keys ease with a small overshoot. Idle breathing and blinks run on every figure all the time.

| act | what it does |
|---|---|
| `idle` | breathing, weight shift, blinks |
| `walk` / `run` | stride from the distance travelled; run bounces, pumps the arms, swings the ponytail |
| `sit` / `stand` | down into a seat (lands with a small squash) / up again |
| `fall` / `getup` | trip, arms fly up, gravity, landing squash, lying flat / back up through a kneel |
| `kneel`, `crouch` | one knee down (adult to child) / curled up hugging the knees, rocking |
| `talk` | beat gestures, nods; mouth shapes from the words |
| `point`, `pointup` | wind-up then point ahead / at the sky |
| `wave` | arm up, forearm waving |
| `hug` | leans in; both hands reach the partner's back (2-bone IK) |
| `hands` | holds hands with `with` (IK to a shared point), standing or walking |
| `cry` | hands to the face, sobs shaking the shoulders, face `cry` |
| `laugh` | leans back, bounces, face `laugh` |
| `scared` | jumps back, trembles, face `scared` |
| `cheer` / `jump` | crouch, jump, land with squash |
| `hold`, `give` | holds the prop / holds it out to someone |
| `lookup`, `turn`, `sleep` | looks up / turns around / dozes in a seat |

A sequence in one shot: `act: [[0, 'walk'], [0.45, 'scared']]` (blends 0.2 s between acts).

Faces (`ex`): `calm happy sad cry angry surprised shock scared laugh firm`. `sad` has a tear, `cry` streams of tears in the light's colour, `scared` trembles, `angry` has the mark. A list `[[0, 'sad'], [0.9, 'happy']]` changes face inside the shot.

## Places (`sets/places.js`)

Each place is a whole lit set in 3-4 depth layers (back 0.08-0.3, middle 0.55-0.8, subject 1, a dark foreground piece 1.35) with one light and moving air. The time of day is the shot's `time`.

| set | what is in it | setOpts |
|---|---|---|
| `home` | wallpaper, window with the town outside, shelf, family picture, clock, door, pendant lamp, armchair, table, rug, sofa in front | `lamp` 0..1 or a function, `door`, `doorLight`, `doorX`, `chairX`, `chairDir`, `tableX`, `windowX` |
| `street` | skyline, row houses with lit windows, pavement, kerb, lamps, bench, bus stop, bin, railing in front | `lamps: [{ x, on }]`, `stopX`, `benchX`, `air: 'rain'` |
| `park` | peaks, hills and trees, big tree, bench, path, pond with ripples, a lamp at night, grass in front | `benchX`, `lampX`, `treeX`, `pondX` |
| `school` | chalkboard with drawings, clock, tall windows, coat hooks, desks and chairs, a desk in front | `boardX`, `desks: [x, ...]` |
| `yard` | big moon and stars, the house with its lit window, door, steps and porch light, fence, fireflies | `lamp`, `door`, `doorLight`, `windowLit`, `houseX` |
| `bus` | windows with the town sliding past, seats, poles, swaying straps, the floor bobbing | `seats: [x, ...]`, `speed`, `brake: t`, `still` |
| `shop` | shelves of jars, counter with a till, hanging lamps, OPEN window, a crate in front | `counterX` |

All places take `gy` (floor), `air` (`dust fog embers rain snow` or `false`), `props: false`, `front: false`. New props for any place: `armchair busStop chalkboard wallClock familyPicture doorway shopShelf seat`, plus the kit's set props (STYLE.md). A shot's own key prop goes in `props: (L, gy, shot) => { ... }` (the demo stands a lit lantern on the bench).

## Camera and cuts (`engine/story.js`)

| size | the lead's STANDING height (a crouch or a seat reads smaller, never zooms in) | use |
|---|---|---|
| `wide` | 30% | establishing, the place is the picture |
| `full` | 34% | the default: whole figure, room around |
| `two` | 33% | frames the group |
| `medium` | 39% | acting reads, still head to feet |
| `ots` | 31% | over the shoulder: the other character soft, back to us, half under a lower corner (36% tall) |
| `close` | 44% | a short face beat (still the whole figure) |
| `ecu` | 50% | 1-1.5 s, at most twice a film |

Owner rule (12-11): wide shots carry the film. The whole character at 25-45% of the frame with the place around it on at least 70% of the film; over 60% on at most 20%. These defaults keep you inside it; `tools/layout-check.mjs` fails a film that is not.

| move | one line |
|---|---|
| `drift` | never fully still (the default) |
| `push` / `pull` | `CAM.push(0.8, 1.05)` in on the act / `CAM.pull(1.08, 0.8)` out to reveal the place (big enough that the two 1-s stills of a shot differ) |
| `pan` | `CAM.pan(150, 0)` sweeps onto the subject |
| `tilt` | `CAM.tilt(-130, 0)` from the sky or ceiling down |
| `truck` | travels with the walkers; the layers slide past (parallax) |
| `shake` | handheld |
| `focus` | rack focus: the world behind goes soft |

Join two with `+` (`'push+shake'`) or pass a list (`move: [CAM.pan(-30, 0)]`). Fine control per shot: `frac` (lead height share), `feetY` (screen y of the feet), `screenX`.

| cut (into the shot) | what you see |
|---|---|
| `hard` | a plain cut |
| `match` | the subject lands where it was in the last shot |
| `whip` | the camera slams sideways out and in, speed lines (0.2 s) |
| `smash` | a punch-in with a shake: quiet to loud |
| `flash` | a short burst of the scene's light |
| `dip` | dips through a dark colour of the grade (never black) |
| `time` | `card: '20 YEARS LATER'` over the new shot for 1 s |

## Rules the engine keeps for you

- Subtitles sit in the band above every head (y 270-500), at most 4 words, the spoken word in yellow, 64+ px, complete from their first frame.
- Every figure stands on the floor with a contact shadow and a rim from the scene light; a held lantern becomes the key light.
- Feet never slide (steps follow distance); nothing moves as one stiff piece (overlap on every act).
- Set decor high on the wall or in the sky (clock, moon, sun, pendant lamp) moves out of the caption band or is left out (`bandY()` in `sets/places.js`): nothing crosses the words. Use `orbSafe()`, `clockSafe()`, `pendantSafe()` for your own high decor.
- Two figures that touch (hug, hold hands) get a keyline in the ground colour (`gap` in `figure()`; any cast entry can ask for it with `gap: true`), so they read as two people, never one white shape.
- `hold: 'phone'` puts the hand on the cheek by IK on the current pose (walking, scared, still); the arm never crosses the head.
- A figure that cries, laughs or flinches while holding the lantern keeps the lantern hand down; the lantern is a hurricane lantern (grey bail, cap, glowing globe with a flame, fuel base) so it reads at phone size.
- Change something inside every shot (an act sequence like `[[0, 'idle'], [0.8, 'lookup']]`, an `ex` change, a walk) and keep shots 1.4-2.4 s: a 1-s contact sheet must never show two stills alike.
- End card: the last shot keeps playing under it (`storyFilm(SHOTS, { end: ['Made with', 'ReelStyles'] })`).
