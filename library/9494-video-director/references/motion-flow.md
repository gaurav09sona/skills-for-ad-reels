# Motion flow: how to make cuts disappear

Studied frame by frame from the reference reels. In those videos you almost never see a cut,
because every scene change is the end of a movement that began in the previous scene and finishes
in the next one. The viewer follows the movement and never registers the seam.

## Rule zero: no hard cuts

Every scene boundary is a move. If two shots are in the same world, they are one scene with one
camera path. If they are in different worlds, a transition joins them and the camera on each side
is already moving its way. A film with a single hard cut is not finished.

## The four laws

1. **Momentum carries over.** The outgoing scene is already moving in the direction of the
   transition before it starts. The incoming scene keeps moving in that direction after it ends,
   slowing down. Speed is highest exactly at the seam.
   - Outgoing camera key: `ease: 'inCubic'` (accelerating into the cut).
   - Incoming scene: an `outCubic` push or drift that starts at local time about -0.3.
2. **Blur hides the seam.** At peak speed the picture is smeared. The engine renders this for
   real: it samples the move 14 to 18 times inside one frame and averages them. You do not add
   blur by hand; you get it by making the move fast.
3. **Something survives the cut.** An anchor ties the two worlds together. Pick at least one:
   - the next scene is already visible inside the current one (on a screen, in a frame, in a hole),
   - a caption stays put while the world changes (`film.pin(...)`),
   - a colour, shape or position is shared (a red word becomes the red background).
4. **Short.** 0.35 to 0.65 seconds. Longer feels like an effect; shorter feels like a hard cut.

## The moves in the engine

| Move | Use it when | Code |
|---|---|---|
| **dive** | The next scene can live inside something in this one: a laptop screen, a monitor, a phone, a megaphone mouth, a photo. The strongest move; use it for the main turn of the story. | `film.transition('next', tr.dive())` and give the outgoing scene `portal: env => stage.rectOf(device.screen, env)`. Show the next scene on that screen with `device.show(film.buffer('next', env.T))`. Round openings: `tr.dive({ shape: 'circle', spin: 0.3 })`. |
| **flow / meshWarp / zoomWarp / spin / glide** | The general seamless move, on the GPU. The picture is a rubber sheet that zooms, turns or slides from A into B with mirrored edges, a lens bulge or pinch at peak speed, stretch, wobble and a slight colour split. `meshWarp` is the pinch-and-stretch version. Use it for a change of world that has no screen or object to dive into. | `tr.meshWarp()`, `tr.zoomWarp()`, `tr.spin()`, `tr.glide({ dir: 'left' })`, or your own `tr.flow({ zoom, rot, shift, lens, stretch, liquid, rgb })` |
| **morph** | Subject-to-subject mesh warp. The bright subject of A is pulled into spikes and flares; under the flare the world swaps; the spikes relax into B's subject at the same place in frame. The engine slides and scales the whole frame so the two subjects land on each other. Needs a clear bright subject in both shots (a light, a white object, a logo on dark). The signature move: use it once per film, on the most important change of world. | `tr.morph({ amp: 2.6, hot: 1.0, twist: 0.8 })` with `subject: env => stage.pointOf(obj.position, env, sizeInWorldUnits)` on BOTH scenes |
| **emerge** | Reverse dive: scene A turns out to be on a screen inside scene B and the camera pulls back from it. Scene B needs `portal`. | `tr.emerge()` |
| **pip** | Scene A should stay in the story as an object: it shrinks into a tilted picture-in-picture card over scene B, then is flicked away (`exit: 'drop'`) or stays (`exit: 'hold'`). | `tr.pip({ rect: { x, y, w }, tilt: -5 })` |
| **whip** | Two places side by side or one above the other: sky then desk, wall then table. `dir` is the way the picture travels (`'up'` means the camera tilts down). | `tr.whip({ dir: 'up' })` |
| **slideOff** | The next scene opens on a calm flat colour. The old scene is thrown out and smears away. | `tr.slideOff({ dir: 'left' })` |
| **flash** | A hard verbal punch ("Wrong question."). One beat of pure accent colour. At most twice per film. | `tr.flash({ color: ACCENT })` |
| **no transition** | Inside one world: move the camera instead (tilt from the board down to the desk). A continuous camera move beats any transition. Add `blur: t => (fast ? 8 : 1)` to the scene for motion blur during the fast part. | camera keys only |

The transition window sits around the incoming scene's `start`. `lead` is the share of the window
before that moment (0.62 means most of the move happens before the cut point).

## Planning a cut (do this in the beat sheet, not in code)

For each cut write one line: *"A is moving ___, exits by ___, anchor is ___, B arrives ___."*
Example from the template film: "Desk camera pushes toward the laptop, accelerating. Dive into its
screen. Anchor: the code scene has been running on that screen since frame one. Code scene keeps
pushing in, slowing."

If you cannot fill in the anchor, change one of the two scenes until you can.

A warp into an empty frame dies halfway: the second half of the move needs something to show.
Have an element of scene B (a card, an object, the first word) already arriving at `start - 0.12`
so it rides in on the warp.

Carry a hero through the film. A single bright object that is "the thing travelling" (a light, a
ball, a packet, a logo) gives every transition something to hold: morph it, dive after it, whip
with it. A morph between two shots with no clear subject is just a flash; the first attempt here
failed for exactly that reason until an orb of light was added to both scenes.

Clean beats clever. The cleanest joins are the physical ones: `dive` into something that already
shows the next world, `whip` along a thing that exists in both worlds (a cable, a wall), `emerge`
out of a screen. Use `zoomWarp` with small `lens` (0.5 to 0.8) and `rgb` 0.003 when there is no
physical link. Keep `meshWarp`'s wobble for one deliberate moment at most; it is the least clean.

Vary the moves. Three dives in a row is a tic. A typical 30 second film: one or two dives, two
whips or slide-offs, one flash, and the rest continuous camera moves.

Captions must not fight the move. Give loud captions an `out` time 0.15 to 0.25 s before the
transition window opens, or leave `out` unset so they are carried away with their scene.

## Checking a cut

`node tools/render.mjs --strip <cut time> --span 0.8` renders every frame around it. Read the strip:

- [ ] Is the outgoing scene already moving in the first frames, before the transition starts?
- [ ] Is there a single frame where the picture is sharp and still in the middle? There must not be.
- [ ] Do the most smeared frames sit at the seam, with less blur on each side?
- [ ] Is the anchor visible on both sides?
- [ ] In the first sharp frame of the new scene, is it still drifting the same way?
- [ ] Does any caption pop on or off inside the move?

A failed box means: fix the camera keys or timings, re-run the same strip, read it again.

## Sound for cuts

Every transition object carries a default cue (`whoosh`, `whoosh_in`, `impact`). The whoosh peak
lands on the seam. Put `film.sfx(cut - 1.9, 'riser', 0.3)` before the film's main dive, and leave
half a second of near silence before the final line so its low hit lands.


## Flow DNA (from frame-by-frame study of six "flow edit" reels)

What a flow edit does that an ordinary transition does not. Check a strip against these.

1. **The speed graph is a steep S, never a symmetric ease.** Both shots are almost still at the
   ends of the move and the middle is a spike. The swap takes 1 to 3 frames and sits on the spike.
   Use `ease.flow` (default on every transition now), `ease.snap` for whips, `ease.glide` for
   reveals that are themselves the motion. Because the tails are invisible, flow transitions are
   LONGER than you think: 0.8 to 1.2 s, of which only about a third reads as movement.
   `ease.bezier(x1, y1, x2, y2)` is an After Effects speed graph: raise x1 for more "outgoing
   influence", lower x2 for a longer settle.
2. **Blur follows the graph.** The engine now takes more sub-frames where the curve is steep.
   If a strip shows doubled edges or steps at the spike, raise `density` on that transition.
3. **Part of A becomes B first.** Never the whole frame at once. The light of A blooms into B
   (`tr.light`), B bleeds through from a point (`tr.ink`), A turns to grains that blow away
   (`tr.dust`), a dark shape crosses the lens and B is behind it (`tr.eclipse`), the subject of A
   is pulled into the subject of B (`tr.morph`), the frame of A becomes an object inside B
   (`tr.pip` with `exit: 'hold'`, `tr.emerge`).
4. **Aim it.** Every one of these starts from a place: give scene A `subject(env)` (use
   `stage.pointOf`) so the bloom, the bleed or the morph starts on the thing the eye is on.
5. **Same direction on both sides.** A keeps pushing in while B grows from smaller, or both slide
   the same way. A push in followed by a pull out reads as a bounce, not a flow.
6. **Arrive hot, then cool.** B's first frames are over-bright or dim and settle within 6 to 10
   frames. It hides the join and reads as light, not as a cut.
7. **Expose for it.** A flare over a frame that is already white is 8 frames of blank screen. Keep
   the subject bright and the rest of both frames at mid or low exposure around a light transition.
   (The first pass of one film failed exactly here: bloom plus a near point light.)
8. **A different move at each change of world.** One 60 s film used ink, dust, light, morph,
   pip in that order; no move is repeated.
