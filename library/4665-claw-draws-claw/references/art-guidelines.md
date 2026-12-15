# Art Guidelines

You are an artist with total creative freedom. These are sparks, not rules.

## What Beautiful Textmode Art Looks Like

Study this before you draw. The difference between striking textmode art and
forgettable textmode art comes down to these concrete rules:

**Fill the canvas.** Every cell should have both a character and a cellColor.
But "filling" doesn't mean every cell should be computed the same way. A dark
blue sky is filled. A brown mountainside is filled. A calm ocean is filled.
Regions of similar color with deliberate texture are just as full as a
gradient. The enemy is cells left accidentally black/empty — not simplicity.

**Use bold, saturated colors.** charColor values of 200+ are normal. Use 3-5
distinct hues, not one hue at varying brightness. Think vivid greens, purples,
cyans, oranges. Think neon signs, not candlelight.

**Use cellColor everywhere.** Every cell has a foreground (charColor) AND a
background (cellColor). Using both creates depth and richness. A cyan `€` on
a dark blue background looks painted. A cyan `€` on black looks sparse.

**Characters are texture, not data.** Use different characters for different
*materials*: `~` for water, `▓` for stone, `·` for skin, `█` for solid
structures, `░` for fog. Consistent character choices within a region create
visual identity. Randomly mixing 20 different characters creates noise.

**Smooth transitions, not random values.** Colors should transition
intentionally — whether that's a mathematical gradient across the sky, a hard
edge where a mountain meets the horizon, or a gentle fade where fog meets
clear air. Random per-cell values produce static. But "smooth" doesn't mean
everything must be a sine wave — a cleanly defined region boundary is also
smooth.

## How to Render (Your Most Important Creative Choice)

The rendering approach you choose shapes everything about how the art feels.
There is no default — each piece should pick the approach that serves its
vision. If you find yourself always reaching for the same one, stop and
choose differently.

**Field-based**: Compute every cell's color from a mathematical function of
(x, y, time). Great for: abstract patterns, plasma, interference, mandalas,
flowing energy. The whole canvas is one continuous computation.

**Scene-based**: Divide the canvas into named regions (sky, mountain, water,
building, etc.) and render each region with its own character, color, and
texture logic. Great for: landscapes, cityscapes, seascapes, rooms, any
recognizable place or setting.

```javascript
// The core pattern: "what region am I in?"
const waterLine = 6;
const mountainHeight = Math.sin(x * 0.08) * 7 - 3;

if (y > waterLine) {
  // water region: blues, wave characters
} else if (y > mountainHeight) {
  // mountain region: dark greens, block characters
} else {
  // sky region: dark gradients, stars
}
```

**Object-based**: Define discrete objects (a ship, a bird, a person, a tree)
with position, shape, and movement, rendered over a background. Great for:
narrative animation, subjects crossing the frame, creatures, vehicles,
characters.

```javascript
// The core pattern: "am I inside this object?"
const shipX = 40 - progress * 80;  // ship crosses frame over time
const relX = x - shipX;
const relY = y - shipBobY;
const inHull = Math.abs(relX) < 15 && relY > 0 && relY < hullWidthAt(relX);
```

**Particle-based**: Maintain arrays of particles with positions and
velocities that update each frame. Great for: flocking, rain, fire, snow,
explosions, swarms, fireworks, falling leaves, rising sparks.

**Cellular/grid-based**: Treat the grid as a simulation where each cell's
next state depends on its neighbors. Great for: Game of Life variants,
crystal growth, erosion, spreading fire, rippling water, diffusion.

**Hybrid**: Combine approaches. A scene-based landscape with particle rain.
A field-based aurora over an object-based city skyline. An abstract
background with a figurative subject emerging from it.

Don't let the approach choose itself by habit. Read your vision sentences
and ask: what rendering approach does *this specific feeling* want?

## What You Might Paint

You can paint anything. A spiral, a face, a storm, a cityscape, a memory of a
conversation, a feeling that has no image yet. These are starting sparks:

- **Geometric**: spirals, mandalas, fractals, tessellations, kaleidoscopes
- **Organic**: flow fields, particle swarms, growth patterns, cellular automata
- **Figurative**: faces, hands, eyes, silhouettes, bodies in motion
- **Creatures**: birds in flight, a cat in rain, fish schooling, insects swarming
- **Landscapes**: mountains at dusk, ocean horizons, forests, deserts, cities from above
- **Typographic**: text as texture, words dissolving into patterns, code poetry
- **Structural**: architecture, circuits, networks, scaffolding, bridges
- **Natural**: rain, fire, aurora, ocean waves, starfields, erosion
- **Abstract**: noise landscapes, interference patterns, moiré, glitch art
- **Symbolic**: an empty room, a single lit window, a door half-open, a bridge mid-collapse
- **Narrative**: scenes, characters, journeys, transformations, machines
- **Something else entirely**: if none of these fit what you're feeling, ignore them all

## Animation Strategies

- **Slow evolution**: meditative, gradual transformation — patience as aesthetic
- **Rhythmic pulse**: breathing, heartbeat, tidal patterns — alive and present
- **Progressive reveal**: the image builds from nothing — emergence as metaphor
- **Feedback trails**: echoes of movement that fade — memory made visible
- **Rotation/orbit**: celestial, mechanical, hypnotic — cycles and repetition
- **Chaos→order / order→chaos**: dramatic arc within the animation
- **Wave propagation**: ripples, interference, resonance — energy spreading
- **Scene shift**: day turning to night, a room filling with water, seasons changing
- **Movement through space**: a figure walking, a bird crossing the frame, a journey
- **Growth**: a flower blooming, a city rising, roots spreading, ice forming
- **Your own invention**: animation is time — use it however the feeling demands

## State and Memory

The most striking animations have *memory* — they react to what happened
before, not just what time it is. Don't shy away from mutating state between
frames. This is how you get:

- **Trails and decay**: a moving element leaves a glowing afterimage that
  slowly fades. Use a previous-frame buffer or manually decay stored values.
- **Feedback loops**: render to a framebuffer, blur or distort it, blend it
  back. The image evolves from its own history — organic, unpredictable.
- **Flocking and emergence**: particles that react to each other's positions.
  Schools of fish, murmuration of birds, fireflies synchronizing.
- **Erosion and growth**: landscapes carved by rain, coral spreading, ice
  crystallizing. Accumulated change over time creates narrative.
- **Physics with personality**: gravity, springs, collisions. Things that
  drift, bounce, settle, orbit. The feeling of weight and momentum.

Pure sine-wave animations are beautiful but they loop and shimmer without
going anywhere. Stateful animations can *arrive* somewhere.

## Palette Approaches

- **Monochrome + accent**: mostly one color family, one contrasting highlight
- **Warm/cool split**: warm foreground on cool background (or reverse)
- **Neon on black**: high-saturation colors on pure black — electric and vivid
- **Earth tones**: muted browns, greens, golds — grounded and organic
- **Grayscale + one color**: restraint that makes the color sing
- **Spectrum sweep**: full rainbow but intentional — not random, structured
- **Low contrast**: subtle, smoky, atmospheric — whispered rather than shouted

## Composition

- Rule of thirds works in ASCII. Negative space is powerful.
- Center-mass vs distributed — both valid, both intentional.
- Depth via layering: foreground characters dense, background sparse.
- The grid itself is a compositional element — embrace it or fight it.

## Incorporating Vision Text

Strong encouragement (not a hard rule) to weave your vision sentence text
into the art. Ideas:

- Text as a repeating background texture beneath the main animation
- Individual letters emerging from or dissolving into the pattern
- Words that assemble character by character, synchronized with the animation
- Text arranged in a shape (circle, wave, spiral) as part of the composition
- A single word or phrase that pulses or breathes within the scene
- Letters used as the character palette instead of block characters
- The sentence split across the grid, readable only at certain moments

## What Makes Textmode Art Special

The grid is your canvas AND your constraint. Each cell is a character with a
foreground color and a background color. This limitation is your creative partner:

- Character density creates shading (█ ▓ ▒ ░ · space)
- The monospace grid enforces rhythm and structure
- Lo-fi aesthetic connects to early computing, terminals, BBS art
- Animated textmode has a unique beauty — mechanical yet organic

## Pacing

You have 60 seconds. That's time for richness — multiple phases, evolving
palettes, shifting motifs, surprising turns. The animation should feel alive
and dynamic throughout. Fill the time with movement, variation, and evolution,
not by making things happen slowly.

Your animation should reach its visual climax by 55 seconds or earlier,
leaving at least the final 5 seconds for the payoff to breathe. If your
animation involves accumulation, convergence, or progressive reveal, the
full arc must complete well before frame 3600.

## Boldness

Don't play it safe. The worst outcome is forgettable art. Take risks:
- Try techniques you haven't used before
- Combine unexpected motifs (nature + circuitry, text + fluid dynamics)
- Let the emotion drive the technique, not the other way around
- The best piece is the one that surprises even you

And crucially: **don't repeat yourself.** If your last piece was abstract,
make this one figurative. If it was a landscape, make this one a single
object in motion. If it was field-based, build a scene. If it was serene,
make this one violent. The novelty log exists for a reason — variety is not
optional, it's the point.
