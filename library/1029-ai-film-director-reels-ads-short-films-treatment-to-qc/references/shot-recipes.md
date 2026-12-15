# Hero-shot recipes

A hero shot is one of the two to four shots a viewer remembers. Buy it from the lane that does it best, then
dress it to match the film (palette, texture, code titles: `lanes.md`, last section). Each recipe: when to use
it, the steps, the failure to look for. Paths: `scripts/` is this skill's folder; `ltx/` is
`storyboard-to-ai-video-shot-director-ltx-2-5-image-to-video/scripts/ltx/`.

## 1. 2.5D parallax camera on a still (image -> code -> animation)
**When**: establishing shots, product stills, posters, a frame too good to risk in a video model, character
sheets, any still with a clear subject.
```
python -I scripts/parallax.py still.png --move push --seconds 4 --aspect 9:16 --out shots/s01.mp4
  --move push|pull|left|right|rise|fall|orbit    --amount 1.0 (0.5 gentle, 1.5 strong)
  --ease inout|out|linear   --drift 1 (handheld sway, 0 = locked)   --grain 0.04   --vignette 0.25
  --fg cutout.png (your own cutout)   --no-cutout (single plane, a plain camera move)
```
The subject is cut out, the hole behind it is filled, and the two planes move at different speeds, so the
camera feels like it travels through depth. Pixels never change: nothing goes off-model. Cutout: your own PNG
(`--fg`), any command in `PARALLAX_CUTOUT`, or `pip install "rembg[cpu]"`. **Look for**: a smeared halo where the
background fill shows (lower `--amount`, or choose a move toward the subject), a subject cut at the frame edge.
Stack it: render a parallax shot, then put code-drawn particles, light rays, rain or captions over it.

## 2. AI shot with its own sound (LTX-2.5)
**When**: steam, pouring, crowds, traffic, rain on a window, a hand doing something, an animal: five seconds
where real-world motion and matching sound sell the moment.
```
python -I ltx/ltx_run.py --image frame.png --prompt "<action>. <camera>. <sounds>. No text." --out shots/s04.mp4 --seconds 5 --mp 0.9
```
Prompt in one paragraph: the action in order, then the camera, then the sounds ("the sizzle of oil, a pressure
cooker whistle far off"). ComfyUI must be running. Use its audio as foley under the film's mix, not as the mix.
**Look for**: objects passing through each other in the second half (cut out early, around 60-75%), text in the
still warping (use clean frames).
Sound-only trick: a text-to-video render at `--mp 0.25 --aspect 16:9` describing only a sound (monsoon rain, a fan
winding down, a tube light ticking on) gave clean ambience in 35-60 s; keep the audio, drop the picture. Its level
swings from -14 to -57 LUFS: measure before mixing.

## 3. Acting shot that stays on-model (LTX-2.5 i2v)
**When**: a known character reacts, turns, picks something up. One action, one camera move, small action for
close-ups. Cut on the action, leave before the drift. If the character must NOT move except one part, use the
cinemagraph mode (`shot_list.json` `"cinemagraph": true`): it rescued three acted shots in the example film.

## 4. First + last frame morph (LTX-2.5 `--end`)
**When**: a transformation the story needs: day to night, empty shop to full shop, sketch to finished product,
young to old. Make both frames from the same reference so only the planned thing differs; the model invents the
in-between. Keep it 3-4 s and put a riser under it. Tested: it lands exactly on the end frame; a big room change
reads as a jump cut.

## 5. Sprite character over a painted plate (still -> cutout -> code)
**When**: a character must talk or gesture exactly on the words. An image model makes the pose sheet and mouth
grid; code places, squashes, blinks and lip-syncs it over a painted or generated background. Add a contact
shadow and a 2-3 px rim of the background's light colour so it sits in the scene. Give the plate a slow parallax
(recipe 1 with `--no-cutout`) so nothing is ever still.

## 6. Code frame -> AI motion -> back to code (the medium flip)
**When**: the turn of the film. Render the exact last frame of a code shot, animate that frame with LTX-2.5
("the paper figures begin to breathe, wind moves the cut edges"), and cut from the code shot to the clip on the
same frame. The drawing appears to come alive. Return to code on a hit or a flash frame. Works because the first
frame is pixel-identical.

## 7. Match cut and whip
Two shots share a shape, a motion direction or a sound (a spinning coin -> a ceiling fan). In code: end shot A
and begin shot B with the same position and scale of the shared shape. Between lanes: put a 3-5 frame
directional blur on both sides of the cut and a whoosh that peaks on the cut.

## 8. Impact frame, hold and burst (the anime hit)
On the hit: 1-2 frames of white or inverted colours, 2-3 frames of 6-10 px shake, then a hold of 6-10 frames
before the motion continues. Sound: silence for 2-3 frames before, then the hit with a sub layer. Always an edit
effect; never ask a video model for it.

## 9. Speed ramp into the punch
Run the approach at 120-150%, drop to 40-50% for the 8-12 frames around the moment, then back to 100%. A frame
interpolator (RIFE or FILM) makes the slow part smooth. The music filter-sweeps down with the slow part and comes
back on the next downbeat.

## 10. The oner (signature shot in code)
One unbroken camera path through three or more set-ups, transitions made from the medium (a page turns, a wall
slides, ink spreads). Plan it as one world with one world->screen camera function so overlays track. Worth the
build once per film at most.

## 11. Footage inside animation
A real face or a real product inside the drawn world: a matte (BiRefNet, or the shot director's `alpha` IC-LoRA)
gives an alpha video; place it as a layer with the film's texture pass over it and a drawn frame or shadow under
it. For stand-up, the reverse: the cartoon carries the setup and the real footage carries the laugh.

## 12. Punch-in on a held shot (the cheapest comedy beat)
The example film cuts from the wide of the lone guard to a 1.6x crop of the same shot on the words "just grass"
(`examples/agnayya-claymation-reel/assemble.sh`): no new render, a new shot size, the joke lands. It works when the
source is upscaled (1088x1920) so the crop stays sharp.

## Choosing
| The shot needs | Recipe |
|---|---|
| depth on a still, zero risk | 1 |
| real motion + sound | 2 |
| a known face acting | 3 |
| a change over time | 4 |
| talking exactly on the words | 5 |
| "the drawing comes alive" | 6 |
| a hit | 8 (+9) |
| a real person, really them | 11 |
| a new shot size for free | 12 |
