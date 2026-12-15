---
name: gsap
description: >
  Use this skill for ANY task involving GSAP (GreenSock Animation Platform) — including animations,
  scroll-based effects, SVG animation, text animation, UI transitions, drag-and-drop, morphing,
  motion paths, and interactive motion design. Trigger this skill whenever the user mentions:
  GSAP, GreenSock, ScrollTrigger, animation library, tweens, timelines, scroll animation,
  SplitText, Flip plugin, DrawSVG, MorphSVG, MotionPath, Draggable, smooth scrolling, page
  animations, hero animations, scroll-driven UI, entrance animations, exit animations, parallax,
  pinning, scrubbing, stagger animations, or any web animation that needs to be production-grade.
  ALWAYS use this skill before writing a single line of GSAP code — it tells you exactly which
  plugin to use, which docs to read first, and how to avoid the most common mistakes.
---

# GSAP Animation Skill

**CRITICAL WORKFLOW**: Before writing ANY GSAP code, follow this process:
1. **Identify** what type of animation is needed (scroll, text, SVG, UI, etc.)
2. **Find the right plugin** using the Plugin Selector below
3. **Read the documentation link** for that plugin before coding
4. **Apply the patterns** from this skill

This skill contains the full knowledge base from the entire GSAP v3 documentation (v3.14.2).

---

## 📚 Quick Reference — Official Docs

| Resource | URL |
|----------|-----|
| **Docs Home** | https://gsap.com/docs/v3/ |
| **Installation** | https://gsap.com/docs/v3/Installation |
| **Cheatsheet** | https://gsap.com/cheatsheet |
| **Ease Visualizer** | https://gsap.com/docs/v3/Eases |
| **Getting Started** | https://gsap.com/resources/get-started |
| **Common Mistakes** | https://gsap.com/resources/mistakes |
| **Position Parameter** | https://gsap.com/resources/position-parameter |
| **Keyframes Guide** | https://gsap.com/resources/keyframes |
| **Accessibility** | https://gsap.com/resources/a11y |
| **React Guide** | https://gsap.com/resources/React |
| **SVG Guide** | https://gsap.com/resources/svg |

---

## 🔌 Plugin Selector — Read This First

Use this table to identify which plugin to use, then **fetch the doc link before coding**.

| Goal | Plugin | Doc Link |
|------|--------|----------|
| Scroll-triggered animations | **ScrollTrigger** | https://gsap.com/docs/v3/Plugins/ScrollTrigger/ |
| Smooth scrolling | **ScrollSmoother** | https://gsap.com/docs/v3/Plugins/ScrollSmoother/ |
| Scroll to a position | **ScrollToPlugin** | https://gsap.com/docs/v3/Plugins/ScrollToPlugin |
| Split text into chars/words/lines | **SplitText** | https://gsap.com/docs/v3/Plugins/SplitText/ |
| Scramble/decode text effect | **ScrambleText** | https://gsap.com/docs/v3/Plugins/ScrambleTextPlugin |
| Replace text content | **TextPlugin** | https://gsap.com/docs/v3/Plugins/TextPlugin |
| Layout transition animations | **Flip** | https://gsap.com/docs/v3/Plugins/Flip/ |
| Drag and drop | **Draggable** | https://gsap.com/docs/v3/Plugins/Draggable/ |
| Physics momentum/throw | **InertiaPlugin** | https://gsap.com/docs/v3/Plugins/InertiaPlugin/ |
| Scroll/touch/wheel detection | **Observer** | https://gsap.com/docs/v3/Plugins/Observer/ |
| Draw SVG strokes | **DrawSVG** | https://gsap.com/docs/v3/Plugins/DrawSVGPlugin |
| Morph SVG shapes | **MorphSVG** | https://gsap.com/docs/v3/Plugins/MorphSVGPlugin |
| Animate along a path | **MotionPath** | https://gsap.com/docs/v3/Plugins/MotionPathPlugin |
| Edit path in browser | **MotionPathHelper** | https://gsap.com/docs/v3/Plugins/MotionPathHelper |
| 2D physics (gravity, friction) | **Physics2D** | https://gsap.com/docs/v3/Plugins/Physics2DPlugin |
| Physics on any property | **PhysicsProps** | https://gsap.com/docs/v3/Plugins/PhysicsPropsPlugin |
| Debug/visualize timelines | **GSDevTools** | https://gsap.com/docs/v3/Plugins/GSDevTools |
| Animate PixiJS objects | **PixiPlugin** | https://gsap.com/docs/v3/Plugins/PixiPlugin/ |
| Animate EaselJS canvas | **EaselPlugin** | https://gsap.com/docs/v3/Plugins/EaselPlugin |
| Animate CSS stylesheet rules | **CSSRulePlugin** ⚠️ deprecated | https://gsap.com/docs/v3/Plugins/CSSRulePlugin/ |
| Custom ease curve | **CustomEase** | https://gsap.com/docs/v3/Eases/CustomEase |
| Custom bounce with squash | **CustomBounce** | https://gsap.com/docs/v3/Eases/CustomBounce |
| Custom wiggle/oscillate | **CustomWiggle** | https://gsap.com/docs/v3/Eases/CustomWiggle |
| Rough/jagged ease | **RoughEase** | https://gsap.com/docs/v3/Eases/RoughEase |
| Slow-motion ease | **SlowMo** | https://gsap.com/docs/v3/Eases/SlowMo |
| Scale-compensating ease | **ExpoScaleEase** | https://gsap.com/docs/v3/Eases/ExpoScaleEase |
| Stepped animation | **SteppedEase** | https://gsap.com/docs/v3/Eases/SteppedEase |
| React integration | **useGSAP** | https://gsap.com/resources/React |

For detailed reference on all 34 plugins → see `references/plugins-deep.md`

---

## ⚡ Installation

```bash
npm install gsap
```

```js
// NPM / ES Module
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";
gsap.registerPlugin(ScrollTrigger, SplitText); // ALWAYS register before use
```

```html
<!-- CDN (quick prototyping) -->
<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/ScrollTrigger.min.js"></script>
```

**⚠️ CRITICAL**: Always `gsap.registerPlugin()` before using any plugin or tree-shaking will silently drop it in production builds. Register once at the top of your entry file.

Full installation options → https://gsap.com/docs/v3/Installation

---

## 🎯 Core Concepts — Tween

Docs: https://gsap.com/docs/v3/GSAP/Tween | https://gsap.com/docs/v3/GSAP/gsap.to()

```js
// to() — animate TO these values (most common)
gsap.to(".box", { x: 200, opacity: 1, duration: 1, ease: "power2.out" });

// from() — animate FROM these values to current
gsap.from(".box", { x: -200, opacity: 0, duration: 1 });

// fromTo() — define BOTH start and end explicitly (use when from() causes issues)
gsap.fromTo(".box", { x: -200, opacity: 0 }, { x: 0, opacity: 1, duration: 1 });

// set() — instant property setter (zero-duration tween)
gsap.set(".box", { x: 0, opacity: 0 });
```

### All Special Properties

```js
gsap.to(target, {
  // Timing
  duration: 1,        // seconds (default: 0.5)
  delay: 0.5,         // seconds before starting
  
  // Easing
  ease: "power2.out", // default: "power1.out"
  
  // Repeating
  repeat: 2,          // -1 for infinite
  repeatDelay: 1,     // seconds between repeats
  repeatRefresh: true,// re-records start/end on each repeat (for dynamic values)
  yoyo: true,         // A→B→A→B pattern
  yoyoEase: "power1.in", // different ease for yoyo direction
  
  // Staggering (multiple targets)
  stagger: 0.1,       // seconds between each target's start
  
  // Control
  paused: true,       // don't autoplay
  reversed: false,    // start reversed
  overwrite: "auto",  // "auto" | true | false — handle conflicting tweens
  immediateRender: false, // from/fromTo tweens render immediately by default
  lazy: true,         // batches writes for performance
  inherit: true,      // inherit defaults from parent timeline
  
  // Starting values (even for non-animated props)
  startAt: { x: -100, opacity: 0 },
  
  // Callbacks
  onComplete: () => {},
  onStart: () => {},
  onUpdate: () => {},
  onRepeat: () => {},
  onReverseComplete: () => {},
  onInterrupt: () => {},        // fired when killed mid-animation
  // Each callback has a corresponding Params array:
  onCompleteParams: ["param1"],
  
  // Identification
  id: "my-tween",     // for gsap.getById()
  data: {},           // arbitrary data attached to instance
  
  // Keyframes (multiple states in one tween)
  keyframes: [
    { x: 100, duration: 1 },
    { y: 200, duration: 0.5, ease: "bounce" },
  ],
  
  // Modifiers (live value interception)
  modifiers: {
    x: (value) => Math.round(value / 10) * 10, // snap x to tens
  },
  
  // Snapping
  snap: "x,y",        // snap to nearest integer
  snap: { x: 20 },   // snap to increments of 20
  snap: { x: [0, 50, 100], radius: 10 }, // snap to array values within radius
});
```

### Function-Based Values

```js
// Function called once per target — enables dynamic/randomized values
gsap.to(".box", {
  x: (index, target, targets) => index * 100,
  y: "random(-200, 200)",         // built-in random string syntax
  rotation: "random([0,90,180])", // random from array
  duration: "random(0.5, 1.5)",
});
```

### Tween Control

```js
const tween = gsap.to(".box", { x: 500, paused: true });
tween.play();
tween.pause();
tween.reverse();
tween.resume();           // respects current direction
tween.restart();
tween.seek(0.5);          // jump to 0.5 seconds
tween.progress(0.5);      // jump to halfway
tween.timeScale(2);       // double speed
tween.kill();             // immediately destroy
tween.revert();           // kill + restore to pre-animation state
tween.invalidate();       // re-record start values
tween.then(() => {});     // Promise support

// Chaining is supported
tween.timeScale(2).reverse();
```

Tween properties/methods reference → https://gsap.com/docs/v3/GSAP/Tween

---

## 🎬 Timelines

Docs: https://gsap.com/docs/v3/GSAP/Timeline | https://gsap.com/resources/getting-started/timelines

```js
const tl = gsap.timeline({
  defaults: { duration: 1, ease: "power2.out" }, // inherited by children
  delay: 0.5,
  repeat: -1,
  yoyo: true,
  paused: true,
  onComplete: () => console.log("done"),
  smoothChildTiming: false,   // reposition children to maintain smooth playback
  autoRemoveChildren: false,  // auto-kill children after they finish
});

// Add tweens — they sequence automatically
tl.to(".box1", { x: 200 })
  .to(".box2", { y: 100 })
  .from(".box3", { opacity: 0 });
```

### Position Parameter — THE Most Important Timeline Concept

Docs: https://gsap.com/resources/position-parameter

```js
tl.to(el, { x: 100 })              // end of timeline (default)
  .to(el, { y: 100 }, 2)           // absolute: exactly 2s from start
  .to(el, { x: 0 }, "+=1")         // gap: 1s after prev end
  .to(el, { y: 0 }, "-=0.5")       // overlap: 0.5s before prev end
  .to(el, { opacity: 1 }, "<")     // same start as prev animation
  .to(el, { scale: 2 }, ">")       // same end as prev animation
  .to(el, { rotation: 90 }, "<0.5") // 0.5s after start of prev
  .to(el, { skewX: 10 }, ">-0.2")  // 0.2s before end of prev
  .to(el, { color: "red" }, "myLabel")       // at label
  .to(el, { color: "blue" }, "myLabel+=1")   // 1s after label
  .to(el, { x: 50 }, "-=25%")      // overlap by 25% of inserting anim duration
  .to(el, { y: 50 }, "<25%")       // 25% into previous anim's duration
  .addLabel("scene2", 3)            // place a label at 3s
  .call(myFunc, null, "scene2")     // call function at label
  .addPause("scene2+=1");           // pause timeline 1s after scene2
```

### Nesting Timelines

```js
function buildScene1() {
  const tl = gsap.timeline();
  tl.to(".hero", { opacity: 1 }).to(".title", { y: 0 });
  return tl;
}

function buildScene2() {
  const tl = gsap.timeline();
  tl.to(".section", { x: 0 }).to(".text", { opacity: 1 });
  return tl;
}

const master = gsap.timeline()
  .add(buildScene1())
  .add(buildScene2(), "-=0.5"); // overlap scene2 by 0.5s
```

---

## 🖱️ ScrollTrigger

Docs: https://gsap.com/docs/v3/Plugins/ScrollTrigger/ | Mistakes: https://gsap.com/resources/st-mistakes

```js
gsap.registerPlugin(ScrollTrigger);

// Simple: just trigger once
gsap.to(".box", {
  scrollTrigger: ".box", // shorthand — triggers when .box enters viewport
  x: 500,
});

// Advanced: full config
gsap.to(".box", {
  x: 500,
  scrollTrigger: {
    trigger: ".box",           // element that triggers
    start: "top center",       // [trigger position] [viewport position]
    end: "bottom top",         // when ScrollTrigger ends
    scrub: true,               // link to scrollbar (true or seconds to lag)
    pin: true,                 // pin trigger element during scroll
    pinSpacing: true,          // add space for pin (default: true)
    markers: true,             // DEV ONLY — shows start/end markers
    toggleActions: "play pause resume reset", // onEnter onLeave onEnterBack onLeaveBack
    // action values: "play" | "pause" | "resume" | "reset" | "restart" | "complete" | "reverse" | "none"
    toggleClass: "is-active",  // add class while active
    id: "my-trigger",          // for ScrollTrigger.getById()
    once: true,                // kill after first trigger
    invalidateOnRefresh: true, // re-record animation start values on refresh
    refreshPriority: 1,        // higher = calculated sooner (fix pin ordering)
    anticipatePin: 1,          // prevent flash when pinning fast scroll
    horizontal: true,          // horizontal scroll mode
    endTrigger: "#section-end",// different element for end position
    containerAnimation: tweenRef, // for horizontal scroll sections
    fastScrollEnd: 2500,       // force complete if scroll velocity exceeds px/s
    preventOverlaps: true,     // prevent adjacent STs from overlapping
    pinReparent: true,         // move pinned el to <html> (overflow: hidden fix)
    pinType: "transform",      // "transform" | "fixed"
    pinnedContainer: ".wrapper", // if inside a pinned container
    
    // Callbacks
    onEnter: (self) => {},
    onLeave: (self) => {},
    onEnterBack: (self) => {},
    onLeaveBack: (self) => {},
    onUpdate: (self) => {
      console.log(self.progress, self.direction, self.velocity);
    },
    onToggle: (self) => {},
    onRefresh: (self) => {},
    onScrubComplete: (self) => {},
  }
});

// ScrollTrigger on a timeline
const tl = gsap.timeline({
  scrollTrigger: {
    trigger: ".container",
    start: "top top",
    end: "+=500",
    scrub: 1,
    pin: true,
    snap: {
      snapTo: "labels",
      duration: { min: 0.2, max: 3 },
      delay: 0.2,
      ease: "power1.inOut",
    },
  }
});
tl.addLabel("start")
  .to(".title", { y: -100 })
  .addLabel("middle")
  .to(".image", { scale: 1.5 })
  .addLabel("end");

// Standalone (no animation needed)
ScrollTrigger.create({
  trigger: "#section",
  start: "top 80%",
  onEnter: () => console.log("entered"),
});

// Batch for scroll-reveal patterns (much better than looping ScrollTrigger.create)
ScrollTrigger.batch(".card", {
  onEnter: (elements) => {
    gsap.from(elements, { opacity: 0, y: 60, stagger: 0.1 });
  },
});

// Static methods
ScrollTrigger.refresh();     // recalculate all positions (call after layout changes)
ScrollTrigger.getAll();      // array of all instances
ScrollTrigger.getById("id"); // get by id
ScrollTrigger.killAll();     // kill all instances
ScrollTrigger.saveStyles(".panel"); // save styles for responsive reset
ScrollTrigger.normalizeScroll(true); // prevent mobile browser bar resize jitter

// Start/end syntax
"top bottom"     // when top of trigger hits bottom of viewport
"center center"  // centers align
"80% 20%"        // percentages
"+=300"          // 300px past previous position
"bottom+=200px"  // bottom of trigger + 200px
"clamp(bottom top)" // clamp so it never goes outside page bounds
```

**⚠️ TOP ScrollTrigger MISTAKES** (read before using):
1. **Never nest ScrollTriggers inside timeline tweens** — ST can't control both timeline AND scroll. Apply ST to the parent timeline or use independent tweens.
2. **Two `to()` tweens animating same element at different scroll positions** — the 2nd records the 1st's end as its start, causing a jump. Fix: use `immediateRender: false` on 2nd, or `fromTo()`, or single timeline ST.
3. **One ScrollTrigger for multiple sections** — use a loop, each section needs its own ST.
4. **Static `end` value when element height could change** — use function: `end: () => "+=${elem.offsetHeight}"`
5. **Wrong creation order when pinning** — create in document order, or use `refreshPriority`
6. **Dynamic content needs `ScrollTrigger.refresh()`** — after AJAX, image load, etc.
7. **Scrub animation jumps on load** — `start: "top bottom"` at page top defaults to scroll=0. Adjust start.
8. **Scrub duration doesn't make it longer** — extend `end` position instead

Full mistakes guide → https://gsap.com/resources/st-mistakes

---

## 📜 ScrollSmoother

Docs: https://gsap.com/docs/v3/Plugins/ScrollSmoother/

Requires both ScrollTrigger + ScrollSmoother registered.

```html
<body>
  <div id="smooth-wrapper">
    <div id="smooth-content">
      <!-- ALL page content here -->
    </div>
  </div>
</body>
```

```js
gsap.registerPlugin(ScrollTrigger, ScrollSmoother);

const smoother = ScrollSmoother.create({
  wrapper: "#smooth-wrapper",   // optional if using default IDs
  content: "#smooth-content",
  smooth: 1,                    // seconds to "catch up" to native scroll
  effects: true,                // enable data-speed and data-lag attributes
  smoothTouch: 0.1,             // shorter smooth on touch devices (0 = no smooth)
  normalizeScroll: true,        // prevent mobile browser bar resize
  ignoreMobileResize: true,     // skip refresh on mobile resize
  ease: "expo",                 // smoothing ease (default)
  onStop: () => {},             // when smoothed scroll stops
});

// Parallax via HTML attributes
// data-speed="0.5"  → scrolls at half speed (arrives at natural position when centered)
// data-speed="auto" → auto-calculated for overflow:hidden containers
// data-lag="0.5"    → takes 0.5s to catch up to smooth scroll

// Control methods
smoother.scrollTo("#section", true); // smooth scroll to element
smoother.paused(true);               // lock all scrolling
smoother.smooth(2);                  // change smoothing amount
smoother.getVelocity();              // current scroll velocity
smoother.effects(".cards", { speed: 0.8, lag: 0.2 }); // apply effects programmatically
```

---

## ✂️ SplitText

Docs: https://gsap.com/docs/v3/Plugins/SplitText/

```js
gsap.registerPlugin(SplitText);

// Basic split
const split = SplitText.create(".headline", {
  type: "lines, words, chars", // what to split into
  // optional config
  linesClass: "line",          // CSS class for line elements
  wordsClass: "word",          // CSS class for word elements  
  charsClass: "char++",        // "++" auto-increments: char1, char2, etc.
  mask: "lines",               // overflow:clip wrapper (v3.13+, great for reveals)
  aria: "auto",                // "auto" | "hidden" | "none" — screen reader handling
  autoSplit: true,             // re-split on resize/font load
  deepSlice: true,             // handle nested elements spanning multiple lines
  ignore: "sup",               // elements to leave unsplit
  propIndex: true,             // add CSS variable --char: 3 etc.
});

// Access split elements
split.chars  // array of character elements
split.words  // array of word elements
split.lines  // array of line elements

// Animate split elements
gsap.from(split.chars, {
  opacity: 0,
  y: 100,
  stagger: 0.02,
  duration: 0.8,
  ease: "back.out(1.7)",
});

// Responsive splitting (re-splits on resize)
SplitText.create(".headline", {
  type: "lines",
  mask: "lines",
  autoSplit: true,           // REQUIRED for responsive
  onSplit(self) {
    return gsap.from(self.lines, {  // return animation for cleanup
      opacity: 0,
      y: "100%",             // works great with mask: "lines"
      stagger: 0.05,
      duration: 0.8,
    });
  },
});

// Revert to original HTML
split.revert();
```

**Accessibility**: SplitText auto-adds `aria-label` to parent + `aria-hidden` to child elements. For nested links/elements, set `aria: false` and add a visually-hidden duplicate.

---

## 🔄 Flip Plugin

Docs: https://gsap.com/docs/v3/Plugins/Flip/

```js
gsap.registerPlugin(Flip);

// 3 steps:
// 1. Capture state BEFORE changes
const state = Flip.getState(".cards");
// optional: capture extra CSS props
const state = Flip.getState(".cards", { props: "backgroundColor,color" });

// 2. Make your DOM/CSS changes
container.classList.toggle("grid-view");
// or: move elements, add/remove elements, change classes, etc.

// 3. Animate FROM old state TO new state
Flip.from(state, {
  duration: 0.8,
  ease: "power1.inOut",
  absolute: true,        // use position:absolute during flip (helps flex/grid)
  absoluteOnLeave: true, // use absolute for leaving elements
  nested: true,          // compensate for nested elements also being flipped
  scale: false,          // use width/height (default) not scaleX/scaleY
  fade: true,            // cross-fade when swapping elements with same data-flip-id
  toggleClass: "flipping", // class during flip
  onEnter: (elements) => { // elements entering the scene
    gsap.from(elements, { opacity: 0, scale: 0 });
  },
  onLeave: (elements) => { // elements leaving the scene
    gsap.to(elements, { opacity: 0, scale: 0 });
  },
});

// Flip.to() — forward direction
Flip.to(state, { duration: 0.6 });

// Flip.fit() — move one element to match position/size of another
Flip.fit("#thumb", "#full-image", {
  scale: true,
  duration: 0.5,
});
```

---

## ✨ Easing

Docs: https://gsap.com/docs/v3/Eases | Visualizer: https://gsap.com/docs/v3/Eases

**Core eases** (included, no extra import):
```js
"none" / "linear"                   // steady pace
"power1.out" / "power2.out" / ...   // default. power1–4 × in/out/inOut
"back.out(1.7)"                     // overshoots, configurable
"elastic.out(1, 0.3)"              // springy, configurable
"bounce.out"                        // bouncy
"circ.out"                         // circular curve
"expo.out"                         // exponential, dramatic
"sine.out"                         // gentle sine curve
"steps(12)"                        // stepped, no interpolation (sprite sheets)
```

**EasePack** (import separately):
```js
import { EasePack } from "gsap/EasePack";
gsap.registerPlugin(EasePack);

"rough({strength:2, points:50, template:strong.inOut, taper:both})" // jagged
"slow(0.7, 0.7, false)"   // slow-motion: linearRatio, power, yoyoMode
"expoScale(1, 2)"         // scale compensation: startScale, endScale, baseEase
```

**Custom eases:**
```js
import { CustomEase } from "gsap/CustomEase";
gsap.registerPlugin(CustomEase);

// From SVG path string or cubic-bezier
CustomEase.create("hop", "M0,0 C0.5,0 0.5,1 1,1");
gsap.to(el, { y: -100, ease: "hop" }); // use by name

// CustomBounce — bouncy with squash/stretch
import { CustomBounce } from "gsap/CustomBounce";
CustomBounce.create("myBounce", { strength: 0.6, squash: 3, squashID: "myBounce-squash" });
gsap.from(".ball", { y: -300, ease: "myBounce", duration: 2 });
gsap.to(".ball", { scaleX: 1.4, scaleY: 0.6, ease: "myBounce-squash", duration: 2 });

// CustomWiggle — wobble effect
import { CustomWiggle } from "gsap/CustomWiggle";
CustomWiggle.create("myWiggle", { wiggles: 6, type: "easeOut" }); // types: easeOut|easeInOut|anticipate|uniform|random
gsap.to(".el", { rotation: 15, ease: "myWiggle", duration: 1 });
// Shorthand strings also work:
ease: "bounce(0.6)"          // CustomBounce shorthand
ease: "wiggle(8)"            // CustomWiggle shorthand
ease: "rough({strength:3})"  // RoughEase shorthand
```

**Set global default ease:**
```js
gsap.defaults({ ease: "power2.inOut", duration: 1 });
```

---

## 🎨 CSS Plugin (Built-in)

Docs: https://gsap.com/docs/v3/GSAP/CorePlugins/CSS

```js
// Transform shorthands (ALWAYS use these, not CSS strings)
gsap.to(el, {
  x: 100,              // translateX(100px)
  y: 100,              // translateY(100px)
  xPercent: -50,       // translateX(-50%) — use for centering
  yPercent: -50,       // translateY(-50%)
  scale: 2,            // scaleX + scaleY
  scaleX: 1.5,
  scaleY: 0.8,
  rotation: 360,       // rotate(360deg)
  rotation: "1.25rad", // radians
  rotationX: 45,       // 3D
  rotationY: 45,       // 3D
  skewX: 20,
  skewY: 10,
  z: -200,             // translateZ (3D)
  perspective: 500,    // parent perspective
  transformPerspective: 500, // element-level perspective
  transformOrigin: "center bottom", // % | px | keywords
  svgOrigin: "250 100",      // SVG global coordinate origin
  autoAlpha: 1,        // opacity + visibility combined (use instead of opacity!)
  
  // Any CSS property (camelCase)
  backgroundColor: "red",
  borderRadius: "50%",
  boxShadow: "0 10px 30px rgba(0,0,0,0.3)",
  clipPath: "circle(50%)",
  filter: "blur(0px)",
  
  // CSS variables
  "--my-color": "red",
  "--progress": 1,
  
  // SVG attributes (via attr object)
  attr: { cx: 100, r: 50, fill: "#ff0000" },
  
  // clearProps
  clearProps: "transform",      // clear specific props after tween
  clearProps: "all",            // clear all inline styles added by GSAP
});

// Force 3D (GPU layer) settings — gsap.config()
gsap.config({
  force3D: "auto",     // default: use GPU during anim, revert after
  force3D: true,       // always use GPU
  force3D: false,      // never use GPU
  nullTargetWarn: false,
  units: { left: "%", top: "%" },
  autoSleep: 120,      // frames between idle checks
});
```

**Performance rule**: Animate `transform` (x, y, scale, rotation) and `opacity` only when possible. Never animate `width`, `height`, `top`, `left`, `margin` if you can avoid it — those cause layout recalculation.

---

## 🎭 Staggers

Docs: https://gsap.com/resources/getting-started/Staggers

```js
// Simple stagger
gsap.from(".card", { opacity: 0, y: 50, stagger: 0.1 });

// Advanced stagger object
gsap.from(".card", {
  opacity: 0,
  stagger: {
    each: 0.1,           // delay between each (vs amount = total time split)
    from: "center",      // "start" | "center" | "end" | "edges" | "random" | index
    grid: "auto",        // for grid layouts: [rows, cols] or "auto"
    axis: "x",           // "x" | "y" — for grid, which axis to prioritize
    ease: "power2.inOut", // ease the stagger distribution
  },
});

// Function-based stagger
gsap.from(".card", {
  opacity: 0,
  stagger: (index, target, targets) => index * 0.1,
});
```

---

## 🗝️ Keyframes

Docs: https://gsap.com/resources/keyframes (read before using)

```js
// Object keyframes — most flexible
gsap.to(".box", {
  keyframes: [
    { x: 100, duration: 1, ease: "sine.out" },
    { y: 200, duration: 1, delay: 0.5 },      // gap between keyframes
    { rotation: 360, duration: 2, delay: -0.25 }, // overlap
  ],
  ease: "expo.inOut", // ease the entire block
});

// Percentage keyframes — CSS-like (v3.9+)
gsap.to(".box", {
  keyframes: {
    "0%":   { x: 0, y: 0 },
    "50%":  { x: 100, ease: "sine.out" },
    "100%": { x: 50, y: 100 },
    easeEach: "power2.inOut", // ease between each keyframe
  },
  duration: 2,
  ease: "none",
});

// Simple array keyframes
gsap.to(".box", {
  keyframes: {
    x: [0, 100, 50],
    y: [0, 50, 100],
    easeEach: "sine.inOut",
  },
  duration: 2,
});
```

**Rules**: Only use keyframes in `to()` tweens. `ease` = entire block. `easeEach` = between keyframes.

---

## 🛠️ Utility Methods

Docs: https://gsap.com/docs/v3/GSAP/UtilityMethods

```js
// All accessible via gsap.utils.*
gsap.utils.clamp(0, 100, 150)        // → 100 (clamp between 0–100)
gsap.utils.snap(20, 133)             // → 140 (snap to nearest 20)
gsap.utils.snap([0, 50, 100], 73)    // → 50 (snap to nearest array value)
gsap.utils.mapRange(-10, 10, 0, 100, 5) // → 75 (map range to range)
gsap.utils.normalize(0, 100, 75)     // → 0.75 (map range to 0-1)
gsap.utils.interpolate("red","blue",0.5) // → "rgba(128,0,128,1)"
gsap.utils.wrap(0, 10, 12)           // → 2 (wrap around)
gsap.utils.wrapYoyo(0, 10, 12)       // → 8 (yoyo wrap)
gsap.utils.random(0, 100, 5)         // → random multiple of 5
gsap.utils.random(["a","b","c"])     // → random array item
gsap.utils.shuffle([1,2,3,4])        // → shuffled array (in place)
gsap.utils.toArray(".cards")         // → array of elements from selector
gsap.utils.selector(containerEl)     // → scoped selector function
gsap.utils.splitColor("red")         // → [255, 0, 0]
gsap.utils.getUnit("20px")           // → "px"
gsap.utils.unitize(fn, "px")         // → wraps fn to handle units
gsap.utils.pipe(clamp, snap, setter) // → compose functions left-to-right
gsap.utils.distribute({ base: 0.5, amount: 0.5 }) // distribute values
gsap.utils.checkPrefix("transform")  // → vendor-prefixed property name
```

---

## ⚡ Performance — quickSetter & quickTo

Docs: https://gsap.com/docs/v3/GSAP/gsap.quickSetter() | https://gsap.com/docs/v3/GSAP/gsap.quickTo()

```js
// quickSetter — INSTANT property setter, 50–250% faster than gsap.set()
// Use for mousemove events where you just want to SET a value
const setX = gsap.quickSetter("#cursor", "x", "px");
const setY = gsap.quickSetter("#cursor", "y", "px");

document.addEventListener("mousemove", (e) => {
  setX(e.clientX);
  setY(e.clientY);
});

// Combine with pipe() for power combo
const setXClamped = gsap.utils.pipe(
  gsap.utils.clamp(0, 100),
  gsap.utils.snap(5),
  gsap.quickSetter("#el", "x", "px")
);

// quickTo — ANIMATED setter (animates to each new value)
// Use for smooth cursor followers, animated responses to input
const xTo = gsap.quickTo("#cursor", "x", { duration: 0.4, ease: "power3" });
const yTo = gsap.quickTo("#cursor", "y", { duration: 0.4, ease: "power3" });

document.addEventListener("mousemove", (e) => {
  xTo(e.pageX);
  yTo(e.pageY);
});

// Access underlying tween
xTo.tween.pause();
```

---

## ⏰ Ticker

Docs: https://gsap.com/docs/v3/GSAP/gsap.ticker

```js
// Run code every frame, synchronized with GSAP's engine
gsap.ticker.add((time, deltaTime, frame) => {
  // time = total seconds since start
  // deltaTime = ms since last tick
  // frame = frame number
});

// Remove listener
gsap.ticker.remove(myFunction);

// Throttle FPS
gsap.ticker.fps(30);

// Delta ratio for frame-rate independent game loops
gsap.ticker.add(() => {
  obj.x += 3 * gsap.ticker.deltaRatio(60); // consistent speed at any FPS
});

// Lag smoothing (already on by default: 500ms threshold, 33ms adjusted)
gsap.ticker.lagSmoothing(1000, 16);
```

---

## 🔃 gsap.matchMedia() — Responsive + Accessible

Docs: https://gsap.com/docs/v3/GSAP/gsap.matchMedia()

```js
const mm = gsap.matchMedia();

// Desktop animations (auto-reverted when media query stops matching)
mm.add("(min-width: 800px)", () => {
  gsap.to(".hero", { x: 500 });
  ScrollTrigger.create({ ... });
  return () => { /* custom cleanup */ };
});

// Mobile animations
mm.add("(max-width: 799px)", () => {
  gsap.to(".hero", { y: 200 });
});

// Accessibility — CRITICAL for responsible animation
mm.add("(prefers-reduced-motion: no-preference)", () => {
  gsap.from(".hero", { opacity: 0, y: -100, rotation: 360 });
});

mm.add("(prefers-reduced-motion: reduce)", () => {
  gsap.from(".hero", { opacity: 0 }); // simplified — just fade
});

// Multiple conditions in one callback (conditions syntax)
mm.add(
  {
    isDesktop: "(min-width: 800px)",
    isReducedMotion: "(prefers-reduced-motion: reduce)",
  },
  (context) => {
    const { isDesktop, isReducedMotion } = context.conditions;
    gsap.to(".box", {
      x: isDesktop ? 500 : 100,
      duration: isReducedMotion ? 0 : 1,
    });
  }
);

mm.revert(); // revert all at once
```

Accessibility guide → https://gsap.com/resources/a11y

---

## 🧹 gsap.context() — Cleanup

Docs: https://gsap.com/docs/v3/GSAP/gsap.context()

```js
// Groups all animations for bulk cleanup — use in ANY framework
const ctx = gsap.context(() => {
  gsap.to(".box", { x: 100 });
  gsap.timeline().to(".circle", { y: 200 });
  ScrollTrigger.create({ ... });
  // ALL of the above are tracked
}, scopeElement); // optional: scope all selector text to this element

// Later (e.g., component unmount)
ctx.revert(); // kills + reverts ALL tracked animations

// Add to context after creation
ctx.add(() => {
  gsap.to(".late-element", { x: 50 }); // also tracked
});
```

---

## ⚛️ React Integration

Docs: https://gsap.com/resources/React | Patterns: https://gsap.com/resources/react-basics | Advanced: https://gsap.com/resources/react-advanced

```bash
npm install @gsap/react
```

```jsx
import { useRef } from "react";
import gsap from "gsap";
import { useGSAP } from "@gsap/react";

gsap.registerPlugin(useGSAP, ScrollTrigger); // register once at module level

function MyComponent() {
  const container = useRef();
  const tl = useRef();

  // Drop-in replacement for useEffect — auto handles cleanup
  useGSAP(() => {
    // Selector text scoped to container (no extra refs needed)
    gsap.from(".box", { opacity: 0, y: 50 });

    // Store timeline in ref for external control
    tl.current = gsap.timeline()
      .to(".title", { y: -100 })
      .to(".subtitle", { opacity: 1 });

  }, { scope: container }); // scope is optional but recommended

  // Re-run when dependency changes
  useGSAP(() => {
    gsap.to(".box", { x: endX });
  }, { dependencies: [endX], revertOnUpdate: true });

  return <div ref={container}><div className="box" /></div>;
}

// Context-safe event handlers (animations created AFTER mount)
function MyComponent() {
  const container = useRef();
  const { contextSafe } = useGSAP({ scope: container });

  // ✅ Wrapped in contextSafe — will be cleaned up properly
  const handleClick = contextSafe(() => {
    gsap.to(".box", { rotation: 180 });
  });

  return <div ref={container}><button onClick={handleClick} /></div>;
}
```

**React-specific rules**:
- Store timelines in `useRef`, not `useState` (unless you need child components to see it)
- Use `useState` for timeline if passing it as a prop to children (so they get it on first render)
- Never create animations outside `useGSAP` unless wrapped in `contextSafe()`
- Always register `useGSAP` to avoid React version conflicts: `gsap.registerPlugin(useGSAP)`

---

## 🔠 SVG Animation

Docs: https://gsap.com/resources/svg

```js
// GSAP automatically handles all SVG transform quirks across browsers

// Transforms work exactly like DOM elements
gsap.to("#gear", { x: 100, rotation: 360, scale: 0.5 });

// transformOrigin works the same as HTML
gsap.to("rect", { rotation: 360, transformOrigin: "50% 50%" });

// svgOrigin — transform relative to SVG canvas global coords
gsap.to("#planet", { rotation: 360, svgOrigin: "250 250" });

// Animate SVG attributes
gsap.to("circle", { attr: { cx: 200, r: 50, fill: "#ff0000" } });

// smoothOrigin — prevents jumps when changing transformOrigin
// Enabled by default, disable: CSSPlugin.defaultSmoothOrigin = false
```

**DrawSVG** — animate strokes: https://gsap.com/docs/v3/Plugins/DrawSVGPlugin
```js
// Value describes the VISIBLE portion, not animation direction
gsap.from(".path", { drawSVG: "0%", duration: 2 });     // reveal from start
gsap.to(".path", { drawSVG: "0% 50%", duration: 2 });   // show middle section
gsap.to(".path", { drawSVG: "50% 100%", duration: 2 }); // show end section
// Must have stroke + stroke-width set in CSS or SVG attrs!
```

**MorphSVG** — morph shapes: https://gsap.com/docs/v3/Plugins/MorphSVGPlugin
```js
gsap.to("#circle", { morphSVG: "#star" });     // morph to another path
gsap.to("#shape", { morphSVG: "M0,0 C..." });  // morph to raw path data

// Config for fine control
gsap.to("#shape", {
  morphSVG: {
    shape: "#target",
    shapeIndex: 3,          // offset for point mapping
    type: "rotational",     // "rotational" for spinning morphs
    origin: "50% 50%",
    map: "size",            // "size" | "position" | "complexity"
  }
});

MorphSVGPlugin.convertToPath("circle"); // convert primitives to path first
```

**MotionPath** — animate along path: https://gsap.com/docs/v3/Plugins/MotionPathPlugin
```js
gsap.to("#car", {
  motionPath: {
    path: "#road",           // SVG path element or path data
    align: "#road",          // align to path's coordinate space
    alignOrigin: [0.5, 0.5], // center the element on path
    autoRotate: true,        // rotate to follow path direction
    start: 0,                // start at beginning (0-1)
    end: 1,                  // end at end (0-1)
  },
  duration: 5,
});
```

---

## ♿ Accessibility — Non-Negotiable

Docs: https://gsap.com/resources/a11y

```js
// ALWAYS use matchMedia for motion sensitivity
const mm = gsap.matchMedia();
mm.add("(prefers-reduced-motion: no-preference)", () => {
  // Full animations here
});
mm.add("(prefers-reduced-motion: reduce)", () => {
  // Simplified or no animations
});

// FOUC prevention — set visibility:hidden in CSS, use autoAlpha in GSAP
// CSS: .hero { visibility: hidden; }
gsap.from(".hero", { autoAlpha: 0 }); // autoAlpha handles both opacity + visibility

// SplitText — aria is automatically handled in v3.13+
// aria: "auto" (default) — adds aria-label to parent, aria-hidden to chars/words/lines
```

---

## 🪲 Debugging

```js
// GSDevTools — visual timeline debugger
import { GSDevTools } from "gsap/GSDevTools";
gsap.registerPlugin(GSDevTools);

GSDevTools.create(); // shows all global animations
GSDevTools.create({ animation: myTimeline }); // focus on specific timeline
// Keyboard: Space=play/pause, arrows=speed, L=loop, I/O=in/out points, H=hide

// Markers (ScrollTrigger only, DEV only)
ScrollTrigger.create({
  markers: true, // shows green/red start/end markers
  markers: { startColor: "blue", endColor: "red", fontSize: "10px" },
});

// Quick checks
gsap.getTweensOf(".box");    // active tweens on element
gsap.isTweening(".box");     // is element currently animating?
gsap.getById("my-tween");    // get tween/timeline by ID
gsap.getProperty(".box", "x"); // read current GSAP-tracked value
```

---

## 🚫 Common Mistakes — Must Read Before Shipping

Docs: https://gsap.com/resources/mistakes

1. **`from()` + rapid re-trigger** → current value is used as end value. Fix: `fromTo()`.
2. **`from()` after `to()` on same props in timeline** → `immediateRender: true` makes from() jump to "from" values on creation, so `to()` records wrong start. Fix: `immediateRender: false` on `to()` OR `false` on `from()`.
3. **`repeatRefresh` + `from()` loops** → on repeat, from() animates 0→0. Fix: use `fromTo()`.
4. **Setting transforms in CSS + GSAP simultaneously** → GSAP can't read % or vw back from computed matrix. Set initial transforms with `gsap.set()` too.
5. **`x: "50%"` and `xPercent: 50` simultaneously** → compounds to -100%. Use `xPercent` for % translation, `x` for px.
6. **Creating animations in event handlers** → create upfront with `paused: true`, control with play/reverse.
7. **Not registering plugins** → tree shaking silently drops them. Always `gsap.registerPlugin()`.
8. **`overwrite: false` (default) + rapid hover** → tweens fight each other. Use `overwrite: "auto"`.

---

## 📦 Effects System — Reusable Animations

Docs: https://gsap.com/docs/v3/GSAP/gsap.registerEffect()

```js
// Register once, use everywhere
gsap.registerEffect({
  name: "fadeUp",
  effect: (targets, config) => {
    return gsap.from(targets, {
      opacity: 0,
      y: config.y,
      duration: config.duration,
      stagger: config.stagger,
    });
  },
  defaults: { y: 50, duration: 1, stagger: 0.1 },
  extendTimeline: true, // enables tl.fadeUp(".cards") syntax
});

// Use as standalone
gsap.effects.fadeUp(".cards", { y: 100 });

// Use directly on timeline
const tl = gsap.timeline();
tl.fadeUp(".hero", { duration: 0.8 })
  .fadeUp(".nav", { stagger: 0.05 }, "-=0.3");
```

---

## 🔍 More Resources

| Resource | URL |
|----------|-----|
| Helper Functions | https://gsap.com/docs/v3/HelperFunctions/ |
| React Patterns | https://gsap.com/resources/react-basics |
| React Advanced | https://gsap.com/resources/react-advanced |
| Webflow Guide | https://gsap.com/resources/Webflow |
| Conflict/Overwrite | https://gsap.com/resources/conflict |
| FOUC Prevention | https://gsap.com/resources/fouc |
| immediateRender | https://gsap.com/resources/immediaterender |
| gsap.context() | https://gsap.com/docs/v3/GSAP/gsap.context() |
| gsap.matchMedia() | https://gsap.com/docs/v3/GSAP/gsap.matchMedia() |
| gsap.ticker | https://gsap.com/docs/v3/GSAP/gsap.ticker |
| gsap.registerEffect() | https://gsap.com/docs/v3/GSAP/gsap.registerEffect() |
| gsap.config() | https://gsap.com/docs/v3/GSAP/gsap.config() |
| gsap.defaults() | https://gsap.com/docs/v3/GSAP/gsap.defaults() |

For deep-dive plugin reference → `references/plugins-deep.md`
