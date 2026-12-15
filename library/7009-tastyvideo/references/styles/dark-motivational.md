# Dark Motivational style and format (optional)

An optional style **and story format** for wordless or near-wordless motivational shorts (2-3 min, or a 45-60 s
cut): a simple cream character in a dark room, a phone that pulls him in, and **his inner voice made visible as a
villain**: his own shadow, black with a red glow, that talks in red notification bubbles and a deep, rough voice.
He hits bottom, makes a ritual decision, fails, keeps going (a visible counter), beats the voice at its loudest,
and gets a quiet payoff. Plain Canvas 2D on the shared engine (`lib/shots.js`), fast CPU render. Everything else in
tastyvideo still applies (treatment, stills gate, QA).

Trigger words: dark motivational, motivational short, discipline / focus / habit / procrastination story, inner voice, inner demon,
shadow self, "like DISCIPLINE", dark motivational animation.

Starter (our own work, Oct 2026): [../../templates/dark-motivational/](../../templates/dark-motivational/): a 42 s working film
of the format's spine (hook, the pull, the shadow speaks, the decision, a failed first session, title), with the
villain voice, the beat and one-command `build.sh`. Shared tools it uses: `scripts/tts/voice_fx.py` (character
voices) and `scripts/audio/beats.py` (drum kit, grooves, pump, glue, master).

## 0. What is ours to use, what is not

The format was studied from "DISCIPLINE | An Animated Short Film" (Day One Films, 2026; about 4M views in two weeks).
Structure, pacing, a villain inner voice, a counter, failures, a held title card: that is storytelling grammar and
free to use. **Their signature design is not**: a cream bean character with a **red headband**, and a **black,
red-glowing double** of him that speaks in red handwriting. The starter's marker is an amber headband and the voice
lives in notification bubbles. If the user asks to match DISCIPLINE's look, do it only on that explicit request, say
in one line that viewers will connect the two, and credit it in `CREDITS` as a design modelled on that film at the
commissioner's request (FOCUS did this; see the examples). Never copy their lines, music, scenes or fonts.

## Examples

Stills from FOCUS, a 2:30 film made in this format (the user asked for the reference's character look and the red
headband, so these show the matched version; the starter defaults to the amber marker).

![The shadow speaks](examples/dark-motivational-01.jpg)
*The shadow speaks: his cast shadow stops copying him, lights up red, lays a hand on him; the bubbles are its voice.*

![A session](examples/dark-motivational-02.jpg)
*A session: the marker on, the counter top left, amber lamp light, the locked phone box, the voice still trying.*

![The climax](examples/dark-motivational-03.jpg)
*The climax temptation: the night before, the shadow at full size floods the room with notifications.*

![Contact sheet](examples/dark-motivational-contact.jpg)
*Contact sheet: hook, the scroll, weekday gags, the black mirror, the decision, a session, the flood, the payoff.*

## 1. Why the format works (what to keep)

- **A hook in the first 10 s**: one quiet narrator line over black ("He had a plan tonight."), then the enemy arrives
  (a buzz, a notification). No logo, no intro.
- **A universal, specific struggle**: one bad habit everybody has (the phone, the snooze button, the couch), shown as
  small, funny, repeated scenes (weekday gags), not explained.
- **The inner voice made visible** is the engine: the viewer sees the voice he hears. It is *his* shadow (same
  silhouette, bigger), so it reads as him, not an intruder. Its lines are short, casual and reasonable ("you deserve a
  break", "start tomorrow"): that is what makes it dangerous.
- **Rock bottom with one image** (the phone dies; his face in the black glass) and one honest narrator line.
- **A decision ritual** with a visible marker (he locks the phone in a box and puts on a headband). The marker stays
  on for the rest of the film: the viewer tracks the change at a glance.
- **A counter with failures**: SESSION 1 fails, 9, 23, 40 ... 100. Failing first is what makes it believable; the
  numbers make time pass in seconds.
- **The voice adapts** (a hand reaches out of the box) and **comes back at full strength before the big day** (the
  flood): the climax is internal, won by doing the next small thing, not by a fight.
- **A quiet payoff** (a letter, a result), then an **echo** of the opening frame months later (same desk, the habit
  kept, the voice now only a whisper), then a **held title card** with a two-line lesson.
- **Wordless or simple English** (short on-screen lines, no narration) travels worldwide and works muted; a
  **thumbnail** with one huge word ("SESSION 1.") over the hero and his shadow does half the clicking.

## 2. Beat sheet (84 BPM grid)

| Act | Share of 2:30 | Shots | Music |
|---|---|---|---|
| Hook + the pull | 0-14 % | plan, buzz, grab, time-lapse to 1 AM, the screen-time number | piano motif, soft pad |
| The spiral | 14-22 % | four weekday gags (4 beats each) | + pulse, the dark beat comes in |
| The voice appears | 22-28 % | the shadow stops copying, lights up, speaks | dark beat, riser, tension pad |
| Rock bottom | 28-43 % | 3 AM, the phone dies (hard silence), the black mirror, the floor | stop; single piano notes; slow motif |
| The decision | 43-47 % | box, slam, latch, the marker on, "SESSION 1." | riser, drums enter on the slam |
| The climb | 47-68 % | sessions 1 (fails), 9, 23, 40, 64, 87, 100; two narrator lines | drive beat, builds every 16 beats |
| The temptation | 68-76 % | the night before: the flood; a held breath (silence); the lamp flares, every bubble pops | pound beat, then silence, then the flare |
| Payoff + echo | 76-93 % | quiet, morning, the result, the echo of the opening | soft beat building, the peak beat, soft |
| Title | 93-100 % | the word, the two-line lesson, held >= 4 s | three hits, a held major chord |

A 45-60 s cut keeps: hook, one gag, the voice appears, the decision, two sessions (one failed), the temptation in
two shots, payoff, title.

## 3. Look

- **Stage:** near-black room `#0D0D10` with a soft lighter centre, prop fills `#1F2027`-`#363944`, thin grey prop
  lines `#5E606B` with a **fixed** hand wobble (seeded per shape, no boil), floor line, vignette, 96 px cinema bars.
- **Light grammar** (the colour tells the story): **phone blue** `#4FC3F7` / `#1E88E5` = the pull (it tints his face,
  `tint`); **lamp amber** `#FFB547` = focus (`warm`); **red** `#FF4A3D` / glow `#D7261E` = the shadow and its voice.
  Only real sources glow. The payoff morning is the only warm room.
- **Text:** narrator lines Kalam 46 px `#ECE8DE`, top centre, fade in 0.4 s, hold still. Counter and big lines in
  **Nunito Black** (Kalam's "1" reads as "I"), the counter on a dark plate top left. The shadow's lines are red-glass
  notification bubbles with an app dot that pop in and burst when beaten.
- **Thumbnail** (`index.html?thumb`): the decided face in amber, the red shadow behind, one huge word with an amber
  underline. Render it at 1920x1080 and scale to 1280x720.

## 4. Characters

- **The hero is a bean**: head and body one capsule (`CH.bean`: a stroke of width 2 x `bodyR` from just under the
  hip to the neck, plus the head circle), long tube arms, darker far limbs, plain dot eyes with lids, brows, bags. One
  continuous outline (two passes: all outlines, then all fills).
- **Elbows: IK bends with `-f`** (the forearm folds toward the facing side). With `+f` every forward reach (writing,
  holding the phone, the box) puts the elbow up and behind the shoulder: the user saw it at once as "the arm is bent
  backwards".
- **Seated geometry:** the shoulder must sit well above the desk top (in the starter: hip `SIT.y` 676 for a desk at
  640, shoulders at torso + 2). With the shoulder at desk height a correct elbow drops behind the desk and the hand
  floats; the old fix (elbow up) is the backwards arm. Put the pen far enough across the page that the forearm rests
  on the desk.
- **The near arm grows out of the body:** draw a body-coloured disc at the shoulder between the outline pass and the
  fill pass, so the arm has no outlined cap sticking up like a thumb.
- **Arms near the face:** short arms and a big head mean raised arms cross the face. Hands go out, forward or down;
  the marker is wiped on across the forehead front to back in 0.35 s (the band reveals behind the hand, then the tails
  flick out).
- **The marker** (`band` 0..1): a band clipped to the head, a knot at the back, two tails that flutter with `t`.
- **The shadow** (`CH.shadow`) is the same skeleton and bean as one merged silhouette, drawn three times: a blurred
  red glow, a red rim, the black body; red slit eyes and a grin. `rim` and `face` fade in separately, so it can start
  as a plain cast shadow. Its entrance: it copies his seated pose on the wall (with the phone's shadow), stops
  copying, lights up, stands, lays a hand on him (`noArmN` for the body, then `only: 'armN'` drawn over him).
- Keep any hand of a huge shadow clear of both heads: a hand at a head's edge reads as a bump on it.

## 5. The shadow's voice

- Mark a bubble `v: true` (or `v: { say, asr, fx, speed, overlap }`) and `voice.py` speaks it; the phone's own
  status lines stay silent. Voice it from the shadow's first appearance on.
- Kokoro **am_onyx** (median F0 88 Hz, the deepest English voice; others 113-151 Hz), speed 1.08, then
  `voice_fx.py` preset **villain**: -4.3 semitones (formants too), growl with a 30-46 Hz flutter, breath rasp, a
  second voice 5.2 semitones down 14 ms behind, a 2-6 kHz presence lift, a short dark room.
- **Check with Whisper `small.en`** (`base.en` mishears pitched voices that people understand). Heavier processing
  lost the consonants ("scrolling" -> "grown"); each layer alone was fine, the full stack was not. Rewrite lines TTS
  cannot say: "see?" failed four ways and became "told you." (spoken "Told. You."); "just check" was read as "just
  track" and is spoken "Go on, just check." while the bubble keeps "just check".
- Each line starts 0.1 s after its bubble pops, or after the previous line (never on top of it); a 2 s line needs a
  bubble that holds long enough. In the climax, lines may overlap (`overlap`), panned apart, and must end before the
  held breath. Each line sits about 9 dB over the music under it; the music ducks 6 dB while it speaks.
- The last appearance is a whisper ("psst", `fx: 'psst'`, 9 dB down): the voice never leaves, it gets quieter.

## 6. Music and the beat

- One score on the 84 BPM grid, synthesised: piano motif, saw pad, sub, 8th plucks, string ostinato. The arc lives in
  a per-section gain curve: quiet first minute, the dark beat under the spiral and the shadow, **a hard stop** when the
  phone dies (room tone held down to about -57 dB), drums **enter on the slam**, a build every 16 beats, the climax
  loudest, the held breath silent, a soft return, the payoff peak, three hits on the title.
- Grooves from `beats.py`: `dark` (boom-bap) for the bad nights and the shadow, `drive` for the montage, `peak` for its
  last phrase and the payoff, `pound` for the climax, `soft` for mornings and the echo; fills on each phrase's last
  bar, a crash on each phrase start. **The pump** (the score ducks 5 dB under every groove kick) is what makes the beat
  feel strong.
- "Not motivating enough" meant: no drums until the sessions and a quiet beat when they came. Bring a beat in early
  (dark, under the spiral) and make the montage drive.
- The notification chime is the shadow's sound; duck the music 5.5 dB under every chime and big hit.

## 7. Mix and loudness

- Drum bus: soft saturation, high-pass 70 Hz, -4 dB under 120 Hz; the kick is 56 Hz with a 180 Hz knock. A 47 Hz kick
  put 10 % of the energy under 60 Hz and only 44 % in the phone band; with these it is 60 % / 4-6 % (a beat-driven
  score sits lower than an ambient one: 74 % before the beat).
- `glue()` then `master()`: dense drums pushed the loudness range to 14 LU; `mux.sh` (LRA target 11) then went dynamic
  and overshot to +3 dBTP. Measure `mix.wav` with `ffmpeg -af ebur128=peak=true`; aim I -14 +-0.5, LRA <= 10, true peak
  <= -1.5 dB, so the normaliser stays linear. The limiter ceiling is low (0.70) because saturated drums make
  inter-sample peaks a sample limiter does not see.
- Foley normalisation must exclude the climax (its rain of chimes would push every other sound down).

## 8. Render notes

- Plain Canvas 2D on the CPU: 15-30 ms per frame; shots with canvas blur glows (the shadow, the flood) about 200 ms.
  A 2:30 film renders in about a minute with 4 workers.
- Every frame is a pure function of `t`; the headband tails flutter from `t`; voice processing is seeded per line.

## 9. Pitfalls we hit

- Elbows bent backwards (IK side), then hands floating above the desk (shoulder too low), then thumb-like shoulder
  caps (outlined arm ends): section 4.
- The shadow read as an intruder until it started as his own cast shadow copying his pose.
- Kalam "1" read as "I" on the counter: use Nunito Black for numbers.
- A counter colliding with the wall clock; a held letter covering the narrator line; a bubble crowding a prop. Check
  every text against what is behind it, not only readcheck's timing.
- Chimes read late until their first note was made dominant and the music ducked under them.
- `srt.py` trims overlapping cues to 0.3 s: build cues where the set of visible lines changes (`cues.py`), and fold
  slivers only into a cue that already shows those lines.
- A voice line longer than its bubble's gap: delay it after the previous line instead of overlapping.
- A text that changes ("see?" -> "told you.") gets longer: re-run readcheck (it needed 0.2 s more on screen).
- LRA 14 LU -> normaliser overshoot (section 7); a 47 Hz kick -> muddy on phones (section 7).

## 10. QA additions for this style

- Full-size stills of every seated pose and every reach: the elbow under the shoulder-hand line, the forearm on the
  desk, no arm across the face.
- The shadow: it reads as *him* in its first second; its hands never sit on a head's edge.
- Every voiced line passes `asr_check.py --model small.en`; listen once at full speed with the picture.
- Section loudness: the climax loudest, the planned silences really silent, the voice about 9 dB over the music.
- Thumbnail at 1280x720: the word readable at phone size.
