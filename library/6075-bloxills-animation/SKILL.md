---
name: bloxills-animation
description: >-
  Roblox animation, rigging, combat feel, and camera skill. Covers
  R6/R15/skinned rigs, Moon Animator & Blender FBX pipelines,
  anticipation/active frames/hitstop/smear, `Animator` priorities,
  `GetMarkerReachedSignal`, procedural CFrame springs, `IKControl`, and dynamic
  cameras.
license: MIT
metadata:
  author: Bloxills
  version: "1.0.0"
---

# Bloxills Animation — Rigging, Game Feel & Camera Choreography

Great Roblox games are felt in the first 3 seconds of moving, swinging, shooting, or lifting. Stiff linear keyframes and bare static cameras kill immersion. Combine **snappy animation craft**, **frame-synced VFX/SFX markers**, **procedural CFrame springs**, and **reactive camera choreography**.

---

## 1. Rig Architecture & Authoring Pipeline

| Rig Type | Best For | Key Engineering Notes |
| :--- | :--- | :--- |
| **R6** | Battlegrounds, Anime Combat, Classic Simulators, Fast Obbies | Ultra-clean readable silhouettes, snappy low-joint posing, instant familiarity; animate via `Motor6D` transforms. |
| **R15** | Avatar-forward Social/RP, RPGs, Modern Shooters, Layered Clothing | Full 15-part hierarchy + `IKControl` foot/hand placement + Roblox Dynamic Heads (`FaceControls`). |
| **Custom Skinned (`Bone`)** | Bosses, Animals/Pets, Creatures, Stylized Weapons | Author & weight-paint in Blender (`1 Blender unit = 1 stud` or scale `0.01` consistently), export FBX (`Apply Transform`, `Bake Animation`, disable `Add Leaf Bones`), import via Studio 3D Importer / `rbx-import-asset`. |

### Authoring Tools Best Practices
- **Moon Animator 2 / Roblox Animation Editor**: Use **Cubic / Back / Exponential** easing styles instead of default `Linear`! Snap active strike frames over **2–3 frames at 60 FPS** (`0.033–0.05s`) for explosive impact, while stretching **anticipation** (`0.12–0.22s`) and **follow-through/settle** (`0.18–0.30s`).
- **Animation Markers (Zero Magic `task.wait` Timers!)**: Place named `KeyframeMarker`s (`Windup`, `SmearStart`, `SmearEnd`, `HitStart`, `HitEnd`, `Footstep`, `ReleaseArrow`, `RepPeak`) inside the animation itself and bind `track:GetMarkerReachedSignal(...)` so hitboxes, smear meshes/trails (`bloxills-vfx`), and layered Foley/whoosh/impact sounds (`bloxills-sfx`) stay locked to the exact visual frame even if `AdjustSpeed()` changes!

---

## 2. Runtime `Animator` Layering Rules (`--!strict`)

1. **NEVER call deprecated `Humanoid:LoadAnimation()`**. Always resolve `local animator = humanoid:FindFirstChildOfClass("Animator")`.
2. **Preload & Cache Tracks**: Load and cache `AnimationTrack`s per character (clean up on `CharacterRemoving`); never load a fresh `Animation` instance every attack (hits the 256 active track cap and lags!).
3. **Strict `AnimationPriority` Hierarchy**:
   - `Core` / `Idle` → Breathing, idle stance
   - `Movement` → Walk, sprint, crouch, swim, air-fall
   - `Action` → Equip, interact, bench-press rep loop, reload
   - `Action2` → Basic M1 combos, light skills
   - `Action3` → Heavy finishers, ultimates, dodges/dashes
   - `Action4` → Hitstun, guard-break, knockback, cutscenes (always overrides lower actions)
4. **Crisp Blend Times**:
   - Movement transitions: `fadeTime = 0.15–0.22s`
   - Combat M1 swings / parries / dodges: `fadeTime = 0.04–0.08s` (too slow feels mushy!)
   - Cancel cleanly: `track:Stop(0.06)` before starting the next combo step.

---

## 3. The Game-Feel Multiplier Stack

A great Roblox action NEVER relies on keyframes alone — stack **5 synchronized layers** (complete Luau implementations in [references/combat-procedural-and-camera.md](./references/combat-procedural-and-camera.md)):

1. **Anticipation & Telegraph**: Wind-up pose + subtle glow/audio riser so players read attacks and feel weight.
2. **Smear Frames & Motion Accent (Sakuga Feel)**:
   - On the **1–3 fastest peak swing frames** (`SmearStart` → `SmearEnd` marker, `0.033–0.05s`), pair a subtle `Motor6D.Transform` stretch/overshoot (or fanned blade smear model) with a 3D curved crescent smear mesh & multi-ribbon brushstroke `Trail` (`bloxills-vfx`) + velocity-pitched air whoosh (`bloxills-sfx`) — snap cleanly back on follow-through so silhouettes stay razor-sharp!
3. **Hitstop (Impact Freeze)**: On melee/heavy hit, momentarily drop attacker & victim `AnimationTrack:AdjustSpeed(0.04)` for **`0.04–0.08s`** (3–5 frames) while particles/sparks still play — instantly makes hits feel 10× heavier!
4. **Procedural CFrame Springs**:
   - First-person viewmodels: mouse look sway, walk bob, sprint tilt, firing kickback + spring recovery.
   - Third-person characters: torso lean into turns (`RootJoint.C0` spring), head look-at-target, weapon trail lag.
   - Training/Simulator props (e.g., bench press / pickaxe / bow draw): elastic scale squash-and-stretch + glow pulse on rep completion.
5. **Inverse Kinematics (`IKControl`)**:
   - Foot placement on slopes/stairs (`Enum.IKControlType.Position`, `SmoothTime = 0.08`).
   - Hand-to-weapon grip / climbing ledges / steering wheels / bowstring pull.
6. **Camera Choreography**:
   - **Trauma-Based Spring Shake**: Squared trauma (`shake = trauma^2`) driving Perlin/noise pitch/yaw/roll offsets — decays smoothly, never jerks violently.
   - **FOV Kick**: Sprint (`70° → 78°`), Dash/Ultimate (`70° → 84° → 70°`), Bow Draw zoom (`70° → 56°`).
   - **Projectile / Action Chase-Cam**: Smoothly detach `Camera.CameraType = Scriptable` behind fired arrows/projectiles or cinematic reveals (with live speed-based FOV + smooth return to `Custom` on impact or `CharacterRemoving`!).

---

## 4. Anti-Patterns to Reject
- Linear keyframes with uniform spacing (robotic, zero weight).
- Hardcoded `task.wait(0.35)` to sync hitboxes/VFX instead of `GetMarkerReachedSignal`.
- Animating `HumanoidRootPart` directly from client `CFrame` tweens during normal locomotion (fights physics & triggers anti-cheat).
- Modifying `Camera.CameraType = Scriptable` without a `Janitor`/`Trove` restore guard on death/teleport/error (permanently locks the player's camera!).
- Leaving `AnimationWeightedBlendFix` assumptions outdated — always author non-animated limbs cleanly or set explicit `Priority` & `Weight`.
