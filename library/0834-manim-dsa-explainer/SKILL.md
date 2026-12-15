---
name: manim-dsa-explainer
version: 1.0.0
description: Consolidated skill for building narrative-driven Manim explainer videos for DSA/algorithm content -- covers both single-path walkthroughs (one algorithm, no brute-force baseline) and brute-vs-optimized comparisons, plus a technique-selection grammar, camera/angle presets, and a mandatory "verified by test" beat so every rendered video is traceable to a passing unit test. Supersedes manim-dsa-storytelling + manim-dsa-single-path as the single entry point for DSA video work; still layers on top of manim-explainer-animations, which owns the base mobject/animation API surface.
---

# Manim DSA Explainer (single-path + comparison, unified)

## Relationship to the other skill

Read `manim-explainer-animations/SKILL.md` and its `references/` first -- it owns
the mobject/animation API surface (mobjects, animations, camera, plotting, text,
advanced techniques). This skill owns the **narrative shape** for DSA content
specifically: which of the two formats to use, the 3D-solid vocabulary, the
technique-selection grammar, camera/angle presets, and the mandatory
verified-by-test closing beat.

## Step 0 -- pick the format

- **Comparison (5 acts)**: use when a genuine brute-force baseline exists AND
  the complexity gap is real and instructive (e.g. two-sum brute O(n^2) vs
  hash-set O(n), LIS O(n^2) vs O(n log n)).
- **Single-path (4 acts)**: use for everything else -- sorts, traversals,
  searches, tree/graph operations, single-pass or single-table DP, data
  structure mechanics, bit tricks. This is the default; most of a DSA catalog
  has no real brute/optimized pair, so don't force one.

Both formats close with the same **Act 6: verified by test** (below) -- that
part is not optional and does not vary by format.

## Comparison format -- 5 acts (~45-90s)

1. Cold open -- state the problem as a shape in 3D space, no numbers yet.
2. Brute force -- animate an exhaustive particle sweep (nested loops felt as
   many particle-trips, not a caption saying "O(n^2)").
3. The insight -- one beat naming the single fact the optimized version
   exploits. Give it a full breath.
4. Optimized -- same 3D space, same camera/axes as act 1, short direct path.
5. Payoff -- 2D complexity graph, both curves plotted from the true Big-O
   (Axes.plot, not eyeballed shapes), optimized curve visibly separating.

## Single-path format -- 4 acts (~30-50s)

1. Cold open -- build the data structure/space with the matching solid before
   any code appears.
2. The walkthrough -- real source in a `Code` mobject with a synced
   `SurroundingRectangle` highlight tracking the active line, while a
   particle/marker performs the algorithm in the 3D structure. Largest act.
3. The key property -- why this approach works (loop invariant, structural
   guarantee, base case). Real breath (Write + wait), not skipped just
   because there's no brute-force to contrast against.
4. Payoff -- final state held (sorted array, traced path, returned value).
   Optional fixed-in-frame complexity caption.

## Act 6 -- verified by test (mandatory, both formats)

Every scene must close by showing the actual passing JUnit `@Test` (or
equivalent in the target language) that proves the algorithm animated is
correct -- not a paraphrase, the real `@Test` method body, pulled from the
project's own test file. Use `test_panel()` from the shared style module
(3 lines to call: label + `Code` block + a green check with the expected
result). This exists specifically because it was implemented once, in a
`dsa_style.py` helper, then only used in 3 of 83 scenes in an early batch and
silently dropped for the rest even though the helper stayed available and
imported -- treat "no test_panel call" as a rendering bug, same severity as a
missing highlight sync, not an optional polish pass.

Rules:
- Pull the sample input/output directly from the test file, never invent
  values -- if the walkthrough already used a specific input in act 1/2 (the
  single-path case) it must be the *same* input the test asserts on, so the
  video and the test are visibly the same claim.
- If no test exists yet for the algorithm being animated, do not skip the
  act -- write the missing test first (in the target project's real test
  file, following its existing conventions), confirm it passes, then animate
  it. A video for untested code is not "done."
- Keep this act short (label + code + check, ~1.5-2s hold) -- it is a
  provenance stamp, not a second walkthrough.

## 3D solid vocabulary (data-structure metaphors)

Pick the solid for what it visually implies, not for novelty -- an inconsistent
solid across beats reads as decoration, not explanation. Keep the same solid
for the whole video once chosen.

| Solid | Use for |
|---|---|
| Cube/Prism row along an Axes x-axis | Arrays, sequences, in-place sorts |
| Torus / torus knot | Cyclic structures -- circular buffers, graphs with cycles |
| Sphere cluster in 3D axes | Unordered sets / hash sets (the "seen" set) |
| Cone/pyramid stack, tree layout | Trees, heaps, recursion depth |
| Surface/mesh grid over a 2D domain | DP tables, 2D grid problems |
| Dot/Sphere nodes + Line/Arrow edges | Graphs (BFS/DFS/Dijkstra/MST/bipartite) |
| Cylinder (queue) | FIFO queues / hash buckets |
| Ring (torus + seated dots) | Circular queues, cycle-in-list, ring buffers |
| Cone pointer | Cursor marker -- current index, top-of-stack, current node |
| Min-heap tree (cones, root at top) | Heap-specific structures |
| Split wedge (triangular prism) | Divide & conquer cut point (merge-sort mid,
  quickselect partition, binary-search elimination) |
| Prism grid (flat rectangular-prism grid) | 2D DP tables (edit distance,
  knapsack, LCS) |

## Technique-selection grammar

Choose the Manim technique by the explanatory job, not habit:

| Job | Technique |
|---|---|
| Algebraic manipulation | `TransformMatchingTex` |
| Shape morph, same parts | `TransformMatchingShapes` |
| Same idea, two representations | `TransformFromCopy` |
| Curve produced by motion | `TracedPath` |
| Function plot | `axes.plot` / `plot_parametric_curve` |
| Naming or grouping | `Brace` + label |
| Focus on a term | `SurroundingRectangle` |
| Cancellation | strikethrough `Line`, never deletion |
| Labels/arrows that follow a moving object | `add_updater` |
| Dynamic graph that rebuilds | `always_redraw` + `ValueTracker` |
| 4+ elements moving together | `lag_ratio` cascade |
| Strict sequence in one beat | `Succession` |
| One shape becoming another (no shared parts) | `Homotopy` |
| Code line tracking during execution | `Code` mobject + synced
  `SurroundingRectangle`, see Act 6 rules above |

## Camera and angle grammar

- 3D framing: `phi` about 65-75deg, `theta` about -45 to -60deg.
- Ambient orbit about 0.12 rad/s if used at all; stop the orbit before the
  payoff/verified-by-test beats -- both need to be read as still frames.
- 2D zoom in = focus on one idea, zoom out = restore context.
- Rotations/phases use `rate_func=linear`; arrivals use ease-out cubic;
  emphasis uses `there_and_back`.
- HUD text (titles, act labels, the verified-by-test panel) must go through
  `add_fixed_in_frame_mobjects()` BEFORE positioning (`to_edge`/`to_corner`),
  or it renders lying flat on the xy-plane once the camera tilts. Text
  spatially anchored to a 3D object instead gets rotated out of-plane
  (`label.rotate(90 * DEGREES, axis=RIGHT)`), not fixed in frame. Verify this
  on a real render, not by reading the code -- render `-pql`, then
  `ffmpeg -ss 00:00:0X -update 1 -frames:v 1 out.png` on a mid-tilt frame and
  eyeball it, before trusting the full render.

## Visual grammar

- Background: near-black (Dark Studio palette from
  `manim-explainer-animations/references/style-guide.md`).
- Primary object: blue. Important result / active particle: one consistent
  accent color, reused every beat it appears. Error/conflict: red.
  Solution/analogy: green. Helper object: grey or dashed.
- One idea per shot. Motion represents meaning -- don't animate a swap that
  didn't happen in the real code.
- Preserve object identity: transform, don't fade-swap, when the underlying
  data is the same object across a beat.
- Don't animate more than ~3 independent motions at once; stagger the rest
  with `lag_ratio`.

## Workflow

1. Read the real source and its real test file -- never invent behavior or
   sample values; pull both from the repo (see Act 6 rules if a test is
   missing).
2. Pick format (Step 0), then pick one solid from the vocabulary table for
   the whole video.
3. Storyboard the acts as comments before writing any `self.play()` calls.
4. Build the code panel(s) with the real, verbatim source -- one panel for
   single-path, two (swapped, not `Transform`ed into each other) for
   comparison.
5. Syntax-check first: `python3 -c "import ast; ast.parse(open('X.py').read())"`
   -- cheap, catches typos before a slow render.
6. Render `-pql` (480p15) first, check pacing, camera, and the flat-text
   pitfall; then `-pqh` for final export.
7. Confirm any complexity-graph beat reflects the real Big-O -- plot the true
   functions, don't eyeball curve shapes.
8. Verify exit code 0 and that the output `.mp4` actually exists on disk
   (not just `partial_movie_files/`) before marking a scene done or reporting
   progress -- re-verify from disk, not from memory of a prior turn.

## QA checklist (run before calling a scene finished)

- Does the animation reveal the core insight / key property?
- Are objects transformed instead of arbitrarily replaced?
- Is the code shown real and verbatim, with the highlight synced to the
  line actually executing?
- Is the screen uncluttered, and are colors meaningful (not decorative)?
- Is the pacing comfortable -- not racing through the largest act, not
  padding a trivial one-liner into a full 4-act video?
- Are labels readable and, under a tilted 3D camera, upright (not lying on
  the floor)?
- **Does the scene end with Act 6 -- a real, passing `@Test` shown on
  screen for the exact input animated?** If not, the scene is not finished,
  regardless of everything else on this checklist.
- Does the scene work without narration/sound?

## Common pitfalls

- Forcing a fake "brute force" comparison when there's no instructive worse
  baseline -- use the single-path format instead.
- Padding a trivial algorithm (bit tricks, one-line GCD) into a full video --
  compress the walkthrough act, spend the time on the key-property beat.
- Graphs without a stable layout -- fix node positions once, don't let them
  jump between acts.
- Losing the metaphor -- if a torus was "the graph" in act 1, it must still
  be recognizably the same torus at the payoff; re-derive positions from the
  same data, don't rebuild from scratch with new coordinates.
- **Dropping Act 6.** This happened for 80 of 83 scenes in the source
  project despite the helper (`test_panel`) already existing and being
  imported -- the fix isn't a new helper, it's calling the one that's already
  there, every time.
