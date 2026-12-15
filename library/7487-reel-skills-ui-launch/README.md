# UI launch

A floating dashboard card with a rising chart, KPI chips and a primary button, soft gradient, cursor about to click.

[![Storyboard of the rocket story in the UI launch look: pad, tanks, lift-off, turn, staging, orbit](storyboard.jpg)](../../../showcase/rocket/ui-launch.mp4)

**[Watch the 24 second example](../../../showcase/rocket/ui-launch.mp4)** (with sound) · [the code that draws it](story.js) · [the script every style follows](../../../story/rocket.js)

| | |
|---|---|
| Family | UI, type & abstract |
| Status | **showcase**. The rocket story is rendered in this repo, with sound. Nobody has reported a published video in this look yet. |
| The example runs on | Canvas 2D (kit/story-kit.js) · FFmpeg |
| You could also build it with | HyperFrames · HTML + CSS |
| Cost | free, local |

**Use it when:** App and product launches, SaaS explainers.
**Skip it when:** Anything that is not software.

## The idea

If reaching orbit were an app. Six screens, one cursor, no setting without a consequence.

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

## Storyboard

| # | Beat | Shot | Action | Camera |
|---|---|---|---|---|
| 1 | **On the pad**<br>"How does a rocket reach orbit?" | Card Liftoff with a picture of the rocket and a field Where to? | orbit is typed, the cursor clicks How? | Locked |
| 2 | **Inside the tanks**<br>"About 90% of its weight is fuel and oxygen." | Card Fuel with the open rocket and a donut | The donut closes to 90%, bars Oxygen and Fuel fill, tag Full | Locked |
| 3 | **Lift-off**<br>"Gas blasts down, so the rocket goes up." | Card Launch with a height chart | The button turns green, the rocket draws the chart line as it climbs out of the card | Card shakes 4 px |
| 4 | **The gravity turn**<br>"Then it tips over, to race sideways." | Card Direction with a dial | The cursor drags the handle from 0 to 80 degrees, the switch jumps to Sideways | Locked |
| 5 | **Staging**<br>"Tank empty? Drop it. Lighter is faster." | Card Parts with two rows | Drop is clicked on Stage 1, the row falls out of the card, the speed chart bends upward | Locked |
| 6 | **Orbit**<br>"At 7.8 km/s, it falls around the Earth." | Card Orbit with a small Earth | The switch Keep falling turns on, message You are in orbit | Locked, holds |

## The look, as rules

- White cards on a saturated gradient, large radii.
- Soft, wide shadows.
- One dark primary button.

## How it moves

Cards float in with a spring, the chart draws, KPIs count up, the cursor moves on a curve and clicks.

## Pitfalls

- Use real UI only if you have rights. Draw your own.
- Keep text readable at 9:16.

## Use it

- **Play it live:** `npm run play`, then open `http://localhost:4173/showcase/player.html?pack=ui-type-abstract/ui-launch&play`
- **Render it again:** `node scripts/render-story.mjs ui-launch --stills --video`
- **With an agent:** install the pack ([how](../../../docs/install-agents.md)) and ask for a video in the *UI launch* look, or paste this:

```text
Make a vertical video (9:16, 30 fps) about <TOPIC> in the "UI launch" look from reel-skills.
Read styles/ui-type-abstract/ui-launch/SKILL.md and story.js first and reuse their drawing functions.
The example's idea: If reaching orbit were an app. Six screens, one cursor, no setting without a consequence. Find the version of that idea that fits <TOPIC>; do not put the rocket in unless the topic is rockets.
Palette: #ffffff cards, #14162b text and primary button, #4a5cff brand blue, #ff5c8a rocket pink, #3bb8ff oxygen, #ffa63d fuel, #1fb978 success.
Type: Segoe UI Variable: 22 px labels, 34 px titles, 60 px values. Caption white on the gradient.
Light: Interface light: cards float with a 40 px soft shadow.
Material: White cards with a 28 px radius on a moving blue-violet-pink gradient.
Camera: Locked; the card tilts up to 3 degrees with the cursor.
Transition: The next screen slides in from the right, 0.45 s.
Sound: Lo-fi bed at 108 bpm, pops for controls, chime for success.
Write a six-line storyboard (shot, action, camera) and show it to me before you write code. Then render one still per scene, look at every still, fix what is wrong, and only then render the video.
```

## Sources

- HyperFrames motion graphics blocks

<sub>Generated from `pack.json` by `npm run build`. Edit `pack.json` or `story.js`, not this file.</sub>
