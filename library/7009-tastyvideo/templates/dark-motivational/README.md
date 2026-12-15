# dark-motivational starter

A working 42 s film in the optional Dark Motivational style and format
([../../references/styles/dark-motivational.md](../../references/styles/dark-motivational.md)): a cream bean hero in a dark room,
the phone's pull, his shadow coming alive and speaking in a deep, rough villain voice, the decision (an amber headband),
a failed first session, a title card. Plain Canvas 2D on the shared engine (`/lib/shots.js`), CPU render.

| File | What it is |
|---|---|
| `index.html` | the page: shared `/lib/*.js`, then the four project files |
| `look.js` | `LOOK`: palette and light grammar (`C.blue` pull, `C.amber` focus, `C.red` the voice, `C.band` the marker), wobbly shapes, glows, stage + bars, narrator lines, counter, notification bubbles + bursts, big lines |
| `world.js` | `WORLD`: the set (window with sky, clock, desk, chair, door, lamp + light cone, notebook, stack, phone, timer, the phone box, pen, letter, book, bed, bus, table) |
| `chars.js` | `CH`: the bean hero (`CH.hero`, continuous outline, IK arms, face, `band` marker, `tint` / `warm` light) and his shadow (`CH.shadow`: glow, rim, body, red face) |
| `film.js` | 7 shots on an 84 BPM grid; each shot's `lines` table drives the drawing, readcheck, subtitles, chimes and the voice (`v`). `?thumb` renders the thumbnail |
| `voice.py` | the shadow's voice: Kokoro am_onyx -> `scripts/tts/voice_fx.py` preset `villain` -> `voice/vill/` + `voice/cues.json` |
| `sound.py` | score (`PLAN`: one row per shot), beat (`scripts/audio/beats.py`), foley per event, the voice bus, ducking, pump, glue, master -> `mix.wav` |
| `cues.py` | `events.json` -> `cues.json` (one cue per set of visible lines) for `render/srt.py` |
| `build.sh` | one command: events, voice, speech check, sound, subtitles, frames, mux, poster, thumbnail |
| `fonts/` | Kalam (Regular, Bold) and Nunito, SIL Open Font License 1.1 |

```sh
# once, in the skill: sh scripts/setup.sh core && sh scripts/setup.sh voice
cp -r templates/dark-motivational ../my-film && cd ../my-film      # work on a copy, never in the skill
TV=/path/to/tastyvideo/scripts sh build.sh                    # -> film.mp4, film.srt, poster.jpg, thumbnail.jpg
cd $TV && node render/still.mjs ../my-film 16.5 28 --out ../my-film/stills        # review stills while editing
```

Make a film from it: write the treatment with the beat sheet in the style guide (section 2), add shots to `film.js`
(`shot(id, beats, { lines, events, draw })`), give each new shot a `PLAN` row in `sound.py` and a sound for each new
event type in `SOUND`, mark the shadow's spoken bubbles with `v`, and copy `CREDITS` into the project with the voice
engine and fonts listed. The 2:30 film this was cut from (FOCUS) had 24 shots: weekday gags, a black mirror, a floor
scene, seven sessions, the flood, a morning, a letter, an echo.

Fonts: Kalam by Indian Type Foundry; Nunito by Vernon Adams, Cyreal and Jacques Le Bailly; both SIL OFL 1.1.
