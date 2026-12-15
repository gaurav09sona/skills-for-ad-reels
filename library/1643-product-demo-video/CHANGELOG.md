# Changelog

Versions follow semver: MAJOR = breaking changes to the storyboard schema, script interfaces or
film-folder layout; MINOR = new features or rules that change output; PATCH = fixes and wording.

## 1.3.0 (2026-12-08)

- **Expressive finish** (storytelling.md §12): maxx now asks "Apple-style minimal or fully expressive?"
  with the mode question (maxx.md M0), so the Apple guidelines no longer cap a film that should go
  loud. `finish: 'expressive'`:
  - the hook on a deep brand ground (`backgrounds[0]`) with light type and glowing echoes (`hookExit: 'ghost'`);
  - the highlighter at full strength, with the word knocked out to `markInk`;
  - the brand's gradients at full strength, the loudest on the differentiator;
  - the archetype's wipes in deep brand colours, full Foley, sprites on the end card, ≤6 cues;
  - the toolkit opened up: ≤8 shot cards (≤3 high-energy), moving LYGIA grounds and ≤2 post frags,
    ≤2 vhs looks over ≤7 s, and recorded sounds for every role.

  It is still planned: an energy curve that peaks on the differentiator, one star per beat, the UI never
  covered, everything on the beat. The `premium` finish and its budgets are unchanged.
- Budgets follow the finish: post.mjs (vhs looks), `toolkit.mjs sfx take` (sound roles: premium 3,
  lively 4, expressive all) and lint (cues: premium 3, expressive 6) read it from brand.js.
- Lively and expressive get lint floors: titles ≥3:1 on their ground, and the knocked-out word ≥3:1 on
  the highlighter.

## 1.2.0 (2026-12-08)

- **Removed Bencho and Launchscene.** UI sounds are always the built-in synth: `references/sounds.md`,
  SKILL.md step 4b and the Bencho `sfx/sfx.js` override are gone (recorded sounds return below,
  from Lots of Sounds). Maxx references now come from the toolkit instead of the Launchscene MCP.
- **Maxx toolkit** (`references/toolkit.md`, `toolkit/`): video-shotcraft recipe cards replace outside
  references; librosa checks every cut and cue against the beat (`render.mjs --score` + `beats check`);
  LYGIA shader grounds (`'frag:<name>'`) and post frags, gated on a licence answer; one
  vhs-productions look as a post pass (`post.json`); Lots of Sounds CC0 samples replace up to 4 synth
  roles (`sfx/sfx.js`). Planned per beat in DIRECTION.md, with budgets that post.mjs and toolkit.mjs
  enforce, and commits pinned in `toolkit.lock.json`. The toolkit is maxx only.
- **Premium finish** (storytelling.md §11), the new default in both modes, after how Apple's product films
  look expensive. A new `direction.finish` dial (`premium` | `lively`), separate from the archetype:
  - a quiet void ground (`BRAND.void`, the app's own near-black) with the colour on the UI;
  - `<mk>` words in the accent colour (`emphasis: 'color'`);
  - plain light captions and a window rim (`window.edge`);
  - silent `glide` cuts: a motion-blurred push on matching grounds, a fade onto the end card;
  - sparse sound effects (no hook pops or whooshes, soft taps, one logo hit);
  - no orbiting sprites.

  init.mjs snaps generated cuts to the score's beat (the cut into the `lift` scene to a downbeat).
  New lint checks: the brand font has loaded, cuts are on the beat and, in premium, one loud ground, no
  bright on bright, ink contrast, one caption per shot and ≤3 cues. `finish: 'lively'` keeps the
  previous look.
- Fixes: init picks a grey `muted` (it could take the app's white button text), and `--only <file>`
  now regenerates that file as documented. `beats check` skips "heard" lines on silent glide cuts.

## 1.1.0 (2026-12-04)

- Colour and pacing are separate dials (storytelling.md §10); brand grounds, card sprites and time remap.
- Crops are fitted to measured subjects (`a.frame` → `frameOn`); the score is arranged into sections
  (a break, riser and lift on the differentiator).

## 1.0.0 (2026-12-02)

- Bencho UI sounds via the Bencho MCP; always ask normal or maxx; normal/maxx modes, per-product
  direction, scan + init generators.
- 2026-11-29: first version; MIT licence.
