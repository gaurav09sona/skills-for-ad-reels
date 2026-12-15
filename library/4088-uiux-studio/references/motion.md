# Motion and animation

Sources: Val Head, *Animation in Design Systems* (Adobe, 2019), referred to here as **Head**;
Zajno, *Motion Graphic Design & Animation Principles* (motion.zajno.com), referred to as
**Zajno**. The numeric starter tokens near the end are general industry practice (Material,
Carbon, Apple HIG conventions), **not** from either source; they are labelled that way so you
never attribute a number to a book that does not contain it.

## Contents
1. Why animate at all
2. Motion principles: the "why" layer
3. Building blocks: durations, properties, easing
4. Choreography
5. The technique catalogue (Zajno)
6. Named effects and tokens
7. Starter tokens (general practice)
8. Accessibility and performance
9. Implementation by stack
10. Handing motion to developers

---

## 1. Why animate at all

Every animation needs a job. Zajno lists the jobs UI motion does well:
- draws attention to the detail the user should notice next, and guides the eye from one key
  element to the next;
- helps people navigate: shows where something came from and where it went;
- hints at how an element works (a slider that peeks, a card that tilts when it can be dragged);
- helps people unpack dense information by revealing it in order;
- makes the experience memorable and carries the brand's mood (a fitness brand moves
  differently from an architecture studio).

Zajno also separates **real-time** motion (it follows the finger or cursor as the user acts:
drag, swipe, scroll-scrub) from **non-real-time** motion (it plays after the action: a toast
sliding in after "Save"). Real-time motion must track input with no lag; non-real-time motion
is where duration and easing choices live.

If an animation has no job from this list, cut it. Head's point is the same from the other
side: stating a stance on motion, including "we don't use it here", beats a mishmash.

## 2. Motion principles: the "why" layer

Head: motion principles are the high-level statements that every animation in the product is
measured against. They cover the purpose of motion and the emotion it should convey. Write them
before picking a single easing curve.

**Where principles come from** (use whichever exists):
- the brand's existing design principles, translated to motion ("We simplify" becomes "motion
  is clear and to the point and never distracts from the main task");
- voice-and-tone guidelines: the traits the copy aims for can be expressed in motion;
- a motion audit of an existing product (section 6).

**Three brand attributes.** Head recommends working from three attribute words; that is enough
to focus, not so many that they blur. The interview's "three words for how it should feel" is
this input. Translate each word into motion qualities. For example, "friendly, charming, clear"
suggests a touch of overshoot or follow-through for warmth while keeping the path straight and
the action readable.

**A good principle can be argued with.** Two tests from Head:
1. It has a meaningful opposite. "Motion should not distract" works because distracting motion
   exists.
2. It is objective enough to settle a debate. "All motion is good motion" fails; "animation
   helps users reach their goals" can be checked against a real flow.

Principles turn "do you like it?" into "does it meet principle X?", which is the whole point.

Reference systems Head cites: Microsoft Fluent (physical, functional, continuous,
contextual), Adobe Spectrum (purposeful, intuitive, seamless), IBM Carbon (separate
*productive* and *expressive* motion), Audi (a declaration of dynamic premium character),
Material Design, Firefox Photon (one duration, one curve).

**Productive vs expressive** (Carbon, via Head). If one product has both task-focused screens
and marketing or onboarding moments, define two motion sets. Productive is quick and quiet for
repeated tasks; expressive is slower and more dramatic for moments you want noticed. A
finance app's transaction list and its "you balanced your budget" celebration should not share
a curve.

## 3. Building blocks: durations, properties, easing

Head names three building blocks that give everyone smart defaults so nobody hand-tunes every
animation: **duration, animated properties, easing.**

### Duration (Head's best practices)
- Short durations for simple, small changes (a fade, a color change).
- Longer durations for complex or large movement (page transitions, things travelling on or
  off screen).
- The right timing changes with viewport size: bigger screens mean longer travel distances,
  so they need a little more time.
- Ship durations as design tokens.

### Animated properties
Decide which properties the system animates: opacity, position (translate), scale, rotation,
color, blur, clip/mask, shape. Keeping a short list keeps motion consistent. Zajno notes that
using different property sets on neighbours helps people tell them apart: one element fades
and moves while the one beside it only fades.

### Easing (Head's top advice: make your own curves)
- Do not ship the CSS defaults (`ease`, `ease-in-out`). Custom curves build "motion equity", a
  recognisable brand feel (Sarah Drasner's term, quoted by Head).
- Three curves cover nearly everything:
  - **ease-out** (decelerates to a stop) for things **entering** the view;
  - **ease-in** (accelerates away) for things **leaving** the view;
  - **ease-in-out** for moving from **one point to another** on screen.
- Mark one as the default for when in doubt (Carbon and Pluralsight do this).
- Follow the operating system's native curves for OS components (sheets, navigation pushes);
  use your custom curves for your own components.
- **Easing hierarchy:** add one more dramatic curve reserved for emphasis, like a heavier
  weight in a type scale.
- Starting point if stuck: Penner's easing equations (easings.net), grouped in in/out/in-out
  threes.
- Document each curve with a visual of the curve, the token name, and code for each platform
  (CSS cubic-bezier, iOS, Android, After Effects velocities).

Zajno's easing vocabulary, for describing a feel:
- **Linear:** constant speed. Feels mechanical. Use only for continuous loops, progress bars and
  color or opacity cross-fades.
- **Ease:** slight acceleration and deceleration.
- **Ease-in:** slow start, fast finish.
- **Ease-out:** fast start, gentle stop.
- **Cubic:** longer acceleration and deceleration phases, so the middle feels fast.
- **Slow in, slow out:** the classic animation principle: spend more frames at the start and end
  of a move to give it life.

### Motion study (Head) to find the brand's curves
Animate a plain circle three ways (a fade, a scale, a point-to-point move). Try candidate
curves against the three brand words until the feel matches. Then try them in a prototype in
context, and show colleagues early. A CodePen or a tiny HTML file is enough. When designing for
the user, offer to build this study so they can *see* the candidates side by side.

## 4. Choreography

Head: choreography matters whenever more than one element or property moves at once.

- **Entrances inform exits.** If a panel enters from the bottom, it leaves to the bottom. That
  builds a spatial model ("it lives just below the screen") and the UI becomes navigable by
  feel. In RTL layouts, horizontal directions mirror too.
- **Sequencing.** Simple: everything starts and ends together. Complex (things leaving while
  others arrive): let exits lead, then entrances follow, so the eye can follow the action. Decide
  how elements that persist through a transition behave; continuity keeps the transition
  readable.
- **Overlapping action / stagger.** Offset each item in a group slightly instead of making each
  wait for the previous to finish. It feels organic and shows the items are related. Zajno says
  the same: a slight delay between objects creates softness and layering, signals hierarchy,
  and gives each element its moment.
- **Follow-through** (Disney, via Zajno): parts of an object stop at different times; trailing
  parts settle a beat after the main body.
- **Motion paths.** Curved paths read as organic and soft; straight paths read as efficient,
  urgent and harsher. Pick per brand. Carbon keeps paths on the grid and never diagonal.

## 5. The technique catalogue (Zajno)

Use these names in specs; each comes with the job it does.

| Technique | What it is | Use it for | Watch out |
| --- | --- | --- | --- |
| Offset and delay | Small time offsets between elements | Hierarchy, softness, revealing a list in reading order | Long staggers make people wait; cap the total |
| Fade in / out | Opacity transition | The most flexible show/hide; best paired with a small move or scale | Fade alone can feel limp; several at once need a stagger |
| Transform and morph | One shape becomes another (round icon becomes full image) | Continuity between screens, keeping focus on a key object (shared-element / hero transitions) | Both shapes must be clearly the "same thing" |
| Masking | A shape reveals an image through it; the image can move or scale inside | Soft, spatial image reveals; pairs well with morph | Keep the masked image's motion subtle |
| Dimension | Floating depth: layered cards, objects receding | Narrative, card stacks, flipping through records | Depth must not hide content |
| Parallax | Layers move at different speeds; farther layers move less | A sense of space; subtle cursor parallax as a finishing touch on minimal designs | Vestibular trigger; disable under reduced motion |
| Zoom | Camera moves into or out of an object | Continuity, depth, hinting at off-screen content, showing a product from several angles | Large zooms are a vestibular trigger |

## 6. Named effects, audits and tokens

**Motion audit (Head)**, for an existing product:
1. Scope one product at a time.
2. Collect every animation (screen recordings plus a written description), including
   sign-up, logged-in areas and empty and error states.
3. For each, note: purpose, properties animated, the effect, and the personality it conveys.
4. Group them by primary purpose (entrances/exits, state changes, reveals, emphasis...). Use as
   few groups as logically possible; that is where the patterns surface.
5. Per group, compare durations and curves. Consolidate arbitrary variety into a few purposeful
   tokens. If the audit shows the current motion is wrong, it is fine to start over.

**Named effects.** A small library of named animations (Fluent-style "molecules" such as
`fadeIn` and `slideUp`, or purpose-level effects such as Audi's show/hide, transform, shift and
superimpose). Keep it as small as possible: every effect is maintenance.

**Design tokens.** Durations and easing curves are the obvious tokens. Name by purpose or
size, not by value (`motion.duration.short`, `motion.easing.enter`), so values can be tuned
without renaming.

**Ship in versions.** Head: a v1 with principles plus duration and easing tokens already
gets most of the benefit. Iterate after talking to the people using it.

## 7. Starter tokens (general practice, not from Head or Zajno)

Use these as a default when the user has no brand motion yet, then tune them with a motion
study.

| Token | Value | Typical use |
| --- | --- | --- |
| `duration.instant` | 0-50 ms | Color/state changes on press |
| `duration.short` | 100-150 ms | Hover, toggles, small fades |
| `duration.medium` | 200-300 ms | Dropdowns, cards, modals on mobile |
| `duration.long` | 300-500 ms | Page/screen transitions, large surfaces |
| `duration.expressive` | 500-1000 ms | Hero reveals, onboarding, celebrations (expressive set only) |
| `stagger.step` | 30-60 ms per item | Lists and grids; cap the whole sequence near 300-400 ms |

| Easing token | cubic-bezier | Use |
| --- | --- | --- |
| `easing.standard` (in-out) | `0.2, 0, 0, 1` | Point-to-point moves, default |
| `easing.enter` (out) | `0, 0, 0, 1` or `0.16, 1, 0.3, 1` | Elements entering |
| `easing.exit` (in) | `0.3, 0, 1, 1` | Elements leaving |
| `easing.emphasis` (overshoot) | `0.34, 1.56, 0.64, 1` | Playful brands, success moments |

Rules of thumb from the same practice:
- Exits run a bit shorter than entrances (around 75% of the entrance time).
- Tablets and desktops travel farther, so add roughly 20-30%. Small watches and phones get less.
- Anything over about 500 ms in a productive flow starts to feel like waiting.
- Springs (iOS, Framer Motion, Flutter physics) are a good fit for real-time, gesture-driven
  motion, because they keep the finger's velocity.

## 8. Accessibility and performance

- **Respect reduced-motion settings.** On the web use `prefers-reduced-motion`; on iOS
  "Reduce Motion"; on Android "Remove animations"; in Flutter
  `MediaQuery.disableAnimations`. Replace movement (slide, parallax, zoom, scroll-jacking)
  with a short cross-fade or an instant change. Never just switch information off.
- **No flashing** more than three times per second (WCAG 2.3.1).
- **Let people pause** anything that auto-plays for more than 5 seconds (WCAG 2.2.2).
- **Vestibular triggers:** large-scale parallax, big zooms, spinning and scroll-hijacking.
  Keep them small, or behind the reduced-motion switch.
- **Doherty threshold** (Built for Mars): slow interfaces bore people. Respond to input
  immediately (aim for under about 100 ms visual feedback); an animation must never delay the
  response itself. Show the pressed state at once and animate around it.
- **Performance:** on the web, animate only `transform` and `opacity` (and `filter`
  sparingly); avoid animating width, height, top and left. Use `will-change` only during the
  animation. Keep 60 fps on a mid-range phone, and test on one.
- **Scroll storytelling:** keep the content readable without the animation (progressive
  enhancement). Do not trap the scroll wheel; scrubbed animation should follow native scrolling.

## 9. Implementation by stack

| Stack | Small UI motion | Sequenced and scroll motion | Vector and character animation | 3D |
| --- | --- | --- | --- | --- |
| Plain web | CSS transitions, `@keyframes`, View Transitions API | GSAP + ScrollTrigger, CSS scroll-driven animations | Lottie, Rive | Three.js, model-viewer, Spline |
| React / Next.js | CSS, Framer Motion (`motion`) | Framer Motion, GSAP | Lottie, Rive | React Three Fiber + drei |
| Flutter | Implicit animations (`AnimatedContainer`...), `Curves.*` | `AnimationController`, `Hero`, `flutter_animate` | Rive, Lottie | `flutter_scene`, `model_viewer_plus` |
| iOS (SwiftUI) | `.animation`, springs | `matchedGeometryEffect`, `PhaseAnimator` | Rive, Lottie | SceneKit / RealityKit |
| Android (Compose) | `animate*AsState` | `AnimatedContent`, shared element transitions | Rive, Lottie | Filament, SceneView |

## 10. Handing motion to developers

Head's teams most often ask "how do I tell engineers the details?" Spec every animation as:

```
Element:   Product card (grid)
Trigger:   Enters viewport (once)
Property:  opacity 0 -> 1, translateY 16px -> 0
Duration:  motion.duration.medium (240 ms)
Easing:    motion.easing.enter
Delay:     stagger.step x index (40 ms), cap at 320 ms
Reduced:   opacity only, 120 ms, no translate
RTL:       unchanged (vertical move)
```

A visual of the curve and a recorded prototype beat any amount of prose: show *and* tell.
