# Narrative transitions: the atlas of 24

Source: `creative/transition-atlas.md` and `docs/transitions/data.json` from the saas-motion-kit repository (MIT license, see `LICENSES/saas-motion-kit-MIT.txt`). The GSAP recipes come from that repository; the durations and the "rhythm" and "suited to" columns are writing advice for motion-barel, to be confirmed in preview.

## The principle in three rules

1. **A calm baseline.** In-between beats go out on a straight cut or on one of the assembler's transitions (fade, push). Two or three recurring transitions are enough to set the rhythm of a film. A deliberate straight cut is written `motif:cut` in the storyboard register, so the audit knows it was intentional.
2. **Narrative transitions at the turning points.** Spend them where the story pivots: the hook, the reveal, the proof, the call to action or the payoff. Pick the one whose meaning fits that exact moment. For the variety audit, only the cut, carry, camera and mask families count as narrative; the material and time families enrich the film but do not satisfy the "at least one narrative" check.
3. **No repetition without a reason.** In principle each transition in the atlas is used once per film (some sheets set a stricter cap: T10 at most twice, T22 once or twice). `variety_audit.py` tolerates two uses in a film under 60 s, three beyond that, more if the repetition is marked `motif:`, and rejects the same transition on two consecutive cuts. Two transitions from the same family never follow each other (visual check: the script does not verify this).

Energy: ●○○ calm, ●●○ medium, ●●● high.
Tones (the repository's fixed vocabulary): bold, calm, festive, mysterious, nostalgic, playful, premium, technical, trustworthy, urgent, warm.

Six families:

| Family | Idea |
|---|---|
| Cut | The edit does all the work: no overlap, the meaning comes from how the last frame of A matches the first frame of B. |
| Carry | Something survives the change: an object, a word, a cursor or a line crosses over and becomes part of the next scene. |
| Camera | You move the lens, not the layers: push through, whip, pull back, slide in depth. |
| Mask | One scene opens a window onto the next, and the shape of the window is the message (logo, word, subject, strip). |
| Material | The image is made of a material: folded paper, ink, pixels, glass. A tactile passage. |
| Time | You bend the clock: freeze, rewind, speed up, tick forward. The transition says "before", "later" or "again". |

## Two ways to build a transition in HyperFrames

A reminder of how the engine works: one paused GSAP timeline per shot, rendered frame by frame by the `hyperframes` CLI. Everything must be a function of time: explicit `fromTo` calls, only transform, opacity, clip-path and filter, no `Date.now()` and no unseeded `Math.random()`.

### A. Inside the shot (written transition)

Nearly all 24 transitions in the atlas are built this way. Two possible setups:

- **Bridge shot**: one shot holds both scenes as layers (`#a` above `#b`, or the other way around) and its timeline makes the swap at time `T`. In the recipes below, `T` is the time of the cut in that shot's timeline; `tl.set('#a',{opacity:0},T)` and `tl.set('#b',{opacity:1},T)` do the hard switch.
- **Hard cut between two shots**: for the match cuts (T01 to T04), the end of shot A and the start of shot B are composed to match each other, and the assembler injects nothing between them.

In both cases, never stack an assembler transition on top of a transition already written into the shot: you end up with two transitions on the same cut.

### B. Injected by the assembler

Five basic transitions: `crossfade` (dissolve), `blur-crossfade` (dissolve with blur), `push-slide` (sideways push), `zoom-through` (zoom pass-through), `squeeze` (compression). They are there for background rhythm, not for peak moments, except `zoom-through`, which can stand in for T09 as a simple version.

Ballpark durations (advice, not data from the repository): `crossfade` 0.4 to 0.8 s; `blur-crossfade` 0.5 to 0.8 s; `push-slide` 0.5 to 0.7 s; `zoom-through` 0.6 to 0.9 s; `squeeze` 0.4 to 0.6 s.

### Pitfall #1: double exposure

During an injected fade, both shots are visible at the same time. If the incoming shot brings its titles in from its very first frame, those entrances play under the fade, half transparent, on top of the outgoing content: two layers of text blend together and the image looks dirty.

- Incoming content starts when the fade is almost done: delay shot B's first entrances by roughly 80 to 90% of the transition's duration (for a 0.6 s fade, first entrances around 0.5 s).
- The first frame of shot B is a clean, stable composition (background in place, nothing half revealed).
- The outgoing shot holds its final state during the fade: no exit animation overlapping the entrance.
- Same logic for `blur-crossfade`. For `push-slide`, the incoming shot slides in as a block: its internal animations wait until it has landed. For `zoom-through`, the first frame of B must be the one you dive into.

### Other common pitfalls

- Two chained tweens on the same property: the second one takes `immediateRender:false` (see T22 and T24), otherwise it overwrites the start value on load and the image jumps when you scrub the timeline.
- Never animate layout properties (`top`, `left`, `letter-spacing`).
- `backdrop-filter` and heavy blurs are expensive to render: small area, short move.
- `mix-blend-mode` blends with everything behind it in the same stacking context: isolate the parent (`isolation:isolate`) so the page background does not enter the blend; 3D effects need a perspective on the parent.
- `clip-path` values in `inset()` are measured against the actual frame (1920×1080 in the recipes): recompute them if the format changes (1080×1920, 1080×1080).

## The 24 transitions

### Cut family

#### T01 Match Cut: Shape · ●○○ · premium, calm, trustworthy
- **What it is**: a straight cut between two circles with the same center and the same diameter; the eye reads one shape turning into another.
- **Narrative meaning**: turning a problem into an answer (the alert dot becomes the status ring). Ideal on the cut from hook to reveal: "same thing, new meaning".
- **How to build it**: hard cut; the forward push carries on through the cut. No injected transition.
  ```js
  tl.fromTo('#a',{scale:1},{scale:1.12,duration:1.4,ease:'power2.in',transformOrigin:'50% 45%'},T-1.4); tl.set('#a',{opacity:0},T); tl.set('#b',{opacity:1},T);
  tl.fromTo('#b',{scale:1.12},{scale:1.2,duration:0.7,ease:'power3.out',transformOrigin:'50% 45%'},T);
  ```
- **Duration**: instant cut, carried by a 1.4 s approach and a 0.7 s follow-through.
- **Pitfalls**: a slight offset in position or size reads as a mistake; lock both shapes on the same center. Once per film.
- **Suited to**: ad yes · music video yes · jingle yes (logo) · opener yes.

#### T02 Match Cut: Motion · ●●○ · bold, playful, premium
- **What it is**: an object travels across A, you cut mid-motion, and another object in B continues along the same path at the same speed.
- **Narrative meaning**: passing momentum from cause to effect (a "Send" pill slides, a "Delivered" badge lands where it was headed). Steps that should feel like a single gesture.
- **How to build it**: hard cut on the fastest frame; a directional blur can soften the join.
  ```js
  tl.fromTo('#a .pill',{x:-520},{x:120,duration:1,ease:'power2.in'},T-1); tl.set('#a',{opacity:0},T); tl.set('#b',{opacity:1},T);
  tl.fromTo('#b .badge',{x:120},{x:560,duration:0.6,ease:'power2.out'},T);
  ```
- **Duration**: 1 s of momentum, 0.6 s of arrival.
- **Pitfalls**: direction, position and speed must match on the cut frame. Do not cut on a still object; do not follow it with a whip pan (T10).
- **Suited to**: ad yes · music video yes · jingle possible · opener possible.

#### T03 Graphic Match: Color · ●●○ · bold, premium, warm
- **What it is**: the camera pushes into a flat color area in A until it fills the frame, then cuts to B, which has that color as its background.
- **Narrative meaning**: moving from a detail to a chapter card or a brand moment; the color carries the idea from one scene to the next.
- **How to build it**: inside the shot (scale up from the center of the color area, then cut).
  ```js
  tl.fromTo('#a',{scale:1},{scale:16,duration:0.8,ease:'power3.in',transformOrigin:'63% 53%'},T-0.8); tl.set('#a',{opacity:0},T); tl.set('#b',{opacity:1},T);
  tl.fromTo('#b .title',{y:40,opacity:0},{y:0,opacity:1,duration:0.5,ease:'power3.out'},T+0.1);
  ```
- **Duration**: 0.8 s push, 0.5 s for the title.
- **Pitfalls**: you need a clean flat color; gradients, photos and textures break the match. Pointless between two scenes that already share the same background.
- **Suited to**: ad yes · music video yes · jingle yes · opener yes.

#### T04 Beat Cut with Hold-frame · ●●● · urgent, bold, festive
- **What it is**: A freezes for a beat, desaturated, then a straight cut lands exactly on the downbeat into a tighter B.
- **Narrative meaning**: the "wait for it" before a reveal or a drop; the freeze says "look", the cut delivers the answer. Made for music-driven films.
- **How to build it**: hard cut synced to the tempo grid; the freeze is simply no animation on `#a` between `T-0.5` and `T`.
  ```js
  tl.fromTo('#a',{filter:'saturate(1)'},{filter:'saturate(0.2) contrast(1.1)',duration:0.08,ease:'none'},T-0.5); tl.set('#a',{opacity:0},T); tl.set('#b',{opacity:1},T);
  tl.fromTo('#b',{scale:1.1},{scale:1,duration:0.35,ease:'expo.out'},T);
  ```
- **Duration**: 0.5 s freeze, 0.35 s impact.
- **Pitfalls**: only on a real downbeat, otherwise it looks like a bug. At most one freeze per section, never on a frame the viewer still needs to read.
- **Suited to**: ad yes · music video yes · jingle yes · opener no.

### Carry family

#### T05 Object Carry · ●●○ · playful, trustworthy, warm
- **What it is**: an element leaves A, crosses the change and snaps into its place in B.
- **Narrative meaning**: showing an item moving through a system (an alert becomes a ticket, a file becomes a row). The viewer follows the object, so the scene change feels earned.
- **How to build it**: bridge shot; the object is rendered only once, above both scenes, and travels between two measured positions.
  ```js
  tl.fromTo('#chip',{x:0,y:0,scale:1},{x:-880,y:120,scale:0.92,duration:0.9,ease:'power3.inOut'},T);
  tl.fromTo('#a',{x:0,opacity:1},{x:-240,opacity:0,duration:0.6,ease:'power2.in'},T); tl.fromTo('#b',{x:320,opacity:0},{x:0,opacity:1,duration:0.7,ease:'power3.out'},T+0.2);
  ```
- **Duration**: 0.9 s.
- **Pitfalls**: the object needs an obvious destination in B. One object per transition, and no second carry on the next cut.
- **Suited to**: ad yes · music video possible · jingle no · opener possible.

#### T06 Type Carry · ●○○ · calm, premium, trustworthy
- **What it is**: one word from the headline stays on screen while the rest leaves, then B builds itself around that word.
- **Narrative meaning**: when the next scene proves one word of the promise ("monitored" becomes the title of the monitoring panel). A calm bridge from headline to proof.
- **How to build it**: bridge shot; the headline is split into words, and the kept word is a separate layer above both scenes.
  ```js
  tl.fromTo('#a .rest',{y:0,opacity:1},{y:-30,opacity:0,duration:0.4,ease:'power2.in',stagger:0.05},T);
  tl.fromTo('#word',{x:0,y:0,scale:1},{x:0,y:-300,scale:0.55,duration:0.8,ease:'power3.inOut',transformOrigin:'0% 0%'},T+0.1); tl.fromTo('#b .item',{y:24,opacity:0},{y:0,opacity:1,duration:0.5,ease:'power3.out',stagger:0.06},T+0.5);
  ```
- **Duration**: about 1.2 s.
- **Pitfalls**: the word must keep the same meaning in both scenes. No filler words, no font change mid-flight, never twice in a row.
- **Suited to**: ad yes · music video possible (lyrics) · jingle possible (brand name) · opener yes.

#### T07 Cursor Carry · ●●○ · technical, trustworthy, calm
- **What it is**: a cursor clicks a card, and the clicked card grows until it becomes the next scene.
- **Narrative meaning**: product demos, "click here and this opens". Cause and effect on screen; navigation and zooming into a detail.
- **How to build it**: bridge shot; B is clipped to the rectangle of the clicked card, then the clip opens to full frame.
  ```js
  tl.fromTo('#cursor',{x:-800,y:420},{x:0,y:0,duration:0.7,ease:'power2.inOut'},T-0.9); tl.fromTo('#cursor',{scale:1},{scale:0.85,duration:0.08,ease:'power1.inOut',yoyo:true,repeat:1},T-0.16);
  tl.fromTo('#b',{clipPath:'inset(25% 10% 40% 58% round 24px)'},{clipPath:'inset(0% 0% 0% 0% round 0px)',duration:0.8,ease:'power3.inOut'},T);
  ```
- **Duration**: 0.9 s for the cursor approach, 0.8 s for the opening.
- **Pitfalls**: the clicked element must be the subject of the next scene. Slow, deliberate cursor; not three clicks in one demo.
- **Suited to**: ad yes (demo) · music video no · jingle no · opener no.

#### T08 Line-to-Horizon · ●○○ · calm, warm, premium
- **What it is**: a chart line flattens, stretches across the full width and becomes the horizon or the divider of the next scene.
- **Narrative meaning**: moving from numbers to meaning ("the numbers leveled off" becomes a calm landscape). The exhale after a proof moment.
- **How to build it**: inside the shot; constant stroke width (`vector-effect: non-scaling-stroke`) while it flattens.
  ```js
  tl.fromTo('#line path',{scaleY:1},{scaleY:0.01,duration:0.7,ease:'power3.inOut',transformOrigin:'50% 50%'},T); tl.fromTo('#line',{scaleX:1,y:0},{scaleX:1.4,y:150,duration:0.6,ease:'power3.inOut'},T+0.4);
  tl.fromTo('#b .sky',{opacity:0},{opacity:1,duration:0.6,ease:'sine.out'},T+0.7); tl.fromTo('#b .sun',{y:120},{y:0,duration:0.9,ease:'power2.out'},T+0.8);
  ```
- **Duration**: about 1.7 s.
- **Pitfalls**: a single clean line, not a multi-series chart; B needs a strong horizontal. Do not reuse it for the ending.
- **Suited to**: ad yes · music video possible · jingle no · opener possible.

### Camera family

#### T09 Push-Through · ●●● · bold, technical, mysterious
- **What it is**: the camera rushes into a window in A (a preview, a screen) and comes out the other side into B.
- **Narrative meaning**: going deeper (from the dashboard to a report, from the overview to the product). Works as a reveal: it feels like stepping inside.
- **How to build it**: inside the shot (a thumbnail of B nested in A's window); simple version through the assembler with `zoom-through`.
  ```js
  tl.fromTo('#a',{scale:1},{scale:5,duration:0.9,ease:'power4.inOut',transformOrigin:'1440px 528px'},T); // origin = s·(window top-left corner)/(s−1)
  tl.set('#a',{opacity:0},T+0.9); tl.set('#b',{opacity:1},T+0.9);
  ```
- **Duration**: 0.9 s.
- **Pitfalls**: the window must hold a real thumbnail of B, otherwise the landing jumps. Once per film, not right after another zoom or dolly move.
- **Suited to**: ad yes · music video yes · jingle yes · opener yes (opening).

#### T10 Whip Pan with Motion Blur · ●●● · urgent, playful, bold
- **What it is**: the camera whips sideways so fast that A turns into a horizontal streak and B appears sharp next to it.
- **Narrative meaning**: two things at once ("meanwhile, over at support") or a quick before/after. Adds energy without changing subject.
- **How to build it**: inside the shot (A and B on one wide strip, plus a blurred copy that fades in at peak speed). Failing that, a short `blur-crossfade`, knowing the effect is weaker.
  ```js
  tl.fromTo('#strip',{x:0},{x:-1920,duration:0.45,ease:'expo.inOut'},T);
  tl.fromTo('#strip-blur',{opacity:0},{opacity:1,duration:0.18,ease:'power2.in',yoyo:true,repeat:1},T+0.05); // copy with feGaussianBlur stdDeviation='40 0'
  ```
- **Duration**: 0.45 s.
- **Pitfalls**: two per film at most, never as a back-and-forth pair. Only a horizontal blur works; a regular Gaussian blur looks like a focus problem.
- **Suited to**: ad yes · music video yes · jingle possible · opener no.

#### T11 Dolly-Out Reveal · ●●○ · premium, trustworthy, festive
- **What it is**: the camera pulls back from A until it becomes one tile in a grid of other scenes.
- **Narrative meaning**: revealing scale or context ("this is one of forty"). From a single feature to the whole offering.
- **How to build it**: inside the shot; the grid is built at its final size with A in the target tile, and starts scaled up so that tile fills the frame.
  ```js
  tl.fromTo('#grid',{scale:3.333},{scale:1,duration:1.2,ease:'power3.inOut',transformOrigin:'50% 50%'},T);
  tl.fromTo('#grid .hero',{borderRadius:0},{borderRadius:16,duration:1.2,ease:'power3.inOut'},T);
  ```
- **Duration**: 1.2 s.
- **Pitfalls**: the other tiles must be real, readable content, not filler. Do not follow it with a dive into another tile (it reads as hesitation).
- **Suited to**: ad yes · music video possible · jingle no · opener yes (grid ending).

#### T12 Parallax Slide · ●●○ · warm, playful, calm
- **What it is**: a slide from A to B across three layers moving at three speeds (slow background, main card, fast foreground details).
- **Narrative meaning**: walking through a sequence (prepare, build, ship) when a plain push feels flat. Depth turns the slide into a journey.
- **How to build it**: inside the shot; flat version through the assembler with `push-slide`.
  ```js
  tl.fromTo('#bg',{x:0},{x:-580,duration:1,ease:'power3.inOut'},T); tl.fromTo('#mid',{x:0},{x:-1920,duration:1,ease:'power3.inOut'},T);
  tl.fromTo('#fg',{x:0},{x:-2690,duration:1,ease:'power3.inOut'},T);
  ```
- **Duration**: 1 s, one curve, three distances.
- **Pitfalls**: three layers with clear ratios (about 0.3×, 1×, 1.4×), no more. Not on data-heavy scenes: text moving at several speeds is hard to read.
- **Suited to**: ad yes · music video yes · jingle no · opener yes.

### Mask family

#### T13 Product-Shape Mask · ●●○ · premium, bold, festive
- **What it is**: B appears through the logo (or a key interface shape), and the shape grows until B fills the frame.
- **Narrative meaning**: the handoff from brand to product (the logo opens onto the product). Also a strong first cut after a cold open.
- **How to build it**: inside the shot (`clip-path: inset()` with the shape's corner radius, from its rectangle to full frame).
  ```js
  tl.fromTo('#mark .fill',{opacity:1},{opacity:0,duration:0.25,ease:'power1.out'},T);
  tl.fromTo('#b',{clipPath:'inset(28% 43.5% 49% 43.5% round 62px)'},{clipPath:'inset(0% 0% 0% 0% round 0px)',duration:0.9,ease:'power3.inOut'},T+0.25); tl.fromTo('#mark .line',{scale:1,opacity:1},{scale:6,opacity:0,duration:0.7,ease:'power2.in'},T+0.25);
  ```
- **Duration**: about 1.15 s.
- **Pitfalls**: the shape must stay recognizable when small (simple marks). Once per film, and not in the same film as a text mask (T14).
- **Suited to**: ad yes · music video possible · jingle yes · opener yes.

#### T14 Text Mask · ●●○ · bold, premium, mysterious
- **What it is**: a giant word fills the frame and B shows through its letters; then the letters open up and B takes over the whole frame.
- **Narrative meaning**: title moments and chapter openings where a single word is the message. The classic name reveal of a launch.
- **How to build it**: inside the shot; a knockout layer (ink background, white text, `mix-blend-mode: multiply` above B, isolated parent).
  ```js
  tl.fromTo('#knock',{scale:1.2,opacity:0},{scale:1,opacity:1,duration:0.3,ease:'power3.out'},T);
  tl.fromTo('#knock .ch',{scale:1},{scale:5,duration:0.7,ease:'power4.in',stagger:0.04},T+0.7); tl.fromTo('#knock',{backgroundColor:'#0E1726'},{backgroundColor:'#FFFFFF',duration:0.5,ease:'power2.in'},T+0.85);
  ```
- **Duration**: about 1.5 s.
- **Pitfalls**: you need a very heavy typeface and a visually rich B, otherwise the letters look empty. Short words (3 to 5 letters); never twice per film.
- **Suited to**: ad yes · music video yes (title) · jingle yes · opener yes (title).

#### T15 Focal Iris · ●●○ · technical, urgent, mysterious
- **What it is**: an iris opens from the subject (the anomaly, the button, the face) rather than from the center, and B grows out of that point.
- **Narrative meaning**: drilling into a detail, "look here, this is what it means". Where the iris starts tells you what caused the next scene.
- **How to build it**: inside the shot; the subject's center is the origin for the ring, the clip and the slight zoom.
  ```js
  tl.fromTo('#a .ring',{scale:0.5,opacity:0},{scale:1,opacity:1,duration:0.4,ease:'back.out(2)'},T-0.5);
  tl.fromTo('#b',{clipPath:'circle(0% at 72% 34%)'},{clipPath:'circle(105% at 72% 34%)',duration:0.8,ease:'power3.in'},T); tl.fromTo('#a',{scale:1},{scale:1.2,duration:0.8,ease:'power3.in',transformOrigin:'72% 34%'},T);
  ```
- **Duration**: 0.5 s to flag the subject, 0.8 s to open.
- **Pitfalls**: make the subject obvious first (pulse, ring). Not from the center (that is the stock iris), not on an image with two possible subjects.
- **Suited to**: ad yes · music video possible · jingle no · opener no.

#### T16 Split Stack · ●●● · bold, technical, urgent
- **What it is**: the frame splits into three horizontal strips and B comes in strip by strip, each at its own speed.
- **Narrative meaning**: topic changes and lists ("three things changed"); an editorial, structured feel. Good in a fast feature montage.
- **How to build it**: inside the shot; three copies of B clipped into thirds, same curve, increasing durations.
  ```js
  ['#b1','#b2','#b3'].forEach((s,i)=>tl.fromTo(s,{xPercent:100},{xPercent:0,duration:0.5+i*0.2,ease:'power4.out'},T+i*0.06));
  tl.fromTo('#a',{xPercent:0,filter:'brightness(1)'},{xPercent:-12,filter:'brightness(0.85)',duration:0.9,ease:'power2.in'},T);
  ```
- **Duration**: about 1 s.
- **Pitfalls**: align the strips with B's layout so no headline is split in two at rest. Too busy for a calm film; do not combine with other strip or blinds effects.
- **Suited to**: ad yes · music video yes · jingle possible · opener yes (chapters).

### Material family

#### T17 Paper Fold · ●○○ · warm, playful, nostalgic
- **What it is**: A folds in half like a sheet of paper, and the folded sheet drops away to reveal B.
- **Narrative meaning**: closing one chapter and opening the next (a report folded into a proposal). Friendly and analog.
- **How to build it**: inside the shot; A is cut into two halves, the top half pivots on its bottom edge (parent with `perspective: 1600px`), and the front and back faces swap at 90°.
  ```js
  tl.fromTo('#a-top',{rotationX:0},{rotationX:-180,duration:0.9,ease:'power2.inOut',transformOrigin:'50% 100%'},T); tl.set('#a-top .front',{opacity:0},T+0.45); tl.set('#a-top .back',{opacity:1},T+0.45);
  tl.fromTo('#a-sheet',{y:0,rotation:0},{y:1300,rotation:-6,duration:0.5,ease:'power3.in'},T+0.9);
  ```
- **Duration**: 1.4 s.
- **Pitfalls**: the face swap must land exactly at 90°, otherwise the fold flickers. Too slow for launch energy; never two folds per film.
- **Suited to**: ad yes · music video possible · jingle no · opener possible.

#### T18 Ink Bleed · ●○○ · mysterious, premium, warm
- **What it is**: a drop of ink falls on A and spreads with an organic edge until it covers the image, and B emerges.
- **Narrative meaning**: moments of commitment and craft (signing, approving, publishing). A welcome contrast in a very digital film.
- **How to build it**: inside the shot; blobs grow in a layer with a "goo" filter (`feDisplacementMap` + `feGaussianBlur` + alpha threshold).
  ```js
  tl.fromTo('#ink .blob',{scale:0},{scale:1,duration:1.2,ease:'power2.in',stagger:0.08},T);
  tl.fromTo('#b .title',{opacity:0,y:20},{opacity:1,y:0,duration:0.6,ease:'power3.out'},T+1.1);
  ```
- **Duration**: about 1.7 s.
- **Pitfalls**: needs a slow, calm track; fast ink looks like a splatter. One ink color only; not in the same film as a glitch or a dither.
- **Suited to**: ad yes · music video yes · jingle no · opener yes.

#### T19 Dither / Pixel Sort · ●●● · technical, nostalgic, bold
- **What it is**: B replaces A through an ordered dither: a wave of big pixels sweeps the image, led by a band of colored streaks.
- **Narrative meaning**: technical moments (data being processed, an AI "thinking", a system rebuilding itself). A retro-digital accent.
- **How to build it**: inside the shot; four copies of B, each masked to one cell of a 2×2 Bayer pattern, revealed with an offset.
  ```js
  [0,1,2,3].forEach(i=>tl.fromTo('#b'+i,{clipPath:'inset(0% 100% 0% 0%)'},{clipPath:'inset(0% 0% 0% 0%)',duration:0.9,ease:'none'},T+i*0.12));
  tl.fromTo('#sort-band',{x:-200},{x:1920,duration:0.9,ease:'none'},T);
  ```
- **Duration**: about 1.25 s.
- **Pitfalls**: big pixels only; a fine dither disappears under video compression. Once per film, never over small text that must stay readable.
- **Suited to**: ad possible · music video yes · jingle possible · opener no.

#### T20 Glass Refraction Wipe · ●○○ · premium, calm, technical
- **What it is**: a frosted glass pane crosses the frame; behind it, A turns into B, softened and distorted as the pane passes.
- **Narrative meaning**: understated, premium reveals (a new plan, a redesigned screen, a restrained before/after).
- **How to build it**: inside the shot; the pane and the reveal edge follow the same curve so the edge always stays inside the glass. Failing that, `blur-crossfade`.
  ```js
  tl.fromTo('#pane',{x:-640},{x:2120,duration:1.4,ease:'power2.inOut'},T); // pane: backdrop-filter blur(6px) saturate(1.5)
  tl.fromTo('#b',{clipPath:'inset(0% 100% 0% 0%)'},{clipPath:'inset(0% 0% 0% 0%)',duration:1.4,ease:'power2.inOut'},T);
  ```
- **Duration**: 1.4 s.
- **Pitfalls**: `backdrop-filter` is heavy to render; narrow pane, short move. Invisible on flat, empty scenes; do not combine with other blurry transitions.
- **Suited to**: ad yes · music video possible · jingle no · opener yes.

### Time family

#### T21 Freeze & Rewind Scrub · ●●○ · nostalgic, playful, technical
- **What it is**: A freezes, then rewinds at full speed, the clock running backward, to the earlier moment that becomes B.
- **Narrative meaning**: cause stories ("let's go back to 9:42"), flashbacks, "how did we get here" openings.
- **How to build it**: inside the shot; reverse A's animation with a second `fromTo`, step the clock back, then land on B.
  ```js
  tl.fromTo('#line',{clipPath:'inset(0% 0% 0% 0%)'},{clipPath:'inset(0% 62% 0% 0%)',duration:0.7,ease:'power2.in'},T);
  tl.fromTo('#clock',{yPercent:-80},{yPercent:0,duration:0.7,ease:'steps(4)'},T); tl.fromTo('#b .marker',{scale:0},{scale:1,duration:0.4,ease:'back.out(2)'},T+0.7);
  ```
- **Duration**: about 1.1 s.
- **Pitfalls**: the rewind must reverse a move the viewer has just seen, otherwise it looks like a bug. Once per film; no VHS noise for a premium brand.
- **Suited to**: ad yes · music video yes · jingle no · opener no.

#### T22 Speed Ramp · ●●● · urgent, bold, festive
- **What it is**: the motion slows almost to a stop, launches into a blurred streak through the change, then returns to normal speed in B.
- **Narrative meaning**: covering a distance or a stretch of time in one breath ("from plan to launch"), the music drop.
- **How to build it**: inside the shot; one long track, three chained `fromTo` calls (slow, acceleration, deceleration), plus a blurred copy at the peak. Failing that, a pass-through blur with `blur-crossfade`.
  ```js
  tl.fromTo('#track',{x:0},{x:-240,duration:1.2,ease:'none'},T-1.2); tl.fromTo('#track',{x:-240},{x:-10800,duration:0.65,ease:'expo.in',immediateRender:false},T);
  tl.fromTo('#track',{x:-10800},{x:-11500,duration:0.55,ease:'expo.out',immediateRender:false},T+0.65);
  ```
- **Duration**: 1.2 s of slow motion, then 1.2 s of pass-through.
- **Pitfalls**: you need continuous motion on both sides. One or two per film, on the biggest musical moments, never next to a whip pan (T10).
- **Suited to**: ad yes · music video yes · jingle yes · opener no.

#### T23 Time-lapse Tick · ●●○ · trustworthy, warm, nostalgic
- **What it is**: a clock or calendar ticks through hours or days while the content grows along with it, and the ticking stops on B.
- **Narrative meaning**: results over time ("a week later", "Friday"). Time itself becomes the proof.
- **How to build it**: inside the shot; calendar and bars in steps (`steps()`), clock hand rotating continuously over the same window.
  ```js
  tl.fromTo('#hand',{rotation:0},{rotation:1440,duration:1.2,ease:'power2.inOut'},T);
  tl.fromTo('#days',{yPercent:0},{yPercent:-80,duration:1.2,ease:'steps(4)'},T); tl.fromTo('#bars .bar',{scaleY:0},{scaleY:1,duration:0.01,ease:'none',stagger:0.3},T+0.3);
  ```
- **Duration**: 1.2 s.
- **Pitfalls**: the content must change over time, not just the clock. It suggests waiting, so not for an instant result; not alongside a speed ramp.
- **Suited to**: ad yes · music video possible · jingle no · opener possible.

#### T24 Loop Seam · ●○○ · calm, premium, playful
- **What it is**: the film's last move lands exactly on its first frame, and the loop runs with no visible seam.
- **Narrative meaning**: booth screens, social loops, website hero videos, on-air branding: anything that repeats, often without sound.
- **How to build it**: inside the shot; write the ending like the beginning (the end value of the last tween is the start value of the first frame). Ambient moves complete whole cycles over the loop's duration.
  ```js
  tl.fromTo('#strip',{yPercent:0},{yPercent:-33.333,duration:0.8,ease:'power3.inOut'},1); tl.fromTo('#strip',{yPercent:-33.333},{yPercent:-66.667,duration:0.8,ease:'power3.inOut',immediateRender:false},2.6);
  tl.fromTo('#orbit',{rotation:0},{rotation:360,duration:DUR,ease:'none'},0);
  ```
- **Duration**: the length of the loop; the seam itself lasts zero frames.
- **Pitfalls**: everything must match at the seam (position, color, grain, particle phase). Do not hide a bad seam with a fade: it shows on every pass. Check by comparing the first and last frames of the render (the original repository ships `loop_check.py`, which motion-barel does not include).
- **Suited to**: ad yes (loop) · music video no · jingle possible (looping on-air branding) · opener no.

## Transitions and their effect on rhythm

| Transition | Effect on rhythm |
|---|---|
| T01 Match Cut: Shape | Seamless continuity; reframes the meaning without slowing down. |
| T02 Match Cut: Motion | Extends the momentum; slight acceleration. |
| T03 Graphic Match: Color | Punctuates; opens a chapter. |
| T04 Beat Cut with Hold-frame | Suspends for half a second, then hits: a strong restart. |
| T05 Object Carry | Ties scenes together; slows slightly (the eye follows the object). |
| T06 Type Carry | A breath; measured pace. |
| T07 Cursor Carry | Explainer pace, measured and readable. |
| T08 Line-to-Horizon | An exhale; slows down after a peak. |
| T09 Push-Through | Speeds up; a dive. |
| T10 Whip Pan with Motion Blur | A whip crack; sharp acceleration. |
| T11 Dolly-Out Reveal | Widens; a pause for scale. |
| T12 Parallax Slide | Steady forward motion; a sense of journey. |
| T13 Product-Shape Mask | A peak reveal moment. |
| T14 Text Mask | Stops on a word, then opens up. |
| T15 Focal Iris | Narrows attention; focuses. |
| T16 Split Stack | Chops and structures; speeds up. |
| T17 Paper Fold | Turns the page; slows down. |
| T18 Ink Bleed | Slows down a lot; solemn. |
| T19 Dither / Pixel Sort | Jolts; a nervous accent. |
| T20 Glass Refraction Wipe | Glides; slows down gently. |
| T21 Freeze & Rewind Scrub | Breaks the chronology; suspends, then restarts. |
| T22 Speed Ramp | Compresses time; energy peak. |
| T23 Time-lapse Tick | Speeds up story time without losing the eye. |
| T24 Loop Seam | Removes the ending; seamless loop. |
| `crossfade` (assembler) | Softens; neutral. |
| `blur-crossfade` (assembler) | Softens; dreamy tone. |
| `push-slide` (assembler) | Moves forward; keeps things flowing. |
| `zoom-through` (assembler) | Speeds up; dives. |
| `squeeze` (assembler) | Punctuates; lively tone (check in preview). |

## Logging transitions in the storyboard register

The `scripts/variety_audit.py` audit reads the `transition_out` column. For it to recognize the family, write the names in lowercase with hyphens:

`match-cut-shape`, `match-cut-motion`, `graphic-match-color`, `beat-cut-with-hold-frame`, `object-carry`, `type-carry`, `cursor-carry`, `line-to-horizon`, `push-through`, `whip-pan-with-motion-blur`, `dolly-out-reveal`, `parallax-slide`, `product-shape-mask`, `text-mask`, `focal-iris`, `split-stack`, `paper-fold`, `ink-bleed`, `dither-pixel-sort`, `glass-refraction`, `freeze-rewind-scrub`, `speed-ramp`, `time-lapse-tick`, `loop-seam`.

- Without the original repository's `docs/transitions/data.json` file, the audit classifies by keywords. Verified: all 24 names above land in the right family, as long as you write `glass-refraction` and not `glass-refraction-wipe` (the word "wipe" would file it under mask instead of material).
- On the assembler side: `crossfade`, `blur-crossfade`, `push-slide` and `squeeze` count as basic ("stock") transitions; `zoom-through` is counted in the camera family because of the word "zoom".
- A deliberate straight cut: `motif:cut`. Watch out: the audit files it under the "cut" family, so among the narrative ones. A film made only of `motif:cut` would pass the "at least one narrative transition" check without having any. Your eye has to make the call.
- The values `-`, `none`, `end` and `loop` do not count as cuts.
