---
name: video-editing
description: the creator's complete video-editing playbook — use for ANY request to make, edit, recreate or analyse a video, reel, short, motion graphic or talking-head edit, or when he types /video-editing. Covers how to study a reference frame by frame, his taste rules (learned from his feedback), the styles built so far, the full toolchain on this PC (voice, music, stem separation, matting, stock footage, Remotion), and the review loop. Replaces the older gallery-style, film-director and talking-head-commentary skills.
---

# Video editing — how to think and work for the creator

He is training an AI editing assistant and judges **taste first**. Every detail matters to him. He gives full creative freedom and expects a finished piece, not questions. Read this whole file before touching a video task.

## 0. The five habits (do these every time)
1. **Study before building — and actually look at the frames.** Break the reference down frame by frame first (§2): generate sheets at 480×270 or bigger, **open every one as an image**, and describe what is on screen before writing any code. Measuring cut times and speeds while never looking at the pictures is how the flow recreation failed the first time. Pick stock clips the same way: download the candidates, strip their frames, and look, before choosing one.
2. **One strict look per video.** Pick the style, write its rules in two lines, keep them. No mixing.
3. **Timing comes from data.** Word timings from the voice, cut times from the reference or the beat grid. Never eyeball timings.
4. **Draft → sheet → fix → final.** Render at half size, tile frames with timestamps, compare against the reference *at the same times*, fix, then render full size.
5. **Report honestly.** Say what was checked and what wasn't (I cannot hear audio), and list where the result falls short.

## 0.5 Pick the MODE first (router)
Every request is one of these. Name the mode in one line before building, then follow its section.
| Mode | Trigger | Look / rhythm | Music | Method |
|---|---|---|---|---|
| **A. Long-form YouTube edit** | his 8–20 min talking-head recording | chapters; jump cuts hidden by 2 zoom levels; a visual every 3–8 s (motion-graphic panel, counter, diagram, B-roll); pattern interrupt every 30–45 s | licensed bed per chapter, ducked, −14 LUFS | §13 |
| **B. Funny skit / hyper talking-head** | his short clip, "make it fun", "hyper edit" | treat his real awkward moments as the story; camcorder HUD narration, freeze + label, rewind gag, triptych "attempts", countdown cards, cut-outs on flat colour cards | upbeat licensed track with a breakdown + drop; story acts follow it | §12 (`Hyper.tsx`) |
| **C. Clean talking-head short** | "punchy 60 s for TikTok/Reels", captions + graphics | word-by-word captions on the chest (never the face), 1 graphic per key point, end on a clean line | licensed, ducked | `Talk.tsx`, `references/talking-head-commentary.md` |
| **D. Music edit / beat-cut type** | "sick edit", song-driven, no VO | kinetic CSS-3D type, type walls, shake/RGB on kick/snare | real trending song (private) | §10 (`Chicago.tsx`, `Mira.tsx`) |
| **E. FX world / art-directed** | orb, night vision, thermal, "another realm" | generated orb/tunnels, gradient-map grades, matte silhouettes, LED-dot people | real song or reference audio | §11 (`Realm.tsx`) |
| **F. Motion-graphics explainer** | script with no footage, faceless | generated instrument scenes, Knight grammar, drawn documentary | original score or licensed | §3, §7, §8 |
| **G. Flow / art piece** | "flow", music-only, poetic | one accent, shape rhyme, one hard cut | music only | §2 flow |
| **H. His footage × a reference reel** | "recreate this reel with my clips", an IG link, `Hike/Inspiration/*.mp4` | the reference's exact cut frames, transitions and grade, rebuilt from his clips | the reference's own audio (private copy) | §16 |
| **I. Game-UI reel** | "make it Minecraft", game menus / HUD / mobs over his footage | real game assets from his install, pinned to tracked footage | reference audio + real game sounds | §15 |
| **J. Neon print** (own skill: load `neon-print`) | black paper, stars, glowing engravings, "like the brain video"; graphics behind or between his talking clips | one carried shape, events on words, real silence | drone + bells + knocks | `.claude/skills/neon-print/SKILL.md` |
Modes combine: the strongest pieces put **his own footage inside mode E** (his matte in the generated world). When the footage is thin (a 23 s test), the content is the *situation*, not the words — use every second, including the silent fiddling.

## 1. His taste rules (each one came from his feedback)
- **A slideshow is a failure.** Photos + voice + slow zoom = "a baby did this in CapCut". Every shot needs designed motion or a designed idea.
- **No "Claude look" by default**: dark navy + gold glow + centred serif + soft blur-ins. Use it only if the style truly calls for it.
- **No rounded glass UI cards, no clean app mock-ups.** They read as AI instantly.
- **Do not over-keyframe.** One camera move per shot (two keyframes: start and end). A camera that stops on every word is wrong. Typing shots: lock the camera to the caret so the line slides past.
- **Captions never bounce.** Each word fades in over ~3 frames at its spoken time; phrases build left to right and stay up across picture cuts.
- **Do not put a sound on every cut.** In the human-edited reference only ~1 in 4 cuts had one, and captions were silent.
- **Music has states that follow the script**, including a planned near-silence before the key line. The fastest cutting goes on the driest fact.
- **Text must finish.** Every line's last word must be on screen ≥ 0.4 s before the cut. Check the frame just before every cut.
- **Scale is the most common miss.** After the first draft, compare element sizes with the reference; mine are usually too small.
- **Music**: private edits use real popular songs (see §10). A generated score is only for publishable pieces.
- **Scale of ambition**: when he asks for a "sick"/"cool" edit, go dense and high-energy; a quiet 15 s art piece was "shit".
- **Content**: no emails/brand unless he asks. True stories with one clear turn work best (Golden Record, Mariner 1 hyphen, Knight Capital). A breakup-toned piece was not wanted.
- **Restraint counts as taste**: one idea carried through the whole film (e.g. a single red bar that becomes the minus sign, the hyphen, the underline).
- **A revision changes ONLY what he named.** Hike Minecraft V4 swapped the song and added HUD hearts/hunger/hotbar
  "character cards" nobody asked for → "one of the worst renders, 0/10". Never swap the music, add a new graphic system
  or restyle on a revision. Keep a version he praised as the base and touch only the listed points.
- **"Add more clips" = more distinct shots, not longer or slowed copies of the same shot.** **"Clips too short" = give
  each shot room** (1–3 s holds, intros ~3 s, let an action finish: a jump onto a beam needs its pull-ups after it).
  Rapid 3–6-frame flicker clusters of unrelated shots read as "no focus" — he rejected them.
- **Camera shake only where the reference has it** (Favourite: the opening beat drop and under the title). Shake on
  every shot, or on a walking shot, was "really, really bad". Measure the reference's motion first (phase
  correlation, px/frame) and match it.
- **Speed ramps, CapCut-style**, for a gesture: quick → slow on the key action (the stick point) → whip into the next
  place. A flat 0.5× was "too slow". No frame blending on a ramp — it ghosts limbs; let motion blur sell the speed.
- **Story logic must hold**: whoever throws the ender pearl is the one who teleports; the pearl goes UP and out of frame
  "to make the illusion it travels really high", then cut to him on top. Lying items stay still on a still shot, never
  where the camera moves. Mules are mules (sheep sounds on a mule = wrong).
- **No strangers in frame.** Paint them out (§17) or pick another moment. No selfie clips where he asked for them gone.
- **Names in lowercase** as Minecraft shows them (`player_one`, `player_two`); no chat "X joined the game" lines.
- **Real assets for game references** — the genuine logo, textures, models and sounds from his install, never lookalikes.
- **Extend reference audio without repeating its sound effects.** Repeat only a clean phrase of the separated music
  stem at matching phase (autocorrelate to find the phrase length), and check transients after the splice — an
  extension once played the pearl throw and the eating crunch twice.
- **Deliver 2K (2560×1440) when asked**, give the full-quality local path for his laptop plus a phone copy; he wants the
  original file, not only a compressed one.
- **Grade**: vivid, saturated, faces warm and readable — see the `color-grade` skill for the rules and tools.

## 2. Studying a reference (always first)
Run from a new folder `films/_ref-<name>/`:
1. `scripts/probe.py <video>` → size, fps, duration, cut list (`cuts.json`), loudness per 0.5 s, transcript with word times (`words.json`).
2. `scripts/sheet.py <video> <out.jpg> <every_n_frames> <fps>` → timestamped contact sheets. Use every 4th frame for short pieces; add a frame-by-frame strip for any burst and for caption entrances.
3. Audio: split bands (30–110 Hz bass, 7–16 kHz air) to find music states, hits and drop-outs; compare transient times with cut times and word times before claiming "there is a sound on X".
4. Write `BREAKDOWN.md`: shot table (time · what · move), caption rules, music states, "why it works", and what the pipeline lacks.
5. Then recreate **shot for shot at the same cut times**, changing only the concept and words.

Saved breakdowns (read the relevant one):
- `films/_ref-jensen/BREAKDOWN.md` — word-level B-roll commentary (one clip per word, two-tier centred captions, cream breath cards, speed burst on the statistic, highlighted headlines, one grade).
- `films/_ref-27650/BREAKDOWN.md` — kinetic type + pixel icons + thermal silhouettes (paper/black/red alternation, three word cards, letters on the beat).
- `films/_ref-flow/BREAKDOWN.md` — **flow editing**: monochrome with one orange accent, a chain of shots that rhyme by hero *shape*, halftone as the bridge from drawn world to footage, and exactly one hard cut in 15 s. Also records what the first recreation got wrong.
- "Screen text" reference (Video-41257, no file saved): words typed inside real screens (code, errors, login form, terminal); one move per shot; caret-locked camera; tilted focal plane; cuts on the song grid.

### Flow editing (its own discipline — use when he asks for "flow")
1. **One accent colour, everything else neutral.** This is the rule that makes it look expensive. Grade every shot monochrome and let exactly one hue survive — in Remotion, stack the clip twice: a `grayscale(1)` base, and on top the same clip through an SVG `feColorMatrix` whose *alpha row* is the warmth key (`2.6 -0.35 -2.15 0 -0.16`), so neutral pixels drop out and only the fire/accent keeps colour. Animate that top layer's opacity to make colour arrive on screen. Do **not** try this with `mix-blend-mode: screen` — it goes magenta.
2. **Shape rhyme, not subject rhyme.** Choose each clip because its hero shape matches the previous clip's hero shape (the reference runs a horizontal glowing line six shots in a row). Write the chain down before sourcing anything, then search for shapes.
3. **Never cut unless you must.** One hard cut in the whole piece, placed where both sides are dark and already moving. Everything else is a motion dissolve (opacity + lateral blur) with the drift continuing through it.
4. **Speed is the story.** One accelerating curve tied to the music (slow open → hard acceleration on the bass drop → settle), modelled as a real function with every position derived from it.
5. **One texture bridges two worlds.** Halftone/dither must do double duty: destroy the drawn world *and* build the photographic one. Precompute real halftone dot data offline from a frame of the incoming clip (PIL → JSON of x/y/radius) and animate the radii — a procedural noise field reads as mush.
6. **Reveal through occlusion.** Fill the frame with smoke, then clear it, ramping saturation up as it clears so the hero gains its colour on screen. This is the single most satisfying move in the reference.
7. **Light → dark → light.** Open and close on the same flat page; spend the middle in the dark.
8. **No captions, no voiceover** unless asked. A title riding the scrolling world and a small end credit is the whole text budget.
9. **Scale check**: ground line at 73 % of frame height, title cap height ≈ 15 % of frame height with very wide word spacing, props only ~8 % of frame height and 2–5 on screen.

## 3. Styles built so far (kits live in `remotion/src/`)
| Style | Use for | Kit / example |
|---|---|---|
| Word-level B-roll commentary | faceless explainers, talking-head edits | `kits/CommentaryKit.tsx`, `Knight.tsx` |
| Kinetic type + icons + thermal silhouettes | short poetic/brand pieces | `Make.tsx` |
| Swiss print (paper, ink, one red bar) | one-fact stories | `Hyphen.tsx` |
| Two-ink riso print (cream, cobalt, orange; halftone silhouettes; geometric shapes) | restyling an existing structure/music | `Done.tsx` |
| Flow edit (side-scrolling paper world → halftone → warm-keyed footage, one cut) | music-only pieces, no voiceover | `SlowBurn.tsx` (`LongRun.tsx` is the failed first pass) |
| Drawn documentary (bone linework on black, one amber accent, original synth score, no footage at all) | 1-minute art pieces, true stories with one turn | `Pitch.tsx` |
| Drawn motion graphics (record, orbit map, counters) | science/history stories | `VoyagerV2.tsx` |
| Screens with caret-lock camera | "text inside screens" edits | `Unsent.tsx`, `FiveADay.tsx` |
| Fake-3D illustration (stacked-extrusion discs/shapes, saturated gradient worlds, one carried object, crop to poster → wash → tiny card) | short poetic pieces, music-only | `NotYet.tsx` (ref: `films/_ref-lost/BREAKDOWN.md`) |
| Beat-cut kinetic type on a real song (noir pop, 3-3-2 groove shakes, CSS-3D type, type walls) | high-energy music edits | `Chicago.tsx` |
| Art-directed re-edit: LED-dot talking people, generated orb, 16:9 realm band, matte silhouettes, gradient-map grades | re-making a human edit with our own pictures | `Realm.tsx` (ref `films/_ref-43078`) |
| Halftone dossier (lemo-opuscar style) | case-file stories | `dossier/Engine.tsx`, `FirstSpam.tsx` |
| Hyper talking-head skit (camcorder HUD, cut-outs on orange/black/paper, rewind, countdown cards, 3 acts on breakdown+drop) | his short clips, funny skits | `Hyper.tsx` (§12) |
| FX story reel around his own clip (night-vision CCTV → his voice as an orange waveform crosses generated worlds → orb replies through him in every grade → countdown → back in the room) | 60 s showpiece from thin footage | `Signal.tsx` (§14) |
| Clean talking-head short (chest captions, live mic meter, one graphic per point) | punchy TikTok/Reels from his clips | `Talk.tsx` |
| Caption news / archive light table | news-style, archive documents | `captionnews/Kit.tsx`, `lighttable/Kit.tsx` |
| Game-UI reel over his footage (real Minecraft title screen, spawn loader, lowercase nametags, still dropped items, ender pearl teleport, toast "Challenge Complete! / Build Limit Reached", 3D parrot + sitting wolf from the real models) | "make it Minecraft", gamer edits | `HikeMCV2.tsx` → … → `HikeMCV9.tsx` (V9 = final; kit `hike/mc2kit.tsx`) §15 |
| Hiker reel on a reference cut list (light-leak opener, B&W/negative flash frames on bar ends, "BEST PART OF / NOVEMBER" decode title, halftone band with subject in front, matte flashes, CRT power-off, wind shake on opener+title, speed-ramped opener) | "My favourite" style | `HikeFavV3.tsx` → `HikeFavV6.tsx` (V6 = approved) |
| One-accent B&W world, subject in colour, huge serif words BEHIND the subject, white silhouette flashes, clone | Fynn-style cinematic hiking | `HikeFynn.tsx` §16 |
| Creative-transition friends edit (gesture carry, raised-arm match cuts, window of the next world opening behind the subject, slanted panels, subject-shaped wipe, band insert, golden film grade) | Scooba "We out here" style | `HikeScooba.tsx` §16 |
Older notes: `references/gallery-style.md`, `references/film-director.md`, `references/talking-head-commentary.md` (in this skill folder). The lemo-opuscar library (66 style guides + `DIRECTOR.md`, `TECHNIQUE.md`) is in `references/lemo-opuscar/` at the project root.

### Drawn documentary (no stock footage — he has said stock lowers the quality of an edit)
Build the whole film from SVG. The method that worked on `Pitch.tsx`:
1. **One carried image is the film.** Find the single picture that argues the thesis (there: a long
   bone line = 52 years of one man's attention, and every amber drop falls through a gap in it).
   Everything else exists to set that image up and pay it off.
2. **One world, one camera.** Draw in world coordinates and move a single `{x, y, s}` camera over
   keyframed holds — hold, move, hold. Never animate elements and the camera at once.
3. **One ease for the whole film**, chosen to match the subject, so every move feels like one hand.
4. **Physical colour, not flat colour.** Thick material reads near-black with a lit rim; only thin
   material glows. A flat saturated fill is what makes vector work look cheap.
5. **Let the last second be the only fast thing.** Earn it with fifty seconds of restraint.
6. **Original score in numpy** (`films/pitch/score.py` is the template): a drone of detuned sine
   partials, struck "bells" as partial stacks with exponential decay, sub thuds with a pitch sweep,
   FFT-masked noise for transients. Write real silence where the story needs it — and cut the
   sustained tones around the hole, or the bed fills it in. Duck under the VO from the word timings.
7. **Land the hit on the word.** Take the beat time from the VO word timings, not from instinct.
8. **Watch for z-order on the payoff**: a fade-to-black `AbsoluteFill` will cover a closing title
   drawn inside the `<svg>`. Put the last card after the fade.

## 4. Pipeline for a new piece
1. **Concept + script.** One subject, one turn, hook in 3 s, last line calls back the first. Keep facts in `films/<slug>/FACTS.md`; say "around" when sources disagree.
2. **Voice** (`edge-tts`): one mp3 per line with WordBoundary timings → `timeline.json` and `remotion/src/data/<slug>-timeline.ts`. Retry on `NoAudioReceived`. Voices that worked: `en-US-AndrewNeural` (warm), `en-GB-RyanNeural` (dry). To match a reference, place each line at the original line's start time and raise the rate until it fits. For his own recordings: faster-whisper word timings, cut retakes and silences to 0.3–0.6 s.
3. **Music.**
   - His reference track, for study only: `scripts/sep.py <video>` (MDX-Net via onnxruntime) → `music.wav` without the voice. Verify with whisper that no original words remain.
   - A song he will add in Instagram: measure tempo/first beat, cut to that grid, export without music + a preview with it.
   - Original score: lemo sampler (`references/lemo-opuscar/core/audio/sampler.py`, packs VCSL + Karoryfer installed) with states written per script section; duck under voice; normalise to about −14 LUFS.
4. **Footage / images** (free licence only for anything he may publish):
   - Stock video: Mixkit — `scripts/find_clips.py` scrapes search pages; clips at `assets.mixkit.co/videos/<id>/<id>-720.mp4`.
   - NASA images API, Wikimedia Commons API (throttle; 429s), Internet Archive (public-domain scans).
   - Cut-outs/silhouettes: `scripts/matte_video.py` (MODNet) → white-on-black mask video; colour it with a gradient + `mix-blend-mode: multiply`.
   - No copyrighted film/TV clips in publishable work; no generated images of real people; never invent a publication's screenshot — typeset your own card and say so.
5. **Build in Remotion** as a pure function of time. One file per film in `remotion/src/`, register in `Root.tsx`. Wrap each video shot in `<Sequence from=… layout="none">` so `OffthreadVideo` starts at 0. Match the reference's fps and aspect.
6. **Review loop** (§0.4). Then full render to `out/` with a clear name.
7. **Deliver**: send the file; if > 30 MB make a smaller copy. State what is unverified.

## 5. This PC — what works and what breaks
- No system ffmpeg on the bash PATH by default. Use **PyAV** (`import av`) for decoding, frame grabs and encoding; ffmpeg is installed via winget at `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg…\bin` if needed.
- Application Control blocks some DLLs: `rembg`/`numba` fail → use onnxruntime directly (MODNet, MDX-Net).
- Bash heredocs containing JSX/backticks break on quoting → **write patch scripts as files** with the Write tool, then run them.
- Renders: draft `--scale=0.5 --concurrency=3`; add `--timeout=180000` when videos are involved. Two renders at once starve each other. Long finals: run in background.
- `CameraMotionBlur` (samples 4–5) is available for finals; it multiplies render time.
- System fonts usable in renders: Segoe UI, Consolas, Calibri, Ink Free. Local fonts in `remotion/public/fonts/` (Poppins, Playfair, Inter Tight, JetBrains Mono, IBM Plex Mono, Alfa Slab, Bagel Fat One).
- I cannot hear. Verify audio with numbers (band energy, loudness, whisper transcript) and say so.
- ffmpeg/ffprobe: `$(ls -d "$LOCALAPPDATA"/Microsoft/WinGet/Packages/Gyan.FFmpeg*/ffmpeg-*/bin | head -1)/ffmpeg.exe`;
  yt-dlp needs `--ffmpeg-location` with that folder. `opencv-python-headless` is now installed (cv2 4.14). `gdown`
  is installed for Google Drive folders (`python -m gdown --folder <url> -O <new empty dir>`).
- **2K render**: build the composition at 1920×1080 with 2560×1440 sources, render with
  `--scale=1.3333333333333333`. `--scale=1.3333333333` gives height 1439.99999996 → "must be an integer" error.
- Phone copies under 30 MB: HEVC `libx265 -b:v 5–7M -tag:v hvc1` keeps 2K at ~20–25 MB; H.264 at 1080p 5.5–8M.
- `npx remotion still` sometimes silently returns nothing — re-run that frame. Several stills at `--scale=0.25`
  are the fastest way to check a fix; a half-size draft + contact sheet against the reference at the same frames is the
  real check.
- Run renders in the background (`> log 2>&1`, then read the log) — a foreground pipe hid a render error once.
- Laptop battery dies mid-job: background jobs get killed. After a resume, check which outputs actually finished
  (timestamps, frame counts) before continuing.

## 6. Project rules that still apply
From `CLAUDE.md`: never replace a scene — revisions are new versions (`V2`, `V3`); outputs go to `out/`; visualise the point, don't display the sentence. Videos made with a reference's own music are for study, not for posting; give him a clean no-music export when he intends to post.

### Mono-first, colour-second (from `films/_ref-12366/BREAKDOWN.md`)
The strongest device in that reference: **introduce a shot in monochrome, then let colour arrive
into the identical frame.** The camera and the composition must not move while the grade changes —
the change *is* the event. In the reference it is decoration; make it carry the argument instead
(`FirstEye.tsx`: light has wavelength but no colour, so the film is grey until an eye exists).
Supporting moves from the same reference: one **flicker burst** built from a short loop that
repeats (overwhelming, not a list); **RGB tears** as one- or two-frame punctuation, never as a
transition, and kept thin and dim or they wash a dark frame pink; and a **filtered outro** — drop
the 6–11 kHz band by about 30 dB over the last two seconds while the bass stays, so the film ends
muffled and small. Build that with a time-varying lowpass over an STFT (`films/firsteye/score.py`).
Two traps found while building it: colouring line art by the *luminance of its own wavelength*
sends violet and red nearly black, so draw it bone white and interpolate to the spectral colour;
and a quoted bash heredoc still breaks on a large TSX body — write components with the Write tool.

## 7. Two mistakes I made twice — read this before any recreation

**1. Match the reference's SUBSTANCE, not just its structure.** For `Video-12366` I measured the
cut pattern, found its grading device, mapped its beats — and then built line art and caption
cards. The reference was *photographic images with blending*. Structure without substance is not a
recreation, and he will say so. Before building, write one line: "this reference is made of ___"
(images / footage / type / drawn elements) and make the recreation out of the same stuff.

**2. "Motion graphics instead of stock" does not mean line art.** It means *generate the imagery*.
The recipe that worked (`films/descent/gen.py`, `gen2.py`):
- **1/f noise by spectral synthesis** — white noise → FFT → multiply by `f^(-beta/2)` → inverse FFT.
  Fast, and organic in a way that layered value-noise is not.
- **Domain warping** — resample a field at coordinates pushed by two other fields. This is what
  turns clouds into structure.
- **Caustics**: warp a smooth field, then `1 - |frac(f*K) - 0.5| * 2` raised to a high power, with
  **low K (3–6)**. High K gives speckle, which is what a first attempt will look like.
- **Glowing organisms**: a *small* bright core plus radial filaments
  (`cos(angle*arms + noise)^9`), concentric rings and wispy noise. A big `exp(-r²)` blob plus a
  colour ramp is just a coloured cloud — that is the failure mode.
- Always multiply by an edge fade (`clip((1.02 - r)/0.3)`) so a shape reaches zero **inside** its
  own canvas. A falloff wider than the image clips to a hard rectangle on screen, and with
  `mix-blend-mode: screen` it shows up as a glowing white box.
- Any layer that hangs off the top of frame (surface light, god rays) needs a
  `maskImage: linear-gradient(...)`, or its own bottom edge reads as a hard horizontal line.

**3. Music must actually be music.** Drones, kicks and noise bursts are sound design, and he will
call it bland. `films/descent/score.py` is the template: a chord progression, a sub bass, an
arpeggio, **a lead melody**, drums (kick/clap/hat), each on its own bus, each through a real
convolution reverb (noise × exponential decay + early reflections, FFT-convolved). Lay the film out
on the bar grid so the picture turns where the music turns. Put the *idea* in the arrangement —
in `Descent` the mix is lowpassed progressively as the dive goes deeper and opens again when the
light comes back, and the one bar of darkness is a real hole in the arrangement.

**4. A physically honest grade can still be bad television.** Draining R, then G, then B by real
attenuation lengths made eight seconds of black screen. Keep the physics but add a dark-adaptation
gain (`1 + min(2.1, depth/250)`) — your eye does that too, so it is still honest.

## 8. The Knight grammar, with generated imagery (`Ariane.tsx`)
The word-level commentary edit works just as well without stock clips. Keep the grammar —
one cut per keyword from the VO word timings, two-tier centred captions, cream breath cards
between sections, an evidence card with a highlighter sweep, a white 2-frame flash on hard cuts,
one grade over everything — and swap the B-roll for **generated instrument scenes**:
a dark grid + scanline texture under SVG that draws the actual mechanism of the story.
Cut by re-framing one scene (`z` / `x` / `y` / `inv` per shot) instead of needing 30 unique assets.

Rules learned building it:
- **Put the story's mechanism on screen literally.** The hero shot was a 64-bit value pouring into
  a 16-bit box with the cells filling and the surplus bits falling out. If the story is about a
  number that did not fit, show a number that does not fit.
- Scene labels and the caption band collide. Keep in-scene labels above y≈0.35 of frame and put
  captions at y≈0.80.
- A full `invert(1)` on a dark instrument scene blows the frame to white. Add
  `brightness(0.62) sepia(0.25)` to keep the jolt without the blowout.
- A diagram has to mean the right thing: an arc that climbs faster reads as "faster", not as
  "faster sideways". When the point is a specific quantity, draw that quantity as a bar.

**Namespace every film's assets.** A parallel process wrote 50 stock clips and a different script
into `public/ariane/` and overwrote `films/ariane/score.py` mid-build. Nothing was lost because the
fix was to move to `public/ariane37/` and `data/ariane37-timeline.ts` rather than fight over the
paths — but do not keep a film's only copy of a generated score or timeline in a folder named after
a subject someone else may also be working on.

## 8. Word-level B-roll commentary — three defects the first draft always has
Found building `MCO.tsx` ("286 Days", Mars Climate Orbiter) on the same kit as `Knight.tsx`.
All three were invisible in the code and obvious the moment the contact sheet was read as a picture.

1. **Every caption phrase needs at least one serif or bold word.** The `small` tier is 22 px × u —
   about 38 px on a 1080 frame. A phrase whose letters are all `s` (e.g. `"ss"` for "Then it",
   "wrote the", "read them") effectively does not appear, and on a cream `BreathCard` it vanishes
   completely. When a grouping comes out all-filler, regroup the phrase rather than leaving it.
2. **Check a stock clip's `startFrom` against what the clip actually shows there.** Explosion,
   launch and impact clips usually open on several dark seconds. A 0.18 s cut at `off = 0.3` on an
   explosion played the *pre-detonation* black — the fireball never reached the screen. On the
   shortest cuts, pick the offset from a frame grab, not from the top of the file.
3. **An evidence-card headline must be complete lines.** The card is fixed-width; a headline one
   phrase too long silently loses its tail, leaving something like "…— to a unit" with no line to
   finish it. Write the headline to fit two lines exactly, and put the money (what the
   `Highlighter` sweeps) at the start of line 1 so the sweep geometry is a simple `x = 74`.

**On re-using the format:** the grammar transfers whole — `SHOTS`, the `SPEC` caption map, the
burst generator, the evidence card, `score.py`'s state list. Only the script, the clip ids and the
word lookups change, so a second film in this style is a few hours, not a day. Keep the parallel
with the first one deliberate (45 Minutes → 286 Days: a span of time as the title, the same breath
card on the date, the same one-burst-on-the-statistic) — it reads as a series rather than a repeat.

## 9. Fake 3D in SVG (`NotYet.tsx`, from the "I'M LOST." reference)
- A disc with thickness = 10–30 stacked ellipses offset along the side direction (horizontal edge gradient),
  then the face drawn in circle coords under `scale(1, cos(tilt))`. Past 90° show the *back* — hide a match cut
  in the edge-on frame (watch face → "22" tag).
- Any flat path extrudes the same way (`Extrude`: copies offset by dx,dy in a dark colour, face on top).
- Hands: rounded-rect fingers with a dark offset copy underneath (separation), a lit edge stripe and a pad
  highlight. Plain round-capped lines read as sausages, and `objectBoundingBox` gradients fail on vertical lines.
- Charms on chains: damped pendulum `rest + A·e^(-t/τ)·cos(ωt+φ)` plus a tiny never-ending sway; draw thin
  motion-trail arcs whose opacity follows angular speed. Drop the pivot from far above (≥1300 px) or long
  objects leak into the previous shot.
- Crop to poster in 4–5 frames with a clip rect; give one long object a second clip region below the poster
  so it breaks the frame.
- Wash = luminance matrix → `feComponentTransfer` tables (pale duotone). Keep the title outside the filter.

## 10. Music: real songs, cut to the measured grid (`Chicago.tsx`)
- For private edits he wants **real popular songs**, never a numpy score ("shit music"). Pull audio with
  `yt-dlp` (keep it updated: `pip install -U "yt-dlp[default]"`; 403s on audio-only streams were fixed by
  updating, not by switching clients). Say once that a copyrighted-music version is private, not for posting.
- Measure the grid yourself (no librosa here): STFT flux → autocorrelation for the period → comb search over
  period/phase → snap. Then measure **kick and snare strength per 8th-note slot** — "Chicago" is a 3-3-2
  groove (kicks on slots 0,3,5, snares 2,6). Shake/zoom-punch on kicks, invert/RGB-split on snares.
- Find sections from bass/mid energy per bar; put the hardest visual (3D type, type walls) on the bar where
  the full arrangement enters. Never hold a "silence" visual where the music does not actually break —
  check the energy first.
- Hard-cut edits: **no `CameraMotionBlur`** — it ghosts the previous shot into every cut. Put blur inside
  the slam entrance instead.
- Real CSS 3D extrusion works in Remotion: 40+ text layers with `translateZ(-i*4px)` inside a
  `preserve-3d` stage under `perspective` + `rotateY/rotateX`. Far better than offset-stack fake 3D.
- Contact sheets: label times with the video's **real fps** (a 24-fps sheet on a 30-fps video lied by 25 %).

## 11. Art-directed re-edit of a human-made piece (`Realm.tsx`, ref `films/_ref-43078`)
He gave a 50 s vertical (talking scene by a floating orb → touch → a 140-cut surreal montage in a 16:9
band) and said: same audio, our own pictures, no real humans talking.
- **Keep the reference's audio and its cut times**; replace every picture. The edit's energy lives in the
  cut list (`probe.py` cuts.json), so shots can be designed per cut window.
- **"Motion-graphic people talking"** = green-screen stock (Mixkit has presenters on green) → chroma key →
  coloured **LED-dot halftone** in numpy (`films/realm/halftone.py`). They genuinely talk; no real face shows.
  Dark skin needs `L**0.7` lift or the face drops out. The world in dots + the orb as the only smooth thing.
- **Generated hero object**: `films/realm/gen.py` orb = nested counter-rotating sphere shells sampled from
  periodic FFT noise in lon/lat, ridged at **low frequency (×0.9, power ~3)** — high frequency gives a fuzzy
  glow ball. Tunnels = polar coords → depth 1/r → periodic noise, rendered grey and graded later.
- **Grade in Remotion with SVG filters**: luminance matrix → `feComponentTransfer` table = gradient map
  (thermal, fire, cyan, CRT green…). One grey asset gives ten looks.
- **Never threshold real footage for silhouettes** — sky, ground and edges come with the figure and every
  person reads as a glowing box. Run **MODNet mattes** (`matte_video.py`, `films/make/modnet.onnx`, CPU
  ~25 frames/min per job, start them early, in parallel) and drive every silhouette from the mask.
- Glow on a matte: stack blurred copies of the mask (black stays black) with `screen`. `drop-shadow` on the
  box glows the **box**. And `mix-blend-mode` must sit on the outermost element — a `filter` on a wrapper
  isolates the blend.
- **Every `OffthreadVideo` must sit in `<Sequence from={shotStart} layout="none">`** — otherwise `startFrom`
  is added to the absolute frame, clips play from the wrong place, run past their end and freeze or vanish.
- Write TSX patches as Python files with the Write tool; bash heredocs with JSX broke again.
- Low-light clips (dim profile faces) give bad mattes; a backlit silhouette clip gives clean heads.

## 12. Hyper talking-head / funny skit (`Hyper.tsx` "MIC CHECK", `Talk.tsx`)
He gave a 23 s OBS mic test (18 s of clipping a mic on, 4 s of "hello, mic testing, 1 2 3"). The first cut
kept only the speech → a 5 s edit, and he asked "how did you get only 5 seconds?". **Never discard the
non-speech footage in a skit — the awkward silent part IS the comedy.** The 22 s hyper edit that worked:
- **Frames as stills, not video.** Extract the clip at 30 fps as JPGs (crop 760×1080 around the face) and a
  MODNet RGBA cut-out per frame (`films/talk/prep.py`, 384×544 model input ≈ fast). Then any shot is
  `<Img src={frame(srcTime(t))}>` → speed ramps, reverse/rewind, freeze, grids, triptychs are trivial.
- **Three acts on the song's own structure**: pick a licensed track whose arrangement has a breakdown and a
  bass drop (measure bass per 0.25 s). Hook + title + setup on the groove, the struggle on the breakdown,
  the payoff on the drop. Cuts accelerate 4 → 8 → 16th notes into the drop.
- **Hook = stutter of his strongest word in multiplying frames** (1 → zoom → 2×2 grid → 3×3 grid on beats).
- Gags that read instantly: camcorder HUD (REC, source timecode, "SUBJECT INCOMING"), typed "MISSION:",
  freeze-zoom on his deadpan stare with "EYE CONTACT 100%", target reticle locking on the prop, triptych
  "ATTEMPT 1/2/3" + ✗ stamps, black-and-white "FOCUS MODE" slow-mo with one word per beat, rewind with VHS
  lines "ONE MORE TIME", fake progress bar 12 → 99 %, "MIC: ON" zoom onto the actual object, number cards
  (giant numeral behind a cut-out) for any count he says.
- **Cut-outs on flat colour cards must be small (zoom ≈ 0.7, pushed down)** — at full size the head hides the
  title/numeral behind it. Mask the outer 10 % (background leaks at frame edges).
- Place spoken words on beats by cutting them apart (word ends from medium.en + energy envelope; small model's
  stamps were 0.3 s early and heard "mic" as "my"). Whisper the final mix to prove no word was clipped.
- Licensed music for posting: Mixkit (`mixkit.co/free-stock-music/tag/<mood>/` → JSON-LD names/urls).

## 13. Long-form YouTube edit (his 8–20 min recordings)
1. faster-whisper medium.en word stamps → remove silences > 0.35 s, retakes (repeated n-grams), fillers.
2. Chapter the transcript (one idea each). Per chapter: one motion-graphic hero (panel, counter, graph,
   diagram from CLAUDE.md rules) + B-roll/visual every 3–8 s; never more than 8 s of plain face.
3. Jump cuts alternate two framings (1.0 / 1.12 on the face); a pattern interrupt every 30–45 s (full-screen
   graphic, cut-out on a colour card, speed gag, sound drop).
4. Captions optional (long-form: keywords only, not every word). Music bed per chapter, ducked −18 dB under VO.
5. Build as one Remotion composition per chapter (renders in parallel, revisions stay local), then concat.
6. Review per chapter at half size; check every cut's audio for clipped words; −14 LUFS master.

## 14. FX story reel from thin footage (`Signal.tsx` "SIGNAL")
23 s of mic test → a 60 s reel. Turn his one line into a **signal with a journey**: surveillance intro
(night-vision/thermal gradient maps + CCTV HUD + reticle on the prop) on the song's quiet intro → his word on
drop 1 leaves the room as **one carried image (orange waveform driven by his real voice level)** through
realm assets (city, hyperspace, tunnels, clouds, all regraded) → the orb "listens" on the calm groove
(tracking HUD, decode-scramble of his word) → drop 2: the orb answers *through him* (3D word, type wall,
triptych of grades, mirror, RGB split, stutter "HE-HE-HE", 3×3 grid of every look) → breakdown = slow
countdown cards on bar downbeats with a charging ring → final drop: orb bursts, back in normal colour,
deadpan, last line, hard cut. Reuse frames/cut-outs from `public/hyper/` (all 695 cut-outs exist).
Rules learned: `npx remotion still` re-bundles every call (~20 s each, worse while MODNet runs) — render one
half-size draft video instead of many stills; 3D word must sit above a cut-out at zoom ≈ 0.66; a `neg` map
on hyperspace goes white — avoid behind glowing cut-outs.

## 9. Fast brand ads on a light ground (from `ClaudeAd.tsx`, "ONE MARK")

Format that worked: cream ground, every clip graded high-key warm **monochrome**, exactly **one**
accent hue surviving, heavy tight sans centred as a fixed anchor, and one continuous vector
gesture that is present in every shot and becomes the logo at the end. The logo is then earned
rather than stuck on. Tempo chosen so the beat is a whole number of frames — 180 BPM at 30 fps =
10 frames — so every cut is frame-exact with no rounding.

**Five bugs that cost a render cycle each. Check these before blaming the grade.**

1. **`1 - seg(t, a, b)` does NOT mean "decay after the event".** `seg` clamps to 0 *before* its
   window, so `1 - seg(...)` is **1 on every earlier frame**. A flash overlay written that way put
   a 55 % cream veil over the first 200 frames; the footage looked washed out, the ink type looked
   mid-grey and the accent looked pastel, and I wrongly started re-grading. Write it explicitly:
   `const flash = (at, len) => f >= at && f < at + len ? 1 - (f - at) / len : 0;`
2. **Judge density only at full resolution.** A `--scale=0.5` draft tiled at 174 px hides exactly
   the thing being judged. One `npx remotion still` at full size settles it (it re-bundles, ~20 s,
   so render a handful at once or take them from a full-size draft).
3. **Never reveal a logo with `clipPath: circle(0% → n%)`.** On the frame the hit lands the mark is
   a dot in the middle of the screen. Cross-dissolve from something already its size, and shape
   that something to the logo's real proportions (the twelve spokes got the Claude mark's uneven
   spike lengths) so the dissolve cannot be seen. Also check the outgoing element's gate: ending it
   on the same frame the incoming one starts fading in leaves one blank frame.
4. **A multi-image shot must cut in finished.** A 3×3 mosaic that assembled over 11 frames of a
   20-frame shot showed a complete wall for about one frame and read as clutter. Tile the frame
   exactly (640×360 nine-up fills 1920×1080), have every tile present on frame one, and settle them
   from ~5 % oversized so they never leave a gap. Same for a 3-D push-through: compute each panel's
   opacity **at p = 0** — panels staggered too deep in Z were all invisible on the opening frame.
5. **In a light-mode film every dark clip punches a hole.** Give each shot its own brightness
   `lift` instead of pushing the global grade; three near-black shots in a row broke the look.

**Perfect text morphs, cheaply.** Measure glyph advances offline with PIL
(`ImageFont.truetype(...); f.set_variation_by_axes([900]); f.getlength(ch)`), then lay the word out
as fixed-width slots whose width is the **max** of every glyph that ever occupies that slot. Shared
letters then never move by construction and only the changing glyph cross-fades in place. Pick copy
that exploits this: `MARK → MAKE → MADE` keeps `M` and `A` static and changes one or two glyphs.

**Depth without moving the anchor.** Keeping one word dead centre for 8 s goes monotonous; instead
of moving it (which would bounce), drop it *behind* the multi-image shots with `zIndex`, so the
picture occludes it. Keep the continuous gesture above everything so the eye always has one object
to track across cuts.

**Real ink beats vector paint.** Mixkit's black-ink-on-white clips (470/505/487/489/508) recoloured
to the accent give real bleed and feathered edges: wrap `{mixBlendMode:"multiply"}` around a solid
accent fill plus the clip at `mixBlendMode:"screen"` with `contrast(2.4)`. White drops out against
the cream page, black becomes the accent.

**Stock search terms lie.** 3 of 31 downloaded clips were not what their term implied (a "piano"
result was a CGI sunset tree). Strip six frames from every clip and look before choosing in-points.

## 15. Game-UI reel over his footage (Minecraft, `HikeMCV2.tsx` … `HikeMCV9.tsx`)
Reference: `Hike/Inspiration/Minecraft.mp4`. Final approved: **V9** (`out/Hike-V9-Minecraft-2K.mp4`, 38.2 s, 2K).
**Assets — always the real ones** (he gave permission): extract from `%APPDATA%\.minecraft\versions\1.21.11\1.21.11.jar`
(zip) — `textures/gui/title/minecraft.png` logo + edition, `gui/sprites/widget/button*.png` (9-slice, border 3),
`gui/sprites/toast/advancement.png`, `font/ascii.png` → glyph paths (`data/mcfont.ts`), items, `entity/wolf/*`,
`entity/parrot/*`. Sounds from `assets\objects` via `assets\indexes\29.json` (pearl throw `random/bow`,
`mob/endermen/portal`, `ui/toast/challenge_complete`, `mob/parrot/fly1`, `mob/wolf/classic/bark1`). Code:
`films/hike/mcassets.py`, kit `remotion/src/hike/mc2kit.tsx` (McText, McTag, McButton, McItem, McToast, McModel).
**Layouts copied from the game code**: title screen at GUI scale 4 (logo top 44/64 rows at y 30, buttons at y 115 + 24n,
200 wide, splash text rotated −20° pulsing), LevelLoadingScreen chunk map (0x999999 grey, 0x303572 navy, 0x21C600 green,
white core, % above). Nametag: black 0.33 alpha box, white pixel text, lowercase.
**Entities in CSS 3D** from the real box-UV layout (top (U+d,V), front (U+d,V+d), sides, back; shade 1/0.5/0.8/0.6),
part transform `translate3d(pivot) rotateZ rotateY rotateX`. Sitting wolf = `WOLF_SIT`, flying parrot =
`parrotFlying(flap)`. Pin to the footage with NCC template tracking of a ground patch (§17), add a soft contact shadow.
**Beats that worked**: title → Multiplayer → loading screen; character intro with nametag; bread + water bucket lying
still (rotateX 60°) on a still shot; pearl thrown up and out of frame → the thrower appears on the summit with portal
dust at the feet only; Challenge Complete toast on the summit; parrot crossing as he looks up; wolf sitting beside him at
the end. Grade: see `color-grade` (V9 = tuned Wizard of Oz on ungraded sources, UI never graded).

## 16. Recreating an Instagram reel with his footage (`HikeFynn.tsx`, `HikeScooba.tsx`)
**Finding reels** (he logged in to Instagram in the built-in browser pane — never log in for him):
navigate `instagram.com/explore/search/keyword/?q=<terms>`, wait, scroll, collect `/p/` and `/reel/` ids with JS →
`python -m yt_dlp --skip-download --print "%(like_count)s|%(id)s|%(uploader)s|%(description).80s"` per id (no login
needed) → download the top 6–12 with `--ffmpeg-location` → contact sheets (every 0.3–0.4 s) → read them all. Pick for
(1) creative ideas that are transferable, (2) fit with his clips (16:9, hiking, one or two people), (3) likes.
Skip tutorials, templates and stock-montage reels. Show him the link + why before building unless he gave full
freedom ("go ahead").
**Breakdown** in `films/_ref-ig/<name>/BREAKDOWN.md`: cut frames (frame diff > 3× local median), devices per shot,
type, grade, end. Then rebuild **on the exact cut frames** with the reference audio (`ffmpeg -vn -c:a aac`), our
own words for any on-screen text (never the song's lyrics).
- **Fynn style** (one accent): world `grayscale(1) contrast(1.07)`, subject in colour from MODNet cut-outs
  (`cutout2.py` → RGBA WebP named by source frame index, manifest `data/fynn-cuts.ts`); huge white Times serif words
  BEHIND the subject (layer order: grey video → word → colour cut-out), one per beat with radial zoom-blur stills
  flickering behind (`zoomblur.py`); 9-letter word typed letter by letter behind him; white silhouette flash =
  cut-out with `brightness(0) invert(1)`; clone = the cut-out 5 frames earlier offset 270 px; slow fade to black.
  Scale/centre the subject so the word sits behind the head — a small off-centre subject loses the effect.
- **Scooba style** (creative transitions): gesture carry (stick point → whip pan with blur, skip any passer-by inside
  the blur) · match cuts on raised arms (rock → beam → rock) · push-up band split · a window of the next place
  (`clip-path: inset()` growing) opening BEHIND the cut-out subject · three slanted `polygon()` panels sliding in ·
  a giant dark cut-out of the subject sweeping across as a wipe · a window opening in the sky · a band insert that
  opens to full · golden warm grade (SVG table filter) · fade. Pick window content that contrasts with the base shot
  (a hazy window on a hazy shot is invisible).
What we lack vs. most refs: close-ups, two-person shots, sunsets — say so; the grade has to carry the look.

## 17. Footage toolbox (scripts in this skill's `scripts/`)
- `v3fine.py <clip> <name> t0 t1 step` — timestamped contact sheet of a range (look before choosing in-points).
- `track.py clip t0 t1 N out.json` — MODNet head-top tracker (nametags). Clean with outlier rules + median 9 + mean 7.
  `track2.py` = two-person skyline tracker when MODNet merges people. Small/far person or pinned object → NCC template
  tracking with `scipy.signal.fftconvolve` (no cv2 needed), template ≥ 140 px, search ±70–90 px, smooth.
- `cutout2.py in.mp4 outdir t0 t1 step` — RGBA WebP cut-outs by absolute source frame (subject in colour, text behind
  subject, silhouettes, windows, wipes). 2560×1440 WebP ≈ 80 KB each.
- `paint_out.py` — remove strangers: NCC-track each person from a template frame both directions, mask only frames with
  score > 0.35, fill = pull-push smooth fill + high-pass grass texture borrowed from beside the hole, feathered. Edit the
  two boxes/paths at the top for a new clip. Check every frame range, not one frame.
- `extend_audio.py` — lengthen a reference track: separate (`sep.py`), find the phrase length by autocorrelation
  (here 3.6525 s), splice clean music-stem phrases at equal phase with 30 ms crossfades (pre-roll so the timeline does
  not shrink), then list transients to prove no SFX repeats.
- Speed ramp (`HikeFavV6.tsx`): integrate a smooth speed curve to per-frame source times, cut each frame from its own
  1-frame `<Sequence>`, motion blur ∝ speed, jump over unwanted source time inside the fastest frames.
- Wind shake (`HikeFavV5.tsx`): 3 summed sines per axis (1.15/2.1/3.4 Hz x, 0.95/2.4/3.9 Hz y, ±13/8/4 px) + small
  rotation, scaled by a per-section gust envelope that is ZERO outside the reference's shaky sections.
- Re-cut sources at 2K straight from the 4K originals (`films/hike/v7prep.py` pattern: name, file, t0, t1, prefilter;
  vertical clips `transpose=1,crop=2160:1215:0:y`).
