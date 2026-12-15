# What Makes Vox Animation Special

Single reference for the Vox style — the observed techniques, the principles behind them,
and what we learned actually building it.

**Sources.** 22 transcribed Vox shorts, plus principles contributed
directly (marked *[added]*), plus findings from building with it (§12–13).
Video IDs are cited inline so any claim can be traced back.

**The through-line:** almost every technique is *deliberately degrading digital perfection* —
adding back the mechanical flaws of film and hand-drawn animation to "cut through that clinical
crispness of digital." Then: texture on everything, and aggressive control of where the eye goes.

| | |
|---|---|
| **Framework** | §0 three laws · §0b the frame stack · §0c per-beat algorithm |
| **The look** | §1 cadence · §2 texture · §2b backgrounds · §3 film artifacts · §4 edge boil |
| **Motion** | §5 easing · §5b transitions · §5c camera · §6 depth · §6b parallax |
| **Attention** | §7 directing · §7b on source material · §7c paper cutouts · §7d type |
| **System** | §8 stock elements · §8b charts · §9 sound · §10 cohesion · §11 structure |
| **Doing it** | §12 checklist · §13 production notes |

---

# FRAMEWORK

## 0. Three laws — the decision filter

1. **Motion serves information.** Nothing moves unless narration is delivering the idea it
   carries. **One new idea per moment.** If a proposed animation fails this, cut it.
2. **Evidence looks physical.** Sources render as objects on a desk — paper, shadows, slight
   tilt, UI chrome kept. *Show receipts, don't assert.*
3. **One system.** Same easing, palette, grid and furniture in every frame of every video.

> "A design system, not a vibe. Fixed specs repeated obsessively are what make one coherent
> look. When in doubt, do less, but do it exactly to spec."

## 0b. The frame stack — five layers, five grammars

Every frame is five layers, painted bottom to top. **Each has its own motion grammar and they
never mix** — type doesn't get paper shadows, photos don't pop like UI, hand marks are never
perfectly straight.

| # | Layer | Contents | Grammar |
|---|---|---|---|
| 1 | **Surface** | Warm off-white + paper/grain texture | Static. One global layer, never per-element |
| 2 | **Evidence** | Photos, documents, screenshots, footage, charts | Physical — slides with weight, hard short shadow, tilt ≤3°, slow parallax drift |
| 3 | **Gesture** | Highlighter, circles, arrows, underlines | Draw-on strokes, boiling, always the accent colour |
| 4 | **Voice** | Set type — statements, counters, labels | Orthogonal, on the grid, pops/counts/cuts. **Never tilted** |
| 5 | **Finish** | Grain, colour wash, 1–2% camera drift | Over everything, so the layers weld |

**evidence = what we found · gesture = where to look · voice = what it means**

Sanctioned crossings (rare, ceremonial): the **quote lift** (document → highlight → type lifts
off, doc ghosts behind); the **chart frame** (drawn data + hand circle + set callout on one
object); the **match-move** (a line extends out of footage into a diagram).

## 0c. Per-beat algorithm

For each narration beat:

1. Pick **one focal object** at 50–70% of frame. Demote everything else — gray, dim, small, or exit.
2. Place on the fixed grid. Evidence may tilt ±3°; **type never tilts**.
3. **Evidence enters first** (physical move + foley); camera settles or pushes.
4. **Gesture draws** on the specific detail as VO names it.
5. **Voice states the takeaway** — type lands last, because it's the conclusion.
6. **Declutter** — the frame holds the current idea plus at most one prior element.

> **Enter order = reading order = narration order. The frame is a sequence of arrivals,
> never a static comp.**

---

# THE LOOK

## 1. Frame rate — 12fps cadence

- Frame rate is "always cut to around 12" — via **Posterize Time**. `nRQkbzae2co`
- Applied on top of transitions for an "organic choppy feel." `uT9F6Cmp42o`
- Baked into the logo-reveal recipe too. `9c8AYszUqfY`

## 2. Texture — they almost never use solid color

- **"They almost never use solid colors. Everything is mapped to a texture."** `nRQkbzae2co`
- Source textures intentionally — "like a chef picking the right ingredient," not slapped on
  as an afterthought. `sKqA13yzfcQ`
- **Control strength with Curves (luminance), not opacity.** Opacity makes texture feel
  un-integrated and muddies the colors. The single most actionable note in the set. `sKqA13yzfcQ`
- **Displacement map** the text to the texture so type takes the texture's form. `sKqA13yzfcQ`
- Film dust layer → reads as a film scan. `S1bI4z6GWKc`
- Halftone / **moiré patterns** at Overlay blend — two slightly different grids interacting.
  Normally a defect; used intentionally it adds depth and movement to a flat image. `GKYvzs-pxj0`

## 2b. Layered backgrounds — never a flat solid `vEBZyRfG25M`

Swap a Vox background to solid black and it "instantly loses that editorial feel." Solid
backgrounds are genuinely good at not distracting from the content — but if *every* background
is a flat color, the piece **ends up lacking identity**.

1. Pull a few images that **support the subject** (political piece → the Capitol, newspaper
   scans, political architecture)
2. Pre-comp them
3. **Tint** — blacks to a *dark gray* rather than pure black, whites *slightly* brighter, so
   contrast stays subtle and the layer reads as background
4. Texture over it

This is the missing half of §2. "Everything is mapped to a texture" covers the **surface**;
this covers the **field behind the subject**. A textured flat color is still a flat solid.

## 3. Analog film artifacts

- **Gate weave + flicker** — film frames never landed in the same spot in the gate. Transform
  effect + subtle wiggle on position; Exposure effect + tiny wiggle on exposure.
  `YEzeQd_JYZo` `VGZPQVv2HzU`
- **Chromatic aberration over everything** — easy to miss, always there `nRQkbzae2co`;
  slightly heavier on screen recordings `VhJXec44qUk`
- **Grain** `VGZPQVv2HzU` `zHYnSq9Y188`
- **Scan lines** on screen recordings, Overlay or Color Dodge `VhJXec44qUk`
- Stated reason: not design polish — it makes the viewer "feel like they're part of the
  journalism and part of the story." `VhJXec44qUk`

> **Radial beats uniform.** Scale the R and B channels rather than translating them — real
> lenses disperse outward from center, so you get a clean center and fringing at the edges.
> A uniform translate reads as 3D glasses. *[build finding]*

## 4. Edge boil — hand-drawn line quality

Before modern software every line was redrawn each frame, so shapes naturally wiggled. `bBlqgeC5Eic`

- Animate lines with **Trim Paths**
- **Roughen Edges** — border size ≈ half the stroke width
- **Turbulent Displace** — amount 80, size 2
- Alt-click Random Seed → `time*4` to make the lines move
- More movement: duplicate Turbulent Displace, increase size, lower amount

> **Roughness and boil are two different things, and you usually want only the
> first.** Roughness is the EDGE QUALITY — stack Roughen Edges twice, coarse
> then fine at lower scale, and the line stops reading as a wavy vector and
> starts reading as crayon dragging on paper. Boil is MOVEMENT — the seed
> animating so the line redraws every frame.
>
> The `time*4` seed above assumes artwork sitting in a still frame. Once §3's
> gate weave is running, the frame is already moving, and boiling the lines on
> top of it is two movements fighting: it reads as busy rather than hand-made.
> Keep the roughness, drop the boil, and put any geometric lopsidedness in the
> shape itself with a fixed seed — a hand can't draw a true ellipse, but it
> doesn't redraw the ellipse sixty times a second either. *[build finding]*
>
> In code: `feTurbulence` + `feDisplacementMap` IS Roughen Edges. Two passes at
> different `baseFrequency` and `scale` is the stack. A fixed `seed` is static;
> animating it is the boil. See `components/RoughEdge.tsx`.

---

# MOTION

## 5. Easing — three grammars, and the timing numbers

| | Easing | Duration | Reads as |
|---|---|---|---|
| **Elements** (type, bars, markup) | **hard ease-OUT** — ~80–100% incoming influence, near-zero outgoing | **12–20 frames (0.4–0.7s)** | designed, deliberate |
| **Camera drift** (ambient) | near-linear | continuous, never stops | documentary camera |
| **Camera zoom** (emphasis) | ease in *and* out + motion blur | ~0.4–0.6s | an operator snapping to a subject |

> ⚠️ **Corrected.** This doc previously said "long, slow ease-ins over 1–2 seconds" for elements,
> from `nRQkbzae2co`. That's too slow — **slower reads as template.** The reconciliation: *elements
> move fast (12–20 frames), cameras move slow* (2–5% over 4–6s). The transcript line was about
> camera-ish movement; the 12–20 frame spec governs element builds. *[skill]*

- **Landing:** optional 2–3% overshoot, heavily damped, never bouncy. Then **dead still** —
  elements never idle-drift after landing. Only the comp drifts (§6b). *[skill]*
- **Draw-ons:** trim-path with a hard ease. Highlighter over **8–12 frames**. *[skill]*
- **Boil:** hand-drawn marks jitter at **8–12fps posterized**, never at full frame rate. *[skill]*
- **Slow camera movement / slow zooms** so texture "dances" and stills feel like a physical
  photo being filmed. `GKYvzs-pxj0` `S1bI4z6GWKc`

## 5b. Transitions — vary them, and never cut to blank

**Cutting the curve** — the reason Vox cuts feel invisible: `KtEgj5hMEUk` `uT9F6Cmp42o`
1. Keyframe the first object with heavy ease in/out
2. Parent the second object to the first so they share exact movement
3. Hard cut at the **peak of velocity**

The eye can't catch a cut when both sides are moving at maximum speed. This is the *default*
transition — it's invisible, which is the point.

Four things make it hold up *[skill]*:
- **Match motion vectors across the cut** — a push cuts to a push, a pan continues in the same
  screen direction. Peak velocity alone isn't enough if the directions disagree.
- **Overlap the action** so something is always moving across the seam.
- **1–2 frames of directional blur** cover any residual mismatch.
- **J-cut the audio** so the sentence bridges the visual seam.

**Page turn / page lift.** A visible, decorative transition. Right when the object on screen
**is** paper and turning the page is what that object does. Wrong as a generic transition
between unrelated graphics — there it reads as a slideshow. *[added]*

**Vary them.** A run of graphics all joined by the same transition becomes a tic. Mix the
invisible (curve cut) with the occasional literal one (page turn), chosen by what the content
*is*, not by what's next in the list. *[added]*

**Never cut to blank between graphics.** Going graphic → camera → graphic for a few frames is
a flash, not a transition. See §11.

## 5c. Camera — punch-ins as emphasis *[added]*

A punch-in is the camera version of markup: it says *look here* without drawing anything.

- **Land the punch on the word.** The move should arrive and settle exactly as the narration
  names the thing. Late reads as sloppy; early reads as unmotivated.
- **Target the region, not the frame.** Push toward the row, the phrase, the face — pushing
  toward frame center is just a zoom.
- **Punch, hold, release.** Return to base before any transition so cuts happen at neutral
  zoom, otherwise the magnified jump breaks the curve cut.
- **Ambient drift underneath.** 1–2% linear drift running the whole time, so no frame is
  frozen (§6b) — the punch rides on top of it.

**Zoom-ins ease in *and* out, and blur through the middle.** *[added]* This is the explicit
exception to §6b's near-linear rule — that rule governs **ambient drift**, not zooms:

| | |
|---|---|
| Ambient drift | linear, constant, never stops |
| **Zoom-in** | **ease in *and* ease out** — it accelerates away from rest and decelerates into the landing |
| Through the fast middle | **motion blur** |

A zoom that starts instantly at full speed reads as a jump cut; one that only decelerates
reads as a drift that happened to stop. Both ends need easing because a zoom is a *gesture* —
it has a beginning and an end. And a real lens or camera move smears while it's moving fast;
a pin-sharp fast zoom is the single clearest tell that it was done in software. The blur
should peak exactly where velocity peaks and be absent at both ends.

## 6. Depth out of flat images

- **Parallax** — pick an image with clear fore/mid/background, separate in Photoshop,
  **clone stamp** to patch what's hidden behind each layer, space them in 3D, slow dolly or
  pan. (Free `Depth` plugin does it in one click.) `KkckBGX6Yho` → full breakdown §6b
- **Focus hunting** — adjustment layer + Fast Box Blur, keyframed to shift like a DSLR
  searching for focus. Most effective during a zoom or fast motion. `-BDSN99YfMo`
- **Fringe blur** — soften the frame edges, keep the subject sharp. `S1bI4z6GWKc`
- **Vignette** — guide the eye to the subject. `S1bI4z6GWKc` `VhJXec44qUk`

## 6b. Parallax in full — depth as emphasis *[added]*

The Ken Burns evolution: Burns moves a camera *over* a photo, this moves *through* it.

**Layer prep.** Slice into 2–4 planes — subject, sometimes a midground object, background.
Cut the subject out (Select Subject + edge cleanup), then **patch the hole it leaves** with
content-aware fill or clone stamp so the back plate is complete. The patch matters more than
the cutout: if the move reveals smeared fill behind a shoulder, the illusion dies. The fill
only has to survive the few pixels the move actually exposes — part of why moves stay small.

**The AE rig.** 3D-enable and spread in Z. Then the step everyone skips: **scale compensation**
— pushing a layer back shrinks it, so scale each one back up until frame 1 is pixel-identical
to the original flat photo. The depth stays invisible until the camera moves. Then one slow
move for the whole shot at **2–5% effective scale change across a 4–6 second hold**. If you
consciously notice "that's a parallax effect," it's overcooked. Target: *this photo is slightly alive*.

**The comp can breathe.** Elements go dead still after they land — but that's elements
*relative to the comp*. Holds routinely carry a global **1–2% drift even on fully static
graphics**, so no frame is ever truly frozen.

**The cheap version (the 80/20).** Most shots don't use a camera. Two layers, counter-animated:
background 100→102%, foreground 100→105% — foreground at roughly **2–2.5× the background rate**.
Or opposite-direction position offsets for lateral parallax. Same read, a third of the build,
about six keyframes. The full rig is for hero shots.

**Selling the composite** — three things stop it looking like a cardboard diorama:
- **Edge treatment** — 1–1.5px feather on the cutout. A razor-sharp edge sliding over a moving
  background is the number one tell.
- **Unified grain** — one adjustment layer over the whole comp, **after** the 3D, never
  per-layer. Per-layer grain parallaxes with its plane and instantly exposes the trick.
- **Optional DOF** — slight gaussian on the back plate, sometimes keyframed to increase as the
  camera pushes. On archival work the duotone/color treatment also sits on top of everything,
  gluing the planes together.

**The modern variant.** Depth-map driven — AI depth estimation generating a Z-map that
displaces the whole image. Handles continuously receding surfaces (a street) that plane-slicing
can't, and buys true perspective shift, but smears at depth edges when pushed. Same discipline:
tiny moves. Imitators crank it and get the warped, gel-like look — **the restraint is the style**.

**Why it's there.** Rhetorical work, not decoration. Separating a subject onto its own depth
plane literally *isolates the person being discussed*, and the push lands on the face at the
moment the narration names them. **Depth as emphasis.** Usually with low ambience or room-tone
swell underneath, so the still reads as recovered footage rather than a scan.

---

# ATTENTION

## 7. Directing attention

- **Markup** (circles, arrows, callouts) genuinely improves comprehension — it overrides a
  frame with no hierarchy and says "look here first." An *invisible teacher's hand*. Simple
  shapes + Trim Paths; Roughen Edges for the hand-drawn feel, a second Roughen Edges at lower
  scale for chalk. `XJTCTovyfGM`
- **Map focus pulls** — radial gradient set to Multiply, adjustment layer with Compound Blur
  pointed at that gradient, animate the gradient's center to wherever the viewer should look.
  Maps "manipulate your focus and tell you where to look." `nkJp0kID_mQ`
- **Typography rules:** `OOry5FgjXEU`
  - Yellow pops in (brand color), then fades to charcoal for legibility
  - Random letters / odometer-style "slot machine" pop-in
  - **Never run multiple text animations at once**

## 7b. Emphasis *on source material* — articles, screenshots, documents

When the visual **is** a document, the job is pointing at one region of something the viewer
can't read in the time available.

**Isolate by suppression, not addition.** Knock the whole document back — darken, desaturate,
blur — and let the target region stay at full value. Same logic as the map focus pull
(`nkJp0kID_mQ`), just rectangular. The eye goes to the only sharp, bright thing.
*In practice this beats adding a highlight:* a yellow bar over a row competes with whatever
color the source already uses; suppressing the other rows can't. *[build finding]*

**Highlighter swipe.** A translucent bar wiping across a phrase on the beat. Set it to
**Multiply so it sits under the text** — a bar over the words dims exactly what you're
emphasizing — and let the wipe reveal *with* the narration, not pre-drawn.

**Textured circles and rings.** §7's markup recipe applied over an image: Trim Paths draw-on,
Roughen Edges at border ≈ half stroke width, a second at lower scale for chalk, Turbulent
Displace with `seed = time*4` to boil. A smooth vector circle over a grainy scan reads as
software; a rough, boiling one reads as someone marking up a printout.

**Push into the region.** Rather than showing the whole article and circling a corner, scale in
so the passage occupies real screen area. Cropping *is* emphasis.

**One at a time.** A highlight *and* a circle *and* an arrow means the viewer doesn't know
which to read.

---

# SYSTEM

## 7c. People are paper cutouts *[added]*

**Every photo of a person gets cut out and given a paper edge.** Not a rectangular photo
dropped on the page — the silhouette itself is cut, with a white/off-white border following
the outline and a soft shadow beneath, so the person reads as scissors-cut paper lying on
the page rather than an image pasted into it.

Recipe:
1. **Cut the subject out** — Select Subject + edge cleanup. Same prep as §6b, and that's the
   point: *the cutout you make for parallax is the cutout you border.* Do it once.
2. **Grow the silhouette** by roughly 1–2% of subject height and fill that ring with the paper
   colour — never pure white on a paper stock, always the page colour or a touch lighter.
3. **Soft drop shadow** under the border, offset a few px down-right, low opacity. This is
   what puts it *on* the page instead of *in* it.
4. Optional: rough the border slightly so it reads scissors-cut rather than die-cut, same
   logic as §4's edge boil and §7b's textured circles.

The border does real work beyond style: it separates the subject from a busy layered
background (§2b) without needing a vignette or a blur, and it survives the grain pass because
it's a hard-edged shape rather than a soft matte.

> **Matte quality is the whole job.** A key only works when the subject separates cleanly from
> the backdrop. A white shirt against a white-to-blue studio gradient will not key — the
> silhouette has to come from Select Subject, not a colour key. Budget the cutout as prep,
> not as an effect. *[build finding]*

## 7d. Type — two voices, four words *[skill]*

- **Three registers, never blurred:** heavy sans (800–900) = *our voice* — statements, stats,
  labels. Serif = *quoted voice* — quotes, archival. Mono = *metadata* — dates, file numbers,
  coordinates.
- **Screen shows ~4 words while VO says 20.** The operative phrase only, never the sentence.
- **Emphasis is surgical:** 1–2 words max get the accent colour or highlight. Highlighting
  everything is highlighting nothing.
- **Numbers are protagonists:** huge tabular figures counting up, tiny gray source line beneath.
  *The size contrast is the rhetoric* — confidence on top, receipts underneath.
- **The accent is a cursor.** ~4 colours + 1 accent per video, and **exactly one thing in frame
  wears the accent** — the thing narration is currently on.
- **Quote lift:** show the real document → push toward the passage → highlighter sweeps it →
  the quote lifts off as set type while the document ghosts behind. Attribution: small line
  with a thin rule above, same position every time.

## 8. Recurring furniture — the same few elements, over and over `ZPK_K5ep-vM`

Originally observed as stock After Effects elements. The tooling is incidental;
the point is that a handful of pieces of furniture recur constantly, so they are
worth building once and reusing rather than reinventing per scene.

- **A cursor** — animatable, paired with a screen treatment whenever the subject
  lives on a computer. *(not implemented here — build it if you need it)*
- **Number counters** — monospaced/tabular so digits stay aligned instead of
  jittering as they count. → `components/VoxCounter.tsx`
- **Radio waves** — an expanding, fading ring for callouts and location markers.
  Attention without hand-animating anything. → `components/VoxMap.tsx` markers

## 8b. Charts — argument, not decoration *[skill]*

- **Delete furniture first.** No borders, no background fills, no legends. Hairline or absent
  axes, whisper-gray gridlines.
- **Direct-label** series at line ends in the series colour. *If it needs a legend, redesign
  until it doesn't.*
- **Accent = the series that matters.** Everything else gray.
- **Build in argument order:** axes → data → annotation. Comparisons build serially; bars
  stagger **2–4 frames**, scaling from a bottom anchor.
- **Annotate like a document:** circled points, arrows to the anomaly, plain-language callouts
  ("this is when the law passed"), dashed vertical event markers. **The chart must work muted.**
- **Axis as narrative:** rescale or extend the axis on the "but wait" beat. **Morph** one chart
  into the next state (totals → per-capita, bars reordering) rather than cutting to chart #2.
- **Physicalize scale:** isotype grids (one icon = a million), area comparisons at true ratio.
- Counters ride the draw, tabular figures mandatory, source line bottom-left, small, gray, always.

## 9. Sound — the underrated one

"What makes Vox videos so satisfying? It's the sound." **Tactile sound design** — sounds you
can *feel*: paper rustles, felt marker, film camera snaps, set clicks. Layer them, set levels,
and you've engaged another sense. `bYdrnQS4574`

## 10. Cohesion across a whole video

- **Footage homogenization** — editors get clips from different cameras, eras, quality levels.
  If a shot serves the story you keep it, but never raw: layer *consistent* effects across
  every clip (grain, blur map, chromatic aberration). No required effect list —
  **consistency is the whole point.** `zHYnSq9Y188`
- **Recurring motif** — the "invisible thread" that makes work recognizably yours. A color, a
  pattern, a signature sound. Most people make good videos nobody remembers the author of. The
  best creators stack several so the audience recognizes them faster. `_8etdS8ll8E`

## 11. Structure — where graphics go *[build finding]*

**Merge adjacent beats.** If two graphics are separated by fewer than ~10 frames of camera,
that gap is a **flash**, not a breath. Build them as one continuous graphic and transition
*inside* it. In one build, three separate cards with 5- and 7-frame gaps became one
206-frame graphic with two internal transitions — and the flashes disappeared.

**Data on graphics, judgment on camera.** Statistics, comparisons, and source documents belong
on cards. The pivot, the question, the punchline land harder on the presenter's face —
especially straight after a wall of data.

**The graphics shouldn't be the whole runtime.** Roughly half to two-thirds coverage keeps the
piece feeling presented rather than narrated over slides.

---

# DOING IT

## 12. The Vox pass — checklist

1. Posterize Time → **12fps**
2. Texture on every surface; strength via **Curves, not opacity**
3. Background = **layered subject imagery, tinted** (lifted blacks, softly raised whites) — never a flat solid
4. Gate weave + exposure flicker + **radial** chromatic aberration + grain — **grain last, over everything, one layer**
5. Elements: **hard ease-OUT over 12–20 frames**; keep **ambient camera linear**
   (1–2% over the hold); punches ease in *and* out with blur at peak velocity
   *[corrected — this line used to say "ease UI elements 1–2s", which contradicts
   §5's own correction. Slower reads as template.]*
6. Depth: two counter-animated planes (bg 102%, fg 105%), feathered edge, **1–2% global drift so no frame is frozen**
7. Punch-ins **land on the word**, target the region, release before a transition
8. Emphasis **by suppression** — knock the document back, leave the target sharp. One gesture at a time.
9. Transitions: curve cut by default, vary with a literal one when the object justifies it; **never cut to blank**
10. Tactile sound + one recurring motif that's yours

## 13. Production notes — what bit us

**Render contract** (placing graphics back into Selects):
- fps must match the sequence exactly — read `DraftMeta.fps`, don't trust the label
- SAR must be **1:1**; the CA stage can drift it, so `setsar=1` at the end
- **Clip length ≥ target span**, or the overlay hard-errors. Overlay duration = the *span's*
  duration, not the clip's
- `addMediaResources` must be its own call — it fails alongside an uncommitted new draft
- `expand()` on a span is **semantic, not numeric** — it snaps to word/utterance boundaries.
  For a specific duration, walk `words()` and build with `through()`
- **Edit time is not source time.** Graphics are cut to word timings from the draft, which
  is the EDIT timeline; the synced timeline is SOURCE. Every seam divides them — one removed
  word offsets everything after it by that many frames, and each marker and highlighter past
  that point drifts by the same amount. Place with `draft.overlayResource({resource, over:
  span})`, which takes an edit-timeline Span, **not** `add_clips_to_timeline`, which is
  source-timed. Stage first: an overlay reports `deltaFrames: 0`

**Remotion build findings**:

| Trap | Reality |
|---|---|
| Curve cut into a scene that builds | The cut IS the entrance. If the incoming scene's elements also animate up from zero, the seam lands on a **blank page** — forbidden by §5b/§12, and invisible while scrubbing because it lasts 3–4 frames. Incoming content must arrive already formed |
| Halftone at Overlay blend on a document | Overlay is screen-on-light, so over white it does nothing — and a news page is mostly white. **Multiply**. §2's Overlay note holds for midtone imagery, not paper |
| Full halftone on an article | Remapping luminance turns body copy into dots, and §7b needs the target region READABLE. Screen the dots OVER the artwork instead |
| Gate weave on the 12fps boil clock | §1's cadence is for hand-drawn marks. At 29.97 it re-seeds every ~2.5 frames and the camera buzzes. A gate drifts: ~12-frame period, under half a pixel, flicker ~0.4% |
| `box-shadow` on a cutout | It shadows the **bounding box** — a hard rectangle in mid-air around the silhouette. Non-rectangular children need a `drop-shadow` off their own alpha |
| `accentPop` on a short beat | The yellow→charcoal settle starts ~20 frames after landing. A beat shorter than that leaves the type accented for life — two accented things in frame, against §7d |
| Verifying by sampled frames | Sample 6 frames of 480 and a blank cut hides between them. Sweep **every** frame's min luma (`signalstats` YMIN) — real content sits near 0, an empty page near 200 |
| Hand-typed font family | A wrong family never throws, it falls back silently. `Source Serif 4` registers as `Source Serif Four`. Read family names back off the loader |

**ffmpeg gotchas:**

| Gotcha | Reality |
|---|---|
| `drawbox` `w=0` | Means **full width**, not zero — animated bars flash full-frame before they start. Use `max(2,…)` |
| `blend` on packed RGB | Mishandles it; desaturates or shifts hue. Pin `format=rgb24` at every boundary |
| `perspective` | Has **no alpha** — warps in an opaque frame and fills the vacuum with smeared edge pixels. Let it **skew only**; let `overlay` do the travel |
| `perspective` expressions | No `t` in its namespace — use `on` (frame counter) |
| `zoompan` `d=` | Is *per input frame*. A looped still × `d=N` gives N² frames |
| `crop` w/h | Init-only in some builds; x/y animate per-frame |
| Shell `$` in filters | Write the filter to a file and use `-filter_complex_script`; `$3` becomes a positional arg otherwise |

**Where things live** (in a project using this skill): `src/vox/` (the component
system, copied from the skill's `remotion/`), `public/vox-assets/` (textures,
cutouts, documents, foley), `docs/` (the storyboard for the piece being built).

---

## Adjacent (in the source list, not strictly Vox)

- **Logo reveal** — Simple Choker + Roughened Edges + Posterize Time 12; animate the Choker
  from a positive number to zero. Works on an **alpha channel**, so a white-on-transparent
  raster is the right asset — no vector needed. `9c8AYszUqfY`
- **Map animation** — B&W base from Google Earth Studio, brand themes from the client's own
  site, overlays built in Photoshop and animated in with a smoke video. `Tzma94w_zvY`
- The moiré video analyzes **Johnny Harris**, not Vox — same texture philosophy. `GKYvzs-pxj0`
