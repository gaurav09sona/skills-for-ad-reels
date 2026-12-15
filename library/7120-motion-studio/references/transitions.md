# Transitions

A transition carries an object or an idea across. Choose it by what changes, not by what looks cool.

## Choose by what changes

| What changes | Default transition | Why |
|---|---|---|
| Nothing but time (same place, same subject) | cut on the beat | the eye needs no help |
| The subject, in the same place | shape morph or match cut | one object becomes the next |
| The place, in one world | camera glide (camera.md) | travel shows the relationship |
| The place, between unrelated worlds | whip, cut hidden at peak velocity | speed explains the jump |
| The idea (a turn in the argument) | spring push or mask wipe | a clean break with direction |
| An artifact's next page | page turn | paper subjects only |
| An impact in a church room | light-leak swell | never a white flash in church rooms |

## Energy sets duration

| Energy | Duration | Feel |
|---|---|---|
| Calm (church rooms, scripture) | 0.5-0.8 s | gentle springs, dissolves, light swells |
| Medium (most ads) | 0.3-0.5 s | heavy or default springs, pushes and morphs |
| High (hooks, drops) | 0.15-0.3 s | snappy springs, whips, beat-freeze cuts |

## Rules

1. **One primary transition** for 60-70% of the changes in a piece, plus one or two accents saved for the turns that matter. The primary picks from one family (Families, under the catalogue), and that family is what the ledger and the style guide record. A different transition at every cut reads as a template demo.
2. **The transition is the exit.** Don't animate an element out and then transition: the outgoing scene leaves through the transition itself.
3. **Cuts sit on the grid.** List every hard cut in `timeline.cuts`: motion blur never blends across a cut, and `qa.py sync` checks each one against the beat grid. A whip's cut is the exception: it sits at peak velocity, off the grid, so list its time in `qa.sync.off_grid_ok` as well.
4. **Something carries across.** Every boundary hands a visible element, colour or position to the next beat. If nothing carries, use a cut, not a decorated cut.
5. **Flashes:** three per second at most (WCAG 2.3.1), once a piece, never in church rooms.

## Catalogue

| Transition | Carries | How |
|---|---|---|
| Cut on the beat | rhythm | at `TL.cuts[i]`, on a beat |
| Match cut | a shape, position or colour | both frames composed so the shared shape sits in the same place |
| Shape morph | the object itself | outlines resampled to one point count, progress on heavy (recipe 05) |
| Shared-element travel | a card that becomes the next scene | the element's rect springs to its new rect; a dashed ghost of the start state fades (recipe 17) |
| Mask wipe | direction | `clip-path: inset()` on `P`, left to right |
| Spring push | sequence | outgoing and incoming share one spring (motion-craft.md) |
| Zoom-through | depth: the next scene lives inside this one | `glide` into the target until it fills the frame |
| Whip | speed between two places | snappy travel; velocity smear from `smear(velocity(...))`; the cut sits at peak velocity, off the grid, so list it in cuts and in `qa.sync.off_grid_ok` (recipe 14) |
| Beat-freeze cut | a hit | hold one frame for 2-3 frames on the downbeat, then cut |
| Light-leak swell | warmth, an impact in church rooms | a radial warm gradient ramps in over 0.25 s and decays over about 0.22 s |
| Page turn | an artifact's next page | `rotateY` around the spine on heavy, under `perspective` |

Families: cut (cut on the beat, beat-freeze cut), shape (shape morph, match cut, shared-element travel), push (spring push, mask wipe), light (dissolve, light-leak swell), paper (page turn, scrap covers), camera (zoom-through, whip).

- **Shape morph,** as proven in a 15 s ad:
  1. Resample source and target outlines to the same point count (it used 140).
  2. Match winding by signed area.
  3. Rotate the target's start index to the closest match.
  4. Lerp the points, with progress on heavy, never playful.
- **Mask wipe,** as proven: `inset(-25% R% -25% -5%)` over 0.30-0.34 s on `E.linear`. Stroke draw-on is `strokeDashoffset = len * (1 - P(t, t0, 0.6, E.inOutCubic))`.
- **Whip:** peak velocity comes 0.053 s after release on snappy (0.077 s on default, 0.100 s on heavy). Cut there.

## Don't use

Star or heart irises, tilt-shift, lens flares, hinge or door swings, 3D cube spins, page curls on anything that isn't paper, glitch transitions in church rooms.
