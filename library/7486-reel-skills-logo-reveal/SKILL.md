---
name: reel-skills-logo-reveal
description: Logo reveal look for vertical (9:16) video. Mark and wordmark come out of darkness with a light sweep, ring burst and hairline underline. Good for: A logo opener, an end card, chapter marks of one series. Not for: Anything over 3 seconds.
---

# Logo reveal

Mark and wordmark come out of darkness with a light sweep, ring burst and hairline underline.

- **Use it when:** A logo opener, an end card, chapter marks of one series.
- **Skip it when:** Anything over 3 seconds.

## Files in this folder
- `storyboard.jpg` and `preview.png`: the finished look, six scenes of one example story. Look at both before you plan.
- `story.js`: the code of that example. It is the recipe: palette, textures, drawing functions, staging, caption style, sound.
- `pack.json`: the same facts as this file, as data.

## Art direction
| Colour | Use |
|---|---|
| `#06060d` | darkness |
| `#5b6bff` | to #9b4dff question |
| `#2fb4ff` | to #3a5bff tanks |
| `#ff9a3c` | to #ff3d6e lift-off |
| `#ff5fa2` | to #8a4dff turn |
| `#22d3b6` | to #2f7dff staging |
| `#ffc24a` | to #ff4d7d orbit |

- **Type:** Segoe UI Light, capitals with 0.2 em tracking, 78 px; one small line below a hairline.
- **Light:** A radial glow in the colour of the mark, then one sweep of light across it.
- **Material:** Rounded square with a diagonal gradient, white mark, thin inner highlight.
- **Camera:** Locked, the mark eases in by 6%.
- **Transition:** Dip to black, 0.4 s.
- **Sound:** Epic bed at 84 bpm, one stinger per mark, chime with the sweep.

## The look (keep these in every scene, not only the first)
- Mark on a gradient rounded square, white and readable at 40 px.
- Wide letter-spaced wordmark.
- Radial glow behind.
- For a set: the same grid, the same five moves and the same timing for every mark; only pictogram and colour change.
- Do not imitate an existing brand.

## How it moves
Rings expand, the mark scales in, a sweep passes over it, the wordmark tracks in.

## How the example tells a story in this look
Idea: An identity for a launch. If the six marks stand side by side, they tell the story without words.

| # | Beat | Shot | Action | Camera |
|---|---|---|---|---|
| 1 | **On the pad**<br>"How does a rocket reach orbit?" | Darkness | Ring expands, violet square lands, white rocket inside, sweep, ORBIT? tracks in | Locked |
| 2 | **Inside the tanks**<br>"About 90% of its weight is fuel and oxygen." | Darkness | Blue square, two tank shapes fill to nine tenths, 90% | Locked |
| 3 | **Lift-off**<br>"Gas blasts down, so the rocket goes up." | Darkness | Orange square, rocket rises with two small arcs of smoke, LIFTOFF | Locked |
| 4 | **The gravity turn**<br>"Then it tips over, to race sideways." | Darkness | Pink square, the path bends and ends in the rocket, SIDEWAYS | Locked |
| 5 | **Staging**<br>"Tank empty? Drop it. Lighter is faster." | Darkness | Green square, the lower half fades and drops, DROP IT | Locked |
| 6 | **Orbit**<br>"At 7.8 km/s, it falls around the Earth." | Darkness | Gold square, Earth with a ring and the capsule, ORBIT, 7.8 km/s | Locked, longest hold |

Take the method from it, not the subject: one idea per scene, one thing that changes on screen while the line is read, and a picture that could only exist in this look. Do not put a rocket in a video that is not about rockets.

## Build it
1. Write the script and time it on a real voice or a word list. One sentence per scene.
2. Write a storyboard with shot, action and camera for each scene, like the table above. Show it to the user.
3. Copy `reel-skills-kit/` into the project (it holds the runtime, the renderer and a working template) and follow `reel-skills-kit/template/README.md`. Reuse the drawing functions from `story.js`. The example runs on: Canvas 2D (kit/story-kit.js); FFmpeg. Other ways that work: HyperFrames.
4. Render one still per scene and look at each one at full size. Compare with `storyboard.jpg`. Fix before you render the video.
5. Run the QA gate (skill `reel-skills-qa-gate`) and the house rules (skill `reel-skills-house-rules`) before you call it done.

## Pitfalls
- Use your own logo. Do not recreate brands you do not own.

## Status
showcase: The rocket story is rendered in this repo, with sound. Nobody has reported a published video in this look yet.
