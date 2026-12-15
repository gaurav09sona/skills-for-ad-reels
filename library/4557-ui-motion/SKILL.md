---
name: ui-motion
description: Design, specify and review UI motion — animations, transitions, easing, durations, hover and press feedback, micro-interactions, loading states (skeletons, spinners, progress bars), page/view transitions, stagger, reduced-motion fallbacks and animation performance. Trigger whenever the user mentions animation, animate, transition, easing, cubic-bezier, duration, ms, spring, bounce, fade, slide, hover effect, press state, ripple, micro-interaction, loading state, skeleton, spinner, progress bar, shimmer, toast, modal open/close, parallax, scroll animation, prefers-reduced-motion, "feels sluggish / janky / too fast", "add some polish / delight", or shares CSS/Framer Motion/Compose/SwiftUI animation code, a Lottie file, or a prototype to review — even when the word "motion" is never used.
---

# UI Motion

## Purpose
This skill lets Claude specify motion that communicates rather than decorates: how long a thing moves, along which curve, in what order, and when it must not move at all. The rationale behind every rule is perceptual and physiological: peripheral vision is wired to notice movement, so motion grabs attention whether or not it deserves it; 100 ms feels instant, ~400 ms keeps people in flow, 1 s breaks it; and for people with vestibular disorders unnecessary motion causes real harm. Good motion is therefore brief, eased, asymmetric, purposeful and optional.

## Scope: UI or UX?
This is a UI skill: it owns how motion looks and is timed. It hands off to `ux-accessibility` for the user-impact side of WCAG 2.2.2 / 2.3.1 / 2.3.3 and reduced-motion policy, to `ux-usability-heuristics` for "visibility of system status" (Nielsen heuristic 1) and to `ux-laws-of-ux` for Doherty threshold and response-time psychology. Component state visuals (hover colors, focus rings) belong to `ui-components`; elevation levels animated here are defined in `ui-layout-spacing`; motion color (scrim, shimmer tint) in `ui-color`.

## Core model
**Purpose hierarchy.** Motion earns its place in this order: feedback (your action registered) → orientation (where did that come from / go) → continuity (this is the same object, changed) → delight (brand character). If a motion serves none of the first three, it must be tiny, rare, and removable.

**Duration by magnitude.** Small changes are short (50–150 ms), on-screen container changes medium (200–300 ms), screen-level and long-distance moves long (300–500 ms). Exits are ~20–30 % shorter than entrances. Beyond 500 ms motion reads as delay.

**Easing by direction.** Entering elements decelerate (fast start, soft landing); exiting elements accelerate (soft start, quick departure); elements that stay on screen use a symmetric "standard/emphasized" curve; only looping indicators are linear.

**Choreography.** Related elements move as one system: shared curves, staggered starts of 20–50 ms, total sequence still ≤ 500 ms.

**Consent and cost.** Motion respects `prefers-reduced-motion`, never autoplays longer than 5 s without a pause control, never flashes > 3×/s, and animates only compositor-friendly properties (`transform`, `opacity`).

## Rules

### Rule 1 — Give every motion a job, in priority order
**Principle:** Motion captures attention involuntarily (NN/g); attention spent on motion without meaning is stolen from the task. Justify each animation as feedback, orientation, continuity or delight — in that order of value.
**Do:**
- Feedback: acknowledge every user action within 100 ms (press state, ripple, toggle slide, checkmark).
- Orientation: show where a panel came from (slide from the edge it lives on) and where it goes; zoom in = deeper in hierarchy, zoom out = up.
- Continuity: morph or move the same object rather than swapping it (card → detail, pencil → save icon).
- Delight: reserve for rare, meaningful moments (first success, completed onboarding); keep it ≤ 1 per screen and removable.
**Avoid:**
- Ambient motion on content pages (floating shapes, looping illustrations) — it competes with reading.
- Animations that fill dead time without conveying state ("loading" mascots that hide the real progress).
- Motion used to hijack attention (flashing countdowns, wiggling CTAs).
**Watch out for:**
- Brand teams often request delight first; negotiate it to the tail of the priority list and to reduced-motion opt-out.
- Frequency matters: the more often a motion is seen, the subtler and shorter it must be (a press state daily vs. a confetti burst once).
**Check:**
- For each animation write one sentence "this motion tells the user that ___"; if the blank is "nothing / it looks nice", cut or demote it.
- Count animations visible on first load of a screen: ≤ 1 non-feedback animation.

### Rule 2 — Set duration by size and distance of change
**Principle:** Duration should scale with how much changes on screen: tiny state changes must feel instant, large surfaces need enough time for the eye to follow, and anything over ~500 ms feels like waiting (NN/g, Material, Carbon).
**Do:**
- Micro (icon swap, checkbox, ripple, color change): 50–100 ms (M3 short1–short2; Carbon fast-01 70 ms, fast-02 110 ms).
- Small component (chip select, tooltip, tab indicator, switch): 100–200 ms (M3 short3–short4; Carbon moderate-01 150 ms).
- Medium container (menu, card expand, snackbar, dropdown): 200–300 ms (M3 medium1–medium2; Carbon moderate-02 240 ms).
- Large / screen-level (dialog, bottom sheet, drawer, page transition, shared element): 300–500 ms (M3 medium4–long2; Carbon slow-01 400 ms). Apple system transitions sit around 0.2–0.35 s.
- Scale with travel distance: a 100 px move ≈ 200 ms, full-screen ≈ 300–400 ms; use Carbon's non-linear rule (duration grows slower than distance) rather than constant velocity.
**Avoid:**
- One global duration for everything (e.g. `transition: all 300ms`).
- Anything over 500 ms outside full-screen morphs or deliberate reveals; over 1000 ms is never a UI transition.
- Sub-50 ms transitions on visible moves — they read as flicker.
**Watch out for:**
- Perceived speed also depends on easing; an emphasized curve at 300 ms feels faster than linear at 200 ms.
- Mobile users miss very short, small motions; desktop users find long ones sluggish — bias mobile durations to the top of each band and desktop to the bottom.
- Background dimming (scrims) may run longer (Carbon slow-02 700 ms) because nothing is waiting on it.
**Check:**
- Every duration in code maps to a band above; list any value > 500 ms with its justification.
- Time a full open→close cycle of a dialog: ≤ 0.6 s total.

### Rule 3 — Ease by direction: decelerate in, accelerate out, standard on-screen
**Principle:** Linear motion looks mechanical; easing that mimics mass (fast start when arriving, quick departure when leaving) lets the eye predict where an element will stop, which is what makes motion feel responsive.
**Do:**
- Enter / arrive: decelerate — M3 emphasized-decelerate `cubic-bezier(0.05, 0.7, 0.1, 1)` or standard-decelerate `cubic-bezier(0, 0, 0, 1)`; Carbon entrance `cubic-bezier(0, 0, 0.38, 0.9)`.
- Exit / leave permanently: accelerate — M3 emphasized-accelerate `cubic-bezier(0.3, 0, 0.8, 0.15)` or standard-accelerate `cubic-bezier(0.3, 0, 1, 1)`; Carbon exit `cubic-bezier(0.2, 0, 1, 0.9)`.
- Change in place (resize, move, color, elevation): symmetric — M3 emphasized/standard `cubic-bezier(0.2, 0, 0, 1)`; Carbon standard `cubic-bezier(0.2, 0, 0.38, 0.9)`; legacy Material `cubic-bezier(0.4, 0, 0.2, 1)`.
- Looping indicators only: `linear`.
- Springs (iOS-style) for tactile confirmations (like, add-to-cart): damping ratio 0.7–1.0, ≤ 1 overshoot; never on exits or hover.
**Avoid:**
- Browser default `ease` or `ease-in-out` as the system curve — acceptable fallback, not a specification.
- Ease-in on entrances (element "hesitates then pops") or ease-out on exits (element lingers).
- Bounce/elastic on anything frequent or on disappearing elements.
**Watch out for:**
- An element that leaves but stays nearby (side panel that can be recalled) should use the standard curve, not exit acceleration (Carbon guidance).
- Platform names differ (CSS bezier, After Effects incoming/outgoing %, Compose/SwiftUI named curves); always ship the bezier values in specs (`references/duration-easing-tables.md`).
**Check:**
- grep for `ease-in` on `.enter`/`appear` classes and `ease-out` on `.exit`/`leave` classes → should be zero.
- Every transition declares a named easing token, not `ease`.

### Rule 4 — Make exits faster than entrances
**Principle:** Users must see new things arrive but already know what is leaving; a shorter exit returns control sooner and keeps the interface feeling quick (NN/g, Material, Apple).
**Do:**
- Exit duration ≈ 0.7–0.8 × enter duration: dialog in 300 ms → out 200–250 ms; menu in 200 → out 150; tooltip in 150 → out 75–100.
- Pair with Rule 3: enter = decelerate, exit = accelerate.
- Fade exits can be shorter than movement exits (an opacity-only exit of 100–150 ms is fine).
- On dismissal by the user (swipe, Esc, click outside) start the exit immediately — no delay.
**Avoid:**
- Symmetric open/close specs (`transition: 300ms` both ways).
- Exits that block the next action (users should be able to click the revealed content while the old element is still fading).
- Long "goodbye" animations on toasts or snackbars (> 200 ms).
**Watch out for:**
- Reversible drags (bottom sheet) use the same physics both ways because the user controls them.
- Very short exits (< 75 ms) on large surfaces look like a glitch; keep large exits ≥ 150 ms.
**Check:**
- For each enter/exit pair, exit ≤ 0.8 × enter and ≥ 75 ms.
- Interaction after dismissal is possible before the exit completes (test by clicking immediately).

### Rule 5 — Choreograph groups with short staggers
**Principle:** Related elements should read as one system moving together; a small stagger (20–50 ms) creates order and direction without turning the sequence into a wait.
**Do:**
- Stagger list/grid item entrances by 20–50 ms; cap the whole cascade at ~400–500 ms (stagger only the first 6–10 items, then appear together).
- Share one easing family and one direction across a choreographed group (all cards decelerate in from the bottom).
- Sequence by hierarchy: container first, then content (container 250 ms, content fades in during the last 100 ms).
- Use one focal element per transition; secondary elements fade rather than move.
**Avoid:**
- Staggers > 100 ms per item (a 10-item list then takes > 1 s).
- Multiple elements moving in different directions or with different curves simultaneously (NN/g Hipmunk example: competing animations cancel each other's attention value).
- Staggering on every re-render (only on first appearance or explicit refresh).
**Watch out for:**
- Very long lists: stagger only what is in the viewport.
- Reduced-motion users: staggered fades are acceptable; staggered slides are not (Rule 10).
**Check:**
- Total time from trigger to last element settled ≤ 500 ms.
- ≤ 2 distinct easing curves and ≤ 1 movement axis per choreographed transition.

### Rule 6 — Acknowledge input within 100 ms
**Principle:** 0.1 s is the limit for feeling that the system reacted instantly (Nielsen); a press or hover state that appears later feels broken, and one that appears instantly makes even a slow backend feel responsive.
**Do:**
- Hover: color/elevation change 100–150 ms with the standard curve; on touch devices skip hover states entirely (`@media (hover: hover)`).
- Press/active: change within 1 frame (0–50 ms), e.g. scale 0.97–0.98 or darker fill; release returns in 100–150 ms.
- Ripple/ink: expand 150–250 ms from the touch point; fade 100–200 ms.
- Toggles/checkboxes: 100 ms total for the state animation (NN/g cites Material's switch at ~100 ms).
- Delay hover *reveals* (tooltips, previews) by 300–500 ms to avoid flicker while the pointer travels; show instantly when moving between adjacent items in the same group.
**Avoid:**
- Hover animations longer than 200 ms or with springs.
- Press feedback that waits for the network response.
- Movement on hover that shifts layout (use transform/opacity/color only).
**Watch out for:**
- Keyboard focus needs an instant, non-animated focus ring (see `ux-accessibility`); a 200 ms focus fade hides where focus went.
- Rapid repeated triggers (typing, scrubbing) must not queue animations; interrupt and retarget.
**Check:**
- Record at 60 fps: visible change within 6 frames (100 ms) of pointerdown.
- Hover styles are wrapped in `@media (hover: hover)` or equivalent.

### Rule 7 — Pick loading feedback by expected wait
**Principle:** Response-time limits (Nielsen: 0.1 s / 1 s / 10 s) and the Doherty threshold (< 400 ms) dictate the indicator: nothing for near-instant, an indeterminate indicator for short waits, a determinate progress with an estimate for long ones. Wrong indicators add anxiety or make fast things look slow.
**Do:**
- < ~400 ms (ideally < 100 ms): no indicator; use optimistic UI or the press state alone. Avoid indicators that would flash for < 1 s.
- 1–10 s: indeterminate feedback — skeleton screen for full-page/section loads (mirrors final layout, subtle 1–2 s shimmer), spinner for small local actions (button, row).
- > 10 s: determinate progress bar with percent or step count, plus time estimate or "what is happening" text; keep the UI usable for other tasks.
- Delay showing spinners by 200–300 ms so fast responses never flash one; once shown, keep it ≥ 300–500 ms to avoid flicker.
- Skeletons: 2–3 shapes per card, gray at ~8–12 % contrast, no text; replace with content in a 150–200 ms crossfade.
**Avoid:**
- Spinners for full-page loads (no sense of layout) or skeletons for tiny inline actions.
- Fake/fast-then-stalling progress bars; progress that moves backwards.
- Blocking overlays for anything the user could keep working around.
**Watch out for:**
- Perceived duration: a determinate bar that finishes early feels fast; one that hangs at 99 % feels broken — pace the last 10 % honestly.
- Reduced motion: shimmer becomes a static placeholder; spinners may remain (they convey status) but should not be large or pulsing.
**Check:**
- Instrument p50/p95 wait per action; indicator type matches the band for p95.
- No indicator appears for responses < 300 ms (test with throttling on/off).

### Rule 8 — Make view transitions spatially consistent
**Principle:** Transitions between screens build a mental map: forward navigation moves one way, back reverses it, and shared elements prove that a detail *is* the item that was tapped (NN/g spatial metaphors, Material container transform).
**Do:**
- Hierarchy: child screens slide/expand in from the direction of the trigger (right or bottom in LTR); back reverses the same path with the same or slightly shorter duration.
- Siblings (tabs, carousel pages): slide horizontally in the direction of travel; the indicator moves with them.
- Shared element / container transform for list → detail: 300–500 ms emphasized curve; morph position, size and radius; fade in detail content during the last third.
- Modals/sheets: bottom sheets rise from the bottom (and can be dismissed by dragging down); dialogs scale 0.9→1 + fade in ~250 ms; the scrim fades over the same or longer time.
- Web: use the View Transitions API (`document.startViewTransition`) with `view-transition-name` for shared elements; provide the reduced-motion crossfade fallback.
**Avoid:**
- Random directions (a child slides from the left, back also slides from the left).
- Cross-fading everything (loses orientation) or animating every element on a page change.
- Transitions that move the element the user is reading.
**Watch out for:**
- RTL locales mirror horizontal directions.
- Deep links and browser back arrive without a "from" element — degrade to a fade.
- Shared elements whose aspect ratios differ need a masked crop, not a stretch.
**Check:**
- Navigate forward then back on every route: back is the exact reverse.
- Shared elements keep one identity (no duplicate flash) through the transition.

### Rule 9 — Design microinteractions as trigger → rules → feedback → loops/modes
**Principle:** Dan Saffer's four-part model keeps small interactions complete: a clear trigger, explicit rules for what happens, feedback the user can perceive, and defined behavior over time and repetition.
**Do:**
- Trigger: make manual triggers look interactive (affordance); system triggers (sync done, new message) must not steal focus.
- Rules: define states and constraints (max length, allowed range, what happens on repeat) before animating; the animation illustrates the rule (e.g. the character counter turns red at 0 remaining).
- Feedback: use the least attention-grabbing channel that is still noticed — color/opacity < small movement < sound/haptic; pair motion with a persistent static state (a badge stays after the bounce).
- Loops & modes: decide what happens on the 2nd, 10th, 1000th time (shorten or drop delight after first use); define long-running loops (autosave indicator) with a rest state.
**Avoid:**
- Feedback only through motion (change blindness and reduced-motion users miss it).
- Microinteractions that demand attention every time (bouncing icons, pulsing badges).
- Different feedback for the same action in different places.
**Watch out for:**
- Copy inside microinteractions (labels, error text) is out of scope here; specify only timing and form, and keep the wording consistent with `ux-usability-heuristics` (visibility of system status, error prevention).
- Haptics on mobile complement motion for confirmations; keep them ≤ 1 per action.
**Check:**
- Each microinteraction spec lists trigger, rules, feedback (with ms), loop/mode behavior.
- Feedback remains perceivable with animations disabled.

### Rule 10 — Honor reduced-motion preferences
**Principle:** Vestibular disorders make scaling, panning and parallax physically sickening; WCAG 2.3.3 (AAA) requires that interaction-triggered motion can be disabled, and OS settings already tell you the user's choice. Reduce means *replace*, not merely delete feedback.
**Do:**
- Query `@media (prefers-reduced-motion: reduce)` (CSS) and `matchMedia` (JS/WAAPI); native: iOS `UIAccessibility.isReduceMotionEnabled`, Android "Remove animations".
- Replace movement with opacity: slides → crossfades (150–200 ms); scale/zoom → fade; parallax → static; auto-scrolling carousels → static with manual controls.
- Keep essential state feedback (toggle position, progress bar fill, focus) — instant or fade, never removed.
- Global safety net: under reduce, set `animation-duration` and `transition-duration` to `0.01ms` and `animation-iteration-count: 1` for non-essential animations, then re-enable curated fades.
- Offer an in-app motion toggle when the product is animation-heavy (games, marketing sites).
**Avoid:**
- Ignoring the setting or treating it as "disable everything" so users lose loading indicators and state changes.
- Reduced variants that still move large areas (a "gentler" parallax).
- `scroll-behavior: smooth` without a reduced-motion override.
**Watch out for:**
- `0.01ms` rather than `0` keeps `transitionend`/`animationend` events firing so JS state machines do not stall.
- Component libraries (Framer Motion `useReducedMotion`, Compose/SwiftUI accessibility APIs) have hooks — wire them centrally in the motion token layer (Rule 14).
- The user-impact rules and testing procedure live in `ux-accessibility`; this rule covers the visual replacement.
**Check:**
- Toggle OS reduce-motion: no element translates or scales > 10 px / 5 %; all state feedback still visible.
- Automated: search CSS for `transform` animations without a `prefers-reduced-motion` branch → zero.

### Rule 11 — Limit autoplay, loops and flashing
**Principle:** Moving content that starts by itself and runs beside other content must be pausable after 5 s (WCAG 2.2.2, Level A), and nothing may flash more than 3 times per second (WCAG 2.3.1, Level A) — these protect attention and prevent seizures.
**Do:**
- Any auto-started motion (carousel, video, ticker, animated background) that lasts > 5 s gets a visible pause/stop control or stops itself at 5 s.
- Auto-advancing carousels: ≥ 5 s per slide, pause on hover/focus, stop after one full cycle; better: no auto-advance (NN/g).
- Looping indicators (spinners, shimmer): keep cycle 1–2 s, low contrast, small area (< 25 % of viewport).
- Flashing/blinking: ≤ 3 flashes per second, or below the general and red flash thresholds; avoid full-screen strobing in transitions.
- Provide a static alternative or first frame for decorative loops when paused.
**Avoid:**
- Infinite animated hero backgrounds, animated GIF avatars without pause, notification badges that pulse forever.
- Rapid opacity blinking to attract attention (> 3 Hz).
- "Attention" animations that restart on every scroll into view.
**Watch out for:**
- Video with sound has extra rules (WCAG 1.4.2); coordinate with `ux-accessibility`.
- Live data (charts ticking) is exempt from pause when the motion is essential — but keep it calm.
**Check:**
- List every animation that starts without user action; each is ≤ 5 s or has a pause control.
- Frame-step any flashing element: ≤ 3 luminance flips per second.

### Rule 12 — Use scroll-driven motion with restraint
**Principle:** Scrolling is the user's own motion; adding animation to it (parallax, scroll-jacking, reveal-on-scroll) delays content, disorients, and is a leading vestibular trigger. NN/g found scroll-triggered text reveals slow users down and cause them to miss content.
**Do:**
- Prefer content that is visible on arrival; if revealing on scroll, trigger once, ≤ 300 ms, small displacement (≤ 24 px) and never for primary text.
- Keep parallax to decorative backgrounds only, ≤ 20 % speed differential, and disable it under reduced motion.
- Never hijack scroll (custom scroll speed, snap-forced sections that swallow wheel events); use CSS `scroll-snap` only for carousels/galleries.
- Use `animation-timeline: scroll()/view()` (CSS scroll-driven animations) or IntersectionObserver so motion is tied to scroll position and stays on the compositor.
- Sticky headers: shrink/elevate in ≤ 200 ms once, not continuously per pixel.
**Avoid:**
- Text that fades/slides in as the user scrolls (users wait or scroll past it).
- Horizontal motion driven by vertical scroll.
- Pinning sections that require multiple scroll gestures to pass.
**Watch out for:**
- Marketing pages will push for this; offer a single hero effect with a reduced-motion static version.
- Scroll animations must not change layout height (jank + jumping).
**Check:**
- Reading time with animations on vs off differs by < 5 % in a quick test; no content requires waiting for a reveal.
- With reduced motion enabled, the page has zero scroll-linked movement.

### Rule 13 — Animate only transform and opacity; keep 60 fps
**Principle:** Changes to `transform` and `opacity` can run on the compositor thread without layout or paint; animating width, height, top/left, margin, box-shadow or filters forces layout/paint every frame and produces jank (web.dev).
**Do:**
- Move with `translate`, resize with `scale`, reveal with `opacity`, rotate with `rotate`; animate a `clip-path` only when needed.
- For height reveals (accordions), measure once and animate `transform`/`grid-template-rows: 0fr → 1fr`, or use the View Transitions/FLIP technique (First, Last, Invert, Play).
- Shadows: animate the opacity of a pseudo-element that already carries the larger shadow.
- Promote only the moving element (`will-change: transform` set just before and removed after); avoid blanket `will-change` or `translateZ(0)` on many nodes.
- Batch DOM reads and writes; avoid reading `offsetHeight` inside animation loops (layout thrash).
**Avoid:**
- `transition: all` (animates unintended properties, including layout ones).
- Animating `box-shadow`, `filter: blur()`, `width/height/top/left`, `background-position` on large elements.
- Large numbers of simultaneous animated layers (memory) or animating 100+ list items at once.
**Watch out for:**
- `opacity < 1` and `transform` create stacking contexts — see `ui-layout-spacing` → Rule 14 for z-index traps.
- Some blur/backdrop effects are unavoidably expensive; limit their area and duration.
- Native: keep animations off the main thread (Compose/Core Animation handle this if you avoid per-frame layout).
**Check:**
- DevTools Performance: no Layout/Paint entries during the animation; frame time ≤ 16.7 ms.
- Search CSS for `transition: all` and animated `box-shadow`/`height` → zero (or documented exceptions).

### Rule 14 — Ship motion as named tokens
**Principle:** Motion decisions must be reusable and centrally adjustable (including the reduced-motion switch); a small token set — durations, easings, a few composite "recipes" — replaces hundreds of ad-hoc `300ms ease` declarations.
**Do:**
- Duration tokens by band: `duration.instant` 50, `.fast` 100, `.quick` 150, `.base` 200, `.moderate` 250–300, `.slow` 400, `.slower` 500; or numeric M3 style `short1…extraLong4`.
- Easing tokens by role: `ease.standard`, `ease.decelerate` (enter), `ease.accelerate` (exit), `ease.emphasized`, `ease.linear`; store beziers once.
- Composite tokens: `motion.enter = duration.moderate + ease.decelerate`, `motion.exit = duration.base + ease.accelerate`, `motion.hover = duration.fast + ease.standard`.
- Central reduced-motion override that remaps `motion.*` to fades/near-zero durations.
- Expose the same names in CSS custom properties, JSON (DTCG `$type: "duration"` / `"cubicBezier"`), Figma prototypes and native code.
**Avoid:**
- Component-specific one-off values (`--tooltip-fade: 137ms`).
- Token names that encode values (`--ease-0-2-0-1`) instead of roles.
- Diverging web/native values without a documented reason.
**Watch out for:**
- Framework defaults (Tailwind `duration-150`, `ease-in-out`) are fine as *primitives*; map them to role tokens rather than using them directly in components.
- Keep the total set small (≤ 8 durations, ≤ 6 easings); more is a smell.
**Check:**
- grep for raw `ms` values in component styles; ≥ 95 % use tokens.
- The reduced-motion override is defined once and covers every composite token.

## Workflow
**A. Define a motion system**
1. Choose the character (productive vs expressive, Carbon terms) and the platform bands from `references/duration-easing-tables.md`.
2. Write duration, easing and composite tokens (Rule 14); include the reduced-motion remap (Rule 10, `references/reduced-motion-and-a11y.md`).
3. Specify recipes for the recurring cases: hover/press, enter/exit, dialog/sheet, list stagger, page transition, loading (Rules 6–8, `references/microinteractions-and-loading.md`).
4. Document performance constraints (Rule 13) and autoplay limits (Rule 11).

**B. Specify one animation**
1. State the purpose (Rule 1) and the trigger/rules/feedback/loops (Rule 9).
2. Pick the band by magnitude and distance (Rule 2); set enter and exit separately (Rule 4).
3. Assign easing by direction (Rule 3); add stagger if a group (Rule 5).
4. Write the reduced-motion variant (Rule 10) and confirm only transform/opacity are animated (Rule 13).
5. Deliver a timeline spec (Output format).

**C. Review existing motion**
1. Inventory: list every animation with trigger, duration, easing, properties, autoplay status.
2. Flag: durations outside bands, symmetric enter/exit, wrong easing direction, `transition: all`, layout properties, missing reduced-motion branch, autoplay > 5 s, flashing.
3. Check loading indicators against measured wait times (Rule 7).
4. Report findings with token-based fixes.

## Output format
Deliver a **Motion Spec** with:
1. **Tokens** — table `token | value | use`; CSS `:root` block; reduced-motion override block.
2. **Timeline per animation** — table `element | property | from → to | delay | duration | easing | reduced-motion variant`.
3. **Loading matrix** — table `action | p95 wait | indicator | delay-to-show | min-show`.
4. **Review findings** (audits) — table `location | issue | rule | fix`.

Compact example:
```
| token            | value                          | use                     |
| duration.fast    | 100ms                          | hover, toggles          |
| duration.base    | 200ms                          | menus, exits            |
| duration.moderate| 300ms                          | dialogs, sheets enter   |
| ease.decelerate  | cubic-bezier(0.05, 0.7, 0.1, 1)| enter                   |
| ease.accelerate  | cubic-bezier(0.3, 0, 0.8, 0.15)| exit                    |
| ease.standard    | cubic-bezier(0.2, 0, 0, 1)     | in-place change         |

Dialog open
| element | property  | from → to        | delay | duration | easing          | reduced-motion    |
| scrim   | opacity   | 0 → 0.4          | 0     | 300ms    | ease.standard   | same              |
| panel   | opacity   | 0 → 1            | 0     | 200ms    | ease.decelerate | 150ms fade        |
| panel   | transform | scale(.92) → 1   | 0     | 300ms    | ease.decelerate | none              |
Dialog close: panel opacity 1→0 150ms ease.accelerate; scale 1→.96 200ms; scrim 0.4→0 250ms.
```

## Quick checklist
- Every animation has a stated purpose (feedback/orientation/continuity/delight)?
- Durations within bands: micro 50–100, small 100–200, medium 200–300, large 300–500 ms; nothing > 500 without reason?
- Enter uses decelerate, exit uses accelerate, in-place uses standard, loops linear?
- Exit ≈ 0.7–0.8 × enter and ≥ 75 ms?
- Staggers 20–50 ms; full cascade ≤ 500 ms; one axis, ≤ 2 curves?
- Press/hover feedback visible within 100 ms; hover gated by `(hover: hover)`?
- Loading indicator matches p95 wait (none < 400 ms, indeterminate 1–10 s, determinate > 10 s); spinner show-delay 200–300 ms?
- Forward/back transitions mirror each other; shared elements keep identity?
- Microinteractions specify trigger, rules, feedback, loops/modes; feedback survives without motion?
- `prefers-reduced-motion` branch replaces transforms with fades and keeps state feedback?
- Autoplay > 5 s pausable; flashes ≤ 3/s?
- No scroll-jacking; scroll reveals ≤ 300 ms, ≤ 24 px, never on primary text?
- Only transform/opacity animated; no `transition: all`; frames ≤ 16.7 ms?
- Durations/easings come from named tokens; ≤ 8 durations, ≤ 6 easings?

## References
- `references/duration-easing-tables.md` — when choosing durations/easings; M3, Carbon, Apple, CSS keyword tables with cubic-bezier values and CSS/JS snippets.
- `references/reduced-motion-and-a11y.md` — when implementing `prefers-reduced-motion`, WCAG 2.2.2 / 2.3.1 / 2.3.3 compliance, vestibular-safe alternatives.
- `references/microinteractions-and-loading.md` — when designing hover/press/toggle feedback, loading states, skeletons, progress, staggers and view transitions; includes recipe timelines.

## Sources
- Material Design 3 — Easing and duration; Transitions: https://m3.material.io/styles/motion/easing-and-duration , https://m3.material.io/styles/motion/transitions ; token values cross-checked against `MotionTokens.kt` (androidx) via https://github.com/aldefy/compose-skill/blob/master/skills/compose-expert/references/material3-motion.md
- IBM Carbon Design System — Motion (easing curves, duration tokens, evaluation checklist): https://carbondesignsystem.com/elements/motion/overview/
- Apple Human Interface Guidelines — Motion: https://developer.apple.com/design/human-interface-guidelines/motion
- Nielsen Norman Group — The Role of Animation and Motion in UX (Page Laubheimer): https://www.nngroup.com/articles/animation-purpose-ux/ ; Executing UX Animations: Duration and Motion Characteristics: https://www.nngroup.com/articles/animation-duration/ ; Response Time Limits (Jakob Nielsen): https://www.nngroup.com/articles/response-times-3-important-limits/ ; Progress Indicators: https://www.nngroup.com/articles/progress-indicators/ ; Skeleton Screens 101: https://www.nngroup.com/articles/skeleton-screens/ ; Scroll-triggered text animations: https://www.nngroup.com/articles/scroll-animations/
- Laws of UX — Doherty Threshold: https://lawsofux.com/doherty-threshold/
- W3C WCAG 2.2 Understanding — 2.3.3 Animation from Interactions: https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html ; 2.2.2 Pause, Stop, Hide: https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html ; 2.3.1 Three Flashes or Below Threshold: https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html ; Technique C39: https://www.w3.org/WAI/WCAG22/Techniques/css/C39
- MDN — `prefers-reduced-motion`: https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-reduced-motion
- web.dev — Animations guide and compositor-only properties: https://web.dev/articles/animations-guide , https://web.dev/articles/stick-to-compositor-only-properties-and-manage-layer-count
- Val Head, *Designing Interface Animation* (Rosenfeld, 2016): https://rosenfeldmedia.com/books/designing-interface-animation/
- Dan Saffer, *Microinteractions* (O'Reilly, 2013) — trigger/rules/feedback/loops & modes: https://www.oreilly.com/library/view/microinteractions/9781449342760/
- Easing curve comparison (Material 3 vs iOS, CSS keywords): https://www.toolbox365.net/tutorials/easing-curves-m3-ios/
