# Creative direction (decide before colours)

A film is generic when only the colours change. Choose a personality first; it sets the music and
the motion, then brand.js supplies the paint. Write it as one line, *"Personality: X. Because: Y.
Not: Z."*, at the top of DIRECTION.md (maxx) or in your reply (normal).

## 1. Read the product's personality
From its copy, UI density, radii, type, illustration and audience, place it on three axes:
- **Energy**: calm ↔ driven
- **Warmth**: cool/technical ↔ human/friendly
- **Formality**: serious ↔ playful

State the answer in plain words, plus one thing the film must NOT feel like (the usual SaaS promo,
say). That "not" is what stops the generic default.

## 2. Pick an archetype (`BRAND.direction.archetype`)
| Archetype | Fits | Sound | Motion |
|---|---|---|---|
| `playful` | consumer, creative, community | bright major-7ths, plucks, 108–120 bpm | springy hook, circle wipes, centred |
| `precise` | fintech, dev tools, B2B, data | dorian, sparse plucks, soft half-time kick, ~100 bpm | firm no-overshoot hook, slide wipes, left-aligned, still bg |
| `bold` | launches, sports, commerce | mixolydian, four-on-floor, 16th hats, ~125 bpm | fast stiff springs, diagonal wipes |
| `calm` | wellness, editorial, reading | lydian pads, slow sparse notes, ~72 bpm | blur-in hook, slow drop wipes, round chip |
| `noir` | AI, security, gaming, infra | phrygian, deep sub, swung 16ths, ~92 bpm | firm hook, slide wipes, left-aligned, sharp chip |

None fits? Start from the nearest and override single fields. Set `seed` to something unique to
the product (its name): it varies key, tempo, chord progression and arpeggio pattern, so two
products on the same archetype still sound different. Overrides live in `direction.music` and
`direction.motion`; the full field list is at the top of `scripts/direction.js`.

## 3. Make the rest follow
- **Hook**: write the line in the product's own voice (dry, warm, urgent). Left-aligned archetypes
  suit a statement; centred suits a question. Lead with the product's number or result if it has one.
- **Scene order and pacing**: calm films hold longer (4–6 s scenes, slow camera); bold films cut
  faster (3–4 s) and push in harder. Don't use the same shot rhythm on every product.
- **Camera**: precise/noir favour deliberate slow pushes and few moves; bold favours a decisive
  punch-in on the press.
- **Captions**: wording matches the voice. Corner radius already follows the archetype.
- **Backgrounds**: premium uses the void, with the brand gradient as the one flash. Lively uses the
  brand's own gradients or textures; `bg: 'still'` for serious products. Expressive uses a deep brand
  ground for the hook and first scene, then the brand's gradients (or living LYGIA grounds) at full
  strength, the loudest on the differentiator.
- **Sound cues** in timeline.js: choose kinds that suit it (`ticks` for precise, `boing` for playful,
  `ding` for calm). Premium allows ≤3 cues, only on the hits that matter; expressive ≤6.

## 3a. Finish (`direction.finish`)
The finish sets how much is on screen; the archetype still sets the music, springs, pace and alignment,
so every finish still sounds and moves like its product.
- `premium`, the default for every archetype (storytelling.md §11): the void ground, colour on the UI
  and one accent word, glide cuts, sparse sound. Maxx's "Apple-style minimal".
- `expressive`, maxx when the user chooses "fully expressive" (§12): a dark brand hook with echoes, the
  brand's gradients at full strength on an energy curve, the archetype's wipes, full sound, and the
  whole toolkit. The user picks it, not the archetype (maxx.md M0): a precise product can still go loud.
- `lively`, normal mode only: the archetype's wipes, brand gradients, highlighter and full Foley. Choose
  it when restraint would read cold for this product (kids, community, a party app) or the user asks.

## 3b. Colour vs pace
Pick the colour intensity and the pacing **separately** (storytelling.md §10). The proven default
combines a dark, brand-ground colour script (dark hook, deep middle, one bright flash, paper end card)
with a measured edit (~120–126 BPM, 3–6 s scenes, one continuous differentiator shot). When the user
asks for "more intense", change the ground, type colour, mode, sub and kick/hat density. Keep the
scene lengths unless they ask for a faster cut by name.

## 4. Check
Before rendering, ask: if I swapped the logo and colours with another product I've made, would this
film still work unchanged? If yes, the direction isn't doing its job. Change the archetype or push a
field (tempo, wipe, hook style, pacing) until the film could only be this product's.
