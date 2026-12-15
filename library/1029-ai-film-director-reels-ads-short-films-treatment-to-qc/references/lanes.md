# Lanes: who builds the picture

Pick by what the material **is**, not by which tool is newest. Each lane lists how to start, what it is bad
at, and what we learned using it. This file only routes; the lane's own tools do the building.

## Decision in four questions
1. **Is a real person on camera?** -> Lane E. Animation is added on top or as cutaways.
2. **Is exact timing to a voice, lyric or beat the point, or is there text on screen?** -> Lane A or B.
   Code hits a word to the frame; video models cannot.
3. **Do characters need to talk with moving mouths?** -> Lane C (sprites + lip-sync) or code rigs. Lane D has
   no reliable lip-sync (see the cinemagraph trick in `prompting.md` for short lines).
4. **Is the shot about real-world motion (steam, cloth, crowds, rain, food, a face reacting)?**
   -> Lane D for that shot.

If two answers disagree, the film is a hybrid: spine in the lane of question 2 or 3, hero shots from 4.

---

## A. Code film
- **What**: every frame drawn and animated in code - a canvas or WebGL renderer, Remotion, HyperFrames,
  GSAP, or a style library such as [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) (MIT, not part of
  this repo). The impasto twin of the example film was drawn this way.
- **Flow**: treatment -> one style frame -> a clock from the voice -> scenes -> render -> mux the mix.
- **Strong**: frame-exact timing, type, transitions made from the medium, infinite re-renders, no image cost.
- **Weak**: organic motion and faces; a lazy build becomes "static picture + moving text".

## B. Code art and motion (no image model)
Painted or clay-like worlds drawn in code, kinetic type, moving paintings, data and maps, transparent
overlays for footage. Same strengths and weaknesses as A; use it when the look is the point.

## C. Image -> code animation (stills moved by code)
- **Sprites and lip-sync**: an image model makes a pose sheet and a mouth-shape grid; code cuts them out,
  places, squashes, blinks and lip-syncs them over a plate. A rich 3D-looking character with exact sync.
- **2.5D camera on any still**: `scripts/parallax.py` in this skill (subject cutout, background fill,
  push / pull / pan / rise / orbit with depth, drift and grain). 5 s in about 20 s on CPU, no video model,
  pixels stay exactly on-model. Use for establishing shots, product stills, posters and every still a video
  model would distort.
- **Cost**: a few images. One image per request, a pilot first, tell the user the count before batches over 3.

## D. Image -> offline AI video (LTX-2.5)
| Engine | Start | Good at | Bad at | Time (RTX 5070 Ti 16 GB) |
|---|---|---|---|---|
| LTX-2.5 22B distilled (Lightricks, open weights, local ComfyUI) | the shot director skill: `shots.py` from a `shot_list.json`, or `ltx/ltx_run.py` for one shot | keeps a stylised frame's look (clay, photoreal, 2D anime), its own foley, first+last frame, cinemagraph | faces and rooms drift after ~2 s; text warps | ~65-110 s per 5 s shot at 704x1280 |

- **The recipe**: ONE storyboard sheet (3x2 = six shots in one image) -> panels -> LTX-2.5 per panel, rendered
  1.5 s long -> keep only the good range -> 2x upscale IC-LoRA -> grade, grain, mix. Same sheet = same cast,
  light and grade in every shot. The example film is exactly this.
- **Single hero shots inside a code film**: a still (or a code-rendered frame) -> LTX-2.5 -> grade to the
  film's palette -> code titles on top.
- **Limits to say out loud**: 2-8 s per shot, one action and one camera move, no reliable lip-sync, 704x1280
  generated then upscaled, text warps.
- **Lesson**: one brand client rejected every AI-generated version and took a code-only film. For brand
  clients, ask before using AI pictures.

## E. Footage
Real recordings: pick the take, cut, reframe, captions, sound, QC. For editing tools see our sister repo
[2bft-video-editor](https://github.com/2boysfromtown/2bft-video-editor). The shot director's Lane B turns
ordinary phone footage into cinema footage with LTX IC-LoRAs (relight, add rain, upscale).
- **Laws**: stand-up cartoons cut back to the real footage right after the punch and stay through the whole
  laugh; a client's real picture is never covered; verify audio over the full length before delivery.

## F. 3D
Blender, Unreal, three.js. Worth it for a real camera through a set, product turntables, day-to-night light,
body motion from mocap. The shot director uses a grey Blender blocking (`scripts/blocking.py` there) to lock a product's shape
and camera path for Layout-To-Render. Check the 3D tool is running before
promising this lane; if not, say so and offer A/B/C.

---

## Mixing lanes without the seams showing
1. **One palette**: sample 5 colours from the spine's style frame; grade every bought shot toward them
   (ffmpeg `colorbalance` / `curves`, or a LUT).
2. **One texture**: the same grain, paper or halftone overlay on every shot, added last.
3. **One type system**: all words are drawn in code on top. Ask image and video models for "no text".
4. **One frame rate**: 24 or 30 for the whole film; a frame interpolator (RIFE, FILM) lifts slower clips.
5. **Cut on action or on sound** when changing lane, never on a rest; a whoosh or a hit hides a change of
   medium better than a dissolve.
6. **One sound world**: the bought shot's own audio (LTX) is foley at most; the film's music and ambience
   run through it unbroken.
