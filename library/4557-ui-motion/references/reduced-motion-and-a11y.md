# Reduced motion and motion accessibility

Contents
1. Who is affected and by what
2. The three WCAG success criteria that govern motion
3. `prefers-reduced-motion`: detection on every platform
4. Replacement strategy: what "reduce" means per motion type
5. CSS implementation patterns
6. JavaScript / Web Animations API / frameworks
7. Native platforms
8. In-app motion settings
9. Testing procedure and audit table
10. Related WCAG criteria to coordinate with `ux-accessibility`

---

## 1. Who is affected and by what
- Vestibular disorders (inner-ear balance): large-area movement, parallax, zoom/scale, scroll-linked motion, spinning, and background video cause dizziness, nausea, migraines; recovery can take hours (W3C persona note).
- Photosensitive epilepsy: flashing > 3 Hz over a large area can trigger seizures.
- Attention and cognitive disabilities (ADHD, autism): autoplaying/looping motion beside content makes reading impossible.
- Everyone on a slow device or with battery saver on: long or heavy animations become jank and delay.

Highest-risk motion types, in order: parallax and scroll-jacking; full-screen zoom/scale transitions; large slides across the viewport; auto-playing carousels/video; continuous background animation; flashing. Lowest risk: opacity fades, small (≤ 8 px) movements, color changes.

## 2. The three WCAG success criteria that govern motion
| SC | level | requirement (paraphrased) | applies to | typical fix |
|----|-------|----------------------------|------------|-------------|
| 2.2.2 Pause, Stop, Hide | A | Any moving, blinking, scrolling or auto-updating information that starts automatically, lasts > 5 s and is shown alongside other content needs a mechanism to pause, stop or hide it (unless essential). | carousels, tickers, animated backgrounds, GIFs, live feeds | pause button; stop after 5 s; no autoplay |
| 2.3.1 Three Flashes or Below Threshold | A | Nothing flashes more than 3 times in any 1 s period, or the flash is below the general/red flash thresholds (small area ≈ < 25 % of a 10° field, roughly 341×256 px at typical distance). | strobe effects, rapid blinking, fast alternating colors | remove; ≤ 3 flashes/s; keep flashing regions tiny |
| 2.3.3 Animation from Interactions | AAA | Motion animation triggered by interaction can be disabled unless essential. "Motion animation" = movement/size/position changes; color and opacity changes are not motion. | scroll-triggered effects, parallax, hover/zoom, page transitions | honor `prefers-reduced-motion`; site-wide toggle |
2.3.3 is AAA but is the industry baseline: OS-level reduce-motion support is cheap and expected. 2.2.2 and 2.3.1 are Level A — mandatory everywhere.

## 3. `prefers-reduced-motion`: detection on every platform
Values: `no-preference` (default) and `reduce`. `@media (prefers-reduced-motion)` alone equals `reduce`.

Where users set it (from MDN):
- iOS/iPadOS: Settings → Accessibility → Motion → Reduce Motion
- macOS: System Settings → Accessibility → Display (≤ 15) or → Motion (26+) → Reduce motion
- Windows 10: Settings → Ease of Access → Display → Show animations; Windows 11: Accessibility → Visual Effects → Animation effects
- Android 9+: Settings → Accessibility → Remove animations
- GNOME: Settings → Accessibility → Seeing → Reduced animation; KDE: Animation speed → Instant
- Firefox: `about:config` → `ui.prefersReducedMotion = 1`

Detection
```css
@media (prefers-reduced-motion: reduce) { /* reduced styles */ }
@media (prefers-reduced-motion: no-preference) { /* opt-in animation */ }
```
```js
const mq = window.matchMedia('(prefers-reduced-motion: reduce)');
let reduce = mq.matches;
mq.addEventListener('change', e => { reduce = e.matches; });
```
Prefer the opt-in form (`no-preference`) for non-essential animation so that browsers without support default to no motion.

## 4. Replacement strategy: what "reduce" means per motion type
| motion type                         | reduced alternative                                        | keep? |
|-------------------------------------|------------------------------------------------------------|-------|
| slide/translate enter or exit       | crossfade 150–200 ms                                       | as fade |
| scale/zoom (dialogs, cards, images) | fade; or scale limited to ≥ 0.98                           | as fade |
| shared-element / container transform| crossfade between screens                                  | as fade |
| parallax, scroll-linked movement    | static positioning                                          | remove |
| scroll-triggered reveals            | content visible immediately                                 | remove |
| auto-playing carousel / video       | stopped on first slide/poster; manual controls              | remove autoplay |
| looping background animation        | static frame                                                | remove |
| hover lift (translateY −2/−4 px)    | color/shadow change only                                    | as color |
| press scale (0.97)                  | color change only, or keep (tiny amplitude is generally safe) | keep/color |
| skeleton shimmer                    | static skeleton (no moving gradient)                        | static |
| spinner                             | keep (status is essential); reduce size/contrast            | keep |
| progress bar fill                   | keep (essential); may snap instead of tween                 | keep |
| toggle thumb slide                  | instant position + color                                    | instant |
| smooth scrolling (`scroll-behavior`)| `auto` (jump)                                               | remove |
| confetti / celebratory bursts       | static badge or short fade-in message                       | remove |
| chart data transitions              | direct update; optional 100 ms fade                         | instant |
Principle: keep everything that conveys *state* (a control moved, progress advanced, something loaded), expressed without spatial motion; remove everything that only conveys *character*.

## 5. CSS implementation patterns
Global safety net (keeps `transitionend`/`animationend` events working because durations are not literally zero):
```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```
Then re-enable curated fades that carry meaning:
```css
@media (prefers-reduced-motion: reduce) {
  .dialog, .menu, .toast { transition: opacity 150ms linear !important; transform: none !important; }
  .skeleton { animation: none; background: var(--skeleton-bg); }
}
```
Opt-in pattern for a component:
```css
.card { opacity: 1; }
@media (prefers-reduced-motion: no-preference) {
  .card { transition: transform 200ms var(--ease-standard), box-shadow 200ms; }
  .card:hover { transform: translateY(-2px); }
}
```
Tailwind: `motion-safe:` and `motion-reduce:` variants (`motion-safe:animate-fade-in`, `motion-reduce:transition-none`).

## 6. JavaScript / Web Animations API / frameworks
```js
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
el.animate(
  reduce ? [{ opacity: 0 }, { opacity: 1 }]
         : [{ opacity: 0, transform: 'translateY(16px)' }, { opacity: 1, transform: 'none' }],
  { duration: reduce ? 150 : 300, easing: reduce ? 'linear' : 'cubic-bezier(0.05,0.7,0.1,1)', fill: 'both' }
);
```
- Framer Motion: `const reduce = useReducedMotion();` then swap variants; or `<MotionConfig reducedMotion="user">` to auto-disable transform/layout animations globally.
- GSAP: `gsap.matchMedia()` with `"(prefers-reduced-motion: reduce)"` blocks.
- View Transitions API: in the `::view-transition-old/new` rules, set `animation: none` or a 150 ms crossfade under reduce.
- Lottie: play only the final frame (`goToAndStop`) or provide a static SVG.
- Video autoplay: only with `muted`, `playsinline`, and skip `autoplay` when reduce is set; always provide controls.

## 7. Native platforms
| platform | API | expected behavior |
|----------|-----|-------------------|
| iOS/iPadOS/macOS | `UIAccessibility.isReduceMotionEnabled`, SwiftUI `@Environment(\.accessibilityReduceMotion)`; also `prefersCrossFadeTransitions` | replace push/zoom with crossfade; disable parallax and auto-playing effects; App Store Connect lists "Reduced Motion" as an accessibility feature to declare |
| Android | Settings "Remove animations" (`Settings.Global.ANIMATOR_DURATION_SCALE == 0`), Compose `LocalAccessibilityManager` / reading the scale | skip spatial animation specs; use instant or fade |
| Flutter | `MediaQuery.of(context).disableAnimations` | swap `AnimatedX` widgets for direct builds |
| Windows | `UISettings.AnimationsEnabled` | disable connected animations, use fades |

## 8. In-app motion settings
When a product is animation-heavy (marketing sites, games, data-vis dashboards), add a visible "Reduce motion" toggle:
- Default it to the OS preference; persist the user's override.
- Place it in settings/preferences and, for marketing pages, a small control near the first animated section.
- The toggle drives the same token layer as the media query (single source of truth).
- This satisfies WCAG 2.3.3's "mechanism to disable" even for users who never found the OS setting.

## 9. Testing procedure and audit table
1. Enable OS reduce-motion; reload. Walk every screen and transition.
2. Confirm: no element translates > 10 px or scales > 5 %; no parallax; no autoplay; state feedback still visible.
3. Disable reduce-motion; time any auto-started animation → ≤ 5 s or pausable.
4. Frame-step flashing candidates → ≤ 3 flashes/s; large-area flashes = fail.
5. Check keyboard: focus ring appears instantly; no focus animation delays.
6. Grep code: every `transform`/`translate`/`scale` animation has a reduce branch; `transition: all` is absent; `scroll-behavior: smooth` has a reduce override.

Audit table template
| location | motion type | duration/amplitude | autoplay > 5 s? | flash > 3/s? | reduce branch? | fix |
|----------|-------------|--------------------|-----------------|--------------|----------------|-----|

## 10. Related WCAG criteria to coordinate with `ux-accessibility`
- 1.4.2 Audio Control (auto-playing audio > 3 s) — often paired with autoplay video.
- 2.1.1 Keyboard / 2.4.7 Focus Visible — motion must not hide or delay focus.
- 4.1.3 Status Messages — loading/progress changes announced via `aria-live` so feedback is not motion-only.
- 1.4.13 Content on Hover or Focus — hover-revealed content must be dismissible, hoverable and persistent regardless of animation.
See `ux-accessibility` for testing and conformance reporting; this file covers the motion-specific replacements.
