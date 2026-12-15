# Style picker

A style is a set of materials and a grammar, not a filter. Choose by what the material **feels** like, then
write the style's rules into the treatment (materials, palette, texture, how things move, how a cut is made
from the medium) before any frame.

## Mood -> look family
| The material feels like | Reach for | Why |
|---|---|---|
| A poem, a confession, heartbreak, memory | watercolour, ink wash, scrapbook, one-line drawing, paper lantern | hand-made, quiet, room for the words |
| Attitude, punch lines, power | woodcut, red paper-cut, halftone dossier, silkscreen poster, spy titles | hard edges, two or three inks, cuts on the beat |
| Scripture, myth, old stories told for today | impasto oil, stained glass, ukiyo-e, engraving, paper pop-up, a regional painting tradition | weight and age |
| Jokes, family comedy, memes | rubber-hose, crayon book, mid-century toon, claymation, toy bricks | elastic bodies, readable faces, room for a reaction shot |
| Explainers, "what if", facts, geography | satellite briefing, isometric picture book, whiteboard, chalkboard, blueprint, transit map, data in physical objects | the picture carries the information |
| Founder, shop or brand origin story | archive light-table, newsreel, origin-story documentary (year cold open, one narrated line per real photo, an "And today" payoff) | proof and time |
| News, round-ups, investigation | caption news, briefing board, telestrator, countdown | sources and numbers on screen |
| SaaS, product, launch, client promos | dark keynote, glass product, Swiss motion, living screencast, white model | clean, expensive, device friendly |
| Games, quests, nostalgia | pixel RPG, low-poly island, HD-2D, CRT/ASCII | |
| Anime, action, 80s energy | 80s cel anime, sakuga timing (held pose then a burst) | |
| Songs, lyric videos, trending audio | urban sketch, risograph, Memphis diorama, psychedelic pop, VJ loops | picture rides the beat grid |
| Craft, heritage, jewellery, textiles | paper-cut lightbox, block print, art deco, tilt-shift miniature, silent film | made by hand, like the product |
| Clay, toys, podcasts with characters, folk tales | claymation (AI video from a clay storyboard, as in the example film), toy bricks, Memphis diorama | soft, friendly, a 3D feel |

Many of these looks exist as ready-made code styles in the open-source
[lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) library (MIT; not part of this repo). Any of them can
also be the look of a storyboard sheet for Lane D: describe the materials, not the brand of the style.

## Example of a look that combines two traditions
The example film is "handcrafted claymation stop motion photographed on a miniature set, painted in the
Mysore painting tradition: raised gesso gold-leaf highlights, rich jewel tones". The sheet prompt names the
materials (plasticine with thumbprints, felt and woven-cloth costumes, gold leaf), the camera (shallow depth of
field like a real stop-motion camera) and five palette hex codes. LTX-2.5 kept that look in all six shots
because the style suffix in `shot_list.json` repeats it in every motion prompt.

## Verdicts to respect (from our own films)
- A rejection is for that **kind of job**, not forever. Shadow puppets were rejected for viral attitude reels
  but were fine for a scripture series; HD-2D was fine for a game-style ad but rejected for scripture stories.
- One brand client rejected AI-generated pictures outright: ask brand clients before using them.
- Primitive-shape 3D characters and generic talking-head avatars were rejected: when characters matter, use a
  rich still (Lane C) or a clay/2D storyboard animated in Lane D.
- Standing notes: richer animation (things move, cameras move, not slides); the punch lands on a face; a
  stand-up reel ends on the real laugh.

## Offering options ("suggest me")
Give three, each one line: `Style - why it fits this material - cost`. Make them really different (one
hand-made, one graphic, one hybrid with AI hero shots), recommend one, then continue.

## The seven director voices (camera and staging, any style)
Pick one per film and write it in the plan; it decides lenses, angles and cutting.
| Voice | Promptable words |
|---|---|
| Spielberg | push-ins on faces discovering something, oners that travel, light through haze, the reveal from a low angle |
| Wes Anderson | symmetry, centred subjects, flat planes, whip pans between set-ups, deadpan held faces |
| Kurosawa | weather in every shot, wide lenses with depth, movement in the foreground, cuts on action |
| Fincher | locked-off precise frames, slow controlled moves, cold palette, insert shots of hands and objects |
| Anime sakuga | held poses, then a burst of fast motion; impact frames; speed lines; dramatic low angles |
| Pixar | clear silhouettes, eye-level warmth, the reaction shot as the joke, a slow push at the emotional turn |
| Wong Kar-wai | step-printed motion blur, neon and saturated colour, close framing, voiceover over the picture |

Comedy = wide lens, symmetry, hard cuts, a held pause. Tension = longer lenses, tighter each cut.
Warmth = eye level, two-shots, slower cuts. Power shift = swap the low and high angles at the turn.
