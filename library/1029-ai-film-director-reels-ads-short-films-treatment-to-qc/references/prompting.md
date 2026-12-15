# Prompting video and image models like a director

Learned on 2026-11-11 from the public Seedance 2.5 / 2.0 prompt guides (Runway, Higgsfield, OpenArt, Dreamina,
community lists; none is an official ByteDance document) and re-cut for local engines. Seedance itself is not
used here. What transfers is the **discipline**, not the syntax: those guides describe how a careful director
briefs a camera crew, and LTX-2.5 and still-image models reward the same brief. Everything marked "learned" or
"tested" below was measured on our films (RTX 5070 Ti 16 GB, Windows 11).

## The seven habits (use for every generated shot)

1. **Bind every reference to one job.** Every reference image passed to an image model gets a role line
   ("Image 1: character sheet, copy the person exactly; Image 2: location still, copy the room only, ignore
   the people"). An unbound reference is a guess. A loose one ("for style") drags its background in.
2. **One summary sentence before any detail.** Subject + place + event + look + camera in one line. It is what
   makes separate shots read as one scene. In the plan this is the shot's `what happens`.
3. **Write time, not a picture.** A weak prompt describes a frame; a strong one says what changes from second 0
   to the last second. No gaps: LTX fills uncovered seconds with drift. For a 5 s shot: start state -> one
   action -> end state.
4. **Describe the wanted thing; keep negatives for sound and text.** Broad visual negatives ("no blur, no bad
   hands") underperform. Say "unretouched skin with visible pores" instead of "not plastic". Negatives that do
   work: `no subtitles`, `no on-screen text`, `no music`, `no narration`, and a count lock ("exactly two people
   in the whole shot").
5. **Restate the locks.** Wardrobe, hair, prop, time of day and screen direction are repeated in every shot
   prompt word for word, and once more in a closing `Consistency:` line. Models do not remember the previous
   shot; the words are the only memory.
6. **Give materials physics.** One line on how the moving stuff behaves: "steam rises slowly and thins",
   "cotton shirt creases at the elbow", "single sheets of paper slide separately". Without it cloth goes stiff,
   crowds float and stacks fuse into one block.
7. **Sound is part of the prompt.** For engines that make audio (LTX-2.5): name ambience and two or three foley
   events, then the exclusions. Default for our films: `Audio: room tone, <foley>. No music, no speech.`
   because the voice and music come from our own mix.

## Block order for a shot brief (write this in DIRECTOR-PLAN, then flatten per engine)

```
STYLE     photoreal / stock / grain / shutter, and the one thing it is NOT ("not a clean CGI render")
SUMMARY   one sentence: who, where, what happens, camera
SUBJECT   fixed traits and wardrobe (copied from the cast lock, word for word)
LOCATION  the room and its props, kept apart from the people
BLOCKING  first frame: who is where, facing which way; screen direction
TIMELINE  0-2s ... 2-5s ... whole seconds, no gaps, one action per range
CAMERA    one move per beat under 4 s; lens, height, distance
PHYSICS   how the moving materials behave
LIGHT     named source, direction, hard/soft, one warm accent against a cold base (or the reverse)
AUDIO     ambience + foley; exclusions
LOCKS     Consistency: what must not change
```
The pattern: a visual rule at the top, a sound rule at the bottom, the shots in between.

## Flattening per engine

| Engine | Shape it likes | Notes |
|---|---|---|
| **LTX-2.5** (`ltx_run.py`) | ONE flowing paragraph, present tense, 60-120 words, in time order: summary -> action as it unfolds -> camera -> light -> texture -> audio sentence | The first 20-30 words carry most weight: subject and core action first. With `--image`, do not re-describe what the still already shows; spend words on motion, camera and sound. One move per 5 s shot. |
| **Still images** (storyboard sheets, keyframes) | a fixed line-by-line schema: use case, asset type, request, scene, subject (cast lock), each panel, style/medium, composition, light, palette hexes, text ("none"), constraints | The still IS the lighting and lens decision. Compose with room to move and mid-action. `examples/agnayya-claymation-reel/storyboard_prompt.txt` is a real one. |
| Seedance / Veo / Kling (online, if you use them) | the labelled blocks above, with `@Image N` bindings, `0-6s:` ranges, `HARD CUT`, labelled dialogue lines | up to 30 s, multi-shot in one prompt; 4-6 shots per 30 s at most. |

## Keyframe-read prompt: look at the still, then write the motion

`ltx_run.py` bypasses LTX's own small prompt-enhancer, so the director does that job, with eyes. For every
keyframe: **look at the frame at full size first**, then write the prompt from what is actually in it. Never
write a shot prompt from the storyboard text alone. The still decides the light, lens and pose. The prompt only
adds time, and it must not ask for anything the frame cannot start from (a prop that is not in the hands, a
face that is turned away, rain that is not in the air).

Six parts, flattened into one present-tense paragraph of 60-120 words, in this order:
1. **Anchor**: who and where, in under 12 words, naming what the still shows. Do not re-describe the look.
2. **Cause -> effect**: one action as a chain with its timing ("he lifts the glass, sips, lowers it and
   smiles"), start state -> action -> end state, covering the whole clip with no gaps.
3. **Secondary physics**: what the action moves (the scarf whips, steam thins, drops run down the glasses).
4. **Camera**: one move, its speed and direction ("pushes in slowly", "tracks backward"), or "locked" + `--hold 2`.
   Prefer the words in Lightricks' prompting guide (follows, tracks, pans across, circles around, tilts upward,
   pushes in / pulls back, overhead view, handheld movement, static frame) and end the move with a destination
   clause ("...as the move completes his face fills the centre third").
5. **Light / atmosphere change**: only if it changes in the shot (a sign switches on, the sky darkens).
6. **Foley**: one sentence, ambience plus 1-3 sound events, then exclusions ("No music, no speech."). Name the
   space and the hierarchy: "close leather footsteps on hard wet concrete in a narrow reflective alley, muffled
   rain behind" beats "rain and footsteps".

Multi-shot: LTX-2.5 can make 2-4 shots with hard cuts in one generation (Lightricks' guide). At each cut name
the cut, the new framing, the subject's identifiers again, and whether the sound continues. Untested by us.

Rules learned on our photoreal test films (Nov 2026):
- **Hold the prop in words.** A shot lost the brush mid-stride. The retake prompt "gripping the brush firmly in
  both hands, the brush stays in his hands the whole time" + `--hold 2` kept it.
- **Pass `--neg` for non-photoreal shots.** The template's default negative ("pc game, console game, video game,
  cartoon, childish, ugly") fights anime and 3D, so give them their own:
  `--neg "photoreal skin, live action, blurry, deformed hands, text"`.
- **Morph = first+last frame** across styles (photo -> anime -> 3D, same pose): 3 s, prompt "the whole world
  transforms from X into Y in the same pose, a smooth magical transition". Both tests were clean.
- **Take spread is real.** 10 seeds of one keyframe gave 10 performances and one soft take. Plan 2-3 seeds for
  hero shots and pick by eye.
- **2D anime holds** when both the sheet ("FULLY ANIME, NOT photoreal, NOT 3D") and the LTX suffix
  ("hand-drawn 2D cel animation ... stays 2D anime the whole time") say so: 12 of 12 shots stayed 2D.
- **Clay holds** when the style suffix names the material in every prompt (the example film: 6 of 6).

## Realism vocabulary (photoreal jobs)
- **Capture**: "35mm film still", "large-format digital, full-frame sensor", "anamorphic, oval bokeh", focal
  length ("35mm", "85mm"), camera height and distance, "shallow depth of field, wide open".
- **Imperfection is the realism**: fine grain, slight halation around bright sources, mild chromatic aberration
  at the edges, handheld micro-jitter, lens breathing, a small refocus, dust in a light beam.
- **Skin and surfaces**: unretouched skin, visible pores, natural sheen, stray hairs; worn edges, fingerprints on
  glass, scuffed plastic, frayed cable, paper fibre. Name the wear.
- **Light**: one named motivated source per shot (monitor glow, tube light, window dusk, streetlamp), its
  direction, and a catchlight. Mixed colour temperature reads as real: cold screen + warm lamp.
- **Slow motion** is asked as a capture fact: "shot at 120 fps, played at 24".
- "Cinematic" is not a camera move, a light or a lens. Never spend a word on it.

## Camera words the models read
push in / dolly in · pull back / dolly out · tracking left/right · crane up / boom up · steadicam follow ·
orbit / half orbit · whip pan · locked-off / static · top-down · low angle · handheld · gimbal glide ·
rack focus to <subject> · macro push-in. Under 4 s: one move. Longer: at most two that do not fight
(follow + slow orbit).

## Failure -> fix (every row was seen in one of our clips)
| Seen in the clip | Fix in the prompt |
|---|---|
| Face or clothes change between shots | repeat the cast lock per shot; make all shots from ONE storyboard sheet; end with `Consistency:` |
| Extra people, a twin, a third hand | count lock: "exactly one man in frame for the whole shot" |
| Plastic, game-engine look | STYLE line with a stock and grain + the texture words above + "not a CGI render" |
| Room changes between cuts | LOCATION block fixed and repeated; reuse one location still as a reference |
| Stiff cloth, fused objects, floaty motion | PHYSICS line naming the material and its weight |
| Text or UI warps | never ask for readable text; screens are "soft out-of-focus glow"; titles are drawn in code |
| Unwanted music or talking | `No music, no speech, no narration` in the audio sentence |
| End of shot misses the next shot | first+last frame mode (`--end`), not luck |
| One bad spot in a good clip | regenerate that shot only with one changed line; never rewrite the whole prompt |
| A character who must stay put walks toward camera (example film, guard, 2 seeds) | "stands still / does not walk" fails; switch the shot to `cinemagraph` and name only what moves ("only the Raja's hand moves ... the guard is frozen") |
| Speaking face opens goofy then morphs, mouth shut during the line (example film, shot 06) | cinemagraph: "only his lips, jaw and moustache move as he speaks ... stern eyes fixed, no blink"; then measure mouth motion per frame and place or split the voice on the bursts |
| Reaction close-up: eyes shut, head lurches, eyeline wanders (example film, shot 03) | cinemagraph: "frozen, staring off to the right, only his eyebrows rise slowly; no blink, no head turn" |
| A deity or icon face turns into a generic human within ~1 s when the head turns or the camera pushes | first+last frame between two keyframes that both show the face; or keep the figure still or small; never a long push into the face |
| `--hold` with the same keyframe at both ends -> the shot comes back nearly frozen | for action, give a DIFFERENT end keyframe (mid-air -> landed, wide -> dolly-in); hold only genuinely calm shots |
| Two similar dark costumes swap mid-action | end-frame lock with the right costume; write "only X wears armour" |
| "He glances at the king" -> back of his head for the rest of the clip | "his face toward the camera the whole time, eyes on the road ahead" |
| "Lips move as he asks a question" -> LTX burnt its own subtitle into the frame | write "mutters" or leave speech out; check frames for stray text |
| Asking LTX for speech in the audio line ("a man says one line in Tamil") | it renders gibberish voices that bleed under the real line: prompt the room only, take ambience from a speech-free shot of the same place |

## Iterate like an editor
One variable per retry. Keep the seed when fixing wording, change the seed when the wording was right and the
luck was bad. Log each shot's final prompt and seed (the shot director's `shot_list.json`) so a re-render is
one command and the next film starts from prompts that worked.

## How this skill improves itself
After each delivered film: (1) the critic's five weakest moments and their fixes go into the failure table
above or `timing.md` if they are new; (2) a prompt that worked first time on a new kind of shot is added to
`shot-recipes.md` with its seed and engine; (3) a look the user approved becomes a row in `styles.md`, a look
they rejected becomes a verdict; (4) when a new model or public prompt guide appears, read it for **grammar
that transfers** and add it here with the date and the source, marked tested or untested.

Sources read 2026-11-11: runway.com/resources/seedance-2-5-prompt-guide · higgsfield.ai/blog/seedance-2-5-prompting-guide ·
openart.ai/blog/seedance-2-5-prompt-guide · dreamina.capcut.com/seedance/seedance-2-5-prompt · lumalabs.ai Seedance 2.0
guides; docs.ltx.io prompting guide (read 2026-11-16). The guides disagree on bracket markup for audio; plain labelled
lines are safe in both.

## Measured on our first photoreal film (2026-11-11)
- An image-model photoreal still with palette hexes, "face not visible" and "no readable screen" came out right on
  the first image. LTX-2.5 i2v at `--mp 0.9` kept the photoreal look, 90 s for 5 s.
- "The camera slowly pushes in" over 5 s travels far (medium-wide to tight) and the room drifts in the second half
  (window slides, props appear). Cut within the first 2.5-3 s, or write "pushes in a short distance, about half a
  metre" and repeat the LOCATION lock; for a locked frame use `--hold 2` (shot director).
- LTX text-to-video of PC hardware looked like a grimy sci-fi prop. For anything the viewer knows well (devices,
  hands, faces) start from a still; keep text-to-video for abstract b-roll.
- LTX audio is very quiet (about -55 dB mean): lift it about +14 dB when it is used as room tone.
- Faces drift after about 2 s. What worked: take only the first 1.5-2.5 s and slow it 2-2.4x with ffmpeg
  minterpolate (slow motion reads as intent), and for wide two-person rooms use `parallax.py` on the still.
  Object shots (fans, hands on keys, mic, street) are safe for 2 s cuts. Night shots measured too dark for a phone
  (mean luma ~43) and needed gamma 0.82.
