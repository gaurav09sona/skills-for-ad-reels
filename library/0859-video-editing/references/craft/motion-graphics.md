# Motion graphics, title cards and screenshots

## What matters
Graphics carry the information the voice alone can't make stick (URL, tool name, comparison), and they structure the video through color.

## Rules
- One color per side of a comparison (for example red for the wrong one, gold for the right one, the brand color for the sponsor), held on every shot of the segment: the viewer knows where they are without reading.
- Give the one piece of information to remember (URL, tool name) its own 1 to 2 s shot, in a contrasting color on a dark background.
- On a screenshot, an oversized arrow or marker on the one place to act, rather than a cursor.
- Three textures max, held across the whole video: for example a rough canvas, a halftone dot screen and a light paper. Like the palette and the fonts, consistency is what creates the sense of style.
- To set up a topic: the person cut out in the lower half, desaturated, on a plain background, and the question big in the upper half.
- For a numeric comparison, a two-bar chart that rises or falls on the spoken word, on a light background.
- **One single world for all the on-screen design** (for example a midnight-blue background with light bars and a floor reflection): screenshots, videos and diagrams float in it like cards with shadow and reflection. The viewer recognizes the channel's "universe" and every illustration feels part of the same film.
- **Every number spoken goes up big** in the accent color, at the moment it is said (revenue, views, durations); a rolling counter makes growth tangible.
- **One icon per tool or method**, always the same, recurring like a character throughout the video.
- **Demo through a rebuilt interface** rather than a raw screen capture: a cleaned-up UI, and a list of criteria that tick off one by one as they are said.
- **One concept = one minimal diagram**: two words joined by a line, numbered cards, a grid that fills up for a quantity ("30 videos a month").
- 3D objects (icons, emojis, devices) composited into the talking head or the set to illustrate a word, entrance synced to the word.

- **Everything comes in through blur** (letters, words, cards, a card's content changing; blur from 8-22 px down to 0, 30-90 ms offset between elements), over 0.3 to 0.5 s, and goes out on a 0.2 s fade. No slides or bounces for on-screen design: blur gives depth without fuss.
- Big numbers take the accent color as a gradient with a slight glow, the unit smaller ("$1,947**/mo**").
- The editor's annotations (handwritten arrow and word) are for teaching only; they never appear in the delivered edit.

- **A style is defined as named building blocks** (caption, chapter, UI pop-up, counter, full-screen scene), each with a fixed shape, font and animation, reused identically. Every line of the script calls for a block: comparison = before/after joined by an arrow; software or event = notification on a blurred background; quantity or duration = progress ring with a gray track; list = blurred square that fills up.
- UI notification: slides up from the bottom in 0.2 s, amount rolls in 0.5 s with an ease-out at the end.
- Zoom out of the A-roll: the host's video shrinks into a card inside a wider scene where other elements come in (edits, accounts). It moves from "I say" to "I show" without a cut.

- **Animation "on twos"** (each frame held 2 times, about 15 real fps) for a handmade, paper-collage feel; keep the camera smooth on top.

- **A single UI card that morphs from scene to scene** (size, content) instead of cutting between screens: the viewer follows one object, and the animation feels continuous.
- **UI elements come in one after another**, always in the same order (the container, then the title, then the values, then the button), about 5 frames apart, each from 0 to 100% in just under 1 s with a strong ease-out. Spell this order out explicitly when you have an animation generated: it's what makes it readable.
- Show an interaction with **an Apple-style cursor** (round, translucent gray) that moves in to click, rather than a screen change with no cause.

- More dynamic variant (motion-design Reel rather than editorial on-screen design): slides and rotations with motion blur (360° shutter), fast-then-slow curve; text slides in over 0.1 to 0.2 s, or types on letter by letter (about 30 letters per second) behind a cursor. Pick one entrance family per video and stick to it.
- Counter: 1 to 1.3 s, with a strong ease-out at the end; the hero word gets highlighted by an accent block that sweeps across in 0.2 s.
- **Generated animation**:
  - give a real reference (screen recording, screenshots, or a motion piece to imitate): copying the real interface looks more high-end than inventing one;
  - pick 2 or 3 close references and hold a single style across the whole sequence;
  - sign off before building (script, voice, a beat sheet of the key moments, or six still frames), then fix through a written list of defects, each tied to a precise moment (second and frame);
  - **visuals first** (characters, illustrations, shots, five still design frames), signed off, then the animation: a character drawn straight in code looks too simple. For a whole video, show a **still storyboard** of every scene (one frame each, final photos and text, no motion) and render the animations only once the compositions are approved: fixing a layout on a still costs seconds, on a render it costs a full pass;
  - **named assets**: when a scene shows a real person, place or product, ask the user for the image and its name ("this photo is the founder"); never invent a face for a real person;
  - **one task per request**: the video or the shots first, the on-screen design on top afterward; low-res drafts, high-res final;
  - keep text editable (in the code or the title): changing a word later must not regenerate anything;
  - **watch the motion and listen to the sound yourself** before signing off: AI checks still frames, not camera speed or sound sync;
  - check the layout before delivering: a model that animates a lot often leaves text clipped at the edge or sitting on top of other text; at the end of a revision thread, have the full prompt rewritten so the fixes are kept;
  - have it ask about style, pacing, colors and duration before generating;
  - keep all the animations of one video in the same context, restating what has been signed off.

- Finishing pass on a generated animation or an overly clean motion design: chromatic aberration (RGB offset of about 3%) and a slight radial blur **in the corners only** (inverted circular mask, heavily feathered), center untouched. It takes off the too-clean look.

- A single entrance animation for every scene of a video, for example scale 130%, then 110%, then 100%, fast then settling.
- Soft long shadow (135°) under titles to lift them off a white background, never on running text.
- "Old screen" effect in three layers: fine mosaic (about 200 tiles, no softness), RGB offset, lens curvature around 50% then rescale to hide the corners.

- **Shape grammar**, held across the whole video: circles for people and avatars, rounded squares (about 20 px) for objects and cards, pills for emphasis, thin outlines.

- **Decision screen**: pose the question ("Where are you starting?") over two columns, then dim the rejected branch to about 25% in 0.3 s as the voice picks one.
- **Show the metaphor the voice uses**: "a Lego set" becomes design tokens drawn as bricks stacking up; "not an image generator" appears struck through.
- Measured entrances for a clean data screen: title sharpening out of a blur in 0.2 s; list lines fading in 0.2 s, 0.1 s apart; score bars growing from the left in 0.3 s each, 0.1 s apart, after the labels have been read; paired counters rolling up in 0.6 s, each starting about 0.15 s after the previous one.

- **Most motion design is functional, not art**: the number that pops when the voice says an amount, the map when a country is named, the diagram when a concept is explained. Handle that majority fast and well from a catalogue of proven compositions; keep bespoke, art-directed pieces for the rare moments that need them.
- **Pick the composition from what the sentence talks about**, and keep a catalogue sorted that way: chapter title, quote, statistic, money or income, person introduced, before/after, steps, diagram, place or map, date. One sentence, one category, one composition.
- **Let the editor mark where the motion goes.** On the timeline, a text clip in a dedicated label color (pink, say) on an upper track means "motion design here", and its text is the brief ("introduce him, 19 years old, then a map from France to Andorra"). Animate only those spots, read each brief, and ask before filling the rest of the video on your own. The editor keeps control of placement, you do the craft.
- Before building, settle the **global settings** once for the whole video and show them as visual choices, not jargon: style, animation feel, speed ramps, camera moves, text and object entrances, scene-to-scene transitions, transition blur, zoom amplitude, depth, fonts. Then let the user override per scene (a note, a reference to imitate, or "your call").

## By genre
| genre | setting |
|---|---|
| reels-talking-head | screenshots and title cards instead of filmed B-roll; constant slow movement |
| youtube-educational | single world, floating glass cards, big numbers, rebuilt interfaces |
| documentary-explainer | paper collage, one accent color, black-and-white cut-outs, animation on twos; investigation variant: real documents with the key phrase blacked into a highlight box, grayscale map with the country in near-black |
| podcast-clips (premium) | animations on a light background, words highlighted in an accent-color block, guest cut out |

## Six style families for functional motion design
Pick one per video and hold it.

| family | look | best for |
|---|---|---|
| Premium | deep navy (#000331 to #111244) with violet glows (#432070), thin glowing white lines and nodes, glass cards with a soft blue rim, big white numbers | anything that must feel high-end |
| Iman Gadzhi | near-black red (#0a0103) with a strong red (#83000e), pyramids and tiers, thin serif labels ("Top 1%") | business, motivation |
| Paper collage | torn paper, tape, highlighters, cut-out photos on a dark grid | storytelling with personality |
| Cool education | clear, warm, simple interfaces, handwritten notes | explaining complex ideas |
| Documentary | real documents, highlighted proof, grayscale maps | investigations, storytelling |
| Pixel game | the story told as a game: pixel menus ("Play"), a hero, boss fights with health bars, a world map | playful channels, journeys |

Money scene seen in these families: the balance in a large serif on a dark green (#112010) textured with a faint building, one glowing curve crossing the frame. Before/after: two cut-out heads, the "before" blurred and dim, the "after" sharp with its figure in green.

## Common mistakes
- Measurement: graphics scale animations show up as zooms of -80 to -140%/s in analyze.py; they are not camera moves.
