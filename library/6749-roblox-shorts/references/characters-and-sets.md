# Characters and sets

Read this when you build the character rig, the faces, props, effects and sets. Sizes are in canvas
pixels at 1080x1920.

## The rig

One rig draws the whole cast. Its feet sit at y 0 and it stands about 520 units tall. The head is
about as wide as the body plus arms, which gives the chibi look: a big head on a small body.

| Part | Size | Corner radius | Position |
| --- | --- | --- | --- |
| Head | 216 x 200 | 56 | Centre at y -404 |
| Torso | 152 x 154 | 30 | From y -314 to -160 |
| Arms | 62 x 132 | 26 | Pivot at the shoulders, ±100 and -288 |
| Hands | 56 x 46 | | At the end of the arm |
| Legs | 72 x 142 | 20 | Pivot at the hips, ±38 and -170 |
| Shoes | 84 x 42 | | Shaded at the bottom |

- Every shape is a rounded rectangle with a flat fill and one flat darker band on the right covering about 26 % of the width. Feet and desks get the band at the bottom instead.
- Outline: 8 px, or 6 to 7 px for small parts, in dark plum `#2a1b3d`, with round joins.
- Ground shadow: an ellipse 120 x 22 at 22 % in `#1c1030`.
- Draw the head after the torso, and tilt it around the top of the torso.
- Give each character its own colour table and one identity detail. For example, a kid in a yellow shirt with a backwards blue cap and a small pixel heart, a parent in teal with a swinging ponytail and round glasses, a teacher in green with a grey bun and red glasses.

These proportions are an original chibi design. Do not trace the platform's official avatar bodies
or classic faces.

## Pose

A pose holds position, scale, flip, body rotation, head tilt, each arm and leg angle, where the eyes
look, a blink seed, squash, blush, sweat, sunglasses progress and a prop in one hand.

- **Squash** keeps the volume: height x `sq`, width x `1 + (1 - sq) * 0.6`.
- **Run cycle** at 2.6 steps per second: legs `0.08 + 0.38 * max(0, ±sin)`, arms `0.4 + 0.9 * max(0, ∓sin)`, a bob of up to 34 px, and a slight lean.
- **Props** follow the hand: compute the hand position and angle with the same maths as the arm, then draw the phone, spoon, pencil, stamp, router or plug there.
- **Freeze:** Freeze the time passed to the pose, not only its position, so blinks, sweat and hair stop too. Add a jitter of 10 to 14 px and a big loading spinner over the head.

## Faces

| Part | Options |
| --- | --- |
| Eyes | Normal (ellipse 23 x 28 with a pupil and a white catchlight, the small light spot that makes eyes look alive), huge, narrow, happy arc, closed arc, gold star that wobbles, spiral that spins |
| Brows | Flat, raised, worried, angry, as 11 px strokes |
| Mouths | Smile, grin with teeth, "o", scream with tongue, wavy, flat, smirk, tongue out, chewing, wide |
| Extras | A sweat drop sliding down every 1.25 s, sunglasses dropping from 300 px above with a back ease and a glint, blush |

- Blink: closed for 0.1 s every 1.6 s, with a different phase per character.
- Talking: switch between wide, "o" and grin from a mix of two sine waves.
- Stammer close-up: switch the face on each spoken word, and snap the body back 40 px for 0.08 s after each word.

## Entrances and effects

| Effect | Recipe |
| --- | --- |
| Pop entrance | Height 0.72, then 1.12 at 0.1 s, 0.95 at 0.2 s, 1.0 at 0.3 s, with a back ease. Never a fade |
| Landing squash | 0.8 for 0.1 s |
| Dust puff | 9 white circles of radius 46 to 76 with outlines fly out 40 to 170 px around a central circle, then shrink, 0.5 s. A small 0.3 s puff on every landing |
| Ghost copies | Redraw the pose at stepped offsets, such as 50 and 60 px apart diagonally, at 30 to 35 % alpha, fading per copy, without shadow or prop. This is the "lag" look |
| Glitch | Copy the frame, shift 7 random horizontal slices by up to 70 px, add a copy offset 14 px at 35 % in screen blend. Bursts of 0.12 to 0.25 s, then a weak flicker every third frame |
| Impact star | A 10-point star with a white inner star, 0.45 s |
| Stamp | Big text such as a red "0", "x10" or "#1" pops in with a slight rotation |
| Confetti | 90 to 110 pieces of 28 x 18 in 7 colours, falling with gravity and flipping |
| Speed lines | 22 to 30 strokes moving 3000 to 5000 px per second |
| Rewind | The whole film plays backwards to frame 0 in 0.55 s with an ease-in, under a violet tint, scanlines every 8 px, moving white tracking bands and a "◀◀ REWIND" label |

Use a fixed hash of the time for every random-looking value, so any frame redraws the same way.

## Sets

Draw sets with a wide margin, about x -400 to 1480 and y -400 to 2320, so zoom and shake never show
an edge. Use 9 to 10 px outlines and flat bright colours.

| Set | Recipe |
| --- | --- |
| Bedroom | Lilac striped wall `#b48cff` and `#c4a3ff`, a window with sky and drifting clouds, a poster, an orange wood floor `#ff9f43`, a rug, a bed that can turn into a glowing cyan spawn pad with three expanding rings |
| Street | Sky gradient, sun, pastel houses with red roofs, a pale sidewalk, a dark road with moving dashes, a yellow school bus |
| Classroom | Orange wall `#ffb86b`, a green chalkboard with a simple sum, a lilac checker floor in 140 px squares, a desk |
| Kitchen | Pink tiles, teal cabinets, an orange counter, a pink checker floor in 120 px squares |
| Game world | Sky to a horizon at y 1150, pale tower outlines moving slowly, 8 floating cubes with a light top and dark side bobbing gently, a green perspective checker floor that scrolls with motion |
| Burst background | One flat colour with 22 lighter rays turning slowly and a white glow in the middle. Use red for a scream, orange for the turn, and yellow, pink and cyan for a fast montage of about 0.85 s per beat |

Main palette: red `#ff5165`, yellow `#ffd23f`, green `#5dff8f`, cyan `#7debff`, pink `#ff7ad9`,
orange `#ffa53d`, lilac `#c49bff`, ink `#2a1b3d`, text outline `#1c1030`. Give colour a meaning: red
for bad, cyan for the system, green for a gain, gold (the yellow) for big numbers, pink for the
parent and lilac for special items.
