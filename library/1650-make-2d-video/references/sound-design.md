# Sound design

`audio/mix.py` builds the soundtrack from `story/shots.json`. It ducks the music −9 dB and ambience −5 dB under the voice and normalises the master to −14 LUFS (YouTube), or `config.loudness`.

**Music plan** (`"music"` in shots.json): contiguous sections with a mood and intensity (0–1; higher adds pulse, arps and drums). Moods: `mystery, tension, action, wonder, hopeful, sad, triumph, playful, calm, dark, epic`. Change sections at story turns (the title card, a discovery, danger, the climax, the resolution, the science segment), typically every 30–90 s. Audition with `python audio/music.py --mood tension --dur 20 --out test.wav`. To use the user's own track, set `config.music.file = "input/music.mp3"` (it loops or trims and fades the end). Set `config.music.gainDb` (default −17 relative to the voice) for a louder or quieter bed. The generated music is a serviceable ambient/cinematic bed. For premium results, suggest the user's own licensed track.

**SFX cues** (per shot `"sfx": [{"at": 0.3, "name": "whoosh", "gain": -8}]`, where `at` is seconds from the shot start; optional `dur`, `seed`, `pitch`; `name` can also be a path to the user's own WAV/MP3). Library (`python audio/sfx.py --list`, audition all with `--demo build/sfx_demo`):
`whoosh, swish, impact, hit, riser, slowmo, freeze, tick, clock, heartbeat, pop, blip, counter, ding, shimmer, stinger, footstep, kick, whistle, carpass, phonebuzz, phonering, cheer, applause, murmur, rain, thunder, wind, roomtone, city, hum, powerup, glitch, flash, buzz`, plus 33 comedy and skit sounds (see below). Any id from the sound library works as a `name`.
Conventions: `whoosh`/`swish` on camera whips and fast moves. `pop`/`blip` when graphics appear, `counter` under ticking numbers. `riser` 1–2 s before a big reveal, then `impact`/`stinger` on it. `slowmo` going into slow motion, `freeze` on time-stop. `ding`/`shimmer` for realisations and powers. `hit`/`kick`/`footstep` on contact. Gains: subtle UI −12 to −16, normal −6 to −10, big moments −3 to −6. Don't stack more than ~2 cues at the same instant, and leave dialogue clear.

**Ambience beds** (per shot `"amb": {"name": "rain", "gain": -20}`; looped with 0.4 s fades): `rain, wind, city, roomtone, murmur, hum`. Use them on most shots for a continuous world, at −18 to −28.


## Sound library and "sound only where it's needed" (cartoon skits and Reels)
- **No background music by default** (the reels preset sets `music.enabled: false`). Sound is placed only at the moments that call for it: an action, a reaction, an emotion beat or a punchline. Silence between lines is fine and keeps the dialogue clear.
- **The library:** `aitrends-2d-studio/library/sounds/`. `index.json` lists the 68 built-in sounds (synthesised, free to use, previews in `preview/*.mp3`); `my_index.json` plus `my/` hold the user's own sounds, which plugin updates never overwrite. Browse with `python tools/sounds.py --list`, `--tag comedy` or `--find kiss`.
- **Use any id as a cue:** shot `"sfx": [{"at": 1.2, "name": "kiss", "gain": -6, "dur": 2, "fadeOut": 0.4}]`, or as an ambience bed `"amb": {"name": "hospital", "gain": -22}`.
- **Bundled real recordings** (`library/sounds/pack/`, listed in `pack_index.json`, shipped with the plugin): `laugh_single`, `laugh_single_2`, `laugh_single_3` (a person laughing), `gasp_man`, `gasp_woman` (shocked gasp / "ahh!"), `shock_faaah` (dramatic "faaah" twist reaction), `shock_effect`, `woow_crowd` (amazed "woooow"), `punch_real`, `boom_real`, `snore_real`, `cat_meow`, `notification_real`. **Prefer these over the synthesised versions** for human sounds: laughs, gasps and reactions.
- **Pick sounds by moment:**
  - thinking / "hmm": `thinking`, `clock`
  - idea: `idea`
  - realisation: `angelic`
  - kiss / romance: `kiss`, `music_romantic`
  - joke landing: `rimshot`
  - failure: `sad_trombone`, `slide_down`
  - awkward silence: `crickets`
  - "wait, what?": `record_scratch`
  - shock twist: `shock_faaah`, `gasp_woman` / `gasp_man` (match the character), `shock_effect`, `dun_dun`, `boom_real`
  - laughing: `laugh_single`, `laugh_single_2`, `laugh_single_3` (vary them across videos)
  - amazed: `woow_crowd`
  - nervous: `gulp`, `heartbeat`
  - sneaking: `sneak`
  - running off: `zip_away`, `whoosh`
  - funny moment: `music_funny` (a 2–5 s sting)
  - sad beat: `music_sad`
  - suspense: `music_tension`, `music_mystery`
  - win: `music_victory`, `cheer`
  - money: `cash`
  - visitors: `doorbell`, `knock`
  - phone: `phonering`, `notification`
  - fights: `punch`, `glass_break`, `boing`
  - sleep: `snore`
  - cars: `car_drive`, `car_horn`, `car_brake`, `carpass`
  - hospital: `hospital` (amb), `flatline`
  - outdoors: `wind`, `rain`, `city`
  - crowds: `murmur`, `applause`
- **Density:** about 1 sound per 3–4 s. Never stack more than 2 at once. Music stings: 2–5 s, at −12 to −16 dB, with a `fadeOut`.
- **When the library has nothing for a moment:** if the user supplies a file (or a sound they own or licensed), add it with
  `python tools/sounds.py --add <file> --id <snake_id> --tags a,b,c --desc "..." [--trim] [--start s --dur s] --source "<where it came from>"`.
  It's normalised, saved to `library/sounds/my/` and listed in `my_index.json`, so every future video can use it. Otherwise, write a new synthesised sound in `audio/sfx.py` (`@sfx(...)`), run `python tools/sounds.py --build-index --previews`, and tell the user (engine sounds are overwritten by plugin updates, so a sound worth keeping should also be exported to `my/` with `--add`).
- Real human sounds (laughter, crowd gasps, screams, real kisses) sound fake when synthesised. Ask the user for a file they own, or for a royalty-free one (CC0 / Pixabay licence), and add it to the library.
