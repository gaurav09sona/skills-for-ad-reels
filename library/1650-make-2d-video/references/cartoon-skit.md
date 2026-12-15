# Cartoon skit Reels (style `cartoon`)

The second look of the studio: **bright, flat cartoon with thick black outlines**, big round heads with detailed expressive faces, hair and clothes on thin stick limbs, daylight rooms. Characters **speak their own lines** (mouths synced to the dialogue) and one bold caption word appears at a time. It's built for 10–60 s Facebook / Instagram Reels and TikTok skits: setup → twist → reaction.

The cinematic look (style-bible.md) and this one share the same engine, timeline, renderer and sound. Pick one per video and don't mix them.

## 1. Inputs
- **Dialogue script (required).** One spoken line per row: `NAME (emotion): text` or `NAME [emotion]: text`. A row without `NAME:` continues the previous speaker. `NARRATOR:` lines are fine. Keep words exactly as spoken.
  ```
  GIRL (crying): Honey, before I die, I have to confess.
  I cheated with your brother, your father, and your best friend.
  BOY (flat): I know, honey. That's why I poisoned you.
  GIRL (shocked): AAAH!
  ```
- **Voice:** either the user's recorded or exported dialogue audio (`--voice`), or generated voices with `tools/tts.py` (ElevenLabs or OpenAI key in the environment). `--provider google` uses Google Cloud Text-to-Speech (`GOOGLE_TTS_API_KEY`). Default to the premium **Chirp 3 HD** voices, the most natural ones (male: `en-US-Chirp3-HD-Charon`, `Puck`, `Fenrir`, `Orus`, `Algieba`, `Iapetus`; female: `Kore`, `Aoede`, `Leda`, `Zephyr`, `Sulafat`, `Gacrux`), set in `input/voices_google.json`. They give exact line timings and estimated word timings. `en-US-Neural2-*` voices sound plainer but give exact word timings; the key must allow the Cloud Text-to-Speech API). `--provider espeak` makes free, offline, robotic **draft voices** for previews (needs `espeak-ng`; voices in `input/voices_espeak.json`); replace them before publishing.
- **Characters:** the number and looks change per video. Use the user's descriptions, or invent them from the script.
- **Locations:** use the user's list or derive it from the script. Prefer `library/sets/` and extend or add sets there so later videos can reuse them.

## 2. Pipeline (inside `aitrends-2d-studio/`)
```bash
python tools/new_project.py --preset reels --name <slug> --script "<dialogue.txt>" [--voice "<audio>"] --title "<title>"
# voices: EITHER the user's audio (given with --voice) ...
python tools/transcribe.py --project projects/<slug> --lang en --model small     # aligns the script + tags speakers
# ... OR generated voices (exact word timings, no Whisper):
python tools/tts.py --project projects/<slug> [--provider elevenlabs|openai] [--model eleven_v3]
python tools/beats.py --project projects/<slug> --target 2.0
```
- The `reels` preset sets 9:16, 1080×1920, 30 fps, style `cartoon`, `bars: none`, one-word captions (`captionStyle {y: 0.66, max: 1, size: 104}`), quieter music (−22 dB) and louder SFX.
- `transcribe.py` with a dialogue script tags each word with its `speaker` and writes `timeline/lines.json`. If the timeline came from `parse_script.py` or was edited by hand, run `python tools/dialogue.py --project projects/<slug>` to tag it.
- **Voices file** `input/voices.json` maps speaker to voice id. It's created with defaults on the first `tts.py` run. Tell the user which default went to which character, and offer to change them (ElevenLabs voice ids from their Voice Library; OpenAI voices: alloy, ash, coral, echo, fable, onyx, nova, sage, shimmer). `eleven_v3` turns the `(emotion)` tag into an audio tag (crying, whispers, laughs…).
- Never print, log or save the API key.
- A word with `"cap": false` in `words.json` is spoken but not captioned (screams, gasps, sound words).
- **On-screen text options (config.json):** `captionStyle: {preset: 'word' | 'phrase' | 'boxed' | 'subtitle'}` (plus `y`, `size`, `max`, `boxColor`), `captions: false` for none, `hook: "Husbands be like 😂"` (a top banner for the whole video; a shot's `"hook": false` hides it), `watermark: "@channel"` (small text in the lower middle). Emoji need the Noto Color Emoji font (bundled with most desktops; Linux: `fonts-noto-color-emoji`).
- **Reaction-clip ending:** `python tools/outro.py --project projects/<slug> --clip <user's own clip> --dur 3.5` appends it, giving `out/<title>_outro.mp4`. Only use clips the user owns or has licensed.

## 3. Skit structure and pacing
- **Hook in the first 1–2 s:** open on the most dramatic line or a reaction, never on a title card.
- **Shots:** 3–8 for a 10–30 s skit, with a median of 2–3.5 s. Cut on line changes: whoever starts talking usually gets the cut.
- **The twist line** gets its own medium shot on the speaker (deadpan reads funny).
- **The ending** is a giant reaction close-up (`toonFace`, shocked, sob or furious) with a camera punch-in and shake, plus an `impact` or `stinger` SFX. Hold it 1.5–2.5 s. A loopable ending is good for Reels replays.
- Optional "Follow for more" end card: `UI.bigLine` on a flat colour, 1.5 s, `captions: false`.
- Use 9:16 framing: medium two-shots and close-ups, and keep faces in the middle 60% of the height.

## 4. Safe zone (Facebook / Instagram Reels)
The app UI covers about the **top 14%** (header) and the **bottom 35%** (caption, profile, buttons), plus a strip on the right (like/comment/share). Keep faces between about 15% and 62% of the height, and keep captions at ~0.62–0.70 (default 0.66). Don't put important things in the right 12%.

## 5a. The library (use it before writing anything new)
- **People:** `library/cast/people.js` holds 22 base people (#1–#22: men, women, kids, teens, plain stickmen). **Roles:** `library/cast/roles.js` holds 22 kits (R1–R22: doctor, nurse, surgeon, mechanic, police, chef, teacher, student, office worker, boss, receptionist, delivery rider, farmer, builder, waiter, reporter, burglar, patient, bride, groom, cleaner, shopkeeper).
  `person('man_beard', 'mechanic', { hatColor: '#3a6ea5', name: 'BOB' })` keeps the person's face, hair and build and swaps the clothes for the role's (plus its hat and tool). Tweaks: any character option, `add: [...]` or `remove: [...]` accessories, `prop: null` for no tool.
- **Locations:** `library/sets/catalog.js` holds 30 presets: `loc('street_night')(g, t, cam, extraOpts)` or `loc(20)`.
- **Pictures:** `library/catalog/people.png`, `roles.png` and `locations_01–04.png`. Refresh them with `python tools/catalog.py`.
- **Saving new things:** `library/cast/my_people.js`, `my_roles.js`, `library/sets/my_locations.js` and `library/sets/my/*.js` (numbers from 101). These are never overwritten by plugin updates. See `library/README.md`.

## 5. Characters: `engine/toon2d.js`
```js
import { drawToon, toonFace, sitBed, withArms, spread, TPROPS } from '/engine/toon2d.js';
import { POSES, posesAt, breathe, walkPose } from '/engine/rig2d.js';    // all 28 poses work for toon figures
import { speakerTalk } from '/engine/core.js';

drawToon(g, { x, y: GY, s: 1.5, facing: -1, ch: BOY, expr: 'deadpan', t: info.globalT,
  pose: breathe(posesAt(t, [[0, 'stand'], [1.2, 'crossArms']]), t, 1, 2),
  talk: speakerTalk('BOY', info.globalT), blink: (info.globalT % 3.3) > 3.18, look: [-0.5, 0.3], prop: TPROPS.phone });
toonFace(g, E.W / 2, E.H * 0.44, 380, { ch: GIRL, expr: 'shocked', t: info.globalT, talk: 0.8 });   // giant close-up, front view
```
- **Size:** a figure is ~420 units tall at `s = 1`. In 9:16, wides use `s` 1.2–1.5, medium shots use a camera zoom of 1.6–2.2, and close-ups use `toonFace` with R 300–420.
- **Talking:** `talk: speakerTalk('NAME', info.globalT)` moves only that character's mouth, while their own words play. Listeners get `talk: 0` and react with expressions.
- **Expressions:** `neutral smile happy laugh sad cry sob worried nervous scared surprised shocked angry furious deadpan bored smirk evil suspicious thinking confused disgusted love embarrassed sleepy dead`. Change them on the beat of the words. Crying characters keep `cry` while talking: the mouth becomes a grimace with teeth.
- **Poses:** any `POSES` name. `sitBed` is for sitting up in bed (y = mattress top + ~100·s). `withArms(sitBed, 'talk')` keeps the body of one pose and the arms of another. `spread(n, cx, width)` gives x positions for a group of any size.
- **Characters (`scenes/cast.js`)**, one object each, identical in every shot:
  `{ name, skin: white|toon|light|tan|brown|dark|'#hex', hair: none|spiky|short|buzz|side|bob|long|ponytail|pigtails|bun|curly|afro|mohawk|messy, hairColor: black|brown|blonde|red|grey|white|'#hex', top: hoodie|tshirt|shirt|sweater|jacket|suit|dress|tank|gown|labcoat|overalls|police|scrubs|none, color, color2, legs: '#hex'|null, skirt, shoes, accessory: [glasses|sunglasses|sunglassesUp|cap|beanie|bow|headband|earrings|necklace|tie|mask|hood|bandage|plaster|cast|apron|hivis|chefHat|nurseCap|hardHat|policeCap|veil], accColor, hatColor, apronColor, vestColor, tieColor, prop (a default tool), shirtText, textColor, facial: beard|mustache|stubble|goatee, lashes: true, lips: '#hex', age: kid|adult|old, kid: true, build: slim|normal|big, height: 0.85–1.15 }`
- **Telling characters apart:** give every character a different top colour, plus a different hair style or accessory. With 5 or more characters, also vary skin, hair colour, build or height. Kids use `kid: true`; grandparents use `age: 'old'` with grey hair.
- **Props:** `TPROPS.phone oldPhone cup glass letter knife gun flashlight match clipboard mic flowers bag ring wrench spatula baton notebook tray box broom` (held in the near hand; `match` has an animated flame). `flame(g, x, y, s, t)` draws fire anywhere.
- **Archetypes:** burglar = black hoodie + `accessory: ['mask', 'hood']` + gun or flashlight; pure stickman = `skin: 'white', top: 'none'`; injured = `bandage`, `plaster`, `cast`.

## 6. Sets: `library/sets/` and `engine/toonkit.js`
Prefer `loc('<preset id>')` (§5a); the set functions below are what the presets call. New sets added in 0.4.0: `hospitalWard` (`beds`, `beds[]`, `front`), `hospitalCorridor` (`signs`), `highway` (`sky`, `speed`, `car`), `villageRoad`, `garage` (`carColor`, `sign`), `shop` (`counterTop`, `front`), `policeStation` (`behind`, `desk`).

Ready-made sets (each `name(g, t, cam, opts)` returns `{ GY, CX, … }`):

| set | returns | options |
|---|---|---|
| `hospital` | `bed {x, w, top, headX, footX}`, `front(g)` | `sky`, `bedX`, `blanket`, `flatline` |
| `bedroom` | `bed`, `front(g)` | `sky` (night default), `blanket`, `wall` |
| `livingRoom` | `sofa {seat}` | `sky`, `wall`, `sofaColor` |
| `kitchen` | `table {top}` | `steam`, `tableX`, `table:false` |
| `office` | `desk {top}` | `sign`, `sky`, `deskX` |
| `classroom` | — | `board: ['text']`, `desks:false` |
| `restaurant` | `table {top}` | `sky`, `wall` |
| `street` | — | `sky: day|sunset|night`, `car`, `carColor` |
| `park` | `bench {seat}` | `sky`, `benchX` |
| `clinic` | `desk {top}`, `deskX` | `deskX`, `behind: g => …` (draw the doctor behind the desk) |
| `morgue` | `table {x, top}` | `bodyX` |
| `hotelRoom` | `bed`, `front(g)`, `phoneAt` | `sky`, `ringing`, `bedX` |
| `reception` | `deskTop`, `front(g)` (the counter, drawn after the receptionist) | `sign` |
| `carNight` | `seat` (sit people at `seat + 104·s`) | `speed` (city lights streaming past) |
| `village` | — | `sky` |
| `carFront` | `seat`, `driverX`, `passengerX`, `front(g)` (dashboard and wheel) | `sky`, `speed`, `driverSide` |
| `interrogation` | `tableTop`, `front(g)` (the table) | `sway`, `cup`, `folder` |
| `office` | `desk` | `behind: g => …`, `computer: false`, `computerDX`, `sign`, `wall` |
| `restaurant` | (as above) | `behind: g => …` (diners drawn behind the table) |
| `gymReception` | `counterTop`, `front(g)` (the counter) | `sign` |
| `artGallery` | `canvas {x, y, w, h}` | `tag` (price tag on the blank canvas, e.g. `'$5'`), `blankX` |
| `darkRoom` | `dark(g, [x, y], r)` (radial blackout, call last) | `phoneOnMonitor`, `deskX`, `top` |
| `callCenter` | `desk {top}` | `behind: g => …` (agent behind the desk), `sign` |
| `beach` | `GY` (sand line) | `sky: day|sunset` |

New props (`TPROPS`): `metalDetector`, `disk`, `fork`; accessory `headset`. Location presets #35–40: `gym`, `art_gallery`, `dark_room`, `call_center`, `beach`, `beach_sunset`.
| `houseFire` | — | `fire` (0..1) — night street, burning house, fire truck with flashing lights |
| `airportSecurity` | `archX`, `arch(g)` (draw after the passenger), `beltTop` | `alarm`, `archX` |
| `fortuneTent` | `tableTop`, `ball {x, y, r}` | `behind`, `crack` (0..1), `glow`, `tableX` |
| `weddingHall` | `archX`, `frontRowSeat {x, y, s}`, `front(g)` | `guests`, `frontRow`, `rows` |
| `poolside` | `waterY`, `poolX`, `loungerSeat` (pose `LOUNGE`), `water(g, x, w)`, `front(g)` | `sky`, `sign` |
| `dentalClinic` | `chair {x, y, s, pose: RECLINE, head}`, `front(g)` | `chairX`, `lamp`, `sky` |
| `heavenGate` | `leftX`, `rightX`, `signs` | `signL`, `signR`, `lineReact: 'stand' \| 'facepalm'`, `lineCount` |
| `gymFloor` | `tmX`, `tmTop`, `tmFront(g)`, `doorX`, `exitX`; export `treadmill()` | `speed` (>10 = MAX), `doorOpen`, `exitOpen` (0..1), `logo` |
| `policeStation` | (as above) | `fan: true`, `wall` |

| `bank` | `windowX`, `counterTop`, `seats` (waiting view), `front(g)` | `view: 'counter' \| 'waiting'`, `serving`, `behind`, `empty` |
| `libraryHall` | `deskX`, `deskTop`, `front(g)` | `sign`, `behind`, `deskX`, `sky` |
| `petShop` | `cages: [{x, y, s}]` (parrot perches), `cageFront(g)` | `prices`, `spotlight`, `sign`, `banner` |
| `safari` (+ `dustCloud(g, x, y, t, size, dir)`) | `front(g)` (grass over feet) | `sky`, `jeep`, `dust` |
| `mars` | `door {x, y}`, `front(g)` | `doorOpen`, `flag` (`{x, colors}`), `dust`, `rocket` |
| `barberShop` | `chair`, `bench`, `mirror`, `inMirror(g, fn)` (reflections), `front(g)` | `hairPile`, `sign` |
| `interviewRoom` | `deskTop`, `seatL`, `seatR`, `front(g)` | `behind`, `logo` (pose `feetUp` = feet on the desk) |
| `smallClinic` | `deskTop`, `doctorSeat`, `patientSeat`, `front(g)` | `behind`, `nextOn`, `skeleton` (0..1 laughing poster falls) |
| `taxiNight` | `cam` (use it for people: it rocks), `driver`, `passenger`, `front(g)` | `swerve`, `stopped`, `rain`, `speed`, `fare` |
| `classroom` | + `boardX`, `teacherX`, `backBench`, `kidSeats` | + `apples: [a, b]`, `kids`, `kidsReact: 'laugh'` |

**Animals (0.9):** `library/cast/animals.js`: `drawLion`, `drawParrot`, `animalFace`. In a skit, cast an animal as `{ animal: 'lion' | 'parrot', name, ...options }` (lion: `bib`; parrot: `color`, `glasses`, `old`, `prop: 'coffee'`); expressions, `talk`, `pose` (`stand`/`sit`, `perch`/`point`/`wings`) and `faceX` close-ups work like for people.
0.9.0 adds presets #50–61, roles R33–37 (`astronaut`, `barber`, `librarian`, `cashier`, `taxiDriver`), accessories `astroHelmet`, `astroPack`, `goldChain`, `glassesChain`, `shine` (bald shine + sparkle), `ch.glassesDrop` (0..1 glasses slide off), poses `feetUp`, `whisper`, `slam`, props `ruler`, `newspaper`, `token`, `toyGun`, `scissors`, `shaver`, `teacup`, `flag`, `camcorder`, `chalk`, `chalkBroken`. Plan keys: `chAnim` (keyframe any character field, e.g. `{"hair": [[0, "afro"], [1.6, "none"]]}`), keyframed `x`, `y`, `s`.
0.8.0 adds location presets #41–49 (`house_fire`, `airport_security`, `fortune_tent`, `wedding_hall`, `hotel_pool`, `dental_clinic`, `heaven_gate`, `gym_floor`, `police_station_town`), roles R23–32 (`firefighter`, `security`, `genie` (blue, smoke tail), `fortune`, `priest`, `lifeguard`, `dentist`, `angel` (halo + wings), `trainer`, `pajamas`), accessories `fireHelmet`, `curlers`, `sunHat`, `bigHat`, `headscarf`, `halo`, `wings`, `medMask`, `hoops`, `soot`, `collar`, `whistle`, facial `longBeard`, props `magicLamp`, `tickets`, `drill`, `slipper`, `statement`, `suitcase`, `magazine`, `juice`, `cane`, `book`, and sounds `fire_crackle`, `siren`, `dental_drill`, `splash`, `detector_beep`, `poof`, `whistle_tune`, `crack`.

Import them with an absolute path: `import { hospital } from '/library/sets/hospital.js';`. Draw the people after the set and then call `front(g)` where the set has one (blanket over the legs). Sets with a bed or table in front cover the lower body. That's intended for seated or behind-the-table staging.

**Comic FX (toonkit):** `thought(g, x, headTopY, t, {text | draw, w, h, dx, dy, appear})`, `speech(g, x, y, w, h, tailX, tailY, text)`, `notes(g, x, y, t)` (music notes), `ringing(g, x, y, t)`.
**Split screen:** `split(g, g => sceneA(g), g => sceneB(g), {dir: 'h' | 'v'})` from core.js, for phone calls and "meanwhile" shots.
**Looks:** style `cartoon` (colour) or `sketch` (pencil greyscale, paper grain).

**New locations:** write `library/sets/<name>.js` from `toonkit` pieces: `room` (wall/floor/ceiling, tiles, planks, stripe), `window_` (day/night/sunset sky, city/trees view, curtains, blinds), `door` (sign), `frame`, `clock`, `shelf`, `plant`, `lamp`, `rug`, `bed`/`bedFront`, `ivStand`, `heartMonitor`, `cabinet`, `table`, `chair`, `sofa`, `tv`, `desk`, `computer`, `fridge`, `counter`, `stove`, `pot`, `whiteboard`, `schoolDesk`, `counterBar`, `skyBg`, `cloud`, `ground` (grass/sidewalk/road/sand), `tree`, `house`, `building`, `streetLamp`, `bench`, `car`, plus `box`/`el`/`ln`/`inkFill` for custom shapes. Rules: flat fills, the ink outline (`OL`) on everything, one soft shade at most, daylight-bright colours, walls and floors extended past the frame, and no `Math.random`. Put a new set in the library (not only in the project) and add a row to the table above.

## 7. Camera and editing
- A slow push-in on every shot (`z` +0.06–0.12 over the shot). On the punchline, punch in (`key(t, [[0, 0.9], [0.18, 1.05], …])`) and `shake`.
- Hard cuts. Use a `whip` only for a time or place jump.
- Close-up backgrounds: `blurLayer(g, 8–12, g => set(g, t, cam))` and then `toonFace`.

## 8. QC (in addition to render-qc.md)
- [ ] Only the speaking character's mouth moves, and it stops between their words.
- [ ] Expressions match each line (crying while confessing, deadpan on the twist, shock at the end).
- [ ] Faces sit in the safe zone, and the caption doesn't cover a face (reframe with the camera `y`).
- [ ] Every character keeps the same look in every shot, including close-ups (same hair and accessories).
- [ ] No floating figures: feet on the floor, `shadow: false` for people sitting in or on furniture.
- [ ] Final file: 1080×1920, 30 fps, audio present, length 10–90 s.
