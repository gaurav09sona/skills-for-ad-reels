# Chat text story: STORY PACK (30-60 s story films with a cast, places, camera and cuts)

Use this when you want **animated characters, emotional story, camera moves and scene changes**, not only a chat on a phone.
It works with any coding agent (Claude Code, Codex, Cursor, a person with an editor): plain files, plain steps, no special tools.

**This style has no people by nature** (it is a chat). In story mode the chat contacts step out of the phone: soft-lit
"avatar people" with round heads and ears, a shaped shirt (shoulders wider than the waist, a collar, a soft top light and
a fine weave), thick rounded limbs, mitten hands with a thumb, a thick dark ink edge and a warm rim toward the key light,
each one dressed in its chat-avatar colour. The chat stays in every shot, so the film still reads as a chat story:
- the **frosted glass slab** (`chat`): the place blurred and darkened through glass, bokeh, the contact header
  (avatar, name, online / typing…) and the bubbles popping in, above the heads under the subtitle band;
- the **lit phone in the foreground**: a blurred ledge across a bottom corner with the phone lying on it and its screen
  light on the surface (on by default, `fg: false` turns it off, `fgSide: 1|-1` picks the corner);
- the **phone close-up** (`insert`) and the **lock-screen time jump** (`card: { lines, time, note }`: the next place
  blurred behind a big clock and a notification).
One key light per place, a mood grade, dust in the light, grain.

Files: `templates/story.html` + `templates/story-v.js` (9:16 demo "Ben's first text", 36 s), `engine/story.js` (camera,
cuts, subtitles, cards, phone insert), `characters/cast.js` (cast + acting), `sets/places.js` (7 places).
The chat films (`templates/film.js`, `templates/film-v.js`) are unchanged.

## Steps

1. **Write the story in 4-5 beats**, one hero: hook (frame 0 already in action, the premise said in the first 2 s), build
   (a failed try), turn, emotional payoff, ending beat. Strict time order, no flashbacks, cause before result.
2. **Write the SHOT LIST first** (in `film.js`, the `shots` array), one line per shot, 1.2-2.2 s each, 30-60 s in total.
3. **Check every shot** before you build: it names a `set`, an action (`do`), an emotion (`face`), a `size`, a `move`
   and a `cut`, and it has a `sub` (the spoken line). Neighbouring shots change place, size or side. At most 2-3 close
   shots (`close`, `ecu`, `insert`) in the film; wide shots carry it (see Framing).
4. **Build**: `cp templates/story.html index.html; cp templates/story-v.js film.js`, then edit the shots. Keep
   `data-duration` in `index.html` equal to the sum of the shot `d` values (`STORY.dur`).
5. **Look at stills**: `npx -y hyperframes@0.8.96 snapshot . --at 1,4,8,12,16,20 --no-end -o snapshots`, open the PNGs.
6. **Sound** (`../RENDER.md` section 4): make the voice from the `sub` lines (Kokoro locally, or your own ElevenLabs file),
   get word timings (`npx -y hyperframes@0.8.96 transcribe audio/voice.wav --json`, or ElevenLabs alignment) and paste
   them as `words: [{ word, start, end }, ...]` into `STORY` (the subtitles then follow the voice, the active word in
   saffron). Paste these lines into `index.html` where the SOUND comment is (one per file you have in `audio/`; a missing file fails the lint):
   ```html
   <audio id="voice" class="clip" data-start="0" data-duration="35" data-track-index="1" src="audio/voice.wav"></audio>
   <audio id="music" class="clip" data-start="0" data-duration="35" data-track-index="2" data-volume="0.25" src="audio/music.mp3"></audio>
   <audio id="sfx" class="clip" data-start="0" data-duration="35" data-track-index="3" src="audio/sfx.wav"></audio>
   ```
   Without `words` the subtitles
   spread each shot's `sub` over the shot. Put a whoosh on every `whip`, a hit on every `smash`, a pop on every bubble.
7. **Render**: `bash tools/render.sh out.mp4` in the foreground (lint, layout check, render, `tools/vcheck.sh`).
   Then `ffmpeg -i out.mp4 -vf fps=1,scale=180:320,tile=9x4 -frames:v 1 sheet.jpg` and look at it.

## A shot

```js
{ d: 2.0, set: 'porch', opts: { open: 1 }, grade: 'night', hero: 'lia', size: 'wide', move: 'truck', cut: 'hard',
  sub: 'Lia runs out.',
  cast: [{ who: 'lia', x: -160, dir: 1, do: [[0, 'run', { to: 90 }], [0.8, 'idle']], face: 'laughing' },
         { who: 'ben', x: 330, dir: -1, do: [[0, 'walk', { to: 260 }], [0.8, 'wave']], face: 'happy' }] }
```
Times inside `do`, `face` (`[[0, 'scared'], [1.0, 'surprised']]`) and `talk` (`[[0.2, 1.6]]` or `true`) are seconds
from the shot start. `seat: -190` sits a character on the seat top at world y -190 (sofa -200, bus/kitchen chair -190,
park bench -160); `phone`, `type`, `point`, `wave`, `hug` keep the seated legs. `hero` = the one the camera frames
(the layout guard tracks it); everyone else must stay whole inside the frame.

## Function table

| Kind | Call | What it does |
|---|---|---|
| Cast | `lia` (child, mint) · `ana` (woman, coral) · `sam` (man, saffron) · `ben` (elder, indigo, cap, glasses) | fixed designs in `CAST.DESIGNS`; never change proportions per shot |
| Acting | `idle` | breathing, blinks, head drift |
| | `walk {to, speed}` · `run {to, speed}` | leg cycle with arm overlap (arms lag), body bob, lean; moves x to `to`, faces the way it goes |
| | `sit` · `stand` | eases down onto `seat`; rises with a forward lean (anticipation) |
| | `fall` · `getup` | stumble back, drop with a bounce and squash; up again with a knee step |
| | `point` · `wave` · `cheer` · `slump` | wind-up then spring overshoot; waving forearm; jump with arms up; shoulders drop |
| | `phone` · `type` | phone in hand, screen light on the face; thumbs typing |
| | `hug` · `hold` | arms forward around the partner (place them about 130 px apart, facing); hand reaching to hold hands |
| | `talk` (field) | mouth shapes A/O/E/M while talking |
| Faces | `neutral happy sad angry surprised scared laughing` | sad rolls tears, scared trembles and sweats, angry flushes; every change pops (reaction) |
| Places | `living street park school porch bus kitchen` | far 0.3 / back 0.65 / floor 1.0 / blurred near 1.45 parallax, one key light; `opts.flip`, `night`, `open`, `view`, `board` |
| Light | `grade: night dread dawn day warm neon`, `to` | time of day and mood; `to` turns the grade inside the shot |
| Sizes | `wide` 34% · `full` 40% · `medium` 45% · `close` 60% · `ecu` (the face) · `ots` (+`ots: 'ana'`: the shoulder figure whole and soft at the frame side) · `insert` (the phone) | hero height as a share of the frame; `frame: 'l'|'c'|'r'` |
| Moves | `push pull pan tilt truck follow shake focus` (join with `+`) | zoom in/out about the hero, screen slide, look down from above, parallax slide, trail a walker, handheld, background goes soft |
| Cuts | `hard match whip smash flash dip` + card shots | match keeps the hero's screen place and size; whip 0.2 s fast pan (`way: -1` the other way); smash punch-in; flash 0.15 s; dip 0.25 s to `dip` colour |
| Time jump | `{ d: 1.3, card: { lines: ['THAT NIGHT'], time: '21:47', note: 'Lia: are you there?' } }` | phone lock screen over the next place (blurred): big clock, the words on a coral pill, a notification springs in; `style: 'stripes'` gives the old flat card |
| Chat | `chat: { name, initial, color, typing: [a, b], msgs: [{ text, from: 'me'|'them', at, read }] }` | the frosted glass slab with header and bubbles (y 548+, above the heads); use it on most shots. `w` (default 700) and `dx` (slide it left/right) put it over the side away from a standing figure. HEADROOM: the camera zooms out about the feet so no head starts under the slab (`STORYE.clear`); if that makes the hero too small, narrow the slab and slide it, or move the standing figure |
| | `insert: { name, history, msgs, typing }` | the lit phone close-up with messages popping in (counts as a close shot) |
| | `fg` / `fgSide` | the blurred ledge with the lit phone in the foreground (default on) |
| | `bubbles: [{ text, from, at, read, x, y }]` | a single loose bubble (older; prefer `chat`) |
| Subtitles | `sub` per shot, or `words` timings | 3 words at a time in the band y 270-500, the active word saffron |

## Framing (owner 12-11)

Wide shots carry the film: the whole character at 25-45% of the frame height with the place around them on at least 70%
of the film; close-ups (over 60%) at most 20% of it. The sizes above are built for that (`wide` 34%, a `push` adds 10%).
`tools/layout-check.mjs` fails a film that is too zoomed. Labels and subtitles live in the band above the heads; heads
stay below y 520.

## Pitfalls

- Two shots in a row that look alike read as a hold: change the place, the side (`frame`, `opts.flip`) or the size every shot, and keep shots 1.3-1.6 s.
- Hugs: place the pair 150-170 px apart facing each other, in a `full` or `wide` shot; the ink edges keep them two people.
- The last shot under the end card is dimmed by it: give it a bright grade (`day`), `fg: false` and a move.

- A `walk`/`run` that leaves the frame fails the layout check: end it inside (`to`), or make the walker the hero with `move: 'follow'`.
- `fall` makes the hero short: show it on a non-hero, or in a `full` shot.
- Every shot moves; never more than 2 s on one picture.
- The school board's words sit under the subtitle band in wide shots; on a `medium`/`ecu` shot in `school` they climb into it: wipe them there with `opts: { board: ' ', board2: ' ' }`.
- Keep the last 2 s (the end card) free of `sub` and `bubbles`: give them their own shot with the cast still acting.
- Faces are never covered: the chat slab and the end card (y 704-1024) push the camera out until every head is below them (`STORYE.clear`, engine default). Under the end card the cast stands small (about 26%), which is the wide the owner wants.
- Over-shoulder (`ots`) draws the shoulder figure big and soft at the frame side; its face stays inside x 65-940.
