# Dark Keynote: story pack

Make a 30-60 s vertical story film with acting characters, real places, camera moves, cuts, subtitles and sound, in the Dark Keynote look. Everything is plain HTML + JavaScript run by HyperFrames, so any coding agent can follow these steps: Claude Code, Codex, Cursor, or you by hand. No tool from one vendor is needed.

The look stays the kit's own: near-black navy, hairline grid floors, raised navy surfaces with a 2 px hairline, one mint accent, light from one visible source per place. The people are made of the same surfaces: navy clothes, light heads and hands, and a dark glass visor face whose eyes and mouth are drawn in light, like the app hero in `characters/cast.js`.

What it fits: the people have light metal heads and glowing eyes, so viewers read them as robots or avatars, and every place is a navy-and-neon set. Use it for stories about software, products, a launch, a company or the future. A story about real people in a past era or a far place (a 1968 lab, a village, a war) gets another style: in a blind test the Dark Keynote cast read as "glowing robots in a neon city" in a 1968-1980 story, twice (12-14).

## Steps

1. **Copy the story page:** `cp templates/story.html index.html && cp templates/story-v.js film.js`.
2. **Write the story first, in five beats:** HOOK (frame 0 is already in action and the subtitles state the premise inside 2 s), BUILD (the problem grows), TURN (one moment changes it), PAYOFF (the feeling lands), END BEAT (one quiet picture that closes it). Use one hero, keep strict time order (no flashbacks) and give each place one new step of the story.
3. **Write the voice script** (about 2.3 words per second of film) and make the voice: `npx -y hyperframes@0.8.96 tts script.txt -o audio/voice.wav -v bm_fable`, or bring your own ElevenLabs file. Get the word timings with `npx -y hyperframes@0.8.96 transcribe audio/voice.wav --json` and save them as `audio/words.json` (`[{ "word", "start", "end" }]`, the same shape Whisper or ElevenLabs alignment gives).
4. **Write the SHOT LIST in film.js**, one line per picture, 1.6-2.4 s each (a new picture at least every 2 s). Line each shot up with the words it shows.
5. **Check every shot before you build.** Each shot needs a `set`, at least one cast member with an `act` and an `emo`, a `size`, a `move` and a `cut`. Two neighbouring shots must differ in place, size or angle. Count the sizes: `wide`, `full` and `ots` must make up at least 70% of the film; `close` and `xclose` together at most 20%.
6. **Set `data-duration`** on `#dk-stage` in index.html to the sum of the shot `dur`s.
7. **Look at stills:** `npx -y hyperframes@0.8.96 snapshot . --at 1,5,9,13,17,21 --no-end -o snapshots`. Check that the people stand whole on the floor, faces read, subtitles sit in the band above the heads, and nothing is cut by the left, right or top edge.
8. **Sound:** see "Sound" below. Then render with `bash tools/render.sh`. It lints, runs the layout check before rendering, renders, runs `tools/vcheck.sh`, and only names the film `out.mp4` when every check passes. If a check fails, fix the shot it names and run it again.

## A shot

```js
{ dur: 2, set: 'street', cast: [
    { who: 'theo', x: 380, to: 600, act: 'walk', emo: 'calm' },
    { who: 'mia', hold: 'theo', act: 'walk', emo: 'happy', dir: 1, side: 1, talk: 1 } ],
  focus: 'theo', size: 'wide', move: 'truck', follow: true, cut: 'hard', grade: ['night', 'win'] }
```

| Field | What it does |
|---|---|
| `dur` | Seconds (1.6-2.4). |
| `set` | A key of `PLACES` in film.js. |
| `cast[]` | `who` (key of `CAST`), `x` (stage px; 300-780 keeps the place visible around them), `to` (walks or runs to this x between `t0` and `t1`), `y` (default: the place's floor line), `s` (scale, default 1), `dir` (1 right, -1 left; default: the way they travel), `act`, `emo`, `talk` (1 = mouth moves), `du` (start the act this many seconds in, so frame 0 is mid-action), `with` (partner for `hug` / `hugdown` / `hold`), `hold` (partner, to walk hand in hand), `side` (1 = to the partner's right), `z` (who stands in front, e.g. a hugged child `z: 210`). |
| `focus` | The main character. The layout guard measures it as the hero. Default: the first in `cast`. |
| `size` | `wide` 34% of the frame height, `full` 40%, `medium` 52%, `close` 62%, `xclose` (the face), `ots` (over the shoulder, with `ots: 'id'` in the foreground). |
| `move` | One move, or two joined with `+` (`push+shake`). |
| `cut` | How this shot comes in. |
| `grade` | `'night'`, `'alarm'`, `'focus'`, `'win'`, `'gold'`, or `[from, to]` to turn the colour inside the shot. Default: from the place's time of day. |
| `card` | Time-jump text (`'Next morning'`), used with `cut: 'time'`. |
| `crowd` | 0..1 for the audience set: 1 = the crowd jumps and cheers. |
| `cx`, `follow` | Camera centre x (default: the middle of the cast); `follow: true` makes the camera follow the cast while they travel. |

## Cast (characters/people.js)

`DK.person(parent, { kind, name })`. Each kind has one fixed design; change a colour in `DK.PEOPLE`, never per shot. `engine/story.js` creates the people from `CAST`, so you only list them.

| Kind | Height at s 1 | Design |
|---|---|---|
| `child` | 512 px | Big head, two hair puffs, green hood stripe, backpack |
| `woman` | 724 px | Long violet hair that swings, dress whose skirt sways, violet hem |
| `man` | 766 px | Short hair, blue collar and tie |
| `elder` | 688 px | White hair tufts, amber glasses and buttons, a stoop, and a cane he holds while standing, walking and talking |

| Act | Motion |
|---|---|
| `idle` | Breathing, sway, blinks; the arms and head lag the body |
| `walk` | Opposite arm swing and a bob; the stride follows the real speed so feet never slide |
| `run` | Lean, high knees, bent arms, flight phase |
| `sit` | Sits on the place's seat (`P.seat`), or on its own stool where the place has none; the legs dangle when the seat is high |
| `kneel` | One knee down |
| `fall` | Stumble (anticipation), gravity fall, bounce on impact; ends lying |
| `lie` | Lying on the ground, breathing |
| `getup` | From lying, through a kneel, to standing |
| `talk` | Hand beats and nods; the mouth moves (`talk: 1`) |
| `point` | Pulls back, shoots out with overshoot, a finger appears |
| `wave` | Arm springs up, forearm waves |
| `hug` / `hugdown` | Arms open, wrap, gentle sway; `hugdown` kneels to hug a child. Use `with: 'id'` and the partner is placed chest to chest |
| `hold` | Hand in hand with `with` / `hold: 'id'`; works while walking; the hands meet at one height for any two sizes |
| `cheer` | Crouch, then a jump with arms in a V, squash on the landings |
| `slump` | Heavy, head down |
| `reach` | Arm forward, body leans after it |
| `'walk>sit@1.2'` | Any sequence; every switch blends over 0.35 s |

| Emotion | Face (light on the visor) | Body |
|---|---|---|
| `calm` | Tall pill eyes, small mouth | none |
| `happy` | Arc eyes, smile (mint) | lifted head, small bounce |
| `sad` | Drooping blue eyes, frown, tears falling | head down, shoulders in |
| `angry` | Slit coral eyes, brows down, tight mouth | leans in, fists, tremor |
| `surprised` | Big round white eyes, O mouth | leans back, jolt, hands up |
| `scared` | Small trembling eyes, wobbling mouth, sweat drop | leans back, hands to the face, shakes |
| `laughing` | Closed arc eyes, open mouth that bounces | rocks back and forth |

The app hero (`DK.hero`, cast.js) still works in story films: build it in `build(S)` and draw it in `each()`.

## Places (sets/places.js)

Every place has three parallax layers (far, mid, near), one visible light (`P.light`), a floor line for the cast (`P.feet`), and a time of day where it has sky (`tod: 'day' | 'dusk' | 'night'`, with a matching default grade from `PLACE.GRADE`).

| Call | Place |
|---|---|
| `PLACE.home({ tod })` | Living room: window with sky and skyline, curtains, sofa (`P.seat`), floor lamp, pictures, rug, plant |
| `PLACE.street({ tod, signs })` | Shopfronts with awnings, skyline, lamp posts, bench (`P.seat`), kerb. `signs`: up to 5 shop-sign words from the story's own place and era (default blank) |
| `PLACE.park({ tod })` | Hills, trees, bench (`P.seat`), lamp post, bushes |
| `PLACE.school({ kind: 'class', board })` | Classroom: board with your text, clock, desks |
| `PLACE.school({ kind: 'office', tod })` | Office: glass wall with city, desks with monitors |
| `PLACE.school({ kind: 'audience' })` | Seat rows with a reacting crowd (`crowd` in the shot), front row in front of the cast |
| `PLACE.house({ tod: 'night' })` | Night exterior: house with lit windows, porch lamp, door, fence, mailbox, moon, trees |
| `PLACE.shop({ sign })` | Shop: shelves, pendant lamps, glowing sign, counter in front of the cast |
| `PLACE.shop({ kind: 'bus' })` | A vehicle: windows with the city sliding past, poles, seats, a rocking ride |
| `PLACE.stage()`, `PLACE.room()`, `PLACE.hall({ kind })` | The kit's first sets: keynote stage with a giant screen (`P.screen`), room at night with a desk and monitor, server hall or city |

Put a story's own content inside them in `build(S)` (for example text on `S.place.stage.screen` or `S.place.room.monitor._screen`), and move it in `each(t, S, shot, u)`.

## Camera and cuts (engine/story.js)

| Move | What it does |
|---|---|
| `drift` | Default: a slow slide with a slight zoom, so no shot ever holds still |
| `push` / `pull` | Zoom in / out about the subject's body |
| `pan` / `panL` | Sideways with a small roll |
| `tilt` / `tiltUp` | Starts above (or below) and settles on the subject |
| `truck` / `truckL` | Travels sideways with stronger parallax (far 0.28, near 1.9); add `follow: true` for walking shots |
| `crane` | Rises with a small zoom |
| `shake` | Handheld; join it with another move (`push+shake`) |
| `focus` / `defocus` | Rack focus: the background sharpens (or goes soft) |
| `static` | No move (avoid it: a hold fails the vcheck) |

| Cut | What it does |
|---|---|
| `hard` | A plain cut |
| `match` | The new shot opens with the focus character at the same screen place and size as the last shot ended |
| `whip` | The last shot whips out sideways and this one whips in, with a horizontal motion blur (0.14 s each side) |
| `smash` | Punch-in and a shake on the first 0.35 s (from quiet to loud) |
| `flash` | A 0.16 s flash in the light's colour |
| `dip` | Dip through a navy-blue colour (never black) over 0.22 s each side |
| `time` | A time-jump card (`card: 'Next morning'`) slides in over the new shot with a light sweep |

Framing defaults (owner 12-11): wides carry the film, with the whole character at 25-45% of the frame height and the place around them. The camera also slides itself so everyone in the shot stays inside x 90-990, and pulls back when they cannot fit. In `close` / `xclose` shots only the focus character is drawn when the others would be cut by the edge.

## Subtitles

The words from `audio/words.json` show in phrases of up to 4 words, in the label band above the heads (y 270-500). The word being spoken lights up in the accent; words still to come are dim. They sit in one fixed place, so they never jump.

## Sound

`templates/story.html` marks where the sound goes: `audio/voice.wav`, `audio/music.mp3` and `audio/sfx.wav`, or one `audio/mix.wav`. The steps are in `../RENDER.md` step 4:

- **Voice:** step 3 above.
- **Sound effects:** one per visible event, taken from the shot list. A whip gets `whoosh-fast-hard`, a smash `impact-deep-hard` with a `riser` into it, a flash `boom-hit-medium`, a dip a `reverse-whoosh`, a card `swish-medium`, a sit or landing `impact-medium-soft`, and the payoff gets `shimmer` then `chime`. Write them to `cues.json` and run `node ../../tools/sfx.mjs cues.json audio/sfx.wav --length <dur>`.
- **Music:** only a track you hold a licence for, ducked under the voice.

Paste the clips you have inside `#dk-stage` in index.html, with the same `data-duration` as the stage:

```html
<audio id="voice" class="clip" data-start="0" data-duration="35" data-track-index="0" src="audio/voice.wav" data-volume="1"></audio>
<audio id="music" class="clip" data-start="0" data-duration="35" data-track-index="1" src="audio/music.mp3" data-volume="0.14"></audio>
<audio id="sfx" class="clip" data-start="0" data-duration="35" data-track-index="2" src="audio/sfx.wav" data-volume="0.6"></audio>
```

Or mix them into one `audio/mix.wav` and use one clip, as the demo does:

```sh
ffmpeg -i audio/voice.wav -i music.ogg -i audio/sfx.wav -filter_complex "[0]apad=whole_dur=35,asplit[va][vb];[1]atrim=0:35,afade=t=out:st=33.5:d=1.5,volume=0.2[m];[m][vb]sidechaincompress=threshold=0.05:ratio=4[md];[2]apad=whole_dur=35[s];[va][md][s]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5" audio/mix.wav
```

## Rules the checks enforce

- Frame 0 is already in action (use `du` to start an act part-way in).
- A new picture at least every 2 s.
- Everyone whole and inside the left, right and top edges; only feet and floor may run off the bottom.
- Subtitles never cover a face.
- The focus character is never under 25% of the frame. A lying (`fall` / `lie`) character is small, so make someone standing the `focus` of that shot.

`tools/layout-check.mjs` and `tools/vcheck.sh` fail the film otherwise.

## The demo

`templates/story-v.js` is "Theo's first keynote", 35 s and 18 shots. The cast is Theo (elder), Mia (child) and Ana (woman), across 7 places: room, home, house at night, street, backstage hall, stage and audience. The emotions are happy, scared, angry, sad with tears, surprised and laughing. The moves are push, truck, pull, tilt, pan, shake, crane, defocus and focus. The cuts are hard, dip, time, whip, smash, flash and match. Change the story, keep the shape.
