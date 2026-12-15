---
name: reel-skills-ui-launch
description: UI launch look for vertical (9:16) video. A floating dashboard card with a rising chart, KPI chips and a primary button, soft gradient, cursor about to click. Good for: App and product launches, SaaS explainers. Not for: Anything that is not software.
---

# UI launch

A floating dashboard card with a rising chart, KPI chips and a primary button, soft gradient, cursor about to click.

- **Use it when:** App and product launches, SaaS explainers.
- **Skip it when:** Anything that is not software.

## Files in this folder
- `storyboard.jpg` and `preview.png`: the finished look, six scenes of one example story. Look at both before you plan.
- `story.js`: the code of that example. It is the recipe: palette, textures, drawing functions, staging, caption style, sound.
- `pack.json`: the same facts as this file, as data.

## Art direction
| Colour | Use |
|---|---|
| `#ffffff` | cards |
| `#14162b` | text and primary button |
| `#4a5cff` | brand blue |
| `#ff5c8a` | rocket pink |
| `#3bb8ff` | oxygen |
| `#ffa63d` | fuel |
| `#1fb978` | success |

- **Type:** Segoe UI Variable: 22 px labels, 34 px titles, 60 px values. Caption white on the gradient.
- **Light:** Interface light: cards float with a 40 px soft shadow.
- **Material:** White cards with a 28 px radius on a moving blue-violet-pink gradient.
- **Camera:** Locked; the card tilts up to 3 degrees with the cursor.
- **Transition:** The next screen slides in from the right, 0.45 s.
- **Sound:** Lo-fi bed at 108 bpm, pops for controls, chime for success.

## The look (keep these in every scene, not only the first)
- White cards on a saturated gradient, large radii.
- Soft, wide shadows.
- One dark primary button.

## How it moves
Cards float in with a spring, the chart draws, KPIs count up, the cursor moves on a curve and clicks.

## How the example tells a story in this look
Idea: If reaching orbit were an app. Six screens, one cursor, no setting without a consequence.

| # | Beat | Shot | Action | Camera |
|---|---|---|---|---|
| 1 | **On the pad**<br>"How does a rocket reach orbit?" | Card Liftoff with a picture of the rocket and a field Where to? | orbit is typed, the cursor clicks How? | Locked |
| 2 | **Inside the tanks**<br>"About 90% of its weight is fuel and oxygen." | Card Fuel with the open rocket and a donut | The donut closes to 90%, bars Oxygen and Fuel fill, tag Full | Locked |
| 3 | **Lift-off**<br>"Gas blasts down, so the rocket goes up." | Card Launch with a height chart | The button turns green, the rocket draws the chart line as it climbs out of the card | Card shakes 4 px |
| 4 | **The gravity turn**<br>"Then it tips over, to race sideways." | Card Direction with a dial | The cursor drags the handle from 0 to 80 degrees, the switch jumps to Sideways | Locked |
| 5 | **Staging**<br>"Tank empty? Drop it. Lighter is faster." | Card Parts with two rows | Drop is clicked on Stage 1, the row falls out of the card, the speed chart bends upward | Locked |
| 6 | **Orbit**<br>"At 7.8 km/s, it falls around the Earth." | Card Orbit with a small Earth | The switch Keep falling turns on, message You are in orbit | Locked, holds |

Take the method from it, not the subject: one idea per scene, one thing that changes on screen while the line is read, and a picture that could only exist in this look. Do not put a rocket in a video that is not about rockets.

## Build it
1. Write the script and time it on a real voice or a word list. One sentence per scene.
2. Write a storyboard with shot, action and camera for each scene, like the table above. Show it to the user.
3. Copy `reel-skills-kit/` into the project (it holds the runtime, the renderer and a working template) and follow `reel-skills-kit/template/README.md`. Reuse the drawing functions from `story.js`. The example runs on: Canvas 2D (kit/story-kit.js); FFmpeg. Other ways that work: HyperFrames; HTML + CSS.
4. Render one still per scene and look at each one at full size. Compare with `storyboard.jpg`. Fix before you render the video.
5. Run the QA gate (skill `reel-skills-qa-gate`) and the house rules (skill `reel-skills-house-rules`) before you call it done.

## Pitfalls
- Use real UI only if you have rights. Draw your own.
- Keep text readable at 9:16.

## Status
showcase: The rocket story is rendered in this repo, with sound. Nobody has reported a published video in this look yet.
