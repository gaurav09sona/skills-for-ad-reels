# Maxx mode

Maxx makes the film curated and art-directed: grounded in the craft of real launch films, every
choice made on purpose, and unmistakably this product's. It runs the normal workflow with these additions. Spend
tokens on judgement (references, direction, review), not on re-reading engine code or re-rendering.

Read once: this file, `toolkit.md`, `direction.md`, `storytelling.md`. `TK=~/.claude/skills/product-demo-video/toolkit/toolkit.mjs`. Read `compositor.md` and `capture.md` only
when you hand-tune those parts.

## M0. The finish: Apple-style minimal or fully expressive (ask with the mode)
Maxx can go two ways, and only the user can choose. Ask once, right after they pick maxx (in the same
multiple-choice prompt when the harness allows two questions), unless their request already says:

> "Apple-style minimal (restraint: a quiet void, colour only on the product, invisible cuts, almost no
> effects) or fully expressive (go nuts: loud brand colour, bold transitions, full sound, every library
> in the toolkit)?"

- **Minimal** → `"finish": "premium"` (storytelling.md §11). The toolkit adds only what the engine lacks.
- **Expressive** → `"finish": "expressive"` (storytelling.md §12). The toolkit is planned in full,
  on an energy curve that peaks on the differentiator.
- Words in the request decide it without asking: "Apple", "minimal", "clean", "premium", "understated"
  → premium; "bold", "loud", "hype", "maximal", "go nuts", "wild", "expressive" → expressive.
- Don't pick for them because of the product's archetype: a precise fintech product can still want a
  loud launch, and a playful app can still want restraint. The archetype keeps setting music and motion.
- Ask once per film. To switch later, change `finish` in storyboard.json and brand.js, run
  `node init.mjs --only brand`, and re-plan the toolkit table (M2).

## M1. Curate references (after the scan, before the storyboard)
References come from **video-shotcraft**'s recipe cards (`toolkit.md`): techniques distilled from
real launch films, with timing and easing you can build. `node $TK setup shotcraft`, then for each
planned beat (hook, each scene, the differentiator, end card) list one category and shortlist a card.
If the user gives reference films of their own, use them too: run `beats grid` on their audio for
tempo and section lengths, and look at key frames of only those films.

**Curate; don't collect.**
- Shortlist from the one-line index first; read in full only the ≤4 cards you will build.
- Choose cards that contrast with each other: one for structure, one for motion, one for emphasis.
  Don't pick three of the same kind. Premium: at most one high-energy card (it goes on the differentiator).
  Expressive: up to three, the strongest on the differentiator, and the other beats a notch below it.
- Take technique and numbers only, never footage, music, copy or brand assets.

## M2. Art direction → `DIRECTION.md` (one page, replaces separate storyboard/reference docs)
1. **Personality**: three words, plus what it must NOT feel like. Cite which reference proves the point.
2. **References**: a table of card (or film) · beat · technique · what we take · what we don't.
3. **Visual language**:
   - Framing per scene (`window` for clarity, `tilt` for a hero reveal, `bleed` for immersion when no
     key UI sits in the bottom 12%).
   - A colour script: which ground behind which scene.
     - Premium (storytelling.md §10–11): the void for the hook (light type) → the void through the
       middle, so the UI carries the colour → one bright brand flash on a card or a dark-UI beat →
       paper end card. Name the one loud thing in each beat; everything else stays quiet.
     - Expressive (§12): the deep brand hook → the first scene deep, a notch down → loud brand grounds
       (or living LYGIA grounds) climbing → the loudest on the differentiator → paper end card. Write the
       energy curve as a row of low / mid / peak per beat, and name the star of each beat.
   - The type of the hook (`style`, alignment, size).
4. **Camera language**: how this film moves. For example, "slow deliberate pushes, one pan to the payoff,
   wide only for the layout reveal". Every scene's camera must follow it.
5. **Rhythm** (set it independently of colour; §10): scene lengths from the cards' durations (frames ÷ 30) or a reference's `beats grid` sections, within storytelling.md
   limits. Include one deliberate change of rhythm: a held beat before the differentiator, or a harder,
   faster wipe (`wipeD`) into it.
6. **Sound**:
   - Archetype plus overrides (`music.bpmFixed` ±8 of a reference's `beats grid` BPM when there is one, `mode`,
     `kick`/`hat` density).
   - A signature cue on the differentiator, plus the other hits. Premium: at most two others (≤3 cues
     in all, no whooshes; the music carries the glides). Expressive: ≤6 cues, full Foley and recorded
     sounds for any role, and the music pushed with the picture (`kick`/`hat` density, a deeper `sub`)
     so the peak is loudest on the differentiator.
7. **Hook options**: two hooks and two scene orders. Pick one of each and give a one-line reason.
8. **Toolkit plan** (`toolkit.md`): one row per library use: beat · the gap it fills (premium) or what it
   adds (expressive) · item · settings · check. Premium: the default is the built-in engine, and a row
   must name what the engine lacks there. Expressive: a row for every library, each one dropped only
   with a one-line reason, within the expressive budgets. Ask the user now about anything with a
   licence choice (LYGIA). Set up only the libraries the plan uses.

## M3. Build from the first draft, then hand-tune
- Write `storyboard.json` with `"mode": "maxx"` (it captures at dpr 3) and the `finish` from M0. Give the differentiator a spare
  alternative take (a second scene id you can swap in).
- `init.mjs` gives a working first draft. Then hand-tune `timeline.js` to the camera language and
  rhythm: camera keys per beat, `off`/`speed`/`len`, per-scene `wipe`/`wipeD`/`bgMotion`/`frame`,
  caption timing to marks, and `CUES` for every product moment in the score's key.
- Use the product's own illustrations as `BRAND.sprites` (the scan lists candidates), placed on the hook and end card.
- Build the toolkit plan, row by row (`toolkit.md`): shotcraft moves in `timeline.js`/`demo.html`,
  LYGIA grounds (`frag:`) and post frags, the vhs look in `post.json`, and recorded sounds with
  `sfx take`. Check each row with `stills.mjs --scene <id>` as you go, not all at the end.
- Custom touches are welcome when the brand calls for them: a brand-shaped wipe, the product's own
  easing, a mascot reaction. Write them as pure functions of `t` in demo.html, and grep for the
  section you need rather than reading the whole file.

## M4. Review like a director
- **Pass 1**: the `stills.mjs stills` full sheet. Run the whole `review-checklist.md`.
- **Pass 2**: per scene (`--scene <id> --n 6`), checked against that beat's card (its timing and pitfalls) or reference frame.
  Ask these questions, and fix whatever reads weaker:
  - Does the payoff land as clearly?
  - Is the camera as decisive?
  - Is the type as confident?
  - Does the cut hit the beat?
  - Premium: is anything in the frame competing with the product? (One loud thing; storytelling.md §11.)
  - Expressive: does the energy curve hold (the differentiator is the peak, not one of many), does each
    beat have one star, and does the UI still read under everything? (§12.)
- **Beat pass** (text only, before the final render): `node render.mjs --score`, then
  `node $TK beats check score.wav timeline.json`. Fix what it prints in `timeline.js` and re-run it until it's clean.
- **Stop** when all passes are clean. Don't loop.

## M5. Hand-over extras
Give `DIRECTION.md` (personality → references → toolkit plan → choices) and, for social, which beats to
reframe for 9:16. Name the recorded sounds chosen (so the user can listen and swap), and point to
`toolkit.lock.json` and the credits (`sfx/credits.json`, the notices in `fx/`).
