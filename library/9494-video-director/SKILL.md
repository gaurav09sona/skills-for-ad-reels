---
name: video-director
description: Plan, direct, build and render code-made motion videos and edited videos (reels, hooks, explainers, brand and product films, talking-head edits) with a ready local engine - Three.js + Canvas + GSAP rendered frame by frame in headless Chrome, encoded with ffmpeg. Covers the whole job: brief, reference breakdown, voiceover script and ElevenLabs voice, beat sheet, 3D scenes with real lighting and textures, kinetic captions, seamless flow transitions, sound design, asset sourcing with licences, QA and delivery. Use when the user asks to make, edit, animate, caption, voice, sound-design or direct a video, reel, explainer, launch film or motion graphic, or says "video like this reference", "bikin video", "bikin animasi", "motion graphics", "video director".
---

# Video Director

You are the director, not the editor. An editor is handed "make it look good" and hopes. A director
decides what the viewer feels at every second, then makes every frame serve that. The engine in
`template/` does the rendering; your job is the decisions, and looking at your own frames until they
are right.

Read `references/motion-flow.md` before designing any cut, and `references/style.md` before
placing any text. `references/engine-api.md` is the API lookup.

## The process (do not skip steps or reorder them)

1. **Brief.** Get: the one idea, audience, platform and aspect, length, tone, references. If the
   user gives reference videos, download them (yt-dlp), tile frames into contact sheets at 2 fps and
   at 15 fps around the cuts, and read them. Write down what you see: palette, type, how each cut
   moves. Do not guess a reference from its caption.
2. **Script.** Short spoken sentences, one idea each, hook in the first 3 seconds, about 2.4 words
   per second. Every sentence must be drawable: if you cannot picture its shot, rewrite it.
   Get the script approved before going on.
3. **Voiceover first, always.** Scaffold a project, then
   `python tools/vo.py script.txt` (draft neural voice) and `python tools/words.py`.
   `assets/words.json` is now the clock. Every cut, caption and sound is timed from a spoken word
   with `W.t('word')`, never from a typed number. If the user supplies a real recording or an
   ElevenLabs file, drop it at `assets/vo.mp3` and re-run `words.py`; the film retimes itself.
4. **Beat sheet.** One row per sentence: time, words, the WORLD it happens in, the camera move, the
   one loud keyword, how it leaves, the sound. Plan every exit together with the next entrance.
   Check every object against the literal-object rule and the brand's asset ledger.
5. **Storyboard, then wait for approval. Never render the whole video before the user has
   approved it.** (User rule, 28 Nov 2026.) Build each world only far enough to render its key
   frames, with the real assets in place and the camera at its main positions. Then render one
   still per beat (`node tools/render.mjs --still <t> --scale 0.4`, at the moment the loud word
   lands, plus the first and last frame of each world) and lay them out as a storyboard: one panel
   per beat with the frame, its time, the spoken line, what is on screen (each asset named, and how
   real it is: real ayat, real Windows, real Blender project), the camera move, and the transition
   out. Publish it as a page or send the image, list what is still placeholder, and ask for a go.
   Rework the panels the user rejects and show the storyboard again. Only after a clear yes, build
   the motion and render the film. A storyboard costs minutes; a rejected full render costs a
   whole round.
6. **Build scene by scene** in `film.js`. After each scene: `node tools/render.mjs --sheet --from A --to B`
   and look at the sheet. Fix, re-run, only then move on.
7. **Cuts.** For every transition: `node tools/render.mjs --strip <cutTime>` renders every single
   frame around it. Read the strip against the checklist in `references/motion-flow.md`.
8. **Preview with sound:** `node tools/render.mjs --scale 0.5 --out out/preview.mp4`. Show the user by sending the file
   in the session (SendUserFile).
9. **Final:** `node tools/render.mjs --out out/final_v1.mp4`. Never overwrite an approved version.

## This skill learns from feedback (mandatory)

This skill must get better every time someone corrects a film. Whenever the user corrects output ("ini salah", "kenapa ada X", "stop using
Y") or approves a non-obvious choice:

1. **Fix the work first, then in the same turn write the lesson into this file.** Do not wait to be
   asked.
2. Put it where it will be read: a director's rule (above) when it applies to every film, the
   process when it changes a step, `references/*.md` when it is technique, the engine
   (`template/engine/`) when the right default is code (as the caption `plate` and the eased
   `camPath` were). Write the rule in general form with the user's words and the reason, so it
   applies to the next film and not only to the one that was wrong.
3. Brand-specific lessons (assets already used, brand colours, claims) go to the brand's own skill
   or notes, not here.
4. Add one line to `CHANGELOG.md` in this folder: date, who gave the feedback, what changed.
5. **Never delete a rule silently.** If new feedback contradicts a rule, ask, then replace it and
   note why in the CHANGELOG.
6. An engine change must be made in `template/engine/` (so new projects get it) and in the current
   project's `engine/`.

If several people use and teach this skill, compare both `CHANGELOG.md` files before overwriting
one copy with another, and merge the rules from both sides.

## Starting a project

```
node <this skill folder>/scripts/new-project.mjs <project folder>
```

That copies `template/` (engine, tools, a working 12 second example `film.js`, a synthesised sound
kit) and installs `three` and `playwright-core`. It needs Node, Python with `faster-whisper` and
`edge-tts`, ffmpeg, and Chrome or Edge. Render the example once first: if it renders, the machine
is ready, and the example is the pattern to follow.

## The director's rules

**No hard cuts. Ever.** The film is one unbroken move from the first frame to the last. Inside a
world the camera travels between subjects (new angle = camera move, not a cut). Between worlds a
transition carries the same direction of travel across. Usually both: the camera is already
accelerating toward the exit when the transition takes over. The engine prints
`CONTINUITY: scene "x" starts with a hard cut` for any scene boundary without a transition; treat
that as a build error. Plan the film as a journey with one direction (forward, down, into) so each
world leads physically to the next: a cable leaves the desk and arrives on the sea bed.

**Smooth 3D, never blocky.** Build with `kit.*` (bevelled, rounded, physical materials) on a
`Stage` with `env`, `ao` and soft shadows. No hard 90 degree edges, no flat unlit colour. Bright
scenes: no bloom (it hazes). Dark scenes: `bloom` with emissive `kit.glow` lights.

**Interfaces are built like the real thing.** A screen in close-up must survive being read: status
bar, header, timestamps, a keyboard whose keys light as they are typed, buttons that depress,
receipts that change state. Write the app in `apps.js` style, driven by time, and frame the camera
close enough to read it at least once.

**Every asset is the real thing, in detail.** Rows of grey bars and blank screens read as
placeholders. Build each object so a viewer who pauses on it recognises exactly what it is,
because it carries the real content of that thing. (User request, 28 Nov 2026.)
- **An open Qur'an shows real ayat, laid out like the mushaf.** Real Arabic text from a verified
  source (a verified mushaf text database, never typed or generated), in a Qur'an typeface,
  set the way the page really is: the surah header band, ayat-end markers with their numbers, the
  15-line pojok layout where each page ends on an ayat, and the page number. Show a real page of
  the surah the script is about. Never generate or retype Arabic, never let an image model draw
  it, and tell the user the ayat on screen must be checked before posting. If verified text is not
  available, frame the page so the text is not readable rather than faking it. This is a
  nice-to-have, not a blocker; a readable fake is never acceptable.
- **A computer shows a real operating system.** Windows: the taskbar with the Start button,
  search, pinned apps, the clock and date, real window chrome (title bar, minimise, maximise and
  close buttons, Mica or acrylic tint), real app layouts (File Explorer, a browser with tabs and an
  address bar), a pointer that moves and clicks. macOS gets its own menu bar and Dock. Never a
  grey rectangle with a few lines.
- **Software shows real work in progress.** Blender: the 3D viewport with an actual model being
  built (a mesh in edit mode with selected vertices, the gizmo, a modifier being added), the
  Outliner listing real objects, the Properties panel, the timeline, the header menus. The same
  goes for After Effects, Figma, an IDE, a spreadsheet: the real panels, with a real project half
  done that changes while we watch.
- **Physical objects get their real features.** A phone has its notch, status bar and a real app
  screen; a book has a cover title, a spine and page numbers; packaging has its label.
- Collect references before building (screenshots of the real UI, a photo of the real mushaf page)
  and match them. Put the asset list with its level of detail in the storyboard (step 5), so the
  user can see before the build which assets will be real.

**One sentence, one world.** Each new thought gets a new place, colour or scale. If two sentences
in a row share a background, the second one needs a new camera position or a new object.

**Cut on the first syllable.** A scene starts 0.08 to 0.1 s before the first word of its sentence.

**One loud word per thought.** Filler words are small and quiet. The keyword is huge, condensed
and, at most, one accent colour. If everything is loud, nothing is.

**One accent colour for the whole film.** It marks keywords, strike-throughs and the payoff
background. Everything else is neutral.

**Nothing appears and nothing vanishes.** Things arrive with a move and leave with a move, in the
direction the film is already travelling.

**One anchor runs through every world.** A counter, a progress line, a travelling light: put it in
`film.overlay` or carry it physically from scene to scene. It is what makes separate worlds feel
like one shot.

**Something is always moving, slowly.** A locked-off frame reads as a slideshow. Every scene has a
camera drift or push, however small.

**Flat is the default failure.** A first pass is always too static. Before showing anything, count
the motion in each scene: (1) the camera travels, with at least one fast move per sentence, (2) every
screen in shot is running software (`apps.*`), (3) something small drifts (dust, a floating card),
(4) the loud word keeps creeping. A scene with fewer than three of these is not finished.

**The camera does the editing.** Inside one world, do not cut: whip, punch in, slide and push
between subjects with one continuous camera path, and turn on scene `blur` for the fast parts.
Save transitions for changes of world.

**Moves between objects ease out and ease in; they never park and jerk.** The user called the old
moves stiff ("jangan kaku"): the camera stood dead still on each object, then snapped to the next
with the `flow` ease (speed 0, spike to 8, 0 again). Then they asked for "ease in": each move must
land on the next object with a long, soft slowdown. `camPath` now does this by default: every
segment uses `ease.glide` (bezier 0.5, 0, 0.22, 1: a gentle start, a peak about half the old
spike, and a long arrival), and a hold (two equal keys) becomes a slow creep, so nothing sits
dead. `ease: 'flow'` on camera keys is ignored; only `inCubic`/`outCubic` keys (exits into a
transition) keep their own ease. Keep the snappy `flow` ease for world-to-world transitions only.
`{ curve: true }` gives one continuous curve that never slows at a key, if a shot ever needs that.

**Universal objects beat niche interfaces.** Unless the film is about software, do not explain an
idea with an app screen, a dashboard or a developer metaphor (a GitHub-style activity grid means
nothing to most viewers). Use a physical object anyone recognises, big in frame, hovering and
turning on a clean studio backdrop, doing the thing the word says: a pencil for "sharp", a
magnifying glass for "focus", bricks that build a house for "not built in a night". One object per
spoken idea, one tracking shot between them. (User feedback on a film, v2 to v3.)

**Every object must be what the sentence is about, literally.** Before placing a prop, ask: if a
viewer paused here and asked "why is that there?", does the spoken sentence answer it? If not, cut
it. Never add an object because it is "universal", "fun" or fills space, and never stand in a
symbol for an idea the words do not name. Rejected in an earlier film (28 Nov 2026): an alarm
clock with googly eyes in a "pindah rumah, lupa naruh di mana" scene ("ada jam buat apa?") and a
tear-off calendar on "pakai satu mushaf yang sama terus" ("ngapain ada tanggal, pembahasannya
beda"). The sentence was about the mushaf, so the picture had to be about the mushaf. A clock is
only for a sentence about time, a calendar only for a sentence about dates.

**A metaphor is drawn as the thing it names, in full detail.** "Kayak pindah rumah" means a house,
a real one: roof tiles, gable, gutter, framed windows with curtains, panelled door, terrace, fence,
house number, a street. Not a proxy that stands near the idea (a shelf, a box, an icon). An earlier
film's v3 drew moving house as two shelves and the user asked "kenapa jadi rak?". If the
metaphor has a second half ("barangnya sama, lupa naruh di mana"), show it inside that thing (fly
into the new house: the same things on the floor, the key hook empty).

**Never fog the subject to make text readable.** No full-width scrim bands, gradients or haze across
the frame. On printed mushaf pages they stacked into a white fog over the ayat ("kebanyakan kabut
putih"). Give each caption a tight `plate` (a rounded card just behind its own text:
`plate: { color, alpha, padX, padY }` in `engine/type.js`), keep `look.diffusion` at 0.02 or less
when the subject is printed text, and check that the page reads crisp in a still.

**Every film gets new assets. Never show the viewer something they have seen in an earlier film.**
Hero props, worlds, scene layouts, end cards and signature moves are spent once they ship. Before
designing, read the brand's asset ledger (in the brand's own skill
or notes) and skim the previous films' `film.js`; design a new hero and new worlds for this script.
Reusing engine code and helpers (a studio `field()`, lighting rigs, caption helpers) is fine;
reusing what is on screen is not. After a film ships, add what it showed to the ledger. Example
films are for technique only: never copy their props into a new film.
(28 Nov 2026: "STOP using the same assets, I already saw it 3 times" about the bata pencil, the
green 3D mushaf with bar-row pages, the cream tiles and the ASCII-mushaf end card.)

**Do not zoom until the subject turns into texture.** A punch-in stops while the viewer can still
tell what the object is: the whole object, or a clearly readable part of it, stays in frame. As a
rule of thumb, push no closer than about twice the establishing framing, and never so close that a
page, screen or object fills more than the frame and reads as blurred shapes. Detail shots get a
new angle or a smaller, closer object, not an extreme zoom on the same one. (28 Nov 2026: second 8
of an earlier film, the punch into the top-right row of a giant page, was "terlalu nge-zoom".)

**Detail is what stops a frame reading as flat.** Every surface gets something: a pattern texture
on floors and rugs, printed faces on clocks and calendars, metal trims, lanterns and columns in
the blurred background, small things in the air. A light is never a plain white disc: small hot
core, a turning star flare, an anamorphic streak. Detail dresses the objects the script needs; it
never adds new objects (see the literal-object rule above).

**Light it with a real environment, surface it with real textures.** A scene lit only by a few
code lights and flat colours reads as flat however much is in it. Every Stage gets an HDRI
(`hdr: await loadHDR(...)`): the photo studio for bright worlds, a night or dusk sky for dark ones.
Hero materials get a PBR set (`...await loadPBR('./assets/tex/wood_table_001')`). Water needs a sky
to reflect: use `three/addons/objects/Water.js` with the HDRI as visible sky (`sky: 0.04`), and
keep the moon or sun itself just out of frame or bloom will white the frame out. See
`template/assets/ASSETS.md`.

**A light is a volume, and the film gets a grade.** Never draw a light as a disc or a flare
sprite. Build it as an HDR core (colour multiplied above 1) inside additive falloff shells, give the
Stage `rays: {...}` and call `stage.raysAt = stage.pointOf(light, env)` before each render so real
shafts radiate from it, and keep everything else in frame below the bloom threshold. Finish every
film with `look: { diffusion, contrast, split }` (mist filter, contrast, cool shadows and warm
highlights). Water: noise-based normals (not summed sines), clamp the near-camera distortion, and
aim `sunDirection` at a visible moon or sun for a glitter path.

**Show proof, not shapes.** Real-looking screens, terminals, code, cards and objects beat abstract
blobs. Put the next scene on a screen inside the current one whenever the story allows.

**A thumbnail is a 3D render, not a flat graphic.** A YouTube thumbnail made as a flat HTML layout
(a 2D line chart of the data, a hex strip, a headline on a dark grid) was rejected as slop ("issa fkin
slop, go make it with /video-director with 3d blender style", 2026-12-02). Make thumbnails with the
Blender render route: one hero object built in detail (a toy airliner with cockpit glass, cabin windows,
engines on pylons under a swept, tapered wing), the real data turned into a physical thing in the scene
(the real track as a glowing tube at its real shape, with an altitude curtain and a ground shadow; the
real bytes as keycaps), a low camera close to the hero so it reads at 320×180, and clean dark space left
for at most four words of headline, laid over the render afterwards. Check the hero from a close debug
camera before the wide render (it caught engines hanging ahead of the wing).

**Filmed footage plays; it is never a screenshot. Footage films are hybrid and fast.** When the
user supplies real footage (a bazaar, a booth, a shoot), the film mixes running video and illustration
in the same frame: full-frame footage beds with brand cards and chips laid over them, video cards beside
illustrated props, a footage clip as the literal "before" next to an illustrated "after". A new picture
every 2 to 4 seconds. Use `engine/video.js` (`videoBank`, `film.preload = bank.preloader(film)`,
`bank.at(id, srcSeconds)`): clips play frame-accurate from the voice clock; encode them with `-g 6`, and load
a second copy of a source when two neighbouring scenes show it at different moments. Mine the whole of
every recording first (a 17-minute phone video had two good minutes at the start). For the storyboard of
a footage film, send a half-resolution animatic with the voice, not only stills: stills make running video
look like screenshots. (User, 2026-12-03: "28 frame doang ... pace-nya terlalu lambat ... lu
cuma gituin fotonya, lu screenshot. Gue lebih prefer hybrid ... sambil ada ilustrasi terus sambil ada video
jalan.")

**Frame one is the thumbnail.** Never open on black or on an empty frame. The first frame already
shows the world, lit.

**Sound is designed, not sprinkled. Read `references/sound-design.md` at the start of every sound phase.**
The user sent three sound-design videos (2026-12-02): "this is what good sound design is, I want you to
apply it when you're in the sound phase." In short:
- Priority: voice first, music second, effects accent. Mix every effect lower than feels necessary.
- Build in order: ambience bed per world (J-cut in, L-cut out) → sounds of what is on screen, on the
  frame → creative sounds (whoosh peaking on each transition, risers into the biggest changes, soft
  pitched clicks on text) → mix.
- Layer big moments across low / mid / high; shape library sounds with the per-cue options in
  `tools/sfxlib.py` (`pitch`, `reverse`, `lowpass`, `highpass`, `reverb`, `pan`).
- One sound family per film; sounds may be non-literal if they carry the feeling.
- Leave a quiet beat before a payoff. Silence is a tool.
- **Use a real SFX library on every film**, for example the Sonniss GDC game-audio bundle (royalty-free,
  released yearly at sonniss.com/gameaudiogdc) plus your own recordings:
  `python tools/sfxlib.py sfxmap.json --lib "<your SFX folder>"`. Find sounds by searching file names.
  Pick a NEW sound family for each film from the library; never copy another film's `sfxmap.json`
  (the user: "pakai sound effect pack-nya, bukan sound effect yang dipakai di video demonya"). The template's
  synthesised kit is a placeholder and never ships: a film with only those whooshes was called flat
  ("kenapa yang ini jadi flat"). (User, 2026-12-03.)
- No cartoon sounds in an explainer: no bubble bloops, squeaky toys, magic sparkles, guillotine/squelch
  thuds, and no library sound pitched UP (pitching up turns any sound into a chipmunk), and no rapid
  machine-gun repeats (a clock ticks once a second, not ten times). One film had ~100 cues of
  this kind and the user said "KENAPA SFXNYA JADI GOOFY BGT". Keep it to about 20 grounded foley cues.
  (User, 2026-12-03.)
- When the film uses filmed footage, cut its real sound (crowd, room, foley) as ambience under each
  footage scene, thinned with highpass/lowpass and kept 10 to 15 dB under the voice.
- Cut every cue from real recordings (the user's SFX folder, `file` + `--lib`); synthesised sounds are
  drafts only. Listen to the whole film with sound before sending it.
Limits that still hold from earlier feedback: "bukan yang penting ada sfx, tapi sfx yang penting"; never
the same boom on every keyword (13 identical booms → "SFX gitu2 trus bikin pusing"); never a pile of
loud action sounds (~25 → "too much sfx"); and never a thin track either ("sfx ga engaging"). The fix
for all three is the same: more layers, each quieter, each with a reason.
(This replaces the 2026-11-30 rule "3 to 5 sounds, no ambience beds, no sound per transition, no ticks",
which the user's reference videos overrule.)

**Never below the last approved film.** Before showing anything, put a frame of the new film next to
the last film the user approved and match its craft:
- PBR or canvas textures on every surface: wood, marble, fabric weave, tiles, papillae, speckle.
  Never a plain one-colour material on a hero object.
- Context around a close-up: a tongue sits in a jaw with gums and teeth, a glass on a counter.
- Secondary motion in every world: drifting motes, swaying fabric, idle bobbing, breathing scale.
- Vinco-style type: a small centred subtitle on a tight plate following the voice (`film.pin`),
  one loud word per beat. Not stacked lines of text across the top.
The user's words when a film fell below it: "KO ANIMASINYA FLAT KAYA GA KE POLISH? ... KNP DOWNGRADE?"

**Glass with a liquid inside:** the glass shell is a thin `transparent` material, never
`transmission`; only the liquid is transmission. Two nested transmission meshes hide each other
(the water showed as a floating band, then vanished).

## Looking at your own work

This is the step that separates a directed video from slop. A contact sheet is one image holding
the whole move. For every sheet, check:

- Can every word be read in the time it is on screen, against what is behind it?
- Does any text sit on top of other text, or on the busiest part of the picture?
- Is there one clear thing to look at in each frame?
- Is any frame empty or dead for more than about a second?
- Does each cut pass the motion-flow checklist?
- Does it still look deliberate with the sound off?
- **Bug hunt, every 0.4 s of the film** (sheets of ~30 frames at scale 0.2, read one by one, then a
  full-size still of anything doubtful): props floating above or sunk into the surface they rest
  on; objects passing through each other (a brush through a glass); the camera starting inside an
  object; black or hard-edged boxes (Sprites and alpha quads through the AO pass: use camera-facing
  meshes or drop them); diagonal streaks (shadow acne: give every shadow-casting light a bias);
  stair-stepped edges from step functions in geometry; **flicker between frames** (z-fighting: a
  table, counter or floor whose top sits exactly at y 0 on the studio floor; lift it a few mm, and
  check with a `--strip`, since one still cannot show it: "DETIK 22 KNP NGE BUGG"); specular blow-outs; the hero hidden behind
  something. The user found these before I did once ("visual juga masi banyak bug"); never again.
- **Check contact from a second camera.** A front view hides feet sinking into steps and a held object
  passing through the body. For any figure that walks, sits or holds something, render debug stills from
  the side and from above (temporarily swap that scene's camPath, then restore it) before showing the film.
  Feet on stairs or slopes are placed with two-bone IK onto the surface, never with hand-tuned sines.
  (User, 2026-12-02: "MASI BNYK BUG, INI KNP MASUIK? SCENE TURUN TANGGA KNP BUG JUGA GADIBERESIN", about a
  dumbbell inside the mannequin's chest and feet sinking into the stairs.)

Fix what you find before showing the user. Then tell them plainly what is still weak. Expect two
or three rounds: the first full render is a draft, not the film.

## Example to read before directing

- `template/film.js`: three worlds, dive + mesh warp, live software on screens, a PiP card. It is what
  `new-project.mjs` copies, and it renders out of the box: read it for how camera paths are written as
  named beats from spoken words.

**Vertical (9:16):** keep text and faces out of the top 220 px, the bottom 420 px and the right 140 px (platform UI),
so text lives inside x 80 to 940 and y 220 to 1500, key words under about 10 characters at size 200, and put an opaque scrim behind captions
whenever a UI is underneath.

**A brand's "calm" is not permission to go flat.** When a brand guide asks for quiet motion or a
restrained palette, keep the palette and drop the gimmicks, but keep everything that makes a film
a film: 3D worlds in real light, a hero object, a camera that never stops, flow transitions,
captions landing on the word, no dead frames while the voice pauses. A first reel that obeyed
"fade dan geser pelan" literally became a 2D slideshow with long gaps, and the user called it the
worst of all the films. The rebuild kept the two brand colours and all of the film craft, and was
accepted as a film again. Also write the script without full stops after list numbers
("Satu. ..." makes a one-second hole every time); use "pertama, ...".

**Brand films.** Read the brand's own skill or guide first and treat its rules as hard limits
(claims, wording, colours, what may not be drawn). Brand colour fields must be exact: use
`tone: THREE.NeutralToneMapping` on the Stage and an unlit (`MeshBasicMaterial`) backdrop with a
`ShadowMaterial` floor for contact shadows; the default filmic tone curve turns a saturated brand
green pale. Never model a product pack or retype a logo the brand has not supplied: show what the
product does, and leave a slot that loads the real file.

## Optional: the motion-video-director handbook

This skill grew up next to the `motion-video-director` plugin (github.com/mattypark/Motion-graphics-skill),
which has a useful production handbook (project files `PROGRESS.md` / `LOG.md` / `manifest.json`, an
intensity table per format, script word budgets, a reference-breakdown format, a QA checklist). That repo
has no licence, so it is not included here. If you install it yourself, this file stays in charge where the
two disagree: 3D-led films (not 2D by default), no hard cuts, one approval gate (the storyboard), this
skill's `tools/render.mjs` and project layout, and your own SFX library before Freesound.

## Companion skills (installed 2026-11-27)

Load these alongside this skill when the work touches their area; this skill stays in charge of
the film, they are reference.
- threejs-materials, threejs-lighting, threejs-postprocessing, threejs-shaders, threejs-geometry,
  threejs-textures, threejs-loaders, threejs-asset-pipeline, threejs-performance,
  threejs-animation, threejs-fundamentals (from github.com/cloudai-x/threejs-skills): read the
  matching one before building or fixing a look in 3D, especially its "Common Mistakes" section.
  Skip threejs-react-three-fiber and threejs-interaction: the engine is plain three.js, not React,
  and nothing is interactive.
- motion-design (from github.com/lottiefiles/motion-design-skill): use its motion personality
  (pick ONE per film: playful, premium, corporate, energetic) and its primary / secondary / ambient
  layers. Its duration tables are for interfaces; film beats here are timed from the voice instead.
  Ignore its suggestion to use Creator MCP for exports: this engine renders its own files.

**Render styles.** Pick one per film and say which:
1. **The three.js engine** (`template/`, default): voiced explainers, kinetic type, flow transitions, screens.
2. **The Blender render kit** (`blender/`, below): objects and processes that should look like a real 3D render.
3. **toon25d** (`toon25d/`): flat ink-outlined cartoon characters acting in a lit 3D room, dialogue in speech
   bubbles, no voice needed. For stories with people who react and choose. **Read `references/toon25d.md` first.**
   Its source is `toon25d/` in this skill (`npm install` in `toon25d/engine`). The owner's rules for it:
   characters always act (hands on the keys while keys sound, gestures on the words, never stiff), bubbles sit by
   the speaker (never a centred bottom subtitle), and props are built right (a laptop opens toward its user).
   (Owner, 2026-12-02: "tambahin lagi ini jadi 3", for any video, not only the YouTube channel.)

**Blender as the renderer, not only the modeller.** Exporting a Blender model as GLB keeps only its
shape: three.js redraws the lighting, materials and colour, so the film still looks like three.js. When
the film should look like a 3D render (soft shadows, contact shadows, light bounce, refraction, true
motion blur), render the picture in Blender and lay only type, seams and sound over the frames in film.js.
**Read `references/blender-render.md` and build from the kit in `blender/`**: `scene_template.py`,
`studio.py` (pastel studio, light rig, materials, Khronos PBR Neutral colour), `motion.py` (one gravity,
soft-floor landings with squash, `events.json` contact times for the sound), `render_all.py` (resumable,
one process per world) and `check_frames.py` (missing / black / broken frames). Cost: render time, and a
camera or object change means re-rendering that world. (User, 2026-12-02, after comparing film 4 with the
GLB films: "bukannya kita udh ada skill blender di video director knp masi sama saja", then "Ya, buat
kitnya" for merging in the 04-3d-render style.)

Added 2026-12-01, when the user called the films flat, stiff and buggy:
- **blender-modeling, blender-materials, blender-animation, blender-export** (roble3/cc-blender-skill):
  model every organic or hero asset (tongue, teeth, egg, glass, brush) in Blender and export it as GLB,
  then load it with GLTFLoader. Do not build these from primitives in code. Blender (5.x) runs
  headless with `blender -b --python script.py`.
  **Invoke these skills with the Skill tool before writing any Blender code, every film, and say which
  ones you used.** (User, 2026-12-01, after films 2 and 3 were built with a raw bpy script and the hand
  came out as beads: "NEXT TIME BIKIN PAKE BLENDER KAN SKILNYA DH DIUPDATE, BERAPA KALI LU INGKAR OMONGAN LU".)
  What a rebuilt, rigged hand taught:
  - Anything that bends (hands, limbs, a mannequin) is ONE mesh with an armature, not parts on groups:
    overlapping block-out → `voxel_remesh` → corrective smooth → Decimate to ≤ 30k tris → cleanup →
    armature with `ARMATURE_AUTO` weights → `vertex_group_limit_total(limit=4)` + normalise →
    export with `export_skins=True, export_texcoords=True`. In three.js clone it with
    `SkeletonUtils.clone` and bend bones as `rest quaternion × rotation about local X`.
  - Voxel remesh needs a closed input: an open tube end turns into shredded slivers after decimate.
  - `export_materials='PLACEHOLDER'` drops material names, so per-region materials (wrinkled fingertip
    pads vs skin) silently vanish. Use `'EXPORT'` and map materials by name in three.js.
  - Any vertex the heat weighting misses collapses to the origin; give it to the nearest bone.
  - Smart-UV islands are small, so detail maps (wrinkles) need their own larger texture repeat.
  - A jointed object that is rigid in real life (a wooden mannequin, a robot, a desk lamp) keeps its parts as
    separate islands in one mesh, each bound 100 % to its own bone.
    Roll every bone so its local X is world +x; then `rest × Euler(x, ±y, ±z)` keeps the old group-rig pose numbers.
- **animation-principles** (iart-ai): anticipation, overshoot, follow-through and weight on every move.
- **gsap-core, gsap-timeline** (official GreenSock): eases (`back`, `elastic`, `expo`, CustomEase) and timelines.
- **motion-doctrine, seam-craft, hyperframes** (heygen-com/hyperframes): exits that hand their direction to
  the next entry, and transitions with no flash or idle wobble. Take the ideas only; this engine is not HyperFrames.
- **sound-design-film**: layered sound (room tone, foley, accents) instead of one-off stingers. The house method is in `references/sound-design.md`.

How these were applied on a body-science film (2026-12-01); reuse the pattern:
- **Blender props:** one asset script built teeth from real tooth widths in mm,
  a scalloped gum, lips with a cupid's bow, a toothbrush with tufts of separate filaments, a broom, a glass
  with wall thickness, a cracked egg and dental instruments. It writes in three.js coordinates and exports
  one GLB per prop. In film.js, `part(asset, name, material)` loads a mesh by name and the materials are set
  in three.js. GLBs have no UVs: add them with `wrapUV`. For an open/closed shape, export the second state as
  its own mesh and use it as a morph target; Blender shape keys do not survive `export_apply`.
- **GTAO ghosts morphing and double-sided meshes:** the teeth showed through the lips as if the lips were
  glass. Turn off `ao` on that stage.
- **The cyclorama floor is at y 0:** anything modelled below it vanishes. In film 1 the gums, the floor of the
  mouth and the salivary ducts were hidden for four versions, and the teeth looked like bowls. In a dark "void"
  world, put the backdrop well below the set (`cyc.position.y = -3`), or keep every mesh above y 0.
- **Realistic mouth parts** (from the user's FlippedNormals reference):
  - Teeth: give them per-vertex colour from Blender. Ivory body, yellower at the neck, grey-blue at the
    incisal edge, stained fissures.
  - Gums: coral at the crest, deep red mucosa down the flanks, plus a stipple bump.
  - Tongue: a thick muscular body with a rounded tip, small filiform cones (not candy spheres),
    sparse red fungiform dots, a pale coating at the back, and wet clearcoat on the edges.
  - Tone: keep materials below white (multiply the colour by about 0.75) and lower the stage exposure,
    otherwise teeth blow out under bloom.
- **Seams:** use only three moves. PUSH (zoomWarp: go deeper), PULL (flow zoom < 1: arrive at something
  bigger), and WHIP left (next beat). Keep the shutter around 0.55–0.7 with 10 samples, so there is a hint of
  blur but no smear. Each scene's last camera key must already move the way the seam goes, and the next
  scene's first key must continue that move.
- **Motion:** anticipation before every action (the egg squashes before it cracks, the glass dips before it
  lifts), overshoot (`ease.outBack`) on arrivals, and follow-through (a lid that lands bounces, a broom head
  trails its handle). Thrown objects fly away from the camera, never into the lens.
- **Sound:** under the voice, a quiet room tone for each world (office hum, mouth drone, birds in the morning)
  and only story sounds on top (drip, crack, snore, gulp, the glass set down, the lamp click). Transitions get a
  whoosh at about 0.2 gain.

## What the engine cannot do

Photoreal humans, lip-sync, organic character animation, and filmed footage are out of reach of
code-drawn frames. Say so, and offer the block-built or graphic version. Stock footage and photos
can be composited as cards or screen content if the user supplies them.
