# Story, pacing, captions, camera

Everything here came from real reviews of real demo films: what made people keep watching,
and what a frame-by-frame critique flagged as unreadable, slow, or off-brand.

## Contents
1. Shape of the film
2. Choosing what to show
3. Pacing rules
4. Captions
5. Camera
6. Cursor and clicks
7. Transitions
8. Hook and end card
9. Brand fidelity
10. Colour and pace are separate dials
11. The premium finish (why Apple's films look expensive)
12. The expressive finish (go nuts, on purpose)

## 1. Shape of the film

20–30 s for X / LinkedIn autoplay. Past ~32 s, cut a scene rather than speed everything up.

| Beat | Length | What it does |
|---|---|---|
| Hook | 2–2.5 s | One bold line (≤6 words) with one highlighted word, on the void (premium) or the brand's darkest ground (§10–11). Text on screen within 0.2 s. Illustrations only in the lively finish. |
| 3–5 product scenes | 3–6 s each | One journey or effect each. Real footage in the framed window on a brand gradient. One or two captions each. |
| End card | 3–4 s | Logo lands, tagline with one highlighted word, a small line (URL, "live now", or "Built with …"). Illustrations orbit in. |

The film follows a story spine. "Same dreams. Now they move." → show the moves → "Motion with
meaning." works because the hook asks a question the scenes answer and the end card names it.

## 2. Choosing what to show

- Make a list of every journey/effect, then rank by: how visual it is, how different it is from
  competitors, and how fast it reads. Lead with the most surprising one; keep the
  differentiating moment for the middle and give it the most time.
- One idea per scene. If a scene needs two captions to explain, it's probably two scenes or one
  idea too many.
- Show cause and effect in one frame at least once: the click and the result together (a wide-ish
  shot at ~1.25×), then push in.
- Use the product's real copy and states. Never invent UI labels, statuses or tickers the product
  doesn't have — reviewers spot them, and they misrepresent the product.
- Seed realistic, plentiful data: enough rows to scroll, varied content, real-sounding text. No
  lorem ipsum, no "Test 1". Several takes may need different seed states.

## 3. Pacing rules

- The product is on screen by ~2.5 s and the first real interaction lands by ~7 s at the latest.
  Three title cards in a row before any product is the classic drop-off.
- The user's own feedback on an earlier film: "slow it a tad down, emphasise the key interaction
  more." Snappy means no dead air between beats, not rushed motion. Keep take speed 1.0–1.25×;
  past ~1.3× the UI's own animation looks wrong.
- Let each payoff land: hold ≥0.8–1.2 s on a result before moving the camera or cutting.
- Every scene ends on the result settling, not mid-motion, before the wipe.
- Don't let the final interaction in a take run into a half-finished state (e.g. a page mid-entrance
  under the last wipe) — trim the take or cut sooner.

## 4. Captions

**Quiet by default.** The user does not want loud captions: no black/dark pill, no big shadowed
slab, no bouncing mascot, no pop sound per caption. Captions should be readable and then get out
of the way. Premium (§11): plain light type on the void, in the brand's face, with the key word
turning the accent colour; no chip, no underline. Lively, the template does this:

- They sit in the gradient band *under* the product window (centre y ≈ 1008 of 1080), so they never
  cover the UI. (A bottom-centre caption over the UI covered axis labels, rows and values in every
  review.)
- A soft frosted-light chip (white ~72% + backdrop blur, hairline edge, faint shadow), dark ink text
  at weight 500, ~40 px. `style: 'plain'` drops the chip when the background is calm.
- The key word gets a thin underline in the product's accent that draws in, not a highlighter block.
- In: 0.32 s fade + 12 px rise + blur clearing. Out: 0.22 s fade. No springs, no scale.

Writing:
- ≤6 words. One `<mk>` word: the verb or the payoff ("Titles <mk>rise</mk> into place.").
- Describe what the viewer is seeing, in plain words. Not feature names ("explore any range") —
  outcomes ("Any day, against the S&P").
- Consistent punctuation across all captions (all end with a full stop, or none do). Curly quotes
  and apostrophes (’) to match the product.
- The product's name is spelled the way the product spells it.

Timing:
- Hold ≥2.2 s for ≤4 words, ≥2.8 s for 5–6 words, at full opacity.
- Start ≥0.4 s after a wipe; end ≥0.1 s before the next wipe. Leave 0.2 s between captions.
- `lint()` (printed by stills.mjs and render.mjs) checks all of the above.

## 5. Camera

Keys are `[takeSec, scale, focusX, focusY]`, eased in-out, clamped to the window's edges.

**Cropping (user feedback: "the cropping is quite improper").** Every crop is a frame around a
whole subject, never an arbitrary window:
- Measure, don't guess: in the take, `await a.frame('subject', sel1, sel2, …)` records the union box
  of everything the viewer must see: the control pressed, the readout, *and* where the result lands.
  Fit to it: `TL.frameOn(spot)` → `[zoom, fx, fy]` for the camera, or a tile `spot` in a custom
  compositor (contain-fit + 5–8% pad).
- No frame edge may cut through text, a row of controls, a component's outline or the moving payoff.
  If the tile/zoom can't hold the subject, widen the subject to the next whole component (the whole
  deck, not half of it) or change the tile's shape: portrait for vertical motion, wide for rows.
- Match the tile's aspect to the subject's; don't let a wide tile pad a tall subject with half-cut UI.
- A subject must sit fully inside the capture frame. If zooming the app for a detail take, solve the
  transform origin so the subject is centred and inside 0–1 with a margin; recapture if it isn't.
- Check on the stills sheet at full size: any edge touching text is a fail.

- UI at 1× is unreadable on a phone. Push in to 1.3–1.7× for anything the viewer must read.
- Go wide (1×) at most once or twice in the film: for a layout reveal or a cause-and-effect beat.
  Don't oscillate in and out — 9 camera moves in 13 s read as nervous.
- One move per beat. Pan at a constant zoom between two points of interest rather than out-and-in.
- Arrive *before* the action: the camera should settle ~0.4–0.6 s before the click, then hold.
  `aim(take, sec)` in timeline.js returns the cursor's position at a moment, for focus keys.
- Don't crop the subject: keep the whole highlighted row/number in frame, including its label.
- Capture at deviceScaleFactor 2 for zooms up to ~1.7×; past that, capture at 3 or the UI text goes
  soft next to the crisp captions (lint warns).
- A page-load scene: start pushed in on the headline (~1.4× at the top-left where the greeting is),
  then pull back to 1× as the rest of the page deals in. Hide the cursor (`noCursor: true`).

## 6. Cursor and clicks

- The screencast has no OS cursor; the compositor draws an SVG cursor from the take's cursor log,
  counter-scaled so it stays the same size whatever the zoom, plus a ripple in the brand marker
  colour on each press.
- Aim clicks at an icon, chevron or the edge of a control (`a.to(target, ms, dx, dy)` with dx ≈ 0.2
  or 0.85), so the cursor doesn't sit on the words being clicked.
- Glide with an ease-in-out over 300–650 ms; wait 120–250 ms before pressing so the eye catches up.
- Match the cursor to the brand (fill/stroke in brand.js); don't make it a glossy third logo.

## 7. Transitions

- **Premium (default): `glide`.** The cut you barely see. On the void, the next shot pushes the last
  one across (0.5 s, eased, motion-blurred), so it reads as one camera move. Onto a different ground
  (the paper end card) the window slides out and the ground fades up. It's silent: the music carries it.
  `glideDir` turns it (`left` default, `right`, `up`, `down`); keep one direction for the whole film.
- Lively: brand-coloured circular wipes (three concentric rings in brand colours, 60 ms apart, 0.36 s each)
  between scenes, opening from near where the next action happens (`wipeFrom`).
- Avoid crossfades between UI scenes: they double-expose text on text and muddy the colours.
- The incoming product window rises in on a spring under the wipe; the background drifts slowly.

## 8. Hook and end card

- Hook: words spring up one by one (~0.18 s apart), the highlighter sweeps under the key word, a
  short muted sub-line follows. Exit with a blur dissolve, or for brands about memory, echoes or
  colour, `hookExit: 'ghost'` (the headline splits into brand-coloured echoes).
- If the product has a number or result that is the story ("−$9,674 today"), lead with that.
- End card: logo (the real asset) springs and wipes in, tagline with one highlight, a small line.
  For a launch, the small line is a call to action ("Live now · product.com"). For a build log or
  challenge post, "Built with …" works.
- End card is the brand mark alone at the last frame — no extra glyphs stacked on the wordmark.

## 9. Brand fidelity

- Pull every value from the product's source: colours, fonts and weights, radii, shadows, accent.
  Don't approximate a brand element in the film — reviewers compare it to the real UI frame by frame.
- Use the product's own illustrations/mascots for personality (hook, end card, optional caption
  sprite). Don't draw new ones in a different style.
- Gradient backgrounds come from the brand's own gradient. Add grain to stop banding in the encode.
- Neutral blacks and paper colours match the app's, not a generic #000 / navy.
- Only use weights the product uses. Light (300) text on gradients fails contrast.

## 10. Colour and pace are separate dials

From a side-by-side review of two cuts of the same film (Chessplain, Dec 2026). The user's verdict:
the **intense cut had the better colour**, and the **calm cut had the better pacing**. Treat them as
independent choices. A request for "more intense / dramatic" changes colour, type and sound. It does
not change the edit.

**Colour (what the intense cut got right)**
- Premium (§11) refines this: the "deep middle" is the void (the app's own near-black, a breath of
  the brand's hue), not a busy gradient, so the colour lives on the UI. The bright flash moves to a
  card, or to a dark-UI beat, never behind a light window.
- Put the hook on the brand's darkest ground (a night/ink background from the brand kit) with light
  type (`ink: paper`) and the accent as the highlighter. Lime on near-black pops far harder than on cream.
- Use a colour script, not a cycle: dark grounds (night → the brand's deep gradient) build through
  the middle. Then one **bright brand flash** (e.g. the lime gradient) marks the reward beat, and the
  end card returns to paper as the release. Light → dark → bright → paper reads as a story arc.
- Echo/ghost hook exits glow on dark (`screen` blend) and look flat on paper (`multiply`).
- Wipes in deep brand colours plus one accent ring. Avoid pastel-on-pastel.
- The product window stays true-colour. Never grade or tint the UI to "match" a dark film.

**Pace (what the calm cut got right)**
- About 120–126 BPM, with scenes of 3.3–6 s and the differentiator the longest (~5.5–6 s), total ~23 s.
  Cuts on the beat, but not on every beat.
- Keep the differentiator **one continuous shot**. Splitting it into two hard-cut shots for drama
  breaks the cause → effect the viewer needs, and reads as rushed. To tighten a long payoff, use a
  time remap (`remap`: fast through still holds, ≤1.15× through motion) instead of a cut.
- Push-ins ease over ~0.6 s and arrive before the moment. Fast 0.3 s "punches" on every scene read as
  nervous. Use at most one punch in the film, on the single most dramatic payoff.
- Hard, very short wipes (≤0.15 s) only between beats of the same idea. Between ideas, use ~0.26–0.36 s.
- Intensity on a calm edit comes from: a darker key or mode, a deeper sub, kick/hat density (which can
  lift only on the differentiator), lower-pitched impact cues, and the colour script above.

## 11. The premium finish (why Apple's films look expensive)

From a breakdown of Apple's product films by a studio that makes fintech product videos (Sep 2026).
Restraint is the expensive look: they show less and control everything. This is the default
`finish: 'premium'`. `finish: 'lively'` keeps the older brand-gradient look for products whose
personality needs it (kids, community, playful consumer apps), and only when the user wants it.
In maxx the user chooses between this and `expressive` (§12), the same control turned all the way up.

**1. Composition: one shot, one idea.**
- Each scene shows one thing happening, with room around it. Don't add flashy backgrounds, glow or a
  second effect in the same frame. The emptiness is what reads as expensive.
- One caption per shot (lint warns on two), one camera move, and no orbiting or bobbing sprites.
  The end card is the logo, one line and a URL.
- Maxx toolkit: one effect per frame at most. A LYGIA ground stays near-still and void-dark. A vhs
  look goes only where the user asks for one.

**2. Typography: the brand's face, the same rules everywhere.**
- One family, the product's own (`font.src` from its files), on the hook, the captions and the end card. Use at most
  two weights. Lint warns when the font silently falls back to a system face.
- Same sizes per role across the film: hook, caption, tagline and small line never change between scenes.

**3. Colour: one loud thing, quiet everything else.**
- The ground is a void: the app's own near-black (`BRAND.void`), or its paper for the end card. Never
  `#000`, never a brand gradient behind a light window. All the colour lives on the product's UI.
- Contrast does the work: light type on the void, the accent on one word (`emphasis: 'color'`), a
  1px rim on the window so a dark UI still separates (`window.edge`).
- Never bright on bright. The one flash of brand colour (backgrounds[1]) goes on a card, or behind a
  dark UI, once per film, then the film snaps back to the void. Lint warns when there's more than one loud
  ground, or a loud ground behind a light window.

**4. Transitions: the edit disappears.**
- `glide` (§7) between every scene. No rings, no diagonals, no hard jumps. The camera's own push-ins
  are the only other motion.

**5. Sound: music locked to the cut, effects almost absent.**
- Every cut lands on the score's beat. init.mjs snaps generated cuts to the beat (the cut into the `lift`
  scene to a downbeat), and lint prints any cut more than 3 frames off.
- Sparse effects (`sound.sfx: 'sparse'`): no hook pops, no whooshes, no sprite pops. Presses are a soft
  tap, and there are ≤3 cues, only the hits that matter (the payoff, the reveal). The logo gets one soft hit.
  Never louder than the music, never fighting the picture.

## 12. The expressive finish (go nuts, on purpose)

Maxx's other answer to "how should this feel?", chosen by the user (maxx.md M0). Premium wins by taking
things away. Expressive wins by adding them, with the same control: every library in the toolkit is in
play, the brand's colour goes at full strength, and the transitions and sound are allowed to perform.
Fits: a loud launch, a playful consumer, creator, gaming or community product, a feed where the film has to
stop a scroll, or any time the user says bold, loud, hype, maximal or "go nuts". The archetype still sets
the music and the motion; the finish sets how much is on screen.

**What `finish: 'expressive'` changes (engine defaults, all overridable)**
- Hook on the deepest brand ground (`backgrounds[0]`: the app's near-black pulled toward the accent),
  light type (`voidInk`), the accent highlighter at full strength with the word knocked out to dark
  (`markInk`), and echoes in the brand colours glowing as it leaves (`hookExit: 'ghost'`).
- Loud grounds: the brand's own gradients at full strength behind the scenes. The loudest (`[1]`) goes
  on the differentiator; the first scene stays deep, coming out of the hook.
- The archetype's wipes in deep brand colours with an accent ring, full Foley (a pop per hook word, a
  whoosh into every wipe, sprite pops, an end-card boing), sprites orbiting the end card, and ≤6 cues.
- The toolkit's budgets open up (toolkit.md): up to three high-energy shot cards, moving LYGIA grounds
  and post frags, two vhs looks, and recorded sounds for every role.

**Loud, with a plan (what keeps it from being a mess)**
1. **An energy curve, not a wall.** Loud reads only against something quieter. The hook hits, the
   first scene steps down a notch, the film climbs, and the differentiator is the peak: the loudest
   ground, the high-energy card, the signature sound and the music's lift all land together. Then the
   end card releases onto paper. If every beat is at 10, none of them is.
2. **One star per beat.** Several things can share a frame, but one leads and the rest support it (a
   crash zoom leads, and a light sweep and a whoosh back it up). Two moves fighting for the eye read as
   mush, not energy.
3. **The product is still the hero.** Loud grounds, looks and frags sit around the window, never on
   the UI: a post pass over a clip scene stays at mix ≤0.5, the UI is never graded or tinted, the payoff
   reads at 720p, and titles keep ≥3:1 on their ground (lint).
4. **More of the brand, not a different brand.** The brand's own gradients, colours, font,
   illustrations and mascots. LYGIA grounds are coloured from the brand (`// colors:`), and a vhs look is
   chosen because the brand has that grain. If a logo swap would make the film fit another product, it
   has gone generic, however loud it is.
5. **Every hit on the beat.** More cuts and hits make timing errors louder. Every cut, cue, punch and
   look boundary sits on the score's grid (`beats check`). Loud and off the beat reads as cheap.
6. **The same pacing rules** (§3, §10). A punch or a whip is fast; the scene isn't. The differentiator
   stays one continuous shot. Going nuts changes colour, motion, type and sound, not the scene lengths,
   unless the user asks for a faster cut.

**Premium and expressive, side by side**

| | Premium (§11) | Expressive |
|---|---|---|
| Composition | one idea per shot, room to breathe | one star per beat, supporting layers allowed |
| Typography | the brand's face, quiet, the key word in the accent | the brand's face, performing: highlighter, echoes, sprites; the same size per role |
| Colour | the void, one flash | the brand's gradients at full strength on an energy curve, never over the UI |
| Transitions | invisible glides | the archetype's wipes; a whip or crash zoom on the differentiator; all on the beat |
| Sound | sparse, ≤3 cues, no whooshes | full Foley, ≤6 cues, recorded sounds in any role; never louder than the music's peak |
| Toolkit | the engine first; a row only where it lacks something | every library planned in, each row saying what it adds; one dropped only with a reason |
