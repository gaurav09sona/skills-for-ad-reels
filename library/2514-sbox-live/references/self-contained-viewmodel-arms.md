# Porting a self-contained (non-Facepunch) weapon model into a first-person viewmodel

**When to read this:** you want to add a weapon whose viewmodel is a **self-contained mesh from another
game** (Rust, CS, etc.) — a single gun+hands mesh on its **own skeleton**, with **no separate arms renderer**
and **no bone names in common** with the s&box citizen rig — into a viewmodel system that was built for
Facepunch-style rigs (a `w_`/`v_` gun with a **separate arms model bone-merged** onto it and driven by a
citizen animgraph). Everything here was paid for in a long debugging session getting a **Rust AK** working as
a first-person weapon with the Facepunch human arms retargeted onto it, jitter-free — and then **proven a second
time on the Rust SMG**, which (once the tuning was made per-weapon, §5e-bis) went from download to a working,
placed, animated first-person weapon in one pass with the AK's bone map and animgraph reused wholesale. It
generalises to any foreign viewmodel; a **sibling from the same source is nearly free**.

The end state that works: the rust gun renders as-is; the Facepunch arms are draped over it via a **manual
retarget** (not a bone-merge); the baked rust hands are hidden by a **material override** (not by collapsing
bones); and the arms are driven from the gun's **rendered bone objects** so they don't lag.

---

## 0. The two viewmodel architectures

| | Facepunch FP weapon | Self-contained (Rust) weapon |
|---|---|---|
| Mesh | gun mesh only | gun **+ baked hands** in one mesh |
| Arms | separate `v_first_person_arms_human.vmdl`, **bone-merged** onto the gun | none — hands are baked in |
| Skeleton | citizen names (`hand_R`, `arm_upper_R`, `finger_index_0_R`…) | foreign (`r_hand`, `r_upperarm`, `r_index1`…) |
| Animation | citizen animgraph drives the shared skeleton; arms follow by bone-merge (lag-free) | its own animgraph on its own bones |
| Lighting | diffuse **skin** material authored for the viewmodel pass → reads fine | often a **metal/complex** gun material + a differently-authored hands material → reads dark |

The whole difficulty is that the game's arm pipeline (`Weapon.ApplyArms`, bone-merge, `holdtype`) assumes the
FP shape. A self-contained model breaks all of it, so you build a parallel path.

**Sourcing sibling models — the `rust` org on sbox.game is a goldmine.** `package_search "rust …" type:model`
surfaces a whole catalog published by the **`rust`** org: `rust.v_ak47`, `rust.v_rust_smg`, `rust.v_thompson`,
`rust.v_t1_smg`, `rust.v_semi_auto_rifle`, `rust.vpython`, `rust.v_rust_crossbow`, … — all self-contained
viewmodels from the same source. **They share ONE skeleton** (`r_hand`, `l_hand`, `r_upperarm`, `r_index1`, …,
mirrored `l_*`, on a `pelvis` root), so a **bone map authored for one rust weapon drives every other verbatim** —
confirm with `Model.Load(path).Bones` first, but in practice the AK's 38-bone map drove the rust SMG with **zero
changes**. `package_download <ident>` lands the compiled tree under `game/.claude-sbox/downloads/<ident>/`;
**vendor just its `weapons/<gun>/` `_c` subtree** into `Assets/weapons/<gun>/`. The shared
`materials/hands/rust_hands.vmat` + `materials/default/` you vendored for the first rust weapon are **reused** —
don't re-copy. A vendored viewmodel needs **no cloud mount**; the third-person world model can reuse a Facepunch
mount already in the project (e.g. `w_mp5`), so a whole new gun can need **no `WeaponAssetMounter` change at all**.

**⚠️ Instrument EACH model — siblings from one org still vary on every axis.** Four rust weapons past the AK
were each near-free repeats, yet **every one differed** — most strikingly, FOUR different sequence-naming schemes.
Never assume from the last model:

| model (`rust.*`) | fire seq name (`model.AnimationNames`) | attachments | pivot z (`Bounds.Center.z`) | pairs |
|---|---|---|---|---|
| **SMG** `v_rust_smg` | `v_rust_smg@fire_1` (prefixed, `fire_1`) | `muzzle` **+** `ejection_point` | **−34** (below) → SMG-baseline | 38 |
| **Python** `vpython` | **bare** `attack` (no prefix!) | **0** | **+110** (above, AK-like) | **37** |
| **Thompson** `v_thompson` | `v_thompson@attack` | **0** | +113 (AK-like) | 38 |
| **SAR** `v_semi_auto_rifle` | `v_sar@attack_1` | **0** | +114 (AK-like) | **37** |
| **t1_smg** `v_t1_smg` | **bare** `fire` | **0** | +59.8 | 38 |
| **m92** `v_m92` | `v_m92@attack` | **0** | +120.2 (AK-like, high) | 38 |
| **LR-300** `v_lr300` | `v_lr300@fire_1` (SMG scheme) | **0** | +115.3 (AK-like) | 38 |

So per model, ALWAYS run these four cheap queries before authoring — each was different above:
- `model.AnimationNames` → the graph name-swap targets (prefix? `fire_1` vs `attack` vs `attack_1`?).
- `model_list_attachments` → `muzzle`/`eject` present, or 0 → child markers (§6).
- `model.Bones` → map coverage (`l_clavicle` present → 38 pairs, absent → 37, both fine) + handedness
  (`r_hand`+`l_hand` → two-handed; **all rust pistols seen so far bake BOTH hands**, so the "pistols are
  one-handed" worry hasn't applied — check, don't assume).
- `model.Bounds.Center` → the baseline (pivot ±, §4).

---

## 1. Test/repro infrastructure (this is half the battle)

**Get into a live match fast** without the menu: play `game.scene` directly. `GunGameMapLoader.OnAwake`
falls back to a `FallbackMap` when no lobby settings are staged, so pressing Play drops you onto a map with a
pawn. (Cloud maps take 10–60s to download/mount the first time.)

**`execute_csharp` scene resolution:** once the map has loaded, `Game.ActiveScene` **is** the running play
scene. Quirk: `scene.GetAllComponents<Component>()` returns **0** — enumerate via
`scene.GetAllObjects(true).SelectMany(o => o.Components.GetAll<Component>())` instead. Poll readiness with
`GetAllObjects(true).Count()` (jumps into the thousands) + "is there a non-proxy, non-bot Pawn".

**Give a weapon for testing** (game types aren't referenceable from the REPL — use reflection):

```csharp
var akData = pawn.GetType().Assembly.GetType("GunGame.WeaponData")
    .GetMethod("Find", BindingFlags.Public|BindingFlags.Static).Invoke(null, new object[]{ "ak" });
var inv = pawn.GameObject.Components.GetAll<Component>(FindMode.EverythingInSelfAndDescendants)
    .FirstOrDefault(c => c.GetType().Name == "PlayerInventory");
inv.GetType().GetMethod("Give").Invoke(inv, new object[]{ akData, true });
```

**Stable test session** (so the round doesn't end / demote you mid-test): set the session `MatchMinutes=0`,
`MatchEndTime=0` (both ⇒ no time limit), `MinPlayers=1` (stay Active solo), `Phase=Active`; and
`gg_bot_fill 0` + `gg_bot_clear` to remove bots.

**The compile/hotload cycle — the expensive part:**
- `compile_project` **builds but does NOT hotload into a running play session** — the running game keeps the
  old assembly. You must **stop play → start play** to load new code (which also rebuilds a viewmodel prefab
  with a new component).
- `recompile_project` hotloads **and stops play** ("to avoid cross-context deserialize errors") — either way
  you re-enter play and reload the map each iteration.
- **Two rapid `TogglePlay` calls can cancel out** (leaving you in edit). Toggle once, check `editor_state`,
  toggle again.
- **Prototype the math live** where you can (convar-tunable values), because each recompile costs a full map
  reload. But note: **anything per-frame must be a component** — `execute_csharp` is one-shot, so you can't
  live-prototype a per-frame retarget; you can only tune constants.

**`execute_csharp` gotchas:** no `dynamic` (missing `Microsoft.CSharp` runtime binder); no inline `using`
statements (fully-qualify, e.g. `System.Reflection.BindingFlags`); **`Sandbox.Log` and `Sandbox.Vector3` do NOT
resolve — the globals `Log` and `Vector3` do** (they live in the global namespace, not `Sandbox`); **`Vector3`
has no `ToString("0.#")` overload — format with interpolation `$"{v:0.#}"`**; a mid-teardown/half-loaded scene
makes the component enumeration NRE — if simple guarded calls suddenly throw, check `editor_state` (play
probably stopped). Return a string from the snippet to read a value back (it surfaces as `result`).

**Screenshots for eyeballing the viewmodel** (indispensable — the whole placement/grip loop is visual):
`auto_Sandbox_Game_TakeScreenshot` writes a PNG to `~/sbox-public/game/screenshots/sbox.<timestamp>.png` —
Windows-side but on the 9p mount, so `ls -t ~/sbox-public/game/screenshots/*.png | head -1` then `Read` it.
(`screenshot_scene_to_file`'s `output_path` is ignored / lands Windows-side — don't wait on it.)

**New-weapon registration timing.** `WeaponData.Find`/`.All` is filled in `PostLoad`, which only runs for
resources in the **baked content bundle**. A `.wpn` you author **mid-session isn't in the bundle**, so `Find(id)`
returns null until an **editor restart / build** — *even though* the ladder's direct `rung.Weapon` reference
resolves and gameplay works fine (gg progression uses the rung, not `Find`). For testing before a restart, give
via the **ladder rung** or `ResourceLibrary.Get<WeaponData>("items/<gun>/<gun>.wpn")` (returns the resource
object) and pass that straight to `PlayerInventory.Give` — don't route through `Find(id)`.

**Beware stale handoffs.** A documented "crash" can be stale — the code may have been hardened since. Reproduce
before believing it. (Our documented give-time NRE didn't reproduce; the per-frame paths had been null-guarded.)

**🚨 A `.vanmgrph` or `.wpn`/`.prefab` edited DURING play does NOT reach the running session — restart play
before asking anyone to test it.** `asset_recompile` returns `ok:true` and rewrites the `_c`, but the session
keeps the graph it loaded at play start, and a `.prefab` field change (e.g. `RoundsPerMinute`) doesn't reach a
weapon that's already been given. **The operator then tests your OLD build and reports "it doesn't work"** —
and you go debugging correct code. This cost a full round on the bolt rifle: the state machine and the playback
speeds were both right on disk while the operator was firing a 4.46s animation chain against a 1.25s gate.
Marker/`BaselineOffset` tuning is exempt (it's live scene state) — this bites **assets and prefab fields**.
Rule: *edit → recompile → **stop/start play** → re-give → then hand over.*

**Don't buy debug data with the operator's time.** When something needs observing mid-action, the reflex to
poll the live scene in a loop and ask the operator to "fire repeatedly for 40 seconds" is nearly always the
wrong trade — the game auto-pauses on focus loss, transient state is usually gone by the time the call lands,
and one bad snippet burns the whole run. Prefer, in order: (1) **read the code/graph** and reason; (2) a
**restart + one single shot** as the test; (3) an in-game convar-gated `Log.Info` at the exact site, if you
genuinely need per-event data. A telemetry session is a last resort, not a first move.

---

## 2. The weapon animgraph — author external, name-swap from a proven sibling

**These rust models ship NO animgraph** (`Model.Load(path).AnimGraph == null` — check it; both the AK and SMG
came with only raw sequences). You author an external `.vanmgrph` (a Deploy/Idle/Fire/Reload state machine) and
point the `_v` prefab's `SkinnedModelRenderer.AnimationGraph` at it.

**For a sibling model from the same source, don't build one from scratch — copy a proven graph and name-swap
it.** The graph references sequences **by name**, so `sed` the sequence names + the `m_previewModels` path and
keep every `m_id`:
```sh
sed -e 's/v_ak47u@idle/v_rust_smg@idle/g'   -e 's/v_ak47u@fire_1/v_rust_smg@fire_1/g' \
    -e 's/v_ak47u@reload/v_rust_smg@reload/g' -e 's/v_ak47u@deploy/v_rust_smg@deploy/g' \
    -e 's#weapons/rust_ak47/v_ak47.vmdl#weapons/rust_smg/v_rust_smg.vmdl#g' \
    old.vanmgrph > new.vanmgrph                        # then asset_recompile it
```
Get the **exact compiled sequence names** from `Model.Load(path).AnimationNames` — the compiler normalises the
fbx `@fire-1` (hyphen) to `@fire_1` (**underscore**), so guessing gets it wrong. The AK graph uses one fire
node (`@fire_1`) even though 1/2/3 exist; a sibling copy keeps that.

The two bugs below bite whatever graph you author (the game pokes params the FP convention's way):

1. **Self-resetting params.** The game pokes `b_reload`/`b_draw`/`b_attack` **true on the rising edge only** and
   never clears them. Any such param **must have `m_bAutoReset = true`** in the graph, or it sticks true and the
   state loops forever (reload played endlessly for us because only `b_attack` was auto-reset).
2. **Full-auto fire re-trigger.** The `Fire → Fire` self-transition must key on **`b_attack` alone**. If it's
   `b_attack AND OnAlmostFinished`, a mid-clip shot can't restart the fire animation (the fire clip is longer
   than the 100ms/shot interval and `b_attack` auto-resets before the "almost finished" window), so full-auto
   plays the fire anim **once** then sits. Keep `Fire → Idle` on `OnAlmostFinished`.

The `.vanmgrph` is KV3 and **whitespace-insensitive** — safe to rewrite by hand preserving every `m_id`.
Validate with `animgraph_source_inspect(path)`, compile with `asset_recompile(path)`. See
`references/animgraph-format.md`.

### 2a. A weapon that needs MORE than the four states (bolt-action, pump, burst)

Not every gun fits Deploy/Idle/Fire/Reload. The rust **bolt rifle** ships `@attack_no_boltpull` *and* a
separate `@bolt_cycle`, so the working-the-bolt animation is a state of its own. Adding one to a proven graph
is a contained edit — a 5th sequence node + a 5th `CAnimState`, then rewire Fire:

`Deploy → Idle → Fire → **BoltCycle** → Idle`, with the reload interrupt kept on **both** Fire and BoltCycle,
and the **`b_attack` self-transition DELETED from Fire** (a bolt action cannot re-fire mid-cycle).

Three things that bite:

- ⚠️ **Do the KV3 surgery with BRACE/BRACKET MATCHING, not regex slicing.** A regex like
  `\{ _class = "CAnimStateTransition" [\s\S]*?\},` looks like it grabs a transition but stops at the **first**
  `},` — which is the end of its *condition*, not the transition — silently truncating the block and leaving
  the file one `]` short. `animgraph_source_inspect` then fails with `kv3_parse_failed` and tells you nothing
  about where. Walk the braces to find a block's real extent, build new transitions from an explicit template,
  and **sanity-check `s.count('{') == s.count('}')` and the same for `[`/`]` before writing.**
- ⚠️ **Match the animation length to the gameplay timing — measure it, don't assume.** These source clips are
  authored for another game's cadence and are often far too slow: the bolt rifle's fire (1.458s) + bolt (3.0s)
  is a **4.46s** shot cycle (13 rpm, unplayable), and its reload is **6.5s** against an authored `ReloadTime` of
  3.9s, so the reload would be cut off mid-animation. Fix per node with **`m_playbackSpeed`** so each clip fits
  its gameplay window. Read the real durations off a throwaway renderer — the live one is graph-driven and
  reports `Duration = 0`:
  ```csharp
  var probe = scene.CreateObject(); probe.Flags |= GameObjectFlags.NotSaved;
  var r = probe.Components.Create<SkinnedModelRenderer>(); r.Model = Model.Load( path );
  r.Sequence.Name = "v_bolt_rifle@bolt_cycle";   // now r.Sequence.Duration is real
  ```
- **Let the EXISTING fire gate do the blocking.** "The cycle must block the next shot" is gameplay, not
  animation: set `RoundsPerMinute` so the interval covers the whole chain and give it **margin** (bolt rifle:
  1.85s chain under a 2.0s gate) — don't make them exactly equal. No new code, and the animation can never
  disagree with what the weapon actually permits.

---

## 3. Viewmodel lighting — the tag-light trap

The viewmodel is drawn by a **second camera** that renders **only the `viewmodel` tag** (`RenderTags`), and the
main camera **excludes** that tag. Consequences, verified the hard way:

- **A `viewmodel`-tagged *directional* light does NOT light the viewmodel pass.** We added one and cranked it to
  20× — zero effect. (The `ShotEffects` muzzle-light pattern is a **point** light parented to the **renderer**;
  don't assume a directional tagged light behaves the same.)
- **The pass IS lit** — normal FP weapons read fine on the same map, because their materials are **diffuse skin**
  (`shaders/skin.shader`) authored to sit on ambient.
- A **metal/complex** gun material (`shaders/complex.shader`) reads **black** without strong direct light or a
  reflection probe — which the isolated viewmodel pass doesn't provide. That's why a rust gun looks dark while
  the citizen arms next to it look fine.
- **Always run the control:** give a normal FP weapon (mp5) on the *same* map. If it's lit and only the foreign
  gun is dark, it's material-specific (metal), not the map. If both are dark, it's the map's viewmodel lighting.

`material_get_shader_parameters(path)` (param name is **`path`**) tells you the shader per material. The gun
staying dark is a **separate, unsolved material problem** — replacing the *hands* (below) doesn't fix the gun.

---

## 4. Placement — the model is authored for another game's camera

A foreign viewmodel's geometry is authored for **its** camera, so at your eye it can sit far off-screen. The
Rust AK's mesh is **pelvis-rooted with the gun at chest height (+113 on local Z)**, so placed at the eye it
floats ~113u above view.

- `ViewModel.BaselineOffset` (an eye-space offset applied every frame) can cancel this.
- **Measure the *animated* bounds**, not the static model bounds. `model.Bounds` is the huge bind/ref-pose AABB;
  `renderer.Bounds` after the deploy/idle anim settles is the real posed extent. Reading a bone's eye-local
  position: `camera.WorldTransform.PointToLocal(boneWorldPos)` → `(x=fwd, y=left, z=up)`.
- Bounds/transform reads **lag the offset you just set by a frame** (the placement runs in a later phase) — set,
  then re-measure on a **later** call, not the same one.

**Fast placement for a sibling — target the proven weapon's on-screen spot** (skip trial-and-error). Two models
from the SAME source can have **OPPOSITE pivots** despite identical size: the AK mesh sits **+114 above** its
origin, the rust SMG **−34 below** (`model.Bounds.Center.z`), so the AK's `BaselineOffset` drops the SMG far
below the frame. Recipe:
1. Note where the **working** weapon's mesh centre lands in camera-local space (`camRot.Inverse * (meshCenterWorld
   − camPos)`, read as `(fwd, left, up)`). The AK's good spot is cam-local **`(44, -17, -40)`**.
2. New model: `BaselineOffset = targetMeshCentre − model.Bounds.Center`. For the SMG:
   `(44,-17,-40) − (42.4,-10,-33.6) ≈ (1.5,-7,-6)` — a **perfect placement first try**.

⚠️ **The formula's Y centres the ARM SPAN, not the gun — treat Y as a first guess only.** These models bake the
hands in, so `model.Bounds` spans the **arms** laterally (Y range ≈ ±50 on every rust weapon measured). The
formula therefore centres the *arms* on your target, and a gun whose receiver doesn't sit on that midpoint lands
visibly off to one side — the operator's words on the m249 were *"too much to the right, like gun + hands"*. The
fwd/up components are reliable; expect to shift **Y** live (m249: −17 → **−7**). A quick tell before you even
show it: compare `model.Bounds.Center.y` (≈0, the arm midpoint) with a receiver bone's bind Y (m249's
`_ROOT_m249` is −2.95) — but see the bind-vs-rendered warning below, which is the bigger effect.

**This formula is the thing to reach for FIRST — it has now placed two guns with zero live tuning.** The LR-300
(`model.Bounds.Center = 31.46,-0.05,115.32` → `BaselineOffset 12.5,-17,-155.3`) was signed off by the operator
untouched, as was the AK's arm tuning copied onto it verbatim (`ArmScale 2`, grip `0,-0.3,1.8`, right
`3.1,2.8,-2.5`). So for an **AK-class sibling** (two-handed long gun, pivot ≈ +110…+120), seed from the formula,
**copy the AK's arm numbers, and go straight to the markers** — don't budget a placement round until the operator
says something is off. `model.Bounds.Center` (the STATIC model bounds) is the reliable input here; the liar is
`renderer.Bounds` as a *measurement* (below).

⚠️ **`renderer.Bounds.Center` is a LIAR for placement — measure a GUN BONE OBJECT instead.** §4's opening says
"measure the animated bounds, not `model.Bounds`", but the trap is deeper: `skinnedRenderer.Bounds` **also
returns the huge bind-pose AABB** (e.g. the t1_smg reported a `121×127×190` box centred at `(44,-17,-40)` —
looked perfectly placed — while the actual gun mesh was **94 units below the frame**, invisible). The
symptom: every material/tag/enabled check passes, no errors, yet the operator sees nothing. Don't trust the
bounds centre. With `gun.CreateBoneObjects = true` (already set for the retarget), the viewmodel root gets
child GameObjects at the **real rendered bone poses** — read one of the gun's own bones in camera-local:
```csharp
var wr = vm.Children.First( c => c.Name == "weapon_root" );   // or "pelvis" / a receiver bone
var camLocal = camera.WorldTransform.PointToLocal( wr.WorldPosition );   // (fwd, left, up)
```
Drive `BaselineOffset` so that bone lands ~`(44,-17,-40)` — the mapping is **1:1** (BaselineOffset axes ARE
cam-space fwd/left/up), so `newBaseline = curBaseline + (target − measuredBoneCamLocal)` places it in one step.
Then hand to the operator for the final up/down feel (the gun mesh hangs off the root, so the ideal root height
is a bit above centre — the t1_smg settled at `weapon_root` cam-local up ≈ −19). **Reads lag the set by a
frame** — set, then re-measure on a *later* call.

`BaselineOffset` is a `[Property]`, settable live from `execute_csharp` (`vm.GetType().GetProperty("BaselineOffset")
.SetValue(vm, new Vector3(...))`); refine against the operator's live view, then bake the vector into the `_v`
prefab. (Screenshots are unreliable here — see §1: the agent's screenshot auto-pauses the game and can raise
the pause menu, which blurs/hides the very viewmodel you're trying to see; drive placement off bone-object
measurements + operator feedback, not screenshots.)

---

## 5. The Facepunch-arms retarget (the core feature)

Goal: drape the citizen arms over the foreign gun so the hands grip it, with correct proportions and no jitter.
Built as a component (`ViewModelHumanArms`) that adds a second `SkinnedModelRenderer` (the human arms) as a
child of the viewmodel root and drives it each frame.

### 5a. Why not just bone-merge
Bone-merge matches bones **by name**; the two rigs share **zero** names, so a merge does nothing. Renaming the
foreign model's bones to citizen names would let it merge, **but the skeletons are geometrically incompatible**
(different bind pose, proportions, scale) — a merge then snaps the arms to the foreign bone positions and
**stretches the mesh thin**. So bone-merge is the wrong tool here even with matching names. You retarget.

### 5b. The enabler: separate bone roots
Check the foreign skeleton's hierarchy. The Rust AK's **gun** bones hang off `AK47_ROOT_Bone` and the **arms**
off `pelvis` — two independent roots. That means you can hide/replace the arms without touching the gun.
`Model.Bones.AllBones` each expose `Name`, `Parent`, `LocalTransform`, `Index`.

### 5c. Bind pose lives in `Bone.LocalTransform` — in MODEL space
Despite the name, `Bone.LocalTransform` is the bind pose **in model space** (relative to the model origin), not
relative to the parent. That's exactly the reference frame you retarget from. (Both renderers share the
viewmodel root's world transform, so "model space" is common to gun and arms.)

### 5d. Retarget math (rotation borrowed, proportions kept, hand anchored)
Per mapped bone `(rustBone, humanBone)`, precompute a correction and a bind offset, then each frame:

```csharp
// precompute:
Correction  = rustBone.LocalTransform.Rotation.Inverse * humanBone.LocalTransform.Rotation; // model space
BindOffset  = humanParentBind.Rotation.Inverse * (humanBind.Position - humanParentBind.Position);

// per frame, model space (toModel = gun.WorldTransform):
var rustModel = toModel.ToLocal( rustBoneWorld );
posedRot[i] = rustModel.Rotation * Correction;                          // (1) ROTATION
posedPos[i] = parent<0 ? rustModel.Position                            // arm root: provisional anchor
                       : posedPos[parent] + posedRot[parent] * (BindOffset * scale); // (2) FK, human lengths
if (isHand) grip[side] = rustModel.Position + gripOffset;              // (3) grip target
// after the FK pass, shift the whole arm so its hand lands on the grip:
shift[side] = grip[side] - posedPos[handIdx[side]];
setPos = (posedPos[i] + shift[side]) / scale;                          // /scale: see 5e
arms.SetBoneTransform( humanBone, new Transform( setPos, posedRot[i] ) );
```

Three things, each a lesson:

1. **Rotation is a RIGHT-multiply: `rustRot * (rustBind⁻¹ · humanBind)`.** This carries the rust bone's
   *world-space* rotation-from-bind onto the human bind. A **left**-multiply (`humanBind·rustBind⁻¹ · rustRot`)
   applies the delta in the wrong local frame → **garbled** limbs. This was the single subtlest bug.
2. **Position by forward-kinematics using the HUMAN arm's own bind bone-lengths**, chained from the shoulder.
   **Do not pin every bone to the rust bone positions** — the two arms are different lengths, so pinning
   stretches the human mesh **thin** ("we need meat on the bones"). FK preserves the human proportions.
3. **FK alone lands the hand ~16u off the grip** (arm-length mismatch). Fix by **shifting the whole arm so the
   hand sits on the rust grip** — the shoulder end slides off-screen, which is fine because in first person you
   only ever see the forearms and hands. **Anchor by the hand, not the shoulder.**

The bone map is explicit (`r_upperarm→arm_upper_R`, `r_hand→hand_R`, `r_index1→finger_index_0_R`, … both arms).
List it **parent-first** so the FK pass reads a parent before its children. Human "meta"/"twist" bones with no
foreign counterpart just ride their driven parents.

### 5e. Scale — foreign weapon is bigger than the citizen
The citizen arms are player-scale; the rust weapon is bigger, so 1:1 hands look tiny. Set the arms
**GameObject `LocalScale = scale`** (scales the mesh thickness) **and** multiply the FK `BindOffset` by `scale`
(scales bone spacing to match). Because `SetBoneTransform` takes a transform in the *arms'* local space and the
renderer re-applies its scale, **divide the final position by `scale`** so the bone lands where you intend while
the mesh draws `scale`× larger. `scale` and the grip offsets are **per-weapon `[Property]` fields** with convar
overrides for live tuning — see §5e-bis.

### 5e-bis. Per-WEAPON tuning, not global — the second-gun refactor (do this BEFORE the 2nd gun)
⚠️ **The arm scale/grip AND the bone map must be PER-WEAPON, authored on each `_v` prefab.** The first
self-contained gun can get away with global convars; a second gun at a different scale/grip **immediately fights
them over the same shared numbers**. So on `ViewModelHumanArms`:
- **`ArmScale`, `GripOffset`, `RightGrip`, `LeftGrip` are `[Property]` fields** (baked per `_v` prefab). Keep the
  `gg_arm_*` convars as **live-tuning overrides with a `float.NaN` sentinel default** — resolve as
  `float.IsNaN(cvar) ? property : cvar`, so *unset ⇒ the prefab value wins* and setting a convar overrides
  on-screen for the gun you're dialing in. Two helpers pay off: **`gg_arm_dump`** prints each live viewmodel's
  resolved scale/grip (the copy-paste source for the bake) and **`gg_arm_reset`** sets every override back to NaN
  so you can move to the next gun cleanly.
- **⚠️ Tune the grip via the CONVAR, not a live `[Property]` edit.** The convar is global + static, so it
  **survives the viewmodel being recreated** on respawn/deploy. A direct `prop.SetValue(armsInstance, …)` on a
  live component gets **silently reset to the prefab value** the instant the viewmodel respawns — the classic
  "I moved it and it snapped back / it's not moving" symptom (you're editing a stale/dead instance while a fresh
  one renders at the prefab default). The convar reaches all instances, present and future.
- **`BaselineOffset` has NO convar** (it's on the `ViewModel` component), so to tune it live set it on **every**
  live instance of that weapon's `ViewModel` — repeated gives often leave **2–3 stacked** viewmodels (harmless
  test artifact, but set them all or bake+recompile). Closer to camera = **lower X**.
- ⚠️ **Those "2–3 stacked viewmodels" are N `ViewModel` COMPONENTS on ONE GameObject — not N objects. Dedupe
  by `GameObject.Id` before any RELATIVE edit.** The natural live-tuning loop is
  `foreach (vm in comps.Where(c => c.GetType().Name == "ViewModel").Select(c => c.GameObject)) …`, which yields
  the *same* object 3× — harmless for an absolute set (`LocalPosition = v`, `WorldRotation = r`: last write wins),
  but a **relative** nudge (`child.WorldPosition += delta`) is applied **3×**. Symptom (hit live on the LR-300):
  you ask for "3 forward, 2 right" and the marker lands at **9 forward, 6 right** — the readback prints three
  *different, increasing* values from one loop, which is the tell. Fix every `+=` helper with
  `.GroupBy(g => g.Id).Select(gr => gr.First())`, and print the unique-object count so the shape is visible.
- **The bone map is a per-model `[Property] List<BonePair>`** (a small `sealed class BonePair { string Source;
  string Arms; }`, mirroring how the codebase does other list-properties), **defaulting to the rust skeleton**.
  Rust siblings share that skeleton so the default just works untouched; a model from a **different** game
  authors its own map on its prefab (confirm names with `Model.Load(path).Bones` first).
- Tuning axes: shared `GripOffset` nudges BOTH hands; `RightGrip`/`LeftGrip` fine-tune each hand on top, same
  model-space axes (+X barrel, +Y left, +Z up). The shooting hand usually needs its own tweak (both anchor off
  the shared grip). Whole-viewmodel placement is `ViewModel.BaselineOffset` (§4).
- Bake per weapon: the AK's proven values (`ArmScale 2`, `GripOffset 0,-0.3,1.8`, `RightGrip 3.1,2.8,-2.5`,
  `LeftGrip 0`) drove the SMG well as a **starting point** — copy them onto the new `_v` prefab, then refine.
- Convars aren't `Saved` (reset on Play restart), so once dialed in, **bake the numbers onto the prefab** — the
  convar is a knob, the prefab is the source of truth.

### 5f. THE JITTER FIX (hardest-won)
Manually driving a second `SkinnedModelRenderer` via `SetBoneTransform`, reading the gun's
**`TryGetBoneTransformAnimation`** pose, makes the arms **trail the gun by ~1 frame**. Confirmed:
- **Static gap is 0** (the retarget is spatially perfect) → the lag is purely **temporal**.
- It persists from **every** phase (`OnUpdate`, camera-compose `ICameraModifier`, `OnPreRender`) and **with view
  sway off** — so it's not a read/write phase problem and not the sway.
- Root cause: `TryGetBoneTransformAnimation` is the *animation* pose, which trails what the gun actually
  **renders** by a frame.

**Fix: read the gun's RENDERED pose off its bone objects, not the animation pose.**
```csharp
gun.CreateBoneObjects = true;                       // once
var bo = gun.GetBoneObject( rustBone.Name );        // a live GameObject at the rendered bone pose
var rustModel = gun.WorldTransform.ToLocal( bo.WorldTransform );
```
This tracks exactly what the gun draws → **no jitter**.

**But** the bone objects reflect **overrides**, so you can **no longer hide the baked arms by collapsing their
bones** (that zeroes the very transforms you now read). Hide them by **material** instead (§5g).

### 5g. Hiding the baked arms by material (keeps bones live)
All non-gun geometry (both arms + all fingers) skins to **one material** (here `materials/hands/rust_hands.vmat`,
slot index 4; the four gun materials are slots 0–3). Override that one slot with a **truly invisible** material:

```csharp
var acc = gun.Materials;                             // MaterialAccessor
// find the slot whose acc.GetOriginal(i).Name contains "hands", then:
acc.SetOverride( i, invisibleMaterial );
acc.Apply();                                         // one-shot; overrides persist
```

Getting a **truly invisible** material is fiddly:
- `materials/tools/toolsnodraw.vmat` is **NOT invisible** — it renders a **yellow** tool texture.
- A material built at runtime with `Material.Create(...)` + `Set("F_TRANSLUCENT", 1)` etc. **fails** → the
  **pink/black error checkerboard**. Shader **combos (`F_*`) are compile-time** and can't be set at runtime.
- **Author a real vmat asset** and `Material.Load` it:
  ```
  Layer0
  {
  	shader "shaders/complex.shader"
  	F_TRANSLUCENT 1
  	g_flOpacityScale "0.000"
  	g_vColorTint "[1.000000 1.000000 1.000000 0.000000]"
  }
  ```
  Translucent + zero opacity ⇒ nothing drawn. `asset_recompile` it, then load by path.

### 5h. Where to pose, and prefab wiring
Drive in **`OnPreRender`** (the gun's rendered bone objects are current there). Build the arms + do the material
hide once in `OnEnabled`. Tag the arms GameObject **and its renderer** with `ViewModelCamera.Tag` (else they
draw in the world, not the view) and set `RenderType = ShadowRenderType.Off`. `ApplyDefaultBodyGroups` on the
arms so the model's debug/shadow meshes don't show. Add the component to the `_v` prefab; the game's
`Weapon.ApplyArms` no-ops for it (no bone-merge arms renderer to find), which is fine — this component owns the
arms.

**Self-heal the arms — and make the guard robust, one `!_arms.IsValid()` check is NOT enough.** A code hotload
or a **live prefab reload** migrates the component **without re-running `OnEnabled`** and leaves the arms broken
in *several* shapes, not one:
- (a) `_arms` **null**,
- (b) `_arms` pointing at a **destroyed** renderer, or
- (c) — the one that bit us — the runtime **`Human Arms` child SURVIVES the migration but its
  `SkinnedModelRenderer` is stripped**, while the cached `_arms` field goes **stale**. A guard that only tests
  `!_arms.IsValid()` can **miss (c)** (or rebuild a duplicate on top of the orphan), so the wielder stays
  **silently armless until respawn**. The trigger is mundane and frequent: **editing the `_v.prefab` on disk
  while playing** (baking a tuned muzzle/eject) — the editor's content-watcher hot-reloads the prefab and drops
  the arms renderer every time.

Robust per-frame heal (in `OnPreRender`): **re-acquire the renderer off the surviving child first** (cheap,
the common case), and **only if that fails, purge any stale/renderer-less `Human Arms` children and rebuild** —
then **`BuildPairs()` on EVERY heal** (a re-acquired clone has a different bone set than the stale pair table):
```csharp
if ( !_arms.IsValid() ) {
    var child = GameObject.Children.FirstOrDefault( c => c.Name == "Human Arms" );
    _arms = child?.Components.Get<SkinnedModelRenderer>();          // (c): re-adopt the survivor
    if ( !_arms.IsValid() ) {                                       // (a)/(b): nothing usable
        foreach ( var stale in GameObject.Children.Where( c => c.Name == "Human Arms" ).ToList() )
            stale.Destroy();                                        // kill orphans so we don't stack duplicates
        _arms = null; BuildArms(); HideBakedArmsMaterial();
    }
    BuildPairs();                                                   // rebind bones after adopt OR rebuild
    if ( !_arms.IsValid() ) return;
}
```
Normal deploys/respawns re-clone the whole viewmodel and run `OnEnabled` fresh, so **a die/respawn (or re-give)
always heals a bake-flicker** — the practical rule during tuning: *bake to disk, then respawn to reload; don't
panic when hands vanish for the frames in between.* This only bites live editing; players never see it.

### 5i. Model APIs that matter
- `Materials` returns a **`MaterialAccessor`**: `GetOriginal(i)`, `HasOverride(i)`, `GetOverride(i)`,
  `SetOverride(i, mat)`, `Apply()`.
- `BoneWorldTransforms` **getter throws `NotSupportedException`** — you cannot read the whole rendered pose
  array; use `GetBoneObject(name).WorldTransform` per bone (needs `CreateBoneObjects = true`).
- `SetBoneTransform(bone, t)` takes `t` in the **renderer's local (model) space** — i.e.
  `renderer.WorldTransform.ToLocal(worldTransform)`. GET bone transforms are world; SET is model space.

---

## 6. Muzzle flash / shell ejection — attachments, or a same-named child fallback

The effect system spawns the **muzzle flash, ejected brass, and muzzle light** at the model's `muzzle` / `eject`
**attachments** (`SkinnedModelRenderer.GetAttachment(name)`). **⚠️ Always `model_list_attachments` FIRST — don't
assume "foreign ⇒ none".** The rust AK had **0** attachments, but the rust SMG ships **`muzzle` + `ejection_point`**
— so the answer differs per model even within one source:
- **`muzzle`:** if the model has a `muzzle` attachment, `ResolveAnchor` uses it **directly** — no child needed,
  and a `muzzle` child would be **ignored** (the attachment wins, so you can't scale the flash via a child; the
  built-in point is usually well-placed at the barrel — verify in-fire).
- **`eject`:** the SMG's eject attachment is named **`ejection_point`, not `eject`**, so `GetAttachment("eject")`
  returns null and the code falls back to a **child named `eject`**. Best move: don't eyeball it — **place the
  `eject` child exactly at the model's `ejection_point` attachment**, computed in the viewmodel-root's local
  space:
  ```csharp
  var ep = gun.GetAttachment("ejection_point").Value;          // world transform of the real port
  var local = root.WorldTransform.ToLocal(ep);
  ejectChild.LocalPosition = local.Position; ejectChild.LocalRotation = local.Rotation;
  ejectChild.LocalScale = 2f * Vector3.One;                    // scale brass to match the ~2× gun (below)
  ```
  then bake that local transform into the `_v` prefab. (A model with genuinely **0** attachments needs BOTH
  markers placed by eye via §7.)
- ⚠️ **Seeding a marker from a BONE's bind position is offset by the idle animation — correct it by
  `(rendered − bind)`.** A model with 0 attachments often still names the part you want (the m249 has an
  `ejectport_cover` bone), and seeding the marker from `Bone.LocalTransform` looks like the rigorous move. It
  isn't, on its own: `Bone.LocalTransform` is the **bind** pose, and the deploy/idle animation can translate the
  whole gun a long way off it — the m249's `_ROOT_m249` is bind `17.71,-2.95,134.24` but **renders** at
  `15.92,-18.57,133.75`, i.e. **15.6u to the right**. Seeded from bind, both markers sat 15.6u off and the
  operator had to say "more right" three times before it looked right. Measure the delta once and apply it:
  ```csharp
  var bindPos   = model.Bones.AllBones.First( b => b.Name == "_ROOT_m249" ).LocalTransform.Position;
  var renderPos = vm.Children.First( c => c.Name == "_ROOT_m249" ).LocalPosition;  // CreateBoneObjects=true
  var seed      = someOtherBoneBindPos + (renderPos - bindPos);                    // animation-corrected
  ```
  The bone OBJECT's `LocalPosition` is in the **same space as the markers** (both children of the viewmodel
  root), so this is a straight subtraction — no transforms needed.

**The child fallback** — `ResolveAnchor`, used everywhere effects read an attachment:

```csharp
internal static Transform? ResolveAnchor( SkinnedModelRenderer r, string name )
{
    if ( r.GetAttachment( name ) is { } a ) return a;                 // FP models: real attachment
    var child = r.GameObject.Children.FirstOrDefault( c => c.Name == name );
    return child.IsValid() ? child.WorldTransform : null;             // foreign models: a marker object
}
```

Then author **empty child GameObjects named `muzzle` / `eject`** on the viewmodel prefab, positioned at the
barrel tip and ejection port. They're children of the renderer's GameObject (the viewmodel root) so they ride
the gun. Notes:
- The flash/brass are cloned with the child's **world transform**, so they inherit its **rotation**. Identity
  ≈ view-forward, which is fine for the flash (points down the barrel); **brass ejects along the child's
  forward**, so rotate the `eject` child if shells fly the wrong way. To throw shells **left** (the house
  style), set the child's forward to camera-left with a slight up-arc:
  `eject.WorldRotation = Rotation.LookAt( (cr.Left*1f + cr.Up*0.35f + cr.Forward*0.15f).Normal, cr.Up )`
  (cr = camera `WorldRotation`), read back `eject.LocalRotation`, bake that quaternion. **For a RIGHT-throw**
  (what a real rifle does, and what the operator asked for on the LR-300) swap `cr.Left` → `cr.Right`; the baked
  quaternion comes out as the **sign-mirror** of the left one — left `0.10822,-0.12566,0.64352,0.74725`
  vs right `-0.10823,-0.12567,-0.64352,0.74725`. Either is a one-word change; **ask which side the operator
  wants** rather than assuming the house left-throw. Note the brass prefab's
  `ForceDirection 0,0,-800 World` is just **gravity**, not aim; the launch is a scalar `StartVelocity` along the
  anchor's forward — hence rotation is the only steering knob. Confirmed on the SAR: baked eject rot
  `0.10822,-0.12566,0.64352,0.74725` → shells arc up-left.
- **Verifying brass direction — you cannot screenshot it.** The game **auto-pauses the instant the agent takes a
  screenshot** (focus-loss), freezing the particles, so a tool screenshot never shows brass in flight. And
  firing programmatically is gated: `Firearm.TryFire()` / `FireOne(Transform)` **throw silently** when invoked
  from `execute_csharp` (wrong input/network context). Two working paths: **(1) have the operator fire and
  report the direction live** (the reliable one), or **(2) clone the brass prefab yourself at the eject anchor**
  to eyeball the *launch vector* (`SceneUtility.GetPrefabScene(ResourceLibrary.Get<PrefabFile>(path)).Clone(new
  CloneConfig{ Transform = eject.WorldTransform, Parent = vm, StartEnabled = true })`, tag it `viewmodel`) —
  but even that only animates while unpaused, so the operator is still the judge.
- The clone also takes the child's **SCALE**. A foreign viewmodel scaled up to match the citizen arms (here
  everything runs ~2×, since the rust model is ~2× citizen — see §5e) makes a 1× flash/brass read half-size;
  **scale the `muzzle`/`eject` marker to match** (e.g. 2×) and the effect grows with it — no code, the effect
  just spawns at the marker's transform.
- The fire *sound* uses the eye position (passed down the fire path), not the attachment — it already works.

## 7. Live position tuning with visible markers (the "red/green ball" trick)

To place a point on a viewmodel **by eye** (a muzzle, an eject port, an IK target…), spawn a small **visible
marker** at a guess and move it from the user's feedback, then bake the final local position. This is the
fastest way to nail a viewmodel-space position and it needs **no recompiles** (create/move markers from
`execute_csharp`).

```csharp
var go = scene.CreateObject(); go.Name = "muzzle"; go.SetParent( vmObj );
go.LocalPosition = guess; go.LocalScale = 0.03f * Vector3.One;       // small dev sphere
go.Flags |= GameObjectFlags.NotSaved | GameObjectFlags.NotNetworked;
go.Tags.Add( "viewmodel" );                                          // ⇐ or the weapon camera won't draw it
var r = go.Components.Create<ModelRenderer>();
r.Model = Model.Load( "models/dev/sphere.vmdl" ); r.Tint = Color.Red;
foreach ( var c in go.Components.GetAll<Component>() ) c.GameObject.Tags.Add( "viewmodel" );
```

- **Tag the marker `viewmodel`** (object *and* its renderer's GameObject) — the weapon-only camera renders only
  that tag, so an untagged marker is invisible in the viewmodel (drawn in the world instead).
- **Name the marker the same as the anchor** (`muzzle`/`eject`) so during tuning it *is* the live anchor the
  effect fallback (§6) resolves — you're tuning the real thing.
- **Move it in CAMERA-relative directions**, never model axes: `go.WorldPosition += cam.WorldRotation.Forward * n`
  (also `.Up`, `.Right`). The foreign model's local axes are arbitrary, but "forward/up/left" map cleanly to
  the view. Iterate: nudge → "forward/back? up/down?" → repeat.
- **Bake:** read back `go.LocalPosition`, write it into the prefab as an **empty** child (drop the marker
  renderer). ⚠️ **Reset the child's scale back to its real value when you drop the renderer** — a dev sphere is
  shrunk to ~`0.06` to be a precise dot, and the **flash/brass inherits the child's scale** (§6), so the
  leftover `0.06` doesn't just shrink the effect — at 0.06 it's **imperceptible: the effect spawns but you see
  nothing.** The exact symptom to recognise (hit live on the t1_smg): *"I still see the red/green marker balls
  but fire produces NO muzzle flash and NO shells."* That is never "effects broken" — it's the markers still at
  0.06 speck-scale. Fix = remove the renderers and restore scale (**muzzle → `1`, eject → `2`** to match the
  ~2× gun), and the flash + brass appear instantly. Do this scale-restore **before** the fire-test, not just
  before the bake, or you'll chase a phantom "effects don't work" bug. Watch the colour mapping too — dev-sphere
  tints can read oddly (we tinted one red and the user saw it as "blue").
- **Move in CAMERA space, live, per operator feedback:** `muzzle.WorldPosition += cam.WorldRotation.Up * n`
  (also `.Forward`, `.Right`). Setting `WorldPosition` updates `LocalPosition` immediately (read it back to bake),
  and children ride the viewmodel root next frame — stable. This is the exact loop that placed the Thompson
  muzzle ("up a bit… same again… a bit forward, perfect" → local `63,-2.5,141`).

## 8. The scoreboard of what's fixable

| Problem | Fixed by | Notes |
|---|---|---|
| Arms don't follow (0 shared bones) | manual retarget (§5d) | not bone-merge |
| Arms thin | FK with human bone-lengths (§5d.2) | not position-pinning |
| Hands off the grip | shift arm onto the hand (§5d.3) | shoulder goes off-screen |
| Hands tiny | scale mesh + bone spacing (§5e) | divide SetBoneTransform pos by scale |
| **Jitter / 1-frame lag** | read **rendered** bone objects (§5f) | not `TryGetBoneTransformAnimation` |
| Baked hands showing | invisible-material override (§5g) | not bone-collapse; author a real vmat |
| Dark **hands** | using the citizen arms' well-lit skin material | — |
| Dark **gun** | **unsolved** — it's the metal `complex` material in an unlit vm pass (§3) | arms don't fix it |
| **Muzzle flash slides off the barrel with the strafe lean** | **don't displace the emitter** (§9) | affects every gun; the "fix" WAS the bug |

---

## 9. Never displace a welded effect's emitter (the muzzle-flash-lean bug)

Symptom, reported live and true of **every** weapon: *"the muzzle flash moves/offsets by the amount of our
lean"* — strafe, and the flash slides sideways off the barrel.

**Cause: a well-intentioned "birth-frame compensation" that offsets the effect's emitter object.** The particle
simulator gates its local-space correction on `frame > 0`, so a particle gets no correction on its **birth**
frame and stays one frame behind for life. The tempting fix is to spawn the effect one frame of movement ahead
(`effect.WorldPosition += velocity * Time.Delta`). **It does not work, and it is worse than the problem**:

- The effects are **welded** (`ParticleEffect.LocalSpace = 1`, so particles follow the emitter for their whole
  life). Displacing the emitter therefore displaces the **entire effect permanently** — it never decays back
  onto the barrel the way a one-frame artifact would.
- It is **frame-time scaled**, so it hides at high framerate and screams at low: ~1.7u at 144 fps but **~8u at
  the editor's ~30 fps**, at strafe speed. That's why it was first measured as "subtle lag" and only later read
  as a glaring offset.
- On a **viewmodel** the lateral component is the visible one, because strafing is where the emitter moves most
  (player velocity *plus* the lean/bob/lag swing) — hence "it offsets by the amount of the lean".

**The A/B that settled it** (one convar, one play session, same gun, same strafe): compensate by the player's
velocity → the bug; compensate by the **gun's own measured per-frame delta** (the "surely THIS is the right
quantity" fix) → **still the bug**, because while strafing that delta is the same ~8u magnitude; compensate by
**nothing** → correct. Parenting alone drifts only ~0.5u, which is not visible.

**Rules:** never "fix" a particle-simulator artifact by moving the emitter object of a welded effect — fix it on
the **particles** (a birth-frame position/velocity seed) or leave it. And when adding any such compensation,
**gate it behind a convar with an off mode** so it can be A/B'd live in one session instead of a recompile per
theory; the off mode *is* the control, and here the control won.
```
