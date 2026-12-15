# World sketch — mandatory ASCII map

Save as `projects/[name]/world-sketch.md` **before** `World.tsx`.

Gate: no spatial code without this file. Pre-flight checks existence.

## Format

```md
# World sketch — [Project]
Topology: [name]
World height: [px] — NOT 5000/5200

## Side view (camera travels ↓)

```
Y=0    ┌─────────────────────────────┐
       │ OPEN: cursor macro        │  archetype: macro-hit
       └─────────────────────────────┘
Y=480      ╲  hook ribbon (angled)  ╱   archetype: horizontal-ribbon
Y=1290 ┌──────┐
       │ phone│  3D tilt -12°       archetype: mobile-device
       │  UI  │  scroll interior
       └──────┘
Y=2680   ● stat   ● stat   ● stat     archetype: proof-orbs
Y=3900 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━   archetype: bottom-ticker lockup
```

## Top-down (where content sits on X)

```
|..........|..........|..........|..........|..........|..........|
0         320        640        960       1280       1600      1920

OPEN: content upper-right third only
HOOK: diagonal band lower-left → center
UI:   phone center-right (not center-center)
```

## Camera notes

- Whip 1 @ Y≈480 → hook
- Whip 2 @ Y≈1290 → phone screen
- Open scale: 5.8x on cursor texture
- Lock: flatten rotateX, scale 1.0

## 3 diffs from showcase (visual)

1.
2.
3.
```

## Rules

- **Both** side view and top-down required
- Every zone labeled with **archetype name** (from layout-uniqueness.md)
- Y positions must match `design-variation.json` zones
- Must show **asymmetric** placement (not all center)
- Pre-flight fails if file missing

## Bad sketch (reject)

```txt
"standard launch with browser and CTA"
```

## Good sketch (approve)

Specific Y values, named archetypes, asymmetric X placement, whip notes tied to zones.
