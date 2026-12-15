---
name: wiom-motion
description: Wiom Motion Doctrine (v1.0, locked) — transition and animation rules for the Wiom Android apps, PLUS the Motion Spec procedure (§9) that absorbs the retired motion-agent — the pipeline's HOW-IT-MOVES lane, applied by the design-run operator. Motion tokens (durations, easings), page-to-page transition rules, surface enter/exit, in-screen idioms, the two scoped success motifs, loop specs by reference to wiom-loader, anti-patterns for budget devices, and the rulings ledger (defect backlog tracked in Linear). Use when specifying, reviewing, or implementing any transition or animation in a Wiom app, or at stage 5 of a design run.
---

# Wiom Motion Doctrine — v1.0 (LOCKED)

**Status:** locked by Ashish Agrawal on Aug 26, 2026 (rulings ledger in §7). §2–§6 are normative rules. Shipped code that violates them is a **defect** — tracked as `[Motion DB-n]` issues in Linear (wiom-csp-app), fixed by engineering, never re-legitimized by citing "but it shipped." Future open questions get added to §7 marked OPEN; only OPEN items are flags rather than rules.

**Grounding:** audit of `wiom-csp-app-jul28` (Aug 26, 2026) + the pre-existing written motion specs: `wiom-toast` SKILL §11, `wiom-loader` SKILL §2–§3 (Animation ownership), `wiom-progress-indicator` animation-ownership section. Section numbers refer to the DS repo's `origin/main` — the local clone's working tree is stale and numbers its sections differently.

## 1. Principles

1. **Motion states meaning, never decoration.** A transition exists to say "where did this come from / what changed." If removing the motion loses no meaning, remove the motion.
2. **Calm by default.** Wiom users are often mid-task under pressure (customer standing in front of the partner). Motion never adds urgency; nothing pulses, bounces, or celebrates outside the two sanctioned exceptions: the scoped celebration motif (§5) and SLA-critical status dots (A6.3).
3. **Cheap transforms only.** Budget Tier-3 devices: animate alpha, translate, scale, rotate. Never blur, never `animateContentSize` on long lists, never layout-thrashing animations.
4. **One motif per meaning.** The same meaning (expand, success, loading) always moves the same way, app-wide — success has exactly two motifs because it has two meanings (§5).
5. **Component-internal motion lives in the component's own skill.** `wiom-toast` §11 (including the toast's enter/exit slide and its 2 s / 8 s / persistent timers), `wiom-loader` §2–§3 (Animation ownership — the internal loops only), and `wiom-progress-indicator` remain authoritative for their components. Where this doctrine restates one of those specs (e.g. the §4 toast row) the restatement is a **non-normative mirror — always cite the component skill, never the mirror**. This doctrine governs everything the component skills don't: pages, sheets, dialogs, overlays, steps, in-screen idioms, and how loading states arrive/resolve (the loader skills spec only the loops themselves).

## 2. Motion tokens

Durations:

| Token | Value | Use | Authority |
|---|---|---|---|
| `motion.instant` | 0 ms | Deliberate no-motion (data refresh in place, skeleton ENTRY) | schema-driven re-render; G-7 ruling |
| `motion.micro` | 200 ms | Chevron rotation, icon state, small color/alpha ticks, dialog fade in/out | 11 shipped `tween(200)` sites; D-2 ruling |
| `motion.surface` | 300 ms | Surface enter/exit (sheet, overlay), skeleton→content resolve, color crossfades | M3 sheet default codified; G-1/G-7 rulings; progress color 300 ms |
| `motion.emphasis` | 450–600 ms | Progress fill, draw-on rings, success staging — applies per segment to the dominant stroke; staged sequences may compose emphasis + surface segments (e.g. confirmation motif ring 450 ms + check 300 ms ≈ 750 ms total) | progress fill 600 ms; DeliveryConfirmedScreen.kt:117-126 |
| `motion.page` | 300 ms | Page-to-page cross-fade | D-1 ruling (shipped 700 ms library default is defect DB-1) |

Easings:

| Token | Value | Use |
|---|---|---|
| `ease.standard` | `FastOutSlowInEasing` | Default for one-shot tweens (Compose default) |
| `ease.enter` | `LinearOutSlowInEasing` (EaseOut family) | Things arriving |
| `ease.exit` | `FastOutLinearInEasing` (EaseIn family) | Things leaving |
| `ease.linear` | `LinearEasing` | Loops ONLY (loader, shimmer, scan-line) — never one-shot |
| `spring.settle` | `spring(stiffness = StiffnessMediumLow)` | Enter/exit springs for in-screen reveals (`AnimatedVisibility`) |

Toast note: the toast's own `EaseOut`/`EaseIn` curves come verbatim from wiom-toast §11 (component-owned, D-3 ruling) — they are §11's values, not aliases of `ease.enter`/`ease.exit`.

Rule: a motion with no token is a gap — flag it (`M-GAP`), don't inline a new value.

## 3. Page-to-page transitions

**Shipped reality:** every one of the ~120 NavHost destinations (21 in AppNavGraph.kt + the feature nav-graph extensions wired into the same NavHost) rides the nav-compose default symmetric 700 ms cross-fade — now defect DB-1. The window background is tinted `#FFFAF9FC` so the cross-fade doesn't flash white (themes.xml:3-6); that tint stays.

Rules:
- R3.1 Page transitions are **cross-fade only** — no slides, no shared-axis. Hierarchy is carried by containers (sheet/dialog vs page), not by directional motion. Directionality lives only in the in-route step-change idiom (§5).
- R3.2 The page cross-fade is `motion.page` (300 ms) `ease.standard`, symmetric; back-pop identical. System back and predictive back inherit it. (D-1 ruling.)
- R3.3 NavHost transitions must be **explicit** — tokens passed in code, never left to a library default; a library upgrade must not silently change the app's page motion.
- R3.4 Full-screen overlays drawn above the NavHost (e.g. the FPN overlay) enter/exit with a `motion.surface` fade — never instant. (G-1 ruling; shipped instant mount is defect DB-7.)

## 4. Surface enter/exit

| Surface | Motion | Authority |
|---|---|---|
| Bottom sheet | Slide up from bottom + scrim fade, `motion.surface` `ease.standard` settle (the M3 default, codified) | shipped M3 default; G-4 closed into this row |
| Dialog | Fade in/out `motion.micro`, scrim fades with it | D-2 ruling (shipped platform-default fade is defect DB-2) |
| Toast | Slide in from bottom 300 ms `EaseOut`, slide out 300 ms `EaseIn`; timers 2 s / 8 s / persistent — **non-normative mirror of wiom-toast §11: always cite §11, never this row** | wiom-toast §11, authoritative per D-3 ruling (app's default-spring slide is defect DB-3) |
| Overlay above NavHost | Fade in/out `motion.surface` | R3.4 / G-1 ruling |
| Sheet-over-sheet / dialog-over-sheet | Top surface animates per its own row; the surface below does not move | stacking allowed by wiom-dialog §3 |

## 5. In-screen idioms

- **Expand/collapse** (accordions, drilldowns): chevron rotates 0→180° in `motion.micro` `ease.standard`; body reveals with `AnimatedVisibility` expand/shrink on `spring.settle`. The app's most repeated idiom — keep it exactly.
- **Reveal-on-condition** (CTA appears when a gate passes): fade + slide/expand on `spring.settle`. Every reveal MUST define its exit pair — enter-only `AnimatedVisibility` is a defect (G-5 ruling; shipped enter-only reveals are defect DB-9).
- **Step change inside one route** (wizard steps that aren't nav destinations): directional `AnimatedContent` — forward: `slideInHorizontally { it/3 } + fadeIn` with `slideOutHorizontally { -it/3 } + fadeOut`, mirrored for back (the shipped BookingCancelConfirmSheet pattern, now the rule per G-2; instant step swaps are defect DB-8).
- **Value/color state change** (selected, confirmed): `animateColorAsState` on its default spring; numbers do not roll — no counter animation exists outside wiom-progress-indicator's Circular centre-% count-up, which is component-internal (§1.5); adding one elsewhere is a new §7 item, not a default.
- **Success — two scoped motifs (D-4 ruling):**
  - **Confirmation motif** (money, commit, receipt, step-completion moments): the calm sequence — ring draws on `motion.emphasis` 450 ms `LinearOutSlowIn`, check follows 300 ms, ≈750 ms total. Never bouncy.
  - **Celebration motif** (partner milestone moments only — e.g. first installation, bonus earned; never money/commit surfaces, per A6.4): the spring circle+check pop (`DampingRatioMediumBouncy`, `StiffnessLow`).
  - Every success surface must be classified one or the other; a surface that fits neither is `M-GAP`. (The shipped NetBox swap scan-success bouncy motif needs reclassification — defect DB-4.)
- **Loading:** skeleton ENTERS instantly (`motion.instant` — never delay showing that work started); skeleton→content RESOLVES with a `motion.surface` cross-fade (G-7 ruling). The loops themselves defer to `wiom-loader` §2–§3 (spinner 1 s linear, skeleton shimmer 1.5 s linear sweep, brand loop 1.3 s linear, dots 1 s keyframes) — per the D-5 ruling the loader spec stands, so the app's 1.2 s shimmer is defect DB-5 and the static wallet "ShimmerCard" is defect DB-6.

## 6. Anti-patterns (hard rules)

- A6.1 No per-screen motion invention. Tokens/idioms above or a flag — never a bespoke duration/easing inline.
- A6.2 No infinite animation on determinate states (from wiom-progress-indicator: fills are caller-driven tweens).
- A6.3 `ease.linear` only in loops; loops only in loaders/scanners — with exactly one sanctioned exception (G-6 ruling): a status dot may run its 2 s alpha pulse ONLY for SLA-critical task states. No other content loops, ever.
- A6.4 No celebratory motion on money/commit surfaces — those always use the confirmation motif (§5); motion never delays showing a receipt or confirmation.
- A6.5 Motion must degrade gracefully when Android's "Remove animations" accessibility setting is on — meaning must survive with all animations off.
- A6.6 No motion on list reorders/feed refreshes by default (`motion.instant` is the schema-driven-renderer default for data changes in place).

## 7. Rulings ledger

**Locked Aug 26, 2026 by Ashish Agrawal:**

| ID | Ruling |
|---|---|
| D-1 | Page cross-fade = 300 ms explicit (`motion.page`) |
| D-2 | Dialog = `motion.micro` fade in/out |
| D-3 | Toast: wiom-toast §11 spec stands (300 ms EaseOut/EaseIn); app fixed to spec |
| D-4 | Success: keep both motifs, scoped — confirmation (calm ring) for money/commit/step-completion; celebration (bouncy) for partner milestones only |
| D-5 | Skeleton shimmer: loader spec stands (1.5 s linear); app aligns |
| G-1 | FPN/NavHost overlays fade `motion.surface` |
| G-2 | Wizard steps use the directional slide idiom |
| G-3 | Wallet ShimmerCard gets real shimmer per loader spec |
| G-4 | (pre-lock) bottom-sheet motion closed into §4 row 1 |
| G-5 | Exit pairs required on every reveal |
| G-6 | Status-dot pulse allowed ONLY for SLA-critical states (A6.3 exception) |
| G-7 | Skeleton enters instantly; skeleton→content resolves via `motion.surface` cross-fade |
| G-8 | The wiom-figma path consumes `MOTION_SPEC.md` for Figma prototype motion parity |

**Defect backlog — moved to Linear (Oct 5 2026).** Shipped code that violates a locked rule is an engineering work item. These are tracked in Linear against **wiom-csp-app** as issues titled `[Motion DB-n] …`, not in this doctrine. The IDs DB-1…DB-9 stay stable so the inline references in §2–§5 still resolve. A new defect gets the next DB number and a Linear issue, never a row here.

No items are currently OPEN. A future open question is added here marked OPEN, and agents flag it (`M-OPEN-<id>`) rather than rule on it.

## 8. Consumption

The motion lane of the design pipeline specs motion from this doctrine via the §9 procedure (applied by the design-run operator; the motion-agent it replaces was retired Aug 2026): §2–§6 are citable rules; any §7 item marked OPEN is raised as an `M-` flag, never applied. Implementers (`ui-builder`) and reviewers (`design-qa-agent`) cite this file by section; the wiom-figma operator path consumes `MOTION_SPEC.md` for prototype motion parity (G-8 ruling). Component-internal motion is cited from the component's own skill (§1.5 precedence) — never from this doctrine's mirrors. The engineering to-do list for bringing the shipped app up to this doctrine is the `[Motion DB-n]` issue set in Linear (wiom-csp-app).

## 9. Motion Spec procedure (the pipeline's HOW-IT-MOVES lane)

Applying this section puts you in the motion lane: pattern + duration token + easing token for every screen change and in-screen state change — nothing else. You inherit *which* transitions exist from the Journey Map and *which* containers/components from the Component Spec; you never change screens, containers, components, or code, and you never spec motion inside a component that has its own motion section (its skill owns it). Out-of-lane content routes per the design-run lane map — load the design-run skill for the owner table when applying this section standalone.

**Inputs:** `JOURNEY_MAP.md` §3 (every transition edge) and §4 (state changes with content differences); `SCREEN_HIERARCHY.md` (on-demand disclosure slots — each needs a reveal idiom); `COMPONENT_SPEC.md` (the container per surface, taken as given). Component-skill source of truth: installed `wiom-*` skills first, else the DS repo at `origin/main` via `git show` — never a stale working tree (section numbers differ).

**Output — `MOTION_SPEC.md`** (run directory):

```
## 1. Transitions (from Journey Map §3)
| edge (from → to) | container change | motion pattern | tokens | authority |
Every §3 edge exactly once, including back/escape edges.
## 2. State changes (Journey §4 + Hierarchy on-demand slots)
| screen-id.state or slot-id | change | idiom | tokens | authority |
(expand/collapse, reveal + its REQUIRED exit pair, step change, value/color
change, loading enter/exit, success motif classified per D-4's scoping)
## 3. Component-internal motion — deferred
| component | authority |  ← the ONLY valid place for component-owned motion
## 4. No-motion declarations — deliberate motion.instant, declared not omitted
## 5. Open flags — M-OPEN-<id> / M-GAP / M-CONFLICT
```

**Hard rules (unchanged from the retired agent):** tokens and named idioms only — a raw ms/easing value outside a doctrine quote is a defect; complete coverage — every Journey §3 edge and content-changing §4 state gets a row or a §4-of-this-spec no-motion declaration; locked rulings are specced even where shipped code diverges (cite the DB item); §7 OPEN items are flagged `M-OPEN-<id>`, never resolved in a spec — an edge touched by an OPEN item still gets its row (spec the doctrine's stated baseline and attach the flag; the flag marks the row provisional, it does not excuse the row); every success surface is classified confirmation-vs-celebration per D-4 (celebration never on money/commit); every row cites wiom-motion § or a component skill §; the lane's only output is `MOTION_SPEC.md`.
