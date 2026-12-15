# Transitions

A cut is a hit. Every scene change in a build is punctuated, and the transition belongs to the INCOMING scene: it
covers or pushes out the old scene, then shows its own. Set one with `"in"` on the scene; leave it out and the build
picks from the look and the story.

## The catalogue

| `in` | what happens | timing | use it for |
|---|---|---|---|
| `cut` | a hard cut on the downbeat; the new scene punches in (1.07 to 1 over 0.4s) | 0 frames | lists, beat cuts, anything on the music |
| `whip` | the old scene flies off (0.24s power3.in), the new one flies in (0.4s expo.out from 0.2s before the downbeat); a directional smear from the real speed | lands on the beat | between two type moments; the default glue |
| `whip-left`, `whip-right`, `whip-up`, `whip-down` | the same, in a set direction (`whip` is up on 9:16, left on 16:9: up reads as a thumb swipe on a phone) | | |
| `push` | the old scene and the new one move up together, 0.6s expo.inOut centred on the downbeat, vertical smear | | a calm section change, the lockup |
| `flash` | a hard cut with a white flash (0.5 to 0 over 0.3s) and a camera shake | | an impact, a title |
| `iris` | a dot pops, then a soft-edged circle floods the frame (0.3s power3.in, pale fringe), then a hole opens from the centre onto the new scene (0.28s) | covered on the downbeat | the turn (problem to answer); into a colour world |
| `truchet` | quarter-circle tiles grow in rings from the centre, flip in a wave, then clear to dots as the new scene rises through | covered on the downbeat, clear by +0.44s | into the product, a "system" beat |
| `dive` | only after a `whip-word` with a dot: the camera dives into the full stop until its colour fills the frame, then a hole opens onto the new scene | the flood lands on the downbeat | the big one: into the CTA or the lockup |
| `morph` | only after a `morph`: the last shape grows past the frame, its colour floods, a hole opens | | a "one thing becomes another" hand-off |

After a `burst` the next scene pops out of the collapsing dot (an iris from the centre). After a `headline` with
`strike`, the look's turn transition grows from the X's centre.

## What the build picks when you leave it out

1. After a `whip-word` with a dot: `dive`. After a `burst`: the pop iris. After a `morph`: `morph`.
2. After a problem `headline` with `strike`: the look's `turn` (iris in most looks, a flash in Mono Swiss).
3. Into `beat-cuts`: the look's `list` transition (a cut). Into the first `screen`: the look's `section` (truchet,
   iris or whip). Into the `lockup`: the look's `end`.
4. Anything else: the look's `cycle`, in turn (Poster Bold: whip, cut, whip, flash).

## The handoff rules (built in, worth knowing when you customise)

- **One owner.** The incoming scene's clip starts early (the pre-roll: 0.2s for a whip, 0.37s for an iris, 0.42s for
  a truchet) and owns the cover; the outgoing scene adds no exit of its own under a whip or a push.
- **Nothing sits on an empty frame.** A scene arriving under a cover is hidden until the cover has shut, then
  revealed by the cover's hole; content on a cut is already moving on the downbeat.
- **Covers are hidden once open** (a finished canvas still counts as covering text for `hyperframes check`).
- **The cover colour** differs from the scene it covers and, where it can, from the one it reveals (the accent first,
  then the text colour, then the problem colour). A truchet's arcs flash a colour that reads on its cells.
- **The root background** follows the incoming scene, so no frame shows a gap of the page colour mid-whip.
- **Sound on every one**: a whoosh 0.26s before a whip, a swell before a push, an impact on a cut or an iris, a
  glitch under a truchet, a boom under a dive.

## Rhythm

Vary them: the same transition three times in a row stops being a hit. Spend the big ones (iris, truchet, dive) at
the turns: the answer, the product, the CTA. Whips, cuts and pushes carry the rest.
