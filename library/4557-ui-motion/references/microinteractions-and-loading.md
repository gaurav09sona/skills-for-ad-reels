# Microinteractions, loading states and view transitions

Contents
1. Response-time thresholds that drive everything
2. Microinteraction anatomy (Saffer) with a worked example
3. Hover, press, focus and toggle recipes
4. Loading indicator decision table
5. Skeleton screens: rules and recipe
6. Spinners and indeterminate indicators
7. Progress bars and long operations
8. Optimistic UI and perceived performance
9. Stagger and choreography recipes
10. View transitions: navigation, shared elements, modals, sheets
11. Spec template (timeline)

---

## 1. Response-time thresholds that drive everything
| threshold | source | meaning | design response |
|-----------|--------|---------|-----------------|
| 0.1 s (100 ms) | Nielsen (1993, from Miller 1968) | feels instantaneous; direct manipulation | press/hover feedback must land here; no indicator |
| 0.4 s (400 ms) | Doherty & Thadani (IBM, 1982) | productivity and engagement stay high below this | target for round-trips; use optimistic UI to appear under it |
| 1 s | Nielsen | flow of thought stays intact though delay is noticed | feedback needed beyond this: indeterminate indicator |
| 10 s | Nielsen | limit of attention on the dialogue | determinate progress with estimate; let users do other things |
Indicator rule (NN/g): no looped animation for < 1 s waits (it flashes and confuses); spinners/skeletons for ~1–10 s; percent-done progress for > 10 s. Show-delay of 200–300 ms prevents indicator flashes on fast responses.

## 2. Microinteraction anatomy (Saffer) with a worked example
Four parts: **Trigger** (manual: user acts; system: condition met) → **Rules** (what happens, constraints) → **Feedback** (how the user perceives the rules) → **Loops & modes** (behavior over time and repetition).

Worked example — "Favorite" button
| part | specification |
|------|---------------|
| Trigger | manual: tap/click/Enter on the heart; system: none |
| Rules | toggles saved state; optimistic (assume success); on failure revert and show toast; max 1 request per 500 ms |
| Feedback | fill color change (instant); scale 1 → 1.2 → 1 spring, 350 ms, damping 0.65 (only on *adding*); removal: fade fill 100 ms, no bounce; static filled heart persists; `aria-pressed` toggles; optional light haptic |
| Loops/modes | after the 3rd favorite in a session, drop the bounce to a 150 ms scale 1.08; offline mode: queue and show outline + sync icon |
Reduced-motion: color change only.

Feedback channel ladder (use the lowest rung that gets noticed): color/opacity → small movement (≤ 8 px or ≤ 1.1 scale) → larger movement → sound/haptic. Always pair transient motion with a persistent static state.

## 3. Hover, press, focus and toggle recipes
| interaction | timing | properties | notes |
|-------------|--------|------------|-------|
| hover in    | 100–150 ms standard | background/color, shadow (via pseudo-element opacity), optional translateY(−2px) | only under `@media (hover: hover)`; no layout change |
| hover out   | 100–150 ms standard | same, reversed | same duration is fine for hover |
| press (pointerdown) | 0–50 ms (1 frame) | darker fill or scale(0.97–0.98) | never wait for the network |
| release     | 100–150 ms standard | back to hover/rest | |
| ripple (Material) | expand 150–250 ms decelerate from touch point; fade 100–200 ms | radial-gradient/pseudo-element scale + opacity | clip to component; one ripple per press |
| focus (keyboard) | 0 ms | outline/ring appears instantly | never animate focus; see `ux-accessibility` |
| toggle switch | 100–150 ms standard | thumb translateX, track color | NN/g: ~100 ms total feels immediate |
| checkbox / radio | 100–150 ms | check path draw or fade, box fill | |
| tooltip | show delay 300–500 ms; in 150 ms decelerate; out 75–100 ms | opacity + ≤ 4 px translate | instant when moving between adjacent triggers |
| disclosure (accordion) | 200–250 ms standard | height via `grid-template-rows 0fr→1fr` or FLIP; chevron rotate 180° | reduced: instant |
| tabs indicator | 150–200 ms emphasized | translateX + width (scaleX) | content crossfade 150 ms |
| drag hover / drop target | 100 ms | outline/background; lifted item shadow level +2 | items reorder with 150–200 ms transform |

## 4. Loading indicator decision table
| expected wait (p95) | scope | indicator | show delay | min visible | extras |
|---------------------|-------|-----------|-----------:|------------:|--------|
| < 300–400 ms | any | none; press state + optimistic update | — | — | keep control disabled ≤ 400 ms at most |
| 0.4–1 s | inline action (save, like) | button spinner replacing label or inline check | 200 ms | 300 ms | keep button width stable |
| 1–10 s | full page / section | skeleton screen | 200–300 ms | 500 ms | mirror final layout |
| 1–10 s | small region (row, card, modal body) | spinner (16–24 px) or small skeleton | 200–300 ms | 500 ms | one spinner per region |
| 1–10 s | button-triggered process | button spinner + disabled state | 200 ms | 500 ms | keep label ("Saving…") |
| > 10 s | any | determinate progress bar/ring with % or step x of y, time estimate, cancel | 0 | — | allow other tasks; notify on completion |
| unknown but long (> 10 s) | background job | indeterminate bar + status text ("Processing 3 of 12 files") | 0 | — | never a bare spinner |
| streaming (AI, search results) | list | incremental render with subtle per-item fade 150 ms | 0 | — | avoid re-layout jumps; reserve space |

## 5. Skeleton screens: rules and recipe
- Use for full-page or large-section loads under ~10 s; not for tiny inline actions.
- Shapes mirror the final layout (same heights, same grid) so nothing jumps on arrival; 2–4 shapes per card (image block, title line, 1–2 text lines), no fake text.
- Color: surface + 6–12 % contrast; rounded to the component radius; lines 12–16 px tall with 8 px gaps.
- Shimmer (optional): linear gradient sweep, 1.2–2 s cycle, `linear` timing, low contrast; disable under reduced motion (static blocks).
- Replacement: crossfade skeleton → content 150–200 ms; never re-show a skeleton for cached content.
- Do not show a skeleton for < 300 ms; use a show-delay.
```css
.skeleton { background: linear-gradient(90deg, #eee 25%, #f5f5f5 37%, #eee 63%); background-size: 400% 100%;
  animation: shimmer 1.4s linear infinite; border-radius: var(--radius-md); }
@keyframes shimmer { from { background-position: 100% 0; } to { background-position: 0 0; } }
@media (prefers-reduced-motion: reduce) { .skeleton { animation: none; background: #eee; } }
```

## 6. Spinners and indeterminate indicators
- Size: 16 px inline, 20–24 px in buttons/rows, 40–48 px for a region; never larger than 48 px.
- Rotation 0.8–1.2 s per revolution, `linear`; arc length 25–75 % (avoid full-ring spinners that look static).
- One spinner per visual region; replace, do not stack, when nested loads happen.
- Announce with `role="status"` / `aria-busy="true"` on the region; keep the spinner visible ≥ 300–500 ms once shown.
- Never use a spinner as a full-page load indicator when a skeleton could preview layout.

## 7. Progress bars and long operations
- Determinate whenever total work is known; height 4–8 px, fill tweened 150–300 ms standard easing so jumps look continuous.
- Show percent or "step 2 of 5" and an estimate once ≥ 3 s of data exists; round estimates up; avoid "1 second remaining" for 30 s.
- Keep the last 10 % honest: do not park at 99 %; if the final step is unknown, switch to indeterminate with a label ("Finishing up…").
- On completion: fill to 100 %, brief 200 ms success state (color/check), then remove after 500–1000 ms.
- Allow cancel; keep the rest of the UI usable; notify (toast, badge) if the user navigated away.
- Doherty/lawsofux note: a deliberate short delay (300–600 ms) before showing an instant result can increase perceived value for "analysis"-type actions; use sparingly and never above 1 s.

## 8. Optimistic UI and perceived performance
- Apply the user's change immediately (toggle, like, reorder, send message) and reconcile in the background; on failure revert with a 150 ms transition and an explanatory toast.
- Pre-render the next screen's chrome instantly and stream content into it.
- Reserve space (aspect-ratio boxes, min-heights) so arriving content does not shift layout (CLS).
- Prefetch on hover/intent (150 ms hover delay) so navigation feels < 100 ms.
- Move animation *during* the wait rather than *after*: a 250 ms page transition that overlaps a 200 ms fetch hides the fetch entirely.

## 9. Stagger and choreography recipes
List/grid entrance
```css
.item { opacity: 0; transform: translateY(8px); animation: in 200ms var(--ease-decelerate) forwards; }
.item:nth-child(n)  { animation-delay: calc((var(--i, 0)) * 30ms); }   /* set --i per item, cap at 8 */
@keyframes in { to { opacity: 1; transform: none; } }
@media (prefers-reduced-motion: reduce) { .item { transform: none; animation: in 150ms linear forwards; } }
```
Rules: 20–50 ms per item; cap at 8–10 items (rest appear with the last); total ≤ 500 ms; one direction; no stagger on exit (fade all together 150 ms); no stagger on re-renders.

Container-then-content: container 250–300 ms decelerate; content opacity 0 → 1 over the final 100 ms (delay ≈ duration − 100).

Dialog choreography (open): scrim opacity 0→0.4 300 ms standard | panel opacity 0→1 200 ms decelerate | panel scale 0.92→1 300 ms decelerate. (Close): panel opacity 1→0 150 ms accelerate | scale 1→0.96 200 ms accelerate | scrim 0.4→0 250 ms standard.

## 10. View transitions: navigation, shared elements, modals, sheets
| transition | direction rule | duration | curve | reduced motion |
|------------|----------------|----------|-------|----------------|
| parent → child (push) | child enters from trailing edge (right in LTR) or scales up from tapped item; parent shifts 20–30 % and dims | 300–400 ms | emphasized/decelerate | crossfade 150 ms |
| child → parent (pop/back) | exact reverse of push, same or −50 ms | 250–350 ms | accelerate for leaving child | crossfade |
| sibling tabs | slide in direction of travel; indicator moves with content | 200–300 ms | standard | crossfade |
| list → detail (shared element) | container transform: position, size, radius morph; detail content fades in last third | 300–500 ms | emphasized | crossfade |
| bottom sheet | rise from bottom; dismiss by drag down or accelerate out | 300–400 in / 250 out | decelerate / accelerate | fade |
| side drawer / nav | slide from its edge; stays nearby on close (standard curve) | 250–300 / 200 | decelerate / standard | fade |
| dialog | scale 0.9–0.92→1 + fade, centered | 250–300 / 150–200 | decelerate / accelerate | fade |
| toast/snackbar | from bottom (mobile) or bottom-left/right (desktop), 16 px travel | 240 / 150 | decelerate / accelerate | fade |
| hierarchy zoom (Photos-style) | zoom in = deeper, zoom out = up | 300–400 | emphasized | crossfade |

Web implementation
```js
if (!document.startViewTransition) { navigate(); }
else { document.startViewTransition(() => navigate()); }
```
```css
::view-transition-old(root) { animation: 200ms var(--ease-accelerate) both fade-out; }
::view-transition-new(root) { animation: 300ms var(--ease-decelerate) both fade-in-slide; }
.hero-image { view-transition-name: hero; }   /* shared element */
@media (prefers-reduced-motion: reduce) { ::view-transition-group(*) { animation-duration: 150ms; } ::view-transition-old(root), ::view-transition-new(root) { animation-name: fade-out, fade-in; } }
```
Set direction per navigation (`data-direction="back"`) and swap the animations; mirror in RTL.

## 11. Spec template (timeline)
```
Animation: <name>            Purpose: feedback | orientation | continuity | delight
Trigger: <manual/system>     Rules: <states, constraints, interruption behavior>
| element | property | from → to | delay | duration | easing | reduced-motion |
| ...     | ...      | ...       | ...   | ...      | ...    | ...            |
Exit: <timeline or "reverse, exit tokens">
Loops/modes: <first-run vs repeat, offline, error>
Performance: transform/opacity only; layers promoted: <list>
Accessibility: aria-live/role, focus handling, 2.2.2/2.3.1 notes
```
Hand-off (NN/g, Val Head): provide a timeline table plus a motion comp video; state durations in ms (not frames), easing as cubic-bezier, delays and iteration counts explicitly.
