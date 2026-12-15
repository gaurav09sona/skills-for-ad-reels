---
name: ai-film-director-reels-ads-short-films-treatment-to-qc
description: AI film director for Claude Code - plans and directs a reel, ad, short film, music video or explainer the way a studio director would, before any pixel is made, then drives the build and checks the result. Runs the director's loop - brief, benchmark, lane and style, treatment (DIRECTOR-PLAN.md with logline, hook, shot list, sound plan, budget), look proof, voice as the clock, picture, edit pacing and comedy timing, SFX cue sheet and music pick, a fresh-eyes critic loop and measured QC (-14 LUFS, true peak, black or frozen frames, Reels safe zones). Chooses per shot between code animation, a 2.5D parallax camera on a still, offline AI video with LTX-2.5 (storyboard to video), real footage and 3D. Use when the user says make a reel, short film, AI film, AI video ad, cinematic shot, claymation, direct this, write a treatment, shot list, storyboard, make it premium or viral, or names a look without a pipeline.
---

# AI film director

One brain above the build. The lane tools know **how to build**; this skill decides **what the film is**,
which lane builds each shot, what it costs, and when it is good enough to show.

```
BRIEF -> BENCHMARK -> LANE + STYLE -> TREATMENT (DIRECTOR-PLAN.md) -> COVERAGE + CUT GRAMMAR (for story films)
      -> LOOK PROOF (1 frame / 1 shot) -> VOICE = THE CLOCK -> PICTURE (per lane) -> EDIT (pace, comedy)
      -> SOUND (SFX cue sheet, music pick) -> CRITIC LOOP -> QC -> DELIVER (+ notes for the next film)
```

Why a loop and not a template: the films that worked came from a treatment written before any pixel, one
proven frame before a batch, the voice timed before the picture, and a second pair of eyes before delivery.
The ones that were rejected skipped one of those. Every gate below exists because skipping it once cost a rebuild.

This repo ships three skills that work together:

| Skill | Job |
|---|---|
| **this one** (`ai-film-director-reels-ads-short-films-treatment-to-qc`) | the film: brief, treatment, lanes, voice, sound, critic loop, QC |
| `ai-short-film-coverage-cutting-grammar-storyboard-levels` | story films and series: L0-L5 boards, coverage per beat, measured cutting grammar, `cut_audit.py` |
| `storyboard-to-ai-video-shot-director-ltx-2-5-image-to-video` | builds every Lane D shot: one storyboard sheet -> panels -> LTX-2.5 -> cut -> 2x upscale -> assemble |

Tools in this skill (run with `python -I`, paths relative to this skill folder):
```
python -I scripts/director.py preflight                 # GPU, RAM, disk, ComfyUI, LTX files, ffmpeg: what is ready
python -I scripts/director.py new <slug> [--aspect 9:16] [--lane code|sprites|aivideo|footage|3d|hybrid]
python -I scripts/director.py music --mood funny,indian --secs 45 [--bpm 95-130] [--ad] [--seed N] [--pack DIR]
python -I scripts/director.py qc out/film.mp4 [--expect 45]
python -I scripts/parallax.py still.png --move push|pull|left|right|rise|orbit --seconds 4 --out shot.mp4
```

## 0. Recall (30 seconds, before any question)
If the project or the user has notes from earlier films (a series bible, a brand guide, past delivery notes,
your agent's memory), read them first. A series has its own laws (a series that never preaches, stand-up
reels that end on the real laugh, a brand client who refuses AI-generated pictures). Those laws beat
everything in this file. Do not make the user repeat what is already written down.

## 1. Brief (five lines; ask once, only for what is missing)
`platform + length` · `what the viewer should feel` · `who speaks, in which language` ·
`must show / must not show` · `own page, client ad, or boosted` (decides music and licence rules).
If the user gave no facts, do not invent facts, prices or quotes: write around them, mark placeholders in
the plan, and say so in the delivery note.

## 2. Benchmark (find one before inventing)
- A reference reel or creator given: study its structure, hook and pace (watch frames, read the transcript).
  Take grammar only, never a creator's characters, lettering, frames or music.
- Nothing given: the closest finished project of your own is the best benchmark for the pipeline.

## 3. Lane and style
Pick the lane per **film**, then allow a different lane per **shot** only for hero shots.
Full routing and costs: `references/lanes.md`. Style picker by mood: `references/styles.md`.

| Lane | Picture comes from | Wins when | Cost |
|---|---|---|---|
| **A. Code film** | drawn and animated in code (canvas, Remotion, HyperFrames, GSAP, three.js, or a style library such as lemo-opuscar) | voice-led reels, poems, lyric videos, explainers, ads; exact timing; text on screen | no images; 10-40 min build |
| **B. Code art / motion** | painted or kinetic looks made in code | podcasts, painted worlds, product promos, kinetic type | no images |
| **C. Image -> code animation** | stills from any image generator cut into sprites, lip-sync, or `parallax.py` 2.5D camera | talking characters with a rich look, moving a still without a video model | a few images |
| **D. Image -> offline AI video** | ONE storyboard sheet cut into panels, animated by LTX-2.5 - built with the **shot director** skill | acting, weather, crowds, food, fabric, real-camera feel, shots with their own sound | 1 image + 1-4 GPU min per shot |
| **E. Footage** | real recordings, edited | a person on camera; stand-up, streams, shop takes | none |
| **F. 3D** | Blender, Unreal, three.js | a true camera through a set, product turntables, mocap | long builds |

**Hybrid is the premium move.** Keep one lane as the spine and buy two to four hero shots from C or D: an
establishing shot, the turn, the button. Hold them together with one palette, one grain/texture pass over
everything, code-drawn titles and captions on top (video models warp text), and one sound world.
Recipes: `references/shot-recipes.md`.

When the user says "suggest me" or names no style, offer **three** options (style name, one line on why it
fits this material, cost), recommend one, and continue with it unless stopped. Do not offer a look the user
has already rejected for this kind of job.

## 4. Treatment: DIRECTOR-PLAN.md (no pixels before this exists)
`director.py new <slug>` creates `films/<slug>/` (or `$FILM_ROOT/<slug>`) with the plan template. Fill every part:
1. **Logline** in one sentence, and the feeling at the last frame.
2. **Hook**: what is on screen and heard in the first 1.5 s. A question, a number, a face, a motion
   already in progress. Never a logo, never a fade from black.
3. **Shape**: hook -> build -> the turn (one moment that changes meaning) -> button -> sign-off.
4. **Shot list**: for each shot `id, seconds, size, angle, camera move, what happens (one action),
   lane/engine, sound`. Neighbouring shots differ clearly in size or angle. At least four different
   camera moves in the film and one signature shot people will remember.
5. **Director voice**: one camera-and-staging voice per film (`references/styles.md`, last section).
6. **Sound plan**: voice, ambience, foley list, music brief (mood, BPM band, where it stops).
7. **Budget**: images (tell the user before more than 3), GPU minutes, build time.

For a story film or a series episode, board it with the coverage skill (L0-L5, coverage per beat, the burst)
before any generation. For 2+ reels in one job, build the shared kit (characters, palette, type, sign-off) first.

A worked plan from a real film: `examples/agnayya-claymation-reel/DIRECTOR-PLAN.md` in this repo.

## 4b. Reference stills before directing (films with characters)
Before any keyframe or shot is made, show the options as sheets: one image per 3x2 sheet - **Wardrobe**
(6 outfits, same pose and room), **Cast** (every character, plus 3 designs of the one still undecided),
**Looks** (2 key shots x 3 light/colour directions). Three images give 18 options. Cut the existing material
into a rough animatic of the beats with the voices in place. Let the user pick; build from the picks.
Skip only for pure type/code films or when the user says "just make it".

## 5. Look proof (one before many)
One style frame (lane A/B), one sheet + one sprite test (C), or the storyboard sheet + one animated pilot
shot (D). Look at it yourself at full size. Show the user when the look is new; skip the question when the
look is one they already approved. A wrong first frame poisons every later one.

## 6. Voice is the clock
Record or synthesise the voice **before** animating: the user's own recording, any TTS (ElevenLabs was used
for the example film), or a voice clone of the user only with their consent. Read every line back with
speech-to-text, fix wrong words by re-generating that line only, then measure word times. The plan's shot
times come from the voice, with the breaths in `references/timing.md`. When the user supplies the recording,
their performance leads: picture and music follow their timing.

## 7. Picture
Build with the lane's own tools and rules. Run `director.py preflight` before any GPU work. Independent reels
or sections can go to parallel builder agents, each given the plan, the shared kit and the look proof (briefs
that say what done looks like). GPU jobs go one at a time. Check a contact sheet at the cuts after every pass,
at final size, not thumbnails.
Generated shots (lanes C and D) are briefed with the block order in `references/prompting.md`: bind every
reference, one summary sentence, time not a picture, locks restated per shot, physics, sound; log the final
prompt + seed per shot (the shot director's `shot_list.json` does this).

## 8. Edit: pace and comedic timing
Numbers and the reasons behind them: `references/timing.md` (reading time, cut bands, the
setup-pause-punch-reaction clock, speed ramps, impact frames, the button). The short version: fast because
nothing is wasted, never fast because the viewer could not finish reading; one acceleration, one breath; the
punch lands on a face; the film ends on its biggest moment and the sign-off is short.

## 9. Sound: SFX and music
`references/sound.md` has the cue-sheet method and the music routine. Rules of thumb: every visible action
has a sound in the material of the style; three layers (ambience, foley, music); music ducks under voice and
**stops** for the punch; two real silences (on room tone, never digital silence); -14 LUFS.
Music pick: `director.py music` scores your licensed pack against mood, BPM and length, then chooses at random
among the best fits (seeded, so a re-run gives the same track and a new seed a fresh one). Trending
commercial songs are added in the platform's app by the user, never baked into the file: deliver a `_clean`
master (voice + SFX, no song) for that.

## 10. Critic loop (always at least one round)
Fresh eyes find what the builder cannot. Spawn a critic agent with the mp4, a contact sheet and the plan
(not your opinion of it) and ask for the five weakest moments with timestamps. Fix, re-render, re-check the
fixed spots. A shot that is a static picture with moving text is not done. On the example film one round
found 5 weak moments and all 5 were fixed (DIRECTOR-PLAN.md section 10 there).

## 11. QC and deliver
`director.py qc` (duration, streams, loudness, silent stretches, black or frozen frames, a cut sheet with the
Reels safe zones drawn on it) then the lane's own checks. Deliver: master + `_clean` when music is added
in-app, a phone copy under 30 MB, CREDITS with every licence line, what is placeholder, and what only a human
eye or ear can judge. Then write down what worked and what broke for the next film (`references/prompting.md`
has the failure table to grow).

## House rules (all lanes)
- No invented facts, quotes, prices or testimonials. Clone a voice only with its owner's consent.
- Images and video models: one pilot before a batch; never ask a model for readable text (draw titles in code).
- Brand clients: ask before using AI-generated pictures (one client in our history rejected every AI version).
- Never publish or upload without the user's yes. Never say "done" before the QC numbers are in the reply.

## Reference files
| Read | When |
|---|---|
| `references/lanes.md` | choosing or mixing lanes; what each is bad at |
| `references/styles.md` | choosing a look; mood -> style; director voices |
| `references/shot-recipes.md` | hero shots: parallax, AI shot with its own sound, first+last frame, match cuts, impact frames |
| `references/timing.md` | pacing, reading time, comedy clock, hooks, endings |
| `references/sound.md` | SFX cue sheet, music routine, voice chain, loudness |
| `references/prompting.md` | before writing any prompt for LTX or an image model: block order, locks, realism words, failure -> fix |
| `references/models.md` | engines by job, what they are good and bad at, how long they took on our card |
| `templates/DIRECTOR-PLAN.md`, `templates/cues.csv`, `templates/music-moods.example.json` | the plan, the sound cue sheet, the music pack tags |
| **coverage skill** (`ai-short-film-coverage-cutting-grammar-storyboard-levels`) | films and series episodes: L0-L5 boards, coverage sets per beat, measured cutting grammar, `cut_audit.py` on every cut |
| **shot director skill** (`storyboard-to-ai-video-shot-director-ltx-2-5-image-to-video`) | builds every Lane D shot and turns phone footage into cinema footage (its Lane B) |
