# Posing, blocking & wardrobe — how to place people so they look right

Read this before you place any actor. Every rule here comes from a defect that shipped and had to be fixed.
Visual references: `docs/pose-catalog.jpg` (every clip, still `lab-poses`) and `docs/holds.jpg` (rifle holds,
sitting, kneeling, cast and sling, still `lab-holds` frames 0/1/2).

## 1. Facing math (the #1 source of "tf is this rotation")
- The model is in metres, 1.81 m tall, and its default facing is **+Z**.
- `actor.root.rotation.y = θ` faces **(sin θ, cos θ)** in XZ:

  | θ | faces |
  |---|---|
  | 0 | +Z |
  | π/2 | +X |
  | π | −Z |
  | −π/2 | −X |

- **To face a point:** `θ = Math.atan2(target.x - x, target.z - z)`. Always compute it; never eyeball π ± something.
- **When moving:** facing = direction of travel. Velocity (vx, vz) gives `θ = atan2(vx, vz)`. A walker whose θ disagrees with its velocity moonwalks or crabs.
- **Actor's left** = (cos θ, 0, −sin θ). Use `frontOf(actor, bone, fwd, side, up)` for cameras: it is relative to the facing, so the camera never ends up behind or inside a body.

## 2. Long guns: always use a Hold, never a pistol clip
`Pistol_*` mocap is one-handed. With a rifle in the hand it gives a bowing, folded body with the rifle pointing up or
backward. Rifles and Brens are placed in the **torso frame** and both arms are solved with two-bone IK:

```ts
actor.pose([{ clip: "Idle_Loop", t, loop: true }], undefined, { mode: "aim", at: new THREE.Vector3(x, 1.2, -64) });
```

| mode | use for | base clip |
|---|---|---|
| `aim` (+ `at`) | firing / covering a target; butt in the right shoulder, both hands on | `Idle_Loop` (standing), `Crouch_Idle_Loop` (crouched) |
| `low` | patrol / waiting: low ready, muzzle down-left across the body | `Walk_Loop`, `Idle_Loop` |
| `port` | running or advancing: diagonal across the chest | `Jog_Fwd_Loop`, `Sprint_Loop` |
| `slung` | marching, working, airfield; on the back, arms free | `Walk_Loop`, `Walk_Formal_Loop`, `Fixing_Kneeling` |

- The default for a rifle/bren actor with no hold is `slung`, which is always safe.
- **Cover height decides the base clip.** The aim line is about 1.45 m standing and about 1.0 m crouched. Behind a 1.1 m wall, stand. Behind a 0.6 m berm, crouch. Prone has no clip yet, so don't stage it.
- **Face the target first** (§1), then aim. The IK solves the arms, not the hips.
- **Muzzle flash** (`muzzleFlash(ctx, actor.prop, …)`) only when the hold is `aim`.
- **Knives and kukris** stay hand-parented (`hand_r`) and work with `Sword_*` and `Punch_*` clips.
- **An actor with a cast arm** (`cast` + sling) gets no rifle. The good hand can still work: `Interact`, `Fixing_Kneeling`.

## 3. Moving bodies
- **Root motion is off.** Move `root.position` yourself at the clip's ground speed so the feet don't slide:

  | clip | speed |
  |---|---|
  | `Walk_Loop` | ≈1.25–1.3 m/s |
  | `Walk_Formal_Loop` | ≈1.1 m/s |
  | `Jog_Fwd_Loop` | ≈3.2–3.4 m/s |
  | `Sprint_Loop` | ≈5 m/s |
  | `Crouch_Fwd_Loop` | ≈1 m/s |

- **Real time for bodies:** `t = F / fps`. Never sample a clip with the duration-scaled `f`, because a longer beat would play the run in slow motion and it reads as a hop. Don't cap distance; extend the path or cut.
- **No spine "lean" nudges on runs.** Jog and Sprint already lean. An extra `spine_02` rotation folds the body.
- `nudge(bone, x, y, z)` is for small looks (`neck_01` ±0.2 rad), never for posture.

## 4. Sitting, kneeling, crouching
- **Sitting:** `Sitting_Idle_Loop` / `Sitting_Talking_Loop` with the root on the **floor**. The clip lowers the hips. Put the seat top at **0.45 m** (box 0.5 × 0.45 × 0.45 centred about 0.12 m behind the root, along −facing).
  - Vehicle bench: 0.45 m.
  - Ground sitting: not supported, so use `Crouch_Idle_Loop`.
- **Get up / sit down:** `Sitting_Enter` (≈1.3 s) → `Sitting_Idle_Loop` → `Sitting_Exit`. Blend over 6 frames.
- **Kneeling work** (laying cloth, first aid, filling magazines): `Fixing_Kneeling`. Hands work at about 0.3 m in front of the knees, so put the prop there.
- **Crouching** behind low cover: `Crouch_Idle_Loop`. Advancing crouched: `Crouch_Fwd_Loop`.
- **Talking pair:** both `Idle_Talking_Loop` / `Idle_Loop`, 1.1–1.4 m apart, each facing the other (§1 atan2).

## 5. Staging groups
- Stagger men 1.8–3 m apart and vary their depth by 0.2–0.5 m. Never put them on a perfect line or hide one behind another from the camera.
- Offset clip times per actor (`t + i * 0.37`) so loops don't march in sync.
- Varied height (`scale` 0.96–1.03) and skin tint come from `dress(role, i)`.
- Close-ups: the camera must not sit inside cover or a body. Check with a half-scale still before any full render.

## 6. Wardrobe — roles must read at a glance (`src/engine/three/wardrobe.ts`; full guide: CHARACTERS.md)
`dress(role, i, overrides)` returns a full Look. Roles differ by **value or hue**, not by shades of the same olive:

| role | look |
|---|---|
| infantry | olive shirt, darker trousers, brodie helmet, rifle |
| officer | lighter khaki shirt, peaked cap (or the episode's headgear), no long gun |
| pilot | sand one-piece flying suit, brown leather flying helmet (`flyhelmet`) with goggles |
| aircrew | dark-blue overalls, cap |
| medic | khaki, maroon beret, light webbing |
| navy | whites, white cap |
| enemy | civilian greys and browns, headwraps, mixed sleeves. Never a look-alike of our uniform |
| civilian | earth tones; turban, cap or bare head |

Period-correct colours come from the researcher's notes. These presets are defaults, not facts.

## 7. Pose QC (before a full render)
1. Render half-scale stills at every internal cut: `pnpm studio still <comp> <frames> --scale 0.5`. Make a contact sheet.
2. For each person check:
   - facing matches travel or target;
   - feet on the ground, no sliding;
   - rifle: both hands on, butt at the shoulder, muzzle toward the target or safely down;
   - no folded spine;
   - no clipping into walls.
3. Re-run `lab-holds` after any change to `actor.ts`.
