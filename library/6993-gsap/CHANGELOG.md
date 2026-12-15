# Changelog

All notable changes to the GSAP Skill will be documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [1.0.0] — 2025-04-12

### 🎉 Initial Release

Built from a complete reading of every page of the GSAP v3 documentation (v3.14.2), including all docs pages, all resources pages, all plugin pages, all ease pages, the cheatsheet, and the llms.txt index.

#### Added

**Core Coverage**
- Full Tween reference — all 30+ special properties with examples
- Full Timeline reference — all methods, position parameter with all 15+ syntax variants
- Nesting timelines pattern with modular scene functions
- All control methods (play, pause, reverse, seek, progress, timeScale, kill, revert, invalidate)

**Plugin Selector Table** — 34 plugins mapped to their official doc URLs:
- ScrollTrigger, ScrollSmoother, ScrollToPlugin
- SplitText, ScrambleText, TextPlugin
- DrawSVG, MorphSVG, MotionPath, MotionPathHelper
- Flip, Draggable, InertiaPlugin, Observer
- Physics2D, PhysicsProps
- GSDevTools, PixiPlugin, EaselPlugin, CSSRulePlugin
- CustomEase, CustomBounce, CustomWiggle, RoughEase, SlowMo, ExpoScaleEase, SteppedEase
- AttributesPlugin, ModifiersPlugin, SnapPlugin, EndArrayPlugin

**ScrollTrigger** (complete)
- All 40+ config properties documented
- All static methods (refresh, batch, saveStyles, normalizeScroll, scrollerProxy, etc.)
- 10 documented critical mistakes with fixes
- scrub, pin, snap, toggleClass, once, invalidateOnRefresh, refreshPriority, containerAnimation, preventOverlaps, pinReparent

**ScrollSmoother** (complete)
- Setup HTML structure
- All config options (smooth, effects, smoothTouch, normalizeScroll, ease, ignoreMobileResize)
- data-speed and data-lag attribute patterns
- parallax with data-speed="auto"

**SplitText** (complete, v3.13+ features)
- All config options including new: mask, autoSplit, aria, deepSlice, ignore, propIndex, prepareText
- onSplit callback pattern for responsive animations
- Accessibility guide (aria-label, aria-hidden, screenreader-only duplicate pattern)

**Flip Plugin** (complete)
- 3-step workflow (getState → DOM change → from)
- All config options: absolute, absoluteOnLeave, nested, scale, fade, toggleClass, spin
- onEnter/onLeave callbacks
- Flip.to(), Flip.fit(), data-flip-id pattern

**Easing** (complete)
- All core eases with in/out/inOut variants
- EasePack: RoughEase (all 6 config options), SlowMo (yoyoMode), ExpoScaleEase (scale compensation)
- CustomEase (SVG path, cubic-bezier string)
- CustomBounce with squash/stretch pattern (two synchronized tweens)
- CustomWiggle with all 5 types + amplitudeEase/timingEase
- SteppedEase for sprite sheets
- String shorthand syntax for all custom eases

**CSS Plugin** (complete)
- All transform shorthands (x, y, xPercent, yPercent, scale, rotation, skew, z, perspective)
- 3D transforms (rotationX, rotationY, transformPerspective)
- transformOrigin, svgOrigin, smoothOrigin
- autoAlpha (opacity + visibility combined)
- CSS variables animation
- SVG attr animation
- clearProps
- force3D config
- Performance rule: transform + opacity only

**Staggers** (complete)
- Simple stagger number
- Advanced stagger object: each, amount, from, grid, axis, ease
- Function-based stagger

**Keyframes** (complete, all 3 syntaxes)
- Object keyframes (delay for gaps/overlaps, individual eases)
- Percentage keyframes (CSS-like, easeEach)
- Simple array keyframes
- ease vs easeEach distinction

**Utility Methods** (all 17)
- clamp, snap, mapRange, normalize, interpolate
- wrap, wrapYoyo, random, shuffle, toArray, selector
- splitColor, getUnit, unitize, pipe, distribute, checkPrefix

**Performance**
- quickSetter vs gsap.set() comparison (50-250% faster)
- quickTo for smooth animated followers
- pipe() + quickSetter combo pattern
- ticker.deltaRatio() for frame-rate independent loops
- lagSmoothing configuration

**matchMedia & Accessibility**
- prefers-reduced-motion pattern
- Multiple breakpoints
- Conditions syntax for combined queries
- Animation toggle UI pattern

**gsap.context()** (complete)
- Bulk cleanup pattern
- Scoped selector text
- Works in any framework (Vue, Angular, Svelte, etc.)

**React Integration** (complete)
- useGSAP hook setup and registration
- scope + dependencies + revertOnUpdate config
- contextSafe for post-mount animations
- Store timelines in useRef
- Passing timelines as props (useState vs useRef distinction)
- Passing addAnimation callbacks to children
- React Context for deeply nested components
- Declarative animation wrapper components
- Exit animation pattern (onComplete → setState)

**SVG Guide** (complete)
- Cross-browser transform compatibility
- transformOrigin on SVG elements
- svgOrigin for global coordinate system
- smoothOrigin for jump-free origin changes
- Percentage-based x/y on SVG
- attr plugin for SVG attributes
- DrawSVG: value semantics (visible portion, not animation range)
- MorphSVG: all config options (shapeIndex, type, origin, map, curveMode, smooth)
- MotionPath: align magic, alignOrigin, autoRotate, start/end

**Mistakes Documentation**
- 8 general GSAP mistakes (from(), repeatRefresh, transforms in CSS, xPercent vs x, etc.)
- 10 ScrollTrigger-specific mistakes (nesting, to() logic, single ST for multiple sections, etc.)

**Deep Reference File** (references/plugins-deep.md)
- Draggable: all properties, static methods (hitTest, get, timeSinceDrag), bounds config
- InertiaPlugin: velocity tracking, snap via array/function, linkedProps, duration config
- Observer: all 20+ callbacks, debounce, dragMinimum, tolerance, lockAxis, wheelSpeed
- MotionPath: all 13 helper methods (getRelativePosition, convertCoordinates, getGlobalMatrix, etc.)
- SplitText: complete config reference
- Flip: complete config reference including Flip.batch()
- Physics2D: velocity, angle, gravity, acceleration, accelerationAngle, friction
- PhysicsProps: per-property velocity, acceleration, friction
- GSDevTools: all config, keyboard shortcuts, persist behavior
- EaselPlugin: ColorFilter, ColorMatrixFilter, tint, brightness, exposure
- PixiPlugin: registerPIXI, color formats, ColorMatrixFilter shortcuts, blur, directional rotation
- ScrollToPlugin: autoKill, onAutoKill, offset, max, config()
- CSSRulePlugin: deprecation notice, CSS variables alternative
- Internal plugins: Attributes, EndArray, Modifiers (carousel wrap example), Snap (radius config)
- EasePack: full config for all 5 special eases

**Repository Files**
- README.md with full feature coverage, example prompts, all doc links
- INSTALL.md with 4 installation methods, troubleshooting, build-from-source guide
- CHANGELOG.md (this file)
- LICENSE (MIT)
- build.py helper script
- .gitignore

---

## Roadmap

### [1.1.0] — Planned
- Add GSAP + Three.js pattern examples
- Add GSAP + Canvas animation patterns
- Add page transition patterns (Barba.js, Swup)
- Add Lottie + ScrollTrigger pattern
- Update for any GSAP v3.15+ additions

### [1.2.0] — Planned
- Add Webflow-specific patterns
- Add Nuxt/Vue-specific patterns
- Add Angular-specific patterns
