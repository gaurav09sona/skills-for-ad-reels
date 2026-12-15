# Logo reveal

Mark and wordmark come out of darkness with a light sweep, ring burst and hairline underline.

[![Storyboard of the rocket story in the Logo reveal look: pad, tanks, lift-off, turn, staging, orbit](storyboard.jpg)](../../../showcase/rocket/logo-reveal.mp4)

**[Watch the 24 second example](../../../showcase/rocket/logo-reveal.mp4)** (with sound) · [the code that draws it](story.js) · [the script every style follows](../../../story/rocket.js)

| | |
|---|---|
| Family | UI, type & abstract |
| Status | **showcase**. The rocket story is rendered in this repo, with sound. Nobody has reported a published video in this look yet. |
| The example runs on | Canvas 2D (kit/story-kit.js) · FFmpeg |
| You could also build it with | HyperFrames |
| Cost | free, local |

**Use it when:** A logo opener, an end card, chapter marks of one series.
**Skip it when:** Anything over 3 seconds.

## The idea

An identity for a launch. If the six marks stand side by side, they tell the story without words.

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

## Storyboard

| # | Beat | Shot | Action | Camera |
|---|---|---|---|---|
| 1 | **On the pad**<br>"How does a rocket reach orbit?" | Darkness | Ring expands, violet square lands, white rocket inside, sweep, ORBIT? tracks in | Locked |
| 2 | **Inside the tanks**<br>"About 90% of its weight is fuel and oxygen." | Darkness | Blue square, two tank shapes fill to nine tenths, 90% | Locked |
| 3 | **Lift-off**<br>"Gas blasts down, so the rocket goes up." | Darkness | Orange square, rocket rises with two small arcs of smoke, LIFTOFF | Locked |
| 4 | **The gravity turn**<br>"Then it tips over, to race sideways." | Darkness | Pink square, the path bends and ends in the rocket, SIDEWAYS | Locked |
| 5 | **Staging**<br>"Tank empty? Drop it. Lighter is faster." | Darkness | Green square, the lower half fades and drops, DROP IT | Locked |
| 6 | **Orbit**<br>"At 7.8 km/s, it falls around the Earth." | Darkness | Gold square, Earth with a ring and the capsule, ORBIT, 7.8 km/s | Locked, longest hold |

## The look, as rules

- Mark on a gradient rounded square, white and readable at 40 px.
- Wide letter-spaced wordmark.
- Radial glow behind.
- For a set: the same grid, the same five moves and the same timing for every mark; only pictogram and colour change.
- Do not imitate an existing brand.

## How it moves

Rings expand, the mark scales in, a sweep passes over it, the wordmark tracks in.

## Pitfalls

- Use your own logo. Do not recreate brands you do not own.

## Use it

- **Play it live:** `npm run play`, then open `http://localhost:4173/showcase/player.html?pack=ui-type-abstract/logo-reveal&play`
- **Render it again:** `node scripts/render-story.mjs logo-reveal --stills --video`
- **With an agent:** install the pack ([how](../../../docs/install-agents.md)) and ask for a video in the *Logo reveal* look, or paste this:

```text
Make a vertical video (9:16, 30 fps) about <TOPIC> in the "Logo reveal" look from reel-skills.
Read styles/ui-type-abstract/logo-reveal/SKILL.md and story.js first and reuse their drawing functions.
The example's idea: An identity for a launch. If the six marks stand side by side, they tell the story without words. Find the version of that idea that fits <TOPIC>; do not put the rocket in unless the topic is rockets.
Palette: #06060d darkness, #5b6bff to #9b4dff question, #2fb4ff to #3a5bff tanks, #ff9a3c to #ff3d6e lift-off, #ff5fa2 to #8a4dff turn, #22d3b6 to #2f7dff staging, #ffc24a to #ff4d7d orbit.
Type: Segoe UI Light, capitals with 0.2 em tracking, 78 px; one small line below a hairline.
Light: A radial glow in the colour of the mark, then one sweep of light across it.
Material: Rounded square with a diagonal gradient, white mark, thin inner highlight.
Camera: Locked, the mark eases in by 6%.
Transition: Dip to black, 0.4 s.
Sound: Epic bed at 84 bpm, one stinger per mark, chime with the sweep.
Write a six-line storyboard (shot, action, camera) and show it to me before you write code. Then render one still per scene, look at every still, fix what is wrong, and only then render the video.
```

## Sources

- Finn notes G06

<sub>Generated from `pack.json` by `npm run build`. Edit `pack.json` or `story.js`, not this file.</sub>
