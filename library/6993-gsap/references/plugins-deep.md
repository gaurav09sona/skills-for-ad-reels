# GSAP Plugins — Deep Reference

This file covers every GSAP plugin in detail. Read the relevant section before coding.
All official docs: https://gsap.com/docs/v3/Plugins

---

## ScrollTrigger — Complete Reference
Doc: https://gsap.com/docs/v3/Plugins/ScrollTrigger/

### All Config Properties

```js
ScrollTrigger.create({
  // REQUIRED
  trigger: ".element",        // element (or selector) that triggers

  // POSITIONING
  start: "top center",        // [trigger edge] [viewport edge]
  end: "bottom top",          // same format
  // Edges: top | bottom | center | left | right | percentage | px
  // end: "+=500"             // 500px past start
  // end: () => "+=${el.offsetHeight}" // function (recalculates on refresh)
  endTrigger: "#other",       // different element for end calc
  horizontal: false,          // true = horizontal scroll mode

  // SCRUBBING
  scrub: false,               // true = linked to scrollbar
  scrub: 1,                   // seconds animation "lags" behind scrollbar
  fastScrollEnd: false,       // true or velocity (px/s) to force complete
  
  // PINNING
  pin: false,                 // true | selector | element
  pinSpacing: true,           // add padding to prevent overlap after unpin
  pinReparent: false,         // move pin to <html> (for overflow:hidden)
  pinType: "fixed",           // "fixed" | "transform"
  pinnedContainer: null,      // parent container that's also pinned
  anticipatePin: 0,           // anticipate pin to prevent flash (0-1)
  
  // SNAPPING
  snap: null,
  snap: 0.5,                  // snap to nearest 0.5 increment
  snap: [0, 0.25, 0.5, 1],   // snap to these progress values
  snap: "labels",             // snap to timeline labels
  snap: {
    snapTo: "labels",
    duration: { min: 0.2, max: 3 },
    delay: 0.2,
    ease: "power1.inOut",
    directional: true,        // respect scroll direction
    inertia: true,
    onComplete: () => {},
    onStart: () => {},
    onInterrupt: () => {},
  },
  
  // ACTIONS
  toggleActions: "play none none none", // enter, leave, enterBack, leaveBack
  // values: play | pause | resume | restart | reset | complete | reverse | none
  toggleClass: "active",
  // toggleClass: { targets: ".nav", className: "active" },
  once: false,                // kill after first trigger
  
  // RESPONSIVENESS
  invalidateOnRefresh: false, // re-record animation values on refresh
  refreshPriority: 0,         // order of calculation (higher = sooner)
  
  // CUSTOM SCROLLER
  scroller: window,           // custom scroll container
  
  // CONTAINER ANIMATION (horizontal sections)
  containerAnimation: null,   // tween controlling horizontal movement
  
  // OVERLAP PREVENTION
  preventOverlaps: false,     // or string ID for grouping
  
  // IDENTIFICATION
  id: "my-trigger",
  
  // CALLBACKS — self = ScrollTrigger instance
  onEnter: (self) => {},
  onLeave: (self) => {},
  onEnterBack: (self) => {},
  onLeaveBack: (self) => {},
  onUpdate: (self) => {
    // self.progress = 0-1
    // self.direction = 1 or -1
    // self.isActive = boolean
    // self.getVelocity() = px/s
  },
  onToggle: (self) => {},
  onRefresh: (self) => {},
  onRefreshInit: (self) => {},
  onScrubComplete: (self) => {},
  onSnapComplete: (self) => {},
  
  // MARKERS (dev only!)
  markers: false,
  markers: { startColor: "green", endColor: "red", fontSize: "12px", indent: 20 },
});
```

### Static Methods

```js
ScrollTrigger.refresh();                    // recalculate all positions
ScrollTrigger.getAll();                     // array of all instances
ScrollTrigger.getById("id");               // by ID
ScrollTrigger.killAll();                    // kill all
ScrollTrigger.addEventListener("refresh", fn);
ScrollTrigger.removeEventListener("refresh", fn);
ScrollTrigger.batch(".cards", {            // better than forEach for scroll-reveal
  onEnter: (elements) => gsap.from(elements, { opacity: 0, stagger: 0.1 }),
  batchMax: 5,                             // max per batch
  interval: 0.1,                           // batch interval seconds
  start: "top 90%",
});
ScrollTrigger.saveStyles(".panel, .header"); // save styles for matchMedia revert
ScrollTrigger.clearScrollMemory();          // forget scroll position on nav
ScrollTrigger.defaults({ scroller: "#app" }); // set defaults for all STs
ScrollTrigger.config({
  limitCallbacks: false,   // only call callbacks when active
  ignoreMobileResize: false,
  autoRefreshEvents: "visibilitychange,DOMContentLoaded,load,resize",
  syncInterval: 40,
});
ScrollTrigger.normalizeScroll(true);        // mobile scroll normalization
ScrollTrigger.scrollerProxy("#container", {
  scrollTop(value) {
    if (arguments.length) locoScroll.scrollTo(value, { duration: 0, disableLerp: true });
    return locoScroll.scroll.instance.scroll.y;
  },
  getBoundingClientRect() {
    return { top: 0, left: 0, width: window.innerWidth, height: window.innerHeight };
  },
  pinType: document.querySelector("#container").style.transform ? "transform" : "fixed",
});
ScrollTrigger.isScrolling();
ScrollTrigger.isInViewport(el, 0.2);        // is 20% of el in viewport?
ScrollTrigger.positionInViewport(el, "top"); // position 0-1 in viewport
ScrollTrigger.maxScroll(window);            // max scrollable distance
ScrollTrigger.sort();                       // sort by scroll position
ScrollTrigger.update();                     // force update
ScrollTrigger.snapDirectional(0.2);         // snap helper
```

---

## Draggable — Complete Reference
Doc: https://gsap.com/docs/v3/Plugins/Draggable/

```js
const draggable = Draggable.create("#element", {
  // TYPE
  type: "x,y",      // "x" | "y" | "x,y" | "left,top" | "rotation"
  
  // BOUNDS
  bounds: "#container",                    // element as bounds
  bounds: { minX: 0, maxX: 500, minY: 0, maxY: 300 },
  bounds: { minRotation: 0, maxRotation: 270 },
  
  // TRIGGER
  trigger: "#handle",       // drag handle element (different from target)
  
  // MOMENTUM
  inertia: true,            // requires InertiaPlugin
  throwProps: true,         // alias for inertia
  
  // SNAPPING
  snap: function(value) {
    return Math.round(value / 50) * 50; // snap to 50px increments
  },
  snap: { x: [0, 100, 200], y: [0, 100] },
  
  // AXIS LOCK
  lockAxis: true,           // lock to first dragged axis
  
  // AUTO SCROLL
  autoScroll: 1,            // speed multiplier for auto-scroll
  
  // CLICK THRESHOLD
  minimumMovement: 3,       // px before it's a drag (not click)
  
  // CURSOR
  cursor: "grab",
  activeCursor: "grabbing",
  
  // TOUCH
  allowContextMenu: false,  // allow right-click on touch
  allowEventDefault: false, // allow default touch behavior
  
  // Z-INDEX
  zIndexBoost: true,        // bring to front on press
  
  // CALLBACKS
  onPress: function() { console.log(this.x, this.y); },
  onDragStart: function() {},
  onDrag: function() { console.log(this.x, this.y); },
  onDragEnd: function() { console.log(this.endX, this.endY); },
  onRelease: function() {},
  onClick: function() {},
  onLockAxis: function() { console.log(this.lockedAxis); }, // "x" or "y"
})[0]; // create() returns an array

// Properties
draggable.x; draggable.y; draggable.rotation;
draggable.startX; draggable.startY;
draggable.endX; draggable.endY;
draggable.deltaX; draggable.deltaY;
draggable.isDragging; draggable.isPressed; draggable.isThrowing;
draggable.lockAxis; draggable.lockedAxis;

// Methods
draggable.enable(); draggable.disable();
draggable.kill();
draggable.applyBounds("#new-container");
draggable.update();     // recalculate bounds
draggable.startDrag(event);
draggable.endDrag(event);
draggable.getDirection("start"); // "up"|"down"|"left"|"right" relative to start

// Static
Draggable.get("#el");           // get Draggable instance on element
Draggable.hitTest(el1, el2, "20%"); // overlap detection
Draggable.hitTest(el, event);   // is mouse over element
Draggable.timeSinceDrag();      // seconds since last drag completed
```

---

## InertiaPlugin — Complete Reference
Doc: https://gsap.com/docs/v3/Plugins/InertiaPlugin/

```js
// Basic — define initial velocity
gsap.to(obj, {
  inertia: {
    x: { velocity: 500, max: 1024, min: 0 },
    y: { velocity: -300, max: 720, min: 0, resistance: 1000 },
  },
});

// Snap to array values
gsap.to(obj, {
  inertia: {
    x: { velocity: 500, end: [0, 100, 200, 300] },
  },
});

// Snap via function
gsap.to(obj, {
  inertia: {
    rotation: {
      velocity: "auto", // auto-detected from tracking
      end: (value) => Math.round(value / 90) * 90,
    },
  },
});

// Control duration
gsap.to(obj, {
  inertia: {
    x: { velocity: 500 },
    duration: { min: 0.5, max: 3 },
  },
});

// Auto-track velocity (start tracking BEFORE you need it)
InertiaPlugin.track(element, "x,y"); // tracks velocity of x and y
// ...after user drags...
InertiaPlugin.getVelocity(element, "x"); // read tracked velocity
InertiaPlugin.untrack(element);

// LinkedProps (for 2D snapping logic)
gsap.to(obj, {
  inertia: {
    x: {
      velocity: 500,
      end: (point) => snap(point.x), // gets {x, y} object
      linkedProps: "x,y",
    },
    y: { velocity: -200 },
  },
});
```

---

## Observer — Complete Reference
Doc: https://gsap.com/docs/v3/Plugins/Observer/

```js
Observer.create({
  target: window,              // element to observe
  type: "wheel,touch,pointer,scroll", // comma-delimited
  
  // THRESHOLDS
  tolerance: 10,               // min delta before callbacks fire
  dragMinimum: 3,              // min px to be considered a drag
  wheelSpeed: 1,               // multiplier for wheel delta
  
  // AXIS LOCKING
  lockAxis: false,             // lock to first axis of movement
  axis: null,                  // read-only: "x" or "y" after locking
  
  // DEBOUNCE
  debounce: true,              // batch deltas per rAF (default: true)
  
  // EVENTS
  capture: false,              // use capture phase
  
  // IGNORE
  ignore: ".deadzone",         // ignore events from these elements
  
  // IDENTIFICATION
  id: "main-observer",
  
  // CALLBACKS
  onDown: (self) => next(),    // downward motion
  onUp: (self) => prev(),      // upward motion
  onLeft: (self) => {},
  onRight: (self) => {},
  onChange: (self) => {},      // any direction
  onChangeX: (self) => {},
  onChangeY: (self) => {},
  onToggleX: (self) => {},     // direction changes on X
  onToggleY: (self) => {},
  onClick: (self) => {},
  onPress: (self) => {},
  onRelease: (self) => {},
  onDragStart: (self) => {},
  onDrag: (self) => {},
  onDragEnd: (self) => {},
  onHover: (self) => {},
  onHoverEnd: (self) => {},
  onMove: (self) => {},        // pointer move while hovering (not dragging)
  onWheel: (self) => {},
  onStop: (self) => {},        // when scrolling stops
  onLockAxis: (self) => {},
  
  // self properties
  // self.deltaX, self.deltaY
  // self.velocityX, self.velocityY
  // self.x, self.y (clientX/Y)
  // self.startX, self.startY
  // self.isDragging, self.isPressed, self.isEnabled
  // self.event (original event)
  // self.target
});

// Also available as ScrollTrigger.observe() if ST is loaded
ScrollTrigger.observe({ ... }); // identical API

// Static
Observer.create(...);
Observer.getAll();
Observer.getById("id");
Observer.isTouch; // 0=no, 1=touchOnly, 2=both
```

---

## MotionPath — Complete Reference
Doc: https://gsap.com/docs/v3/Plugins/MotionPathPlugin

```js
gsap.to("#car", {
  motionPath: "#path",  // shorthand for path property

  // Full config
  motionPath: {
    path: "#svgPath",        // SVG element, selector, or path data string
    // path: "M0,0 C100,0 200,100 300,0", // raw path data
    // path: [{x: 0, y: 0}, {x: 100, y: 50}], // coordinate array
    // path: [{scale: 0.5}, {scale: 1}],       // arbitrary property array
    
    align: "#svgPath",       // align to path's coordinate space (AMAZING feature)
    // align: "self",        // move path to element's position
    
    alignOrigin: [0.5, 0.5], // [x%, y%] where to align on element
    autoRotate: true,        // rotate to follow path direction
    autoRotate: 90,          // +90 degree offset
    
    start: 0,                // start position (0-1)
    end: 1,                  // end position (0-1)
    // end: 2 = loop around and stop halfway again
    
    curviness: 1,            // curve tightness for array-based paths
    type: "cubic",           // "cubic" for cubic bezier array format
    
    offsetX: 0,              // horizontal offset
    offsetY: 0,              // vertical offset
    
    fromCurrent: true,       // start from element's current position
  },
  duration: 5,
});

// Helper methods
MotionPathPlugin.convertToPath("circle, rect, ellipse"); // convert SVG shapes to path
MotionPathPlugin.getLength("#path");                     // get path length
MotionPathPlugin.getPositionOnPath(rawPath, progress);   // get {x, y} at progress
MotionPathPlugin.getRelativePosition(el1, el2);          // coord difference between elements
MotionPathPlugin.convertCoordinates(fromEl, toEl, point); // convert between coord spaces
MotionPathPlugin.getGlobalMatrix(el);                    // global transform matrix
```

---

## SplitText — All Config Options
Doc: https://gsap.com/docs/v3/Plugins/SplitText/

```js
const split = SplitText.create(targets, {
  type: "lines, words, chars", // what to split (can omit any)
  
  // CSS CLASSES
  linesClass: "line",          // class added to each line div
  wordsClass: "word++",        // ++ = auto-increment: word1, word2...
  charsClass: "char",
  
  // MASKING (v3.13+)
  mask: "lines",               // "chars" | "words" | "lines"
  // Wraps with overflow:clip for reveal effects — use with y: "100%"
  
  // ACCESSIBILITY (v3.13+)
  aria: "auto",                // "auto" | "hidden" | "none"
  
  // RESPONSIVE (v3.13+)
  autoSplit: true,             // re-split on resize/font load
  // When using autoSplit, create animations inside onSplit callback!
  
  // DEEP SLICE (v3.13+)
  deepSlice: true,             // handle <strong>, <a> spanning multiple lines
  
  // IGNORE ELEMENTS (v3.13+)
  ignore: "sup, .no-split",    // leave these unsplit
  
  // INDEX PROPS (v3.13+)
  propIndex: true,             // add --word: 3, --char: 5 CSS variables
  
  // CUSTOM SPLIT LOGIC (v3.13+)
  prepareText: (text) => text.trim(), // transform text before splitting
  // wordDelimiter: /\s+/,     // custom word delimiter regex
});

// Returned instance
split.chars    // array of char elements
split.words    // array of word elements
split.lines    // array of line elements
split.isSplit  // boolean
split.masks    // mask elements (if mask config used)

// Methods
split.split({ type: "words" }); // re-split with new config
split.revert();                  // restore original innerHTML
split.kill();                    // destroy without reverting

// Static
SplitText.create(targets, config); // same as new SplitText(...)
```

---

## Flip — All Config Options
Doc: https://gsap.com/docs/v3/Plugins/Flip/

```js
// STEP 1: getState
const state = Flip.getState(targets, {
  props: "backgroundColor,color,padding", // extra CSS props to capture
  simple: false,                           // only capture position/size (faster)
});

// STEP 2: Make DOM changes (any changes you want)

// STEP 3: from() — animate from old to new state
Flip.from(state, {
  duration: 0.8,
  ease: "power1.inOut",
  
  absolute: true,          // use position:absolute during flip
  absolute: ".cards",      // only specific elements
  absoluteOnLeave: true,   // use absolute for leaving elements
  
  nested: true,            // compensate for nested element transforms
  
  scale: false,            // scale (true) vs width/height (false, default)
  
  fade: true,              // cross-fade swapped elements (same data-flip-id)
  
  toggleClass: "animating",// class during animation
  
  spin: 1,                 // number of rotations during flip
  
  onEnter: (elements, animation) => {
    gsap.from(elements, { opacity: 0, scale: 0 });
  },
  onLeave: (elements, animation) => {
    return gsap.to(elements, { opacity: 0, scale: 0 }); // return for Flip to wait
  },
  
  // Standard tween props
  onComplete: () => {},
  stagger: 0.05,
  delay: 0.2,
});

// Flip.to() — capture state, make changes, returns animation
Flip.to(state, { duration: 0.6 });

// Flip.fit() — animate one element to match another
Flip.fit("#thumbnail", "#fullsize", {
  scale: true,
  duration: 0.5,
  ease: "power2.inOut",
});

// data-flip-id — correlate elements across DOM changes
// <div data-flip-id="photo-1"> ... </div>
// When elements with same flip-id exist in both states, they get correlated

// Flip.batch() — for React or independent components
Flip.isFlipping(".card");      // is element currently in a flip?
Flip.killFlipsOf(".card");     // kill active flip
Flip.makeAbsolute(".card");    // make absolutely positioned
```

---

## Physics2D
Doc: https://gsap.com/docs/v3/Plugins/Physics2DPlugin

```js
gsap.to(element, {
  physics2D: {
    velocity: 300,        // initial speed (px/s)
    angle: -60,           // direction (-60 = upper right)
    gravity: 400,         // downward acceleration (px/s²)
    // OR:
    acceleration: 400,    // acceleration in accelerationAngle direction
    accelerationAngle: 90, // direction of acceleration
    friction: 0.02,       // 0 = none, 1 = full stop (0.02-0.1 typical)
    xProp: "x",           // custom property name for x axis
    yProp: "y",           // custom property name for y axis
  },
  duration: 3,
  // NOTE: ease is completely ignored
});
// Great for particle systems! Fully reversible.
```

---

## PhysicsProps
Doc: https://gsap.com/docs/v3/Plugins/PhysicsPropsPlugin

```js
// Like Physics2D but for ANY property
gsap.to(obj, {
  physicsProps: {
    x: { velocity: 200, friction: 0.05 },
    y: { velocity: -400, acceleration: 300 },
    rotation: { velocity: 360 },
  },
  duration: 3,
});
```

---

## GSDevTools
Doc: https://gsap.com/docs/v3/Plugins/GSDevTools

```js
GSDevTools.create({
  animation: myTimeline,  // focus on specific animation (else: global)
  container: "#devtools", // mount in specific element
  id: "main",
  paused: false,
  loop: false,
  minimal: false,         // compact mode (auto on <600px)
  inTime: 0,              // in-point (seconds or label)
  outTime: null,          // out-point
  timeScale: 1,
  keyboard: true,         // enable keyboard shortcuts
  persist: true,          // remember settings between refreshes
  globalSync: false,      // sync with global timeline
  hideGlobalTimeline: false,
  visibility: "auto",     // "auto" = hide when not hovered
});

// Keyboard shortcuts:
// SPACE = play/pause | UP/DOWN = speed | LEFT = rewind | RIGHT = end
// L = loop | I = set in | O = set out | H = hide

// ⚠️ Does NOT work with ScrollTrigger-driven animations
```

---

## EaselPlugin
Doc: https://gsap.com/docs/v3/Plugins/EaselPlugin

```js
gsap.ticker.add(() => stage.update()); // REQUIRED: keep EaselJS updating

gsap.to(circle, {
  easel: {
    tint: 0xFF0000,          // or CSS color: "red", "#FF0000", "rgb(255,0,0)"
    tintAmount: 0.5,         // 0-1 how much tint (default 1)
    exposure: 1.5,           // 0-2 (1=normal, 2=blown out, 0=black)
    brightness: 1.5,         // 0-2 (same as exposure but different formula)
    saturation: 0.5,         // 0=gray, 1=normal
    hue: 180,                // degrees
    contrast: 1.5,
    colorize: "blue",
    colorizeAmount: 0.7,
    
    // Or direct ColorFilter control
    colorFilter: { redMultiplier: 0.5, blueMultiplier: 0.8, greenOffset: 100 },
    // Or direct ColorMatrixFilter
    colorMatrixFilter: myCustomFilter,
  },
  scaleX: 0.5, // can animate regular props at same time
});
```

---

## PixiPlugin
Doc: https://gsap.com/docs/v3/Plugins/PixiPlugin/

```js
import * as PIXI from "pixi.js";
import { PixiPlugin } from "gsap/PixiPlugin";
gsap.registerPlugin(PixiPlugin);
PixiPlugin.registerPIXI(PIXI); // REQUIRED

gsap.to(pixiObject, {
  pixi: {
    // POSITION (sub-object flattening)
    x: 200, y: 100,
    scaleX: 2, scaleY: 1.5,
    skewX: 30, skewY: 0,
    rotation: 60,      // DEGREES (not radians!)
    pivotX: 0, pivotY: 0,
    alpha: 0.5,        // opacity
    
    // DIRECTIONAL ROTATION
    rotation: "-170_short",  // shortest path
    rotation: "90_cw",       // clockwise
    rotation: "90_ccw",      // counter-clockwise
    
    // COLOR FILTERS
    tint: "red",             // CSS colors work!
    tint: 0xFF0000,          // or hex
    colorize: "blue",
    colorizeAmount: 0.5,
    saturation: 0,           // 0=gray
    brightness: 2,
    hue: 180,
    contrast: 1.5,
    colorMatrixFilter: customFilter,
    
    // BLUR
    blur: 10,                // auto-creates BlurFilter
    blurX: 10,
    blurY: 5,
  },
});
```

---

## ScrollToPlugin
Doc: https://gsap.com/docs/v3/Plugins/ScrollToPlugin

```js
// Scroll window to position
gsap.to(window, { scrollTo: 400, duration: 1 });

// Scroll to element
gsap.to(window, { scrollTo: "#section3", duration: 1 });

// With offset
gsap.to(window, {
  scrollTo: { y: "#section3", offsetY: 80 }, // 80px from top
  duration: 1,
  ease: "power2.inOut",
});

// Scroll div content
gsap.to("#myDiv", { scrollTo: { y: 200, x: 100 }, duration: 1 });

// Scroll to max
gsap.to(window, { scrollTo: { y: "max" }, duration: 1 });

// Auto-kill if user scrolls
gsap.to(window, {
  scrollTo: { y: 400, autoKill: true, onAutoKill: () => console.log("killed") },
  duration: 2,
});

// Config global autoKill
ScrollToPlugin.config({ autoKill: true });

// ⚠️ Conflicts with CSS scroll-behavior: smooth — remove it from CSS
```

---

## CSSRulePlugin ⚠️ DEPRECATED
Doc: https://gsap.com/docs/v3/Plugins/CSSRulePlugin/

**Use CSS variables instead:**
```js
// PREFERRED approach (no plugin needed)
gsap.to("html", { "--my-color": "red", duration: 1 });
gsap.to("html", { "--spacing": "20px", duration: 1 });
// ⚠️ Animating CSS variables triggers repaint — use sparingly
```

Only use CSSRulePlugin for `::before` / `::after` pseudo-elements (the one case where it's still needed):
```js
const rule = CSSRulePlugin.getRule(".card::before");
gsap.to(rule, { duration: 1, cssRule: { color: "blue", width: "100%" } });
// ⚠️ Must define starting values — CSS calc doesn't work
// ⚠️ Styles inside media queries aren't accessible
```

---

## Internal Plugins (Auto-included, no registration)

### AttributesPlugin
```js
// Animate HTML/SVG attributes
gsap.to("circle", { attr: { cx: 200, r: 50, fill: "blue" } });
gsap.to("rect", { attr: { x: "50%", y: "50%", width: 100, height: 100 } });
gsap.to("input", { attr: { value: 100 } });
// No unit conversion — units must match existing attribute units
```

### EndArrayPlugin
```js
// Animate array of numbers to another array
const arr = [0, 0, 0];
gsap.to(arr, {
  endArray: [100, 200, 50],
  onUpdate: () => myCanvas.draw(arr),
});
// Only animates indexes present in both arrays
```

### ModifiersPlugin
```js
// Intercept values on every tick
gsap.to(".box", {
  x: 500,
  modifiers: {
    x: (value) => Math.round(value / 50) * 50, // snap to 50px increments
    y: (value, target) => value + target.dataset.offset * 10, // use element data
  },
});

// Infinite carousel with wrap
gsap.to(".item", {
  x: "+=600",
  repeat: -1,
  ease: "none",
  modifiers: {
    x: gsap.utils.unitize(gsap.utils.wrap(0, 600)),
  },
});
```

### SnapPlugin
```js
// Snap values during animation (not just at end)
gsap.to(".box", {
  x: 500,
  snap: "x,y",               // snap x and y to nearest integer
  snap: { x: 20 },           // snap x to nearest multiple of 20
  snap: { x: [0, 50, 150] }, // snap x to nearest array value
  snap: { x: { values: [0, 50, 150], radius: 10 } }, // with radius
});
```

---

## EasePack Eases

Doc: https://gsap.com/docs/v3/Eases

### RoughEase
```js
// Config options
ease: "rough"  // defaults
ease: "rough({strength: 2, points: 50, template: power1.inOut, taper: out, randomize: true, clamp: false})"
// strength: how far from template (0.1=tight, 5=wild)
// points: number of jags (10-200)
// taper: "none"|"in"|"out"|"both"
// template: base ease to follow
// randomize: true=random jags, false=even zig-zag
// clamp: prevent going beyond start/end values
```

### SlowMo
```js
ease: "slow"           // defaults: linearRatio=0.7, power=0.7
ease: "slow(0.5, 0.8, false)"  // linearRatio, power, yoyoMode
// linearRatio: 0-1, how much of the middle is linear (0.7 = 70% linear)
// power: strength of ease on each end
// yoyoMode: true = companion ease for fade in/out sync
```

### ExpoScaleEase
```js
// REQUIRED for smooth scale animations — compensates for perceptual non-linearity
ease: "expoScale(1, 2)"              // from scale 1 to scale 2
ease: "expoScale(0.5, 3, power2.inOut)" // custom base ease
// Scale values must be NON-ZERO (use 0.01 instead of 0)
```

### CustomBounce + Squash
```js
CustomBounce.create("myBounce", {
  strength: 0.7,        // 0-1 bounciness
  endAtStart: false,    // true = leap up and bounce back down
  squash: 2,            // squash duration (0=disabled)
  squashID: "myBounce-squash", // auto-generated if omitted
});
// Two tweens required (same duration, same time):
tl.to(".ball", { y: 300, ease: "myBounce", duration: 2 }, 0)
  .to(".ball", { scaleX: 1.4, scaleY: 0.6, ease: "myBounce-squash",
                 transformOrigin: "center bottom", duration: 2 }, 0);

// Shorthand string:
ease: "bounce({strength:0.6, squash:3})"
ease: "bounce(0.6)"
```

### CustomWiggle
```js
CustomWiggle.create("shake", {
  wiggles: 8,           // number of oscillations
  type: "easeOut",      // "easeOut"|"easeInOut"|"anticipate"|"uniform"|"random"
  amplitudeEase: "power1.in",  // advanced: controls amplitude shape
  timingEase: "sine.inOut",    // advanced: controls timing distribution
});
// Wiggle strength = the tween's property value
gsap.to(".el", { rotation: 20, ease: "shake", duration: 1 }); // ±20deg wiggle

// Shorthand:
ease: "wiggle(10)"
ease: "wiggle({wiggles:15, type:anticipate})"
```

### SteppedEase
```js
ease: "steps(5)"   // 5 discrete steps (sprite sheets, counters)
ease: "steps(12)"  // 12 steps
```

---

## Helper Functions
Doc: https://gsap.com/docs/v3/HelperFunctions/

| Helper | Doc Link | Purpose |
|--------|----------|---------|
| seamlessLoop | https://gsap.com/docs/v3/HelperFunctions/helpers/seamlessLoop | Infinite carousel/ticker |
| LottieScrollTrigger | https://gsap.com/docs/v3/HelperFunctions/helpers/LottieScrollTrigger | Lottie + scroll |
| imageSequenceScrub | https://gsap.com/docs/v3/HelperFunctions/helpers/imageSequenceScrub | Canvas image sequence |
| stopOverscroll | https://gsap.com/docs/v3/HelperFunctions/helpers/stopOverscroll | Fix iOS bounce |
| getScrollLookup | https://gsap.com/docs/v3/HelperFunctions/helpers/getScrollLookup | Element scroll position |
| blendEases | https://gsap.com/docs/v3/HelperFunctions/helpers/blendEases | Blend two eases |
| callAfterResize | https://gsap.com/docs/v3/HelperFunctions/helpers/callAfterResize | Debounced resize |
| killChildTweensOf | https://gsap.com/docs/v3/HelperFunctions/helpers/killChildTweensOf | Kill child tweens |
