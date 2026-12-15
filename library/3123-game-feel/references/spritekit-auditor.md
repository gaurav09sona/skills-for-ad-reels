# SpriteKit auditor

A structured procedure for detecting SpriteKit bugs that silently kill feel and
frame rate — physics bugs, frame drops, memory leaks, scene-transition crashes,
unplayable input — by finding both known anti-patterns AND missing/incomplete
patterns. Run this before shipping any SpriteKit scene.

> **Tool use is mandatory.** Run every Glob/Grep/Read this lists; do not reason
> from memory. Run each Grep as written (don't collapse into one mega-regex), then
> Read the matching files to verify context before reporting — grep has high
> recall but needs contextual confirmation.

**Exclude:** `*Tests.swift`, `*Previews.swift`, `*/Pods/*`, `*/Carthage/*`,
`*/.build/*`, `*/DerivedData/*`, `*/.claude/*`.

---

## Phase 1 — Map the scene graph & physics architecture

Build a mental model with tool output in hand.

**Scene inventory:**
```
Glob: **/*.swift (excluding test/vendor)
Grep: import SpriteKit
      class\s+\w+\s*:\s*SKScene          # scenes
      class\s+\w+\s*:\s*SKNode           # custom nodes (often own touch handling)
      class\s+\w+\s*:\s*SKSpriteNode     # custom sprites
      SKView\(  |  SpriteView\(          # host integration (UIKit / SwiftUI)
```

**Physics configuration:**
```
Grep: physicsBody\s*=                    # body construction sites
      physicsWorld                       # gravity, contactDelegate, speed
      categoryBitMask | contactTestBitMask | collisionBitMask
      SKPhysicsContactDelegate | didBegin | didEnd
      struct\s+PhysicsCategory | enum\s+PhysicsCategory
      usesPreciseCollisionDetection
```

**Node lifecycle & action surface:**
```
Grep: addChild\( | removeFromParent\( | removeAllChildren\(
      SKAction\.run | SKAction\.customAction          # closure capture
      \.repeatForever\( | \.repeat\(                   # need withKey:
      run\(.*withKey:                                  # keyed (cancellable)
      update\(_: | didSimulatePhysics | didFinishUpdate
      touchesBegan | touchesMoved | touchesEnded
      isUserInteractionEnabled
```

**Asset & debug surface:**
```
Grep: SKTextureAtlas\( | \.atlas
      SKShapeNode\(                                    # gameplay or debug?
      imageNamed: | SKTexture\(imageNamed:
      showsFPS | showsNodeCount | showsDrawCount | showsPhysics
      #if DEBUG                                        # gating discipline
```

Read 1–2 representative scene files and any custom node subclasses. Produce a
**SpriteKit Map** (5–10 lines): scene count + purpose, custom touch-handling
nodes, PhysicsCategory discipline (named / magic / default), hierarchy pattern
(camera+world+hud / flat / unclear), action surface (`.repeatForever`/`.run`
closure counts), spawn-heavy paths, atlas usage, debug-overlay gating.

---

## Phase 2 — Detect known anti-patterns

Run all eight. Read each match before reporting.

### 1. Physics bitmask issues — CRITICAL/HIGH
Default `0xFFFFFFFF`, missing `contactTestBitMask`, magic-number masks. → Phantom
collisions, contacts never fire, unpredictable physics. Grep `0xFFFFFFFF`,
`4294967295`, `1 <<` outside a `PhysicsCategory`. **Fix:** named `PhysicsCategory`
constants assigned to category/contact/collision on every body.

### 2. Draw-call waste — HIGH/MEDIUM
`SKShapeNode` for gameplay sprites, no atlas, many separate `imageNamed:`. → Each
`SKShapeNode` is its own draw call; 50+ drops frames. **Fix:** pre-render shapes
via `view.texture(from:)`; collect sprites into an `SKTextureAtlas`. (SKShapeNode
behind `#if DEBUG` is fine.)

### 3. Node accumulation — HIGH/MEDIUM
Nodes created, never removed. → Memory growth → frame drops → OOM. Count
`addChild` vs `removeFromParent` per file; flag `addChild` in `update()`/`Timer`/
input callbacks without removal. **Fix:** offscreen `intersects(scene.frame)`
check, TTL action ending in `.removeFromParent()`, or object pooling.

### 4. Action memory leaks — HIGH/MEDIUM
Strong `self` in action closures; `.repeatForever` without `withKey:`. → Retain
cycles prevent scene dealloc; old scene's actions keep running after a transition.
Grep `SKAction\.run\s*\{`, `\.repeatForever\(`, `SKAction\.customAction`. **Fix:**
`SKAction.run { [weak self] in self?.x() }`; `run(action, withKey: "loop")` so it
can be removed. (Closures that don't reference `self` don't need `[weak self]`.)

### 5. Coordinate confusion — MEDIUM/MEDIUM
View coordinates in touch handlers instead of scene coordinates. → Touches Y-flip;
nodes react in the wrong place. Grep `touch\.location\(in:\s*self\.view`,
`location\(in:\s*view`. **Fix:** `touch.location(in: self)` inside an SKScene.

### 6. Custom-node touch without `isUserInteractionEnabled` — MEDIUM/MEDIUM
`touchesBegan` override on an `SKNode`/`SKSpriteNode` subclass without
`isUserInteractionEnabled = true`. → Touches never arrive; override is dead code.
**Fix:** set `isUserInteractionEnabled = true` in the node's init. (SKScene
defaults true.)

### 7. Missing object pooling for hot spawns — MEDIUM/MEDIUM
`SKSpriteNode(...)` in `spawn`/`fire`/`shoot`/`emit` or in `update()`/`Timer`. →
ARC/allocator pressure → frame hitches in intense action. **Fix:** pre-allocate a
pool, deactivate on despawn, reactivate on respawn.

### 8. Missing debug overlays — LOW/LOW
No `showsFPS`/`showsNodeCount`/`showsDrawCount`/`showsPhysics` in dev builds. →
Performance/physics problems go unnoticed; debugging takes 30–120 min instead of
2–5. **Fix:** set them inside `#if DEBUG`.

---

## Phase 3 — Reason about completeness (what's *missing*)

Using the Phase 1 map, check for gaps, not just defects. Require evidence from the
code — don't speculate.

| Question | Detects | Why it matters |
|---|---|---|
| Does every contacting body have explicit `contactTestBitMask`, and is `physicsWorld.contactDelegate` set? | Contact-delegate gap | Masks set but no delegate → contacts silently never fire; looks like physics, is wiring |
| On every transition, are timers invalidated, children removed, `removeAllActions()` called on persistent nodes? | Leaked previous scene | Survivors keep the old scene alive doing invisible work |
| Are nodes spawned in `update()`/recurring actions removed when offscreen (check or TTL)? | Unbounded growth | `showsNodeCount` climbs forever → OOM |
| Does `update(_:)` clamp delta time? | Time-step bomb | First frame after resume gets a multi-second delta → bodies teleport through walls |
| Are gameplay sprites loaded from a single `SKTextureAtlas`? | Atlas opportunity | Non-atlas textures each force a draw call |
| For each fast body, is `usesPreciseCollisionDetection = true` on the *moving* body? | Tunneling | Bodies faster than wall_thickness × frame_rate pass through walls |
| Are debug overlays gated `#if DEBUG`? | Production debug leak | Always-on overlays cost frames + confuse users |
| Do custom nodes release state on `removeFromParent()` (cancel observers/actions, drop refs)? | Detached-node retention | Removed nodes still consume memory; may resurrect via timers |
| Are textures preloaded async before the scene presents? | First-frame stall | Lazy load on first display → 1–2s hitch |
| Is the HUD attached to the camera (not the scene root)? | HUD-scrolls-with-world | HUD drifts offscreen when the camera moves |

---

## Phase 4 — Cross-reference (compound severity)

| Finding A | + Finding B | Compound | Severity |
|---|---|---|---|
| Default bitmask (1) | active contact delegate + `didBegin` | Phantom contacts fire constantly; logic reacts to non-events | CRITICAL |
| Strong self in `.repeatForever` (4) | transition without `removeAllActions()` | Old scene leaks AND keeps spawning into the leaked scene | CRITICAL |
| Node accumulation (3) | spawn from `update()` (60Hz) | Frame rate falls off a cliff in seconds | HIGH |
| SKShapeNode gameplay (2) | many sprite types in scene | Draw count explodes, unbatchable | HIGH |
| Coordinate confusion (5) | custom `anchorPoint` | Touch lands on the wrong sprite; hours to debug | HIGH |
| Custom-node `touchesBegan` (6) | missing `isUserInteractionEnabled` | Silent input dead zones | HIGH |
| Missing pooling (7) | burst spawn (gun, emitter) | Frame hitch every burst | MEDIUM |
| Missing time-step clamp (P3) | physics-heavy scene | Post-resume teleport through walls; state corrupts | HIGH |
| HUD on scene root (P3) | scrolling camera | HUD drifts offscreen | MEDIUM |

Cross-domain overlaps to flag: strong-`self` action capture → memory audit;
main-thread texture loading blocking `update()` → concurrency/performance audit;
always-on debug overlays → energy audit; `SpriteView` recreating the scene on
parent re-render → SwiftUI-performance audit.

---

## Phase 5 — Health score

| Metric | Value |
|---|---|
| Scene count | N SKScene subclasses |
| PhysicsCategory discipline | named / mixed / magic-or-default |
| Add/remove balance | M addChild vs N removeFromParent (ratio) |
| Action capture | M of N closures use `[weak self]` (%) |
| Atlas adoption | atlased / partial / none |
| Object pooling | present for hot spawns / missing |
| Debug overlay gating | `#if DEBUG` / always-on / absent |
| Time-step clamping | present / missing |
| **Health** | **PERFORMANT / DEGRADED / UNPLAYABLE** |

- **PERFORMANT** — no CRITICAL; named bitmasks on every body; balanced add/remove
  with cleanup; `[weak self]` everywhere; gameplay atlased; overlays `#if DEBUG`;
  hot spawns pooled; time-step clamped.
- **DEGRADED** — no CRITICAL, but HIGH/MEDIUM present (SKShapeNode in gameplay,
  missing pooling/atlas, occasional strong-self, no time-step clamp). Runs but
  janks on older devices / long sessions.
- **UNPLAYABLE** — any CRITICAL (default bitmask + active contact delegate, leaked
  scene with running infinite actions, runaway `update()` spawns, or silent input
  dead zones + coordinate confusion).

---

## Output format

```markdown
# SpriteKit Audit Results
## SpriteKit Map
[5–10 lines from Phase 1]
## Summary
CRITICAL: N · HIGH: N · MEDIUM: N · LOW: N
## Health Score
[Phase 5 table]
## Issues by Severity
### [SEVERITY/CONFIDENCE] [Pattern]: [Description]
File: path:line · Phase: [2|3|4]
Issue / Impact / Fix (code) / Cross-audit notes
## Recommendations
1. CRITICAL fixes  2. HIGH fixes  3. completeness gaps  4. test plan
```

Limits: >50 issues in a category → top 10 + total + top-3 files. >100 total →
summarize by category, CRITICAL/HIGH detail only.

---

## False positives (NOT issues)

- `PhysicsCategory` struct/enum definitions (these are the fix)
- `SKShapeNode` only behind `#if DEBUG`
- `[weak self]` already present
- `isUserInteractionEnabled = true` already set on a custom-touch node
- Debug overlays already gated `#if DEBUG`
- add/remove imbalance where missing removals are TTL actions ending in `.removeFromParent()`
- `imageNamed:` for a one-off background (atlas overhead exceeds benefit for one texture)
- `update(_:)` without time-step clamp in a turn-based / non-physics game
- HUD on the scene root in scenes with no moving camera
