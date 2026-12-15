# Craft: storyboard, editing, motion, design, sound

Numbers at 30 fps (1 frame ≈ 33 ms). [practice] = studio convention, no single study; [unverified] = not confirmed at a primary source.

## Studio process

- Fixed stages closed by sign-off: brief → script → boards → style frames → animatic → animation (picture lock) → sound → delivery. "Once we go through a gate, the intention is to never go back through that gate." Giant Ant, Communication Arts.
- Two review rounds per gate: round 1 open, round 2 polish only [practice].
- Storyboard panels are functional (grey boxes, arrows) so nobody judges colour too early [practice].
- Style frames: 3 finished stills at delivery size (opening, busiest shot, end card), rendered in the real pipeline. More than 5 means the art direction is not settled. Shaw, A. (2019). *Design for Motion*, 2nd ed. Routledge.
- Animatic: boards cut to scratch VO and music at real length. Glebas, F. (2009). *Directing the Story*. Focal Press.
- First animation draft is internal; final sound after picture lock [practice].

## Scene list

Fields per row:

`id · start–end (s) · frames · arc role (hook / build / turn / payoff) · shot size (WIDE / MEDIUM / CU / DETAIL) · visual owner (the one thing that carries the shot) · beat or phrase anchor · emotion · information · VO text · words · on-screen text · visual/action · asset (rebuilt UI / capture / graphic / footage) · enters how (already moving?) · leaves how (seam) · match from previous · audio offset (J/L, ±frames) · SFX/music cue · hold?`

Storyboard faults to catch before any pixels (OpenMontage `lib/slideshow_risk.py`, higgsfield `validate_motion_script.py`): the same shot size 3 scenes in a row, more than 60 % static scenes, no hero scene, the same place 3 scenes in a row, a return to a place opening wide again, two shots with the same 8-word description, a scene with no shot intent. `starter/scripts/check-storyboard.ts` checks word rate, digits, the opening sentence, the end card (≥ 3.5 s), each VO take against its scene (0.5 s to spare), scenes shorter than the 18-frame seam next to them (36 frames between two moving seams), a turn on the first scene (WARN), duplicate scene ids, seam direction and 3 same-kind scenes in a row.

Scene duration ≈ VO words ÷ 2.4 + 0.5–1 s. Shots 4–8 s in a 60–90 s film, 5–7 s when UI carries the story [practice].

## Editing

- Rule of Six: a cut serves emotion first, then story, rhythm, eye-trace, 2D plane, 3D space; give up the lower one first. Murch, W. (2001). *In the Blink of an Eye*, 2nd ed. Silman-James.
- Rhythm, pacing and trajectory across cuts: Pearlman, K. (2016). *Cutting Rhythms*, 2nd ed. Focal Press.
- Pacing curve: films open on longer shots, shorten toward the climax and lengthen in the epilogue. Cutting, J. E. (2016). *Psychonomic Bulletin & Review* 23(6). DOI 10.3758/s13423-016-1051-4. Shot lengths cluster (1/f) rather than repeat. Cutting, DeLong & Nothelfer (2010). *Psychological Science* 21(4). DOI 10.1177/0956797610361679. Scaled to short films (a design choice, not measured):

| Part | Share | Shot length × average |
|---|---|---|
| Opening | first ~15 % | 1.3–1.5 |
| Middle | to ~70 % | ~1.0, varied in clusters (e.g. 3 short, 1 long) |
| Run-up to the key line | to ~85 % | 0.5–0.7 |
| Ending | last ~15 % | 1.5–2 |

`check-storyboard.ts` warns when the run-up's mean shot is not shorter than the build's (20–60 %).

- Beat grid: one beat = 1800 / BPM frames (15 at 120 BPM); one 4/4 bar = 240 / BPM s. Main cuts on bars or every 2–4 beats, 1–2 frames early [practice].
- Hold 12–24 frames of stillness or near-silence before the key line, reveal or logo [practice].
- One collision cut (problem image → solution image) at the turn (Eisenstein, *Film Form*, 1949).
### Mix as an arc

- Give each scene a music level and a room-tone level in the storyboard (`music`, `room`), and automate the volume from them; ramp over ~8 frames at each seam (`starter/src/mix.ts` does this, and swells into the scene flagged `turn: true`).
- Fall: music out, room tone up (never digital silence). Tension: music low. Turn: swell from the end of the last line into the payoff, ≥ +4 dB measured. Resolve: music at its natural ending on the end card.
- Library tracks are flat (measured with librosa RMS per 4 s: Incompetech "Inspired" stays within ±1 dB for 2 min); the arc comes from the edit and the automation, not the track.
- Cut the track on its beats (librosa `beat_track`) so its own ending lands on the end card: drop whole bars from the middle with a 0.08 s crossfade (`python scripts/beats.py fit <track> <seconds> public/music.wav`). Check where the track's own ending starts: a long fade-out fitted to a short film can sit under the turn and kill the swell; fit it a few seconds past the film's end and let the automation fade it, then confirm with `arc-check.sh` on the music stem.
- Room tone: crowd walla must be unintelligible: TTS sentences in languages the film does not teach or show, reversed (`areverse`), at least 6 voices overlapped, `lowpass=700,highpass=120,aecho`, loudnorm −26 LUFS, looped; or a recorded ambience with its licence. Check it: run Whisper on the full mix in every window without VO; any word that is not in the script is a P1, and a P0 in a language lesson (it competes with the taught line and fills the viewer's silent turn). The level rule is the one in § Sound (−45 to −50 dBFS under silence, never louder than 12 dB under the VO).

## Seams

Cut at peak velocity, matching direction and speed on both sides (HyperFrames `cut-the-curve` and `motion-doctrine` skills, github.com/heygen-com/hyperframes). `starter/src/seams.tsx` implements them as Remotion presentations; set `seam` per scene in `storyboard.ts`.

| Seam | Exit | Entry | Use |
|---|---|---|---|
| cut the curve (`left`/`right`/`up`/`down`) | accelerates (power4 in) ~12 % of the frame, scale to 1.26, blur to 10 px | starts ~12 % on the other side at 1.26 and 10 px blur, decelerates (power4 out) to rest, same distance and duration | the default between scenes |
| zoom-through (`push`) | scale 1 → 1.2, then stays underneath growing to 1.3 | on top, 0.75 → 1 | going deeper into the same thought |
| inverse zoom-through (`pull`) | on top, scale 1 → 0.8, over the entry held at 1.25 | 1.25 → 1 | arrival, payoff, end card |

No seam changes opacity: the layers switch at the midpoint, and `push`/`pull` keep the other layer underneath so the background never shows.

- One main direction for the whole film; another direction only when it means something.
- On a zoom seam the scale keeps changing the same way across the cut: never a receding exit answered by a grow-from-small entrance.
- Use 3–5 seam kinds per film, each with a cause on screen (zoom through the button that was clicked, the object becomes the next world, colour flood from the CTA, iris from the click). A hard cut is punctuation, at most about a third of the seams.
- Never a crossfade on every cut, never the same entrance for every scene: both read as machine-made (HyperFrames `references/motion.md`).
- Note to fix map: "feels like slides" → enter the next scene through an object; "fast but chaotic" → one owner per shot, fewer simultaneous moves; "smooth but slow" → shorter holds, overlapping seams; "beautiful but generic" → one complete product interaction with a real output (minimax `brand-promo-video-generator`).

- Match cuts carry shape, position, motion direction or colour; keep the subject within ~10 % of frame width across the cut. Smith, T. J. (2012). *Projections* 6(1). DOI 10.3167/proj.2012.060102. Prefer them to wipes and slides on every cut.
- J/L cuts: sound leads (J) or trails (L) the picture by 6–15 frames; hard cuts with sound and picture together are punctuation [practice].
- Ending: motion drops to calm, one held shot 60–90 frames (logo + line + URL) plus ~30 frames tail, on a musical resolution.
- Vary tempo: slow passages and hard stops, never full speed all the way (Motionographer on Apple "Don't Blink").

## Motion

Principles: Thomas, F. & Johnston, O. (1981). *The Illusion of Life*. Abbeville. Tokens: Material 3 motion, IBM Carbon motion (carbondesignsystem.com/elements/motion).

| Token | Value | Use |
|---|---|---|
| enter | `Easing.bezier(0.05, 0.7, 0.1, 1)` (M3 emphasized decelerate) | entrances |
| exit | `Easing.bezier(0.3, 0, 0.8, 0.15)` | exits, 70–80 % of entrance length |
| move | `Easing.bezier(0.2, 0, 0, 1)` (M3 standard) | on-screen moves |
| UI snap | `Easing.bezier(0.2, 1, 0.2, 1)` | rebuilt UI entering (Stripe) |
| short / medium / long | 9 / 15 / 24 frames | small move, element entrance, full-screen move (UI timings × ~1.5 for video) |
| stagger | 3 frames per word, 6 per item, total under ~15 | lists, kinetic type |
| spring | `{damping: 200}` for UI; default (damping 10) bounces | logo/badges only: overshoot 5–10 %, settle in 6–10 frames |

- Never linear, except constant drift (camera push, parallax).
- Landed text holds dead still; the world moves instead (backdrop light, parallax, a camera travelling over a scene). A slow uniform zoom on every scene is a generated-film tell (HyperFrames `references/motion.md`). `starter/scripts/check-mp4.sh` fails any 1.5 s with nothing changing (the final hold excluded).
- Camera over a world bigger than the frame (`starter/src/Camera.tsx`): open tight on an action, hold while it finishes, pull back to show where it sits, travel to the payoff, settle. Repeat a key to hold; moves 14–24 frames; zoom interpolated in log space; arrive one beat before a click; zoom in until UI text is ≥ 28 px on screen; never crop the text being read (liamrjohnston `cinematic-camera`, mort1d `scene-cookbook.md` §23).
- Retargeting: `track()` in `starter/src/motion.ts` sums one spring per new target, so a cursor or panel changes destination mid-move without a jerk (barty-bart `motion-broll`).
- One shape, never cut: a container changes width, height and corner radius (not scale, so text stays sharp) and its content swaps with a short blur, instead of a crossfade between two cards (mort1d `scene-cookbook.md` §22).
- Counters: compute the value from the frame, never through a spring, so motion blur never shows two values.
- Parallax layers at ~0.3 / 0.6 / 1× camera speed [practice].
- Order of entry: frame and headers, then body and images, then data; the most important element last (Carbon choreography).
- Anticipation (3–5 frames, 5–10 % of the distance) only on the hero move; children settle 2–4 frames after their parent [practice].
- Masked reveal: text rises from behind a clip line (`overflow: hidden`, translate 100 % → 0) over 12–18 frames.
- Motion blur on fast moves (180° shutter is the film standard).
- Kinetic type: by word, not by letter (except one headline); emphasise with weight or colour, not a new animation type.
- Hold landed text ≥ 1 s + 0.3 s per word, at least 30–45 frames [practice].
- "PowerPoint motion" = everything enters at once with the same fade, linear, no overlap, no camera. Fix with the tokens above.
- Write the motion language once (2–3 curves, 3 durations, 1 stagger, 1 spring, 1 entrance direction) and reuse the curves and durations in every scene; the text's behaviour still varies by beat (`enter` a new idea, `append` to the line on screen, `swap` one word, `hold` across the cut), so the same rise never repeats on every cut. The starter's `motion.ts` holds it.

## Visual design

- Safe areas: title-safe 90 % (96 px sides, 54 px top/bottom at 1920×1080). 9:16: keep text inside y 360–1420 px and clear of the right 120 px for platform UI. Netflix Backlot, *Title Safe and Safe Action*. Remotion's layout rule for 1080-wide frames: ≥ 80 px from the sides, ≥ 100 px top and bottom, headline ≥ 84 px, supporting text ≥ 44 px.
- Grid: 12 columns (landscape), 4–6 (portrait), 8 px baseline; every value from one constants file. Müller-Brockmann, J. (1981). *Grid Systems in Graphic Design*.
- Type: at most two families; sizes at 1080p: hero 120–200 px, headline 64–96, body 36–48, caption ≥ 28; portrait ~1.2×; 3–4 sizes per frame; display tracking −1 to −3 %, all-caps labels +5 to +12 %; 3–7 words per line, ≤ 2 lines per beat; leading 1.0–1.1 display, 1.3–1.5 body. Bringhurst, R. *The Elements of Typographic Style*. No hairlines (they flicker).
- Colour: ~60 % background, 30 % surfaces and type, 10 % accent; one accent hue, for the focal word or the CTA. Judge colours in the rendered frame, not as swatches. Albers, J. (1963). *Interaction of Color*. No pure #000 or #fff.
- Glow on one hero element per frame at most.
- Glow: blurred copy at 20–40 % opacity, 40–120 px blur in the accent colour, not a hard text-shadow.
- Full-frame dark linear gradients band under H.264: use radial gradients or a solid with a local glow. An accent under 15 % opacity disappears in compression (HyperFrames `references/look.md`).
- Gradients: neighbouring hues, slow (cycle ≥ 8 s), with grain on top to stop banding (8-bit has 256 tones per channel): SVG `feTurbulence` at 3–6 % in overlay, re-seeded every 1–2 frames.
- Vignette 10–20 % at the corners, never a visible ring. Light leaks or bloom ≤ 1 per scene, 10–25 % opacity.
- Depth: 3 planes (background blurred 8–20 px and scaled 1.05–1.1, sharp midground, optional foreground); soft shadows 30–80 px blur, 15–25 % opacity, one light direction.
- One focal point per frame on a thirds point; ≥ 40 % negative space, but no tiny product: a device or browser takes 60–80 % of the width when it is the hero (buildatscale `promo-video`).
- 9:16 text zone: y 360–1420 px, clear of the right 120 px (charlie947 `reel-export`).
- Mixed sources (captures, generated B-roll, footage): level brightness and saturation per clip first, then one shared look in the same order (key, grade, texture, distortion); a 16:9 clip in 9:16 sits on a blurred, darkened copy of itself, never black bars (layer `layer-video-looks`).
- Brand motion: a logo reveal is anticipation 200–400 ms, reveal 400–800 ms, settle 200–400 ms, then 1–2 s still. Ask: would a competitor use identical motion? Without the UI, is the motion still ours? (dylantarre `brand-marketing`, `brand-consistency`).
- Premium tech films share restraint: plain background, one accent, two typefaces, real or faithfully rebuilt UI, ease-out motion, cut on the music, a quiet final lockup.

## Showing the product

- If the product has a UI, show it. Use real captures with a clean cursor and automatic zooms for feature clips (Notion), or rebuild the UI as components for hero shots (Stripe builds demos in code; Stripe blog, *Connect front-end experience*).
- Simplify: remove controls that do not serve the feature, keep it recognisably the product.
- Follow one stable object (one sentence spoken, one subtitle) through the whole change.
- Cursor: SVG cursor along a curve with spring easing, small scale-down on click plus a ripple.
- AI product spine: user intent → the system working → what it can do → execution → output → proof → logo, with at least one chain the viewer follows from request to result (minimax `brand-promo-video-generator`).
- "How it works" diagrams: containers, then nodes, then edges, then labels; the active part lit, the rest at ~0.35 opacity; each colour keeps one meaning for the whole film; hold each step 0.5–1.5 s on its VO line (iart `diagram-animation`).
- Terminal or code inserts: real commands, real output, typed at reading speed; no fake checklist styling (liamrjohnston `terminal-inserts`).
- Device frames mostly for mobile; floating UI on a plain background for software [unverified].

## Multimedia principles (Mayer 2020)

Coherence (cut what does not carry the message) · signalling (highlight the one thing being talked about) · redundancy (no full narration as on-screen text) · spatial contiguity (labels next to the thing) · temporal contiguity (the visual appears on the word) · segmenting (one idea per scene) · modality (explain visuals with voice) · personalization · voice (natural voice). Shorter videos with a person in them engage more: Guo, Kim & Rubin (2014). L@S. DOI 10.1145/2556325.2566239 (learning videos; extrapolated).

## Sound

- Measure the music before cutting (librosa beat and onset analysis, as OpenMontage `music-to-video/scripts/analyze-beatgrid.py`). BPM is reliable only on rhythmic music; on calm beds it invents a metronome, often at double tempo, so pace by phrase and energy instead. Compute beat n as `round(n * fps * 60 / BPM)`, never by adding a rounded beat (drifts 2 frames in 32 beats). A move that lands on a hit starts 40–190 ms early. Start the track at its strong section, not a quiet intro (HyperFrames `references/film.md`).
- Place every SFX from a named cue frame that the scene also reads, never typed seconds (they drift after the first timing edit; mort1d).
- Pick the track before cutting; one track; no vocals under VO. In 60 s: setup 0–8 s, build 8–40 s, lift 40–45 s on the key message, resolve under the logo [practice].
- Fit the track by cutting on bar lines (remove a repeated phrase); end on the track's real ending, never a fade-out. `beats.py fit` does it with a 0.08 s crossfade; a cut by hand takes 10–30 ms:
  `ffmpeg -i m.wav -filter_complex "[0]atrim=0:16,asetpts=N/SR/TB[a];[0]atrim=32:76,asetpts=N/SR/TB[b];[a][b]acrossfade=d=0.03" out.wav`
- Sound accents only with a visible cause (whoosh on a fast move, soft click on a UI tap, riser into the drop, low hit on the title), about one per 3–5 s, 6–10 dB under the VO; cut 200–400 Hz on whooshes. Room tone at −45 to −50 dBFS so silence is never digital zero [practice].
- Rotate 2–3 takes of a repeated SFX; the same whoosh on every cut is a tell. A bed whose energy sits under 150 Hz plays as nothing on a phone speaker (HyperFrames `references/sound.md`).
- After a crescendo, drop to near silence for the lockup with one small sound (Apple "Don't Blink").
- VO direction: "a colleague explaining over coffee", 140–160 wpm, warm, smile on the key line, no upward sell on the brand name.
- Ducking (sidechain): `ffmpeg -i vo.wav -i music.wav -filter_complex "[0]asplit[v][sc];[1][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[m];[v][m]amix=inputs=2:normalize=0[out]" -map "[out]" mix.wav`
- Loudness: −14 LUFS integrated, true peak ≤ −1 dBTP in the delivered file (`scripts/master.sh` measures the AAC file's true peak and lowers its limiter until it is at or under −1: AAC added up to ~3.8 dB on hard transients, and FAILs if the result is more than 1 LU from −14, which happens when short loud hits leave no room under the peak and loudnorm drops out of linear mode: lower the hits) for web and social (Spotify publishes it; YouTube turns loud audio down to ~−14); −16 for Apple/podcast style. EBU R128 (−23) is broadcast only. Two-pass loudnorm:
  1. `ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null -`
  2. `ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1:LRA=11:measured_I=…:measured_TP=…:measured_LRA=…:measured_thresh=…:offset=…:linear=true -ar 48000 final.wav`
  3. `ffmpeg -i video.mp4 -i final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k out.mp4`
  Check on the exported MP4, not the WAV (the AAC encoder can add several dB of peak): `ffmpeg -i out.mp4 -af ebur128=peak=true -f null -`.

## Accessibility and formats

- Captions: WCAG 2.2 SC 1.2.2 (A). If visuals carry meaning the VO does not say, say it in the VO (1.2.3/1.2.5). Contrast 4.5:1 (1.4.3). No more than 3 flashes per second (2.3.1). A hero loop longer than 5 s needs a pause control on the page (2.2.2) and a poster frame for `prefers-reduced-motion`.
- Many feed videos play muted (85 % of Facebook views in 2016, publisher-reported; Digiday). Design for sound off.

| Use | Size | Length | Notes |
|---|---|---|---|
| Site hero loop | 1920×1080 | 6–15 s, seamless | `muted autoplay playsinline loop`, no VO, poster image, small file |
| Site explainer | 1920×1080 | 60–120 s | click to play with sound, captions on |
| Shorts / Reels | 1080×1920 | 15–45 s | hook in 1–2 s; Shorts ≤ 3 min |
| Feed / LinkedIn | 1080×1080 or 1080×1350 | 30–90 s | plays muted |

Compose each format as its own composition with the same scenes, re-laid out, not cropped.
