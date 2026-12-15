# Kinetic type: words that bounce in and out

Every word on screen gets three things: an entrance with physics, a life while it holds, and an exit. The physics
is the tone: problem words land hard and stay put; answer words land with a spring.

## Markup

In any `lines` (headline, cta): `*word*` takes the accent colour and the look's emphasis physics (in some looks a
different face: serif italic in Poster Bold and Neon Night, condensed Archivo in Cream Editorial). `!word!` takes the
problem colour and the alarm physics. Punctuation after the markup is kept: `*seat.*`, `!AI!?`.

## Entrances (`mode`, `emph`)

| mode | motion | numbers | tone |
|---|---|---|---|
| `slam` | falls from 2.2x out of an 18px blur, then a hard squash settle | 0.16s power3.in landing on the word, squash 1.07 / 0.9 settling over 0.26s power4.out | pressure, no bounce |
| `elastic` | from 2.4x, then a jelly settle | 0.14s, elastic.out(1,0.45) 0.45s | the alarm word |
| `drop` | falls 110px stretched (0.85 / 1.3), lands squashed (1.2 / 0.8), springs back | 0.1s power2.in, elastic.out(1,0.4) 0.45s | the answer, the name |
| `squash` | falls tall and thin (0.82 / 1.35), lands flat (1.03 / 0.72), jellies back | elastic.out(1.1,0.38) 0.55s | emphasis in a headline |
| `punch` | scale 1.55 to 1 out of a 12px blur | 0.22s expo.out | supporting words |
| `rise` | rises 90px out of a 14px blur | 0.24s expo.out | calm lines (editorial, swiss) |
| `pop` | scale 0.2 to 1 on a spring, rising 30px | elastic.out(1,0.45) 0.5s | small words |
| `whipL`, `whipR` | whips 1150px in from a side, stretched 1.4 along the travel | back.out(1.25) 0.32s, starting 0.16s before the word | a word arriving from the side |

Motion blur comes from real speed everywhere: 0.003 blur px per px/s, capped (90 for type).

## Exits (`exit`)

| exit | motion |
|---|---|
| `scatter` | each word is blown away from the block's centre, 0.6 of the frame width, with up to 35 degrees of spin (0.34s power3.in) |
| `whip` | an anticipation dip of 22px, then off the frame (0.22s power3.in), lines 0.035s apart, direction from `exitDir` |
| `drop` | falls off the bottom under gravity, stretching (0.42s power2.in) |
| `pop` | each word swells 1.15x, then collapses to nothing with a blur |
| `none` | stays (a whip or push into the next scene moves the whole scene instead, so the build skips the exit there) |

## Holds

A word is never dead: the block floats 5px on a 3.2s sine and pushes in 2.5 percent from its last landing to its exit.
The scene camera pushes too. A width title breathes on the width axis; a stat breathes on it after landing.

## Timing

- Text only: the first word lands on the scene's downbeat (the first word of the film is already landed on frame 0),
  then one word every half beat (`step` changes it).
- Narrated: each headline word lands ON its spoken onset (`tools/narrate.mjs` gives the word times), matched by
  spelling; words the voice does not say keep their grid time.
- Keep a headline to 8 words or fewer; the build warns when the last word lands too close to the scene's end.

## Fitting and sizes

The headline measures itself every frame and shrinks to the safe width and the safe band, so a longer line can
never run off the frame or under the platform's buttons. Big single words (whip-word, beat-cuts, type-wall) fit the
frame width the same way. Sizes the build starts from:

| role | 9:16 | 16:9 |
|---|---|---|
| headline, 2 lines | 128px | 150px |
| headline, 3 lines | 116px | 128px |
| headline, 4+ lines | 102 to 90px | 108px |
| whip-word | 230px | 320px |
| beat-cuts word | 180 to 380px by length | 250 to 520px |
| stat number | 330px | 360px |
| CTA headline | 112px | 132px |
| lockup name | up to 150px | up to 210px |
| kickers, labels | 26px mono | 20px mono |
| captions | 46px | 42px |

On a phone: 22px is the floor for anything readable, headlines 84px and up.

## Fonts

Archivo (variable: width 62 to 125, weight 100 to 900) carries every kinetic word; the width axis is a motion channel
(condensed 62, normal 100, extended 125). Instrument Serif italic for the human line, Plus Jakarta Sans for buttons and
captions, Inter and JetBrains Mono for labels. All ship in `fonts/` with their licences. Canvas text never uses web
fonts (all text is DOM or SVG). Never tween `fontSize` or `letterSpacing`: sizes are transforms, widths are the axis.
