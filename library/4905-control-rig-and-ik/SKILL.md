---
name: control-rig-and-ik
description: Procedural animation and inverse kinematics in Unreal Engine 4.27 (Vite) —
  legacy Control Rig (a pre-release, RigVM-executed graph that manipulates an
  FRigHierarchyContainer of bones/controls/spaces/curves; the 5.x unified URigHierarchy
  and Modular Rig rewrite have not happened yet) and the built-in AnimGraph IK nodes
  (Two Bone IK, FABRIK, CCDIK, Spline IK, Leg IK). Use when implementing foot placement
  on terrain via line traces, hand/weapon IK, look-at, procedural pose fixups, or classic
  skeleton-proportional retargeting. Covers UControlRig, FRigHierarchyContainer, FRigUnit,
  FRigUnitContext, FControlRigExecuteContext, FAnimNode_ControlRig, UControlRigComponent,
  FAnimNode_TwoBoneIK, FAnimNode_Fabrik, FAnimNode_CCDIK, FAnimNode_SplineIK,
  FAnimNode_LegIK. IK Rig, the IK Retargeter, and Modular Rig do not exist in this engine
  version.
metadata:
  engine-version: "4.27.2-vite"
  category: animation
---

# Control Rig & IK

When baked clips are insufficient — feet must land on uneven terrain, hands must grip a
moving weapon — Vite (UE 4.27.2) gives you two procedural animation tools: the **legacy
Control Rig** plugin and the **built-in AnimGraph IK nodes**. There is no IK Rig, no IK
Retargeter, and no Modular Rig in this engine version (see "Not in this engine version"
below) — those shipped starting in UE 5.0/5.5 and have no counterpart here.

## When to use this skill

- Foot/leg placement on uneven terrain, stairs, or slopes via line traces + IK.
- Hand/weapon IK, two-handed grips, look-at or aim offsets.
- Procedural secondary motion or runtime pose corrections authored as a Control Rig graph.
- Proportional retargeting of animations across skeletons that share bone hierarchy/proportions
  (classic Retarget Manager on `USkeleton`) — not cross-skeleton chain retargeting.
- Authoring a Control Rig asset for Sequencer keyframing or building a custom rig in C++.

## The tools — pick by problem

| Tool | Core type | Use for |
|---|---|---|
| **Legacy Control Rig** | `UControlRig` / `FRigHierarchyContainer` | Custom procedural rigs, in-editor keyframing, Sequencer-driven controls |
| **AnimGraph IK nodes** | `FAnimNode_TwoBoneIK`, `FAnimNode_Fabrik`, `FAnimNode_CCDIK`, `FAnimNode_SplineIK`, `FAnimNode_LegIK` | Single-limb or whole-leg IK with no external asset |
| **Retarget Manager** | `USkeleton` (`EBoneTranslationRetargetingMode`, `AnimRetargetSources`) | Proportional retargeting between skeletons sharing the same bone hierarchy |

Enable the **Control Rig** plugin (`Engine/Plugins/Experimental/ControlRig`) — it is
**disabled by default** and its `.uplugin` marks `"IsBetaVersion": true`. Treat it as
pre-release: expect rough editor UX and API that may shift under a future engine upgrade.
The AnimGraph IK nodes need no plugin; they live in `AnimGraphRuntime`, a default module.

---

## Legacy Control Rig

### Mental model

A Control Rig asset (`UControlRig`) already executes its graph through **RigVM** —
`Engine/Source/Runtime/RigVM` is a real runtime module in Vite, and every rig owns a
`URigVM*` that runs compiled bytecode with no per-node allocation. What is *not* yet in
place is UE5's hierarchy rewrite: `UControlRig` does **not** derive from `URigVMHost`,
there is no unified `URigHierarchy`, and there is no `UModularRig`.

Instead, `UControlRig::GetHierarchy()` returns a raw `FRigHierarchyContainer*` — a
struct that bundles four separate typed sub-hierarchies:

| Sub-hierarchy | Field on `FRigHierarchyContainer` | Holds |
|---|---|---|
| Bones | `BoneHierarchy` (`FRigBoneHierarchy`) | Mirrors the skeleton; primary output written to the mesh |
| Controls | `ControlHierarchy` (`FRigControlHierarchy`) | Animatable controls (`ERigControlType`: Bool, Float, Vector, Transform, EulerTransform, …); exposed in Sequencer |
| Spaces | `SpaceHierarchy` (`FRigSpaceHierarchy`) | Transform-only pivots/parents — the 4.27 equivalent of UE5's "Null" element |
| Curves | `CurveContainer` (`FRigCurveContainer`) | Float channels driven by morph targets or procedural logic |

`ERigElementType` in Vite is `Bone`, `Space`, `Control`, `Curve` (no `Physics` element —
that was added later). Elements are addressed by `FRigElementKey` (`FName` +
`ERigElementType`), same concept as later engine versions.

`FRigUnit` (`Units/RigUnit.h`) is the base struct for every graph node; it already
subclasses `FRigVMStruct` (from the RigVM module). Custom C++ rig units subclass
`FRigUnit` or, for nodes that mutate the hierarchy, `FRigUnitMutable`.

### Reading and writing transforms from C++

```cpp
// Convenience wrappers on UControlRig itself (forward to Hierarchy.BoneHierarchy):
FTransform FootTM = ControlRig->GetGlobalTransform(FName("foot_l"));
ControlRig->SetGlobalTransform(FName("foot_l"), NewTM, /*bPropagateTransform=*/true);

// Or go through the hierarchy container directly for local-space and other element types:
FRigHierarchyContainer* Hierarchy = ControlRig->GetHierarchy();
FTransform Local = Hierarchy->BoneHierarchy.GetLocalTransform(FName("foot_l"));
Hierarchy->BoneHierarchy.SetLocalTransform(FName("foot_l"), NewLocal);
```

`GetGlobalTransform`/`SetGlobalTransform` and `GetLocalTransform`/`SetLocalTransform` are
declared on `FRigBoneHierarchy` (and similarly on `FRigControlHierarchy`); there is no
single `URigHierarchy::GetGlobalTransform(FRigElementKey)` entry point spanning all
element types the way UE5 has — index into the specific sub-hierarchy for the element
type you want.

### Authoring a custom FRigUnit

```cpp
// MyFootIKUnit.h  (module must depend on ControlRig and RigVM)
#pragma once
#include "Units/RigUnit.h"
#include "MyFootIKUnit.generated.h"

USTRUCT(meta=(DisplayName="My Foot IK", Category="IK"))
struct FRigUnit_MyFootIK : public FRigUnitMutable
{
    GENERATED_BODY()

    RIGVM_METHOD()
    virtual void Execute(const FRigUnitContext& Context) override;

    UPROPERTY(meta=(Input))
    FName BoneName = NAME_None;

    UPROPERTY(meta=(Input))
    FVector GoalLocation = FVector::ZeroVector;
};
```

```cpp
// MyFootIKUnit.cpp
#include "MyFootIKUnit.h"
#include "Units/RigUnitContext.h"

void FRigUnit_MyFootIK::Execute(const FRigUnitContext& Context)
{
    // FRigUnitMutable-derived units get a mutable Hierarchy through ExecuteContext
    // (FControlRigExecuteContext, an FRigUnitMutable member) — this is how the engine's
    // own mutable units (e.g. RigUnit_SetTransform.cpp) write to the hierarchy.
    FRigHierarchyContainer* Hierarchy = ExecuteContext.Hierarchy;
    if (!Hierarchy) { return; }

    FRigElementKey Key(BoneName, ERigElementType::Bone);
    FTransform T = Hierarchy->GetGlobalTransform(Key);
    T.SetTranslation(GoalLocation);
    Hierarchy->SetGlobalTransform(Key, T);
}
```

Key rules for `FRigUnit` in Vite:
- `RIGVM_METHOD()` marks the method the VM calls each evaluation.
- `Execute` takes `const FRigUnitContext& Context` — **not** a parameterless `Execute()`
  as in the later RigVM-hierarchy rewrite. `Context.Hierarchy` is a `const
  FRigHierarchyContainer*` (read-only) available to every `FRigUnit`.
- Only `FRigUnitMutable` subclasses get a mutable hierarchy pointer, via the inherited
  `ExecuteContext` member (`FControlRigExecuteContext`, declared in
  `ControlRigDefines.h`) — that struct carries `FRigHierarchyContainer* Hierarchy` with
  write access. Non-mutable `FRigUnit`s cannot write to the hierarchy.
- `meta=(Input)` / `meta=(Output)` on `UPROPERTY` members determine pin direction, same
  as later versions.
- The engine's own built-in mutable units (`RigUnit_SetTransform`, `RigUnit_AddBoneTransform`,
  the deprecated `RigUnit_TwoBoneIKFK`, `RigUnit_Control`) follow this exact pattern —
  read them under `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/Private/Units/`
  for more examples.

**Several built-in rig units are already marked deprecated in 4.27** (visible via
`meta=(Deprecated="4.23.0")`/`"4.24.0"`/`"4.25"` on their `USTRUCT`): `RigUnit_Control`,
`RigUnit_AddBoneTransform`, `RigUnit_TwoBoneIKFK`, and — inside the same headers as their
replacements — the plain `RigUnit_TwoBoneIKSimple`, `RigUnit_FABRIK`, `RigUnit_CCDIK`
structs. Each of those three IK units has a co-located, non-deprecated **`...PerItem`**
successor (`FRigUnit_TwoBoneIKSimplePerItem`, `FRigUnit_FABRIKPerItem`,
`FRigUnit_CCDIKPerItem`) that addresses bones by `FRigElementKey` ("Item") instead of a
plain `FName` — this is the same FName-to-element-key migration playing out across the
rig unit library. Don't build new rigs around the deprecated ones; use `RigUnit_SetTransform`
(Hierarchy > Set Transform) for setting bone/control transforms, and the `...PerItem`
Highlevel hierarchy units under `Units/Highlevel/Hierarchy/` for IK inside a rig graph.

### Execution model

There is a single runtime event, `FRigUnit_BeginExecution::EventName` ("Update"),
driven by `UControlRig::Execute(EControlRigState::Update, EventName)` each frame; `Init`
runs once via `EControlRigState::Init`. There's also `FRigUnit_InverseExecution`, used
when Sequencer or the rig editor needs to solve control values back from a manipulated
pose. This is a much flatter event model than UE5's named Construction/Forward
Solve/Backwards Solve events — plan a rig graph around a single forward-evaluation path
unless you need inverse solving for Sequencer manipulation.

### Placing Control Rig in an AnimGraph

`FAnimNode_ControlRig` (extends `FAnimNode_ControlRigBase`, which extends
`FAnimNode_CustomProperty`) integrates a `UControlRig` into an Animation Blueprint. Node
properties actually declared on the struct:
- **Control Rig Class** — the `TSubclassOf<UControlRig>` the node instantiates.
- **Alpha** / **Alpha Input Type** / **Alpha Scale Bias** / **Alpha Curve Name** — standard
  alpha-blend controls, same pattern as other skeletal-control nodes.
- **b Set Ref Pose From Skeleton** — initializes the rig's reference pose from the
  skeleton rather than requiring it be set explicitly.
- **LOD Threshold** — max LOD at which the rig still runs.

Expose rig variables as pins (mark them public/instance-editable in the rig graph), then
wire AnimBP logic (traces, curve reads) into those pins each frame.

### Runtime access via UControlRigComponent

For actors that need Control Rig outside an AnimBP (e.g. a prop driven by game code),
attach a `UControlRigComponent`. `ControlRigClass` is a plain `UPROPERTY`, **not** a
setter function — there is no `SetControlRigClass()` in Vite's `UControlRigComponent`:

```cpp
UControlRigComponent* CRC = NewObject<UControlRigComponent>(this);
CRC->ControlRigClass = UMyFootIKRig::StaticClass();  // plain property assignment
CRC->RegisterComponent();
CRC->Initialize();
```

Access the running instance with `CRC->GetControlRig()`, then call
`ControlRig->SetControlValue<T>(Name, Value)` / `ControlRig->GetControlValue(Name)` to
drive controls from game code, and `ControlRig->GetHierarchy()` for direct bone queries.
`UControlRigComponent::MappedElements` (`FControlRigComponentMappedElement`) lets you bind
scene components or socket transforms as rig inputs/outputs without wiring pins manually.

### FK Control Rig — a ready-made override rig

`UFKControlRig` (`Rigs/FKControlRig.h`, `DisplayName = "FK Control Rig"`) is a built-in
`UControlRig` subclass that exposes one control per bone and either **Replace**s or
**Additive**ly layers a hand-authored pose on top of incoming animation
(`EControlRigFKRigExecuteMode`). It's the fastest way to get an editable per-bone
override layer (e.g. animator pose fixups) without authoring a custom rig graph.

### Sequencer integration

Animators keyframe Control Rig controls in Sequencer through
`UMovieSceneControlRigParameterTrack` (`Sequencer/MovieSceneControlRigParameterTrack.h`),
which drives the rig's inverse-execution path to map keyframed control values back onto
the rig. `GetControlRig()` on the track returns the live `UControlRig` instance for that
binding.

---

## Not in this engine version

**IK Rig, the IK Retargeter, and Modular Rig do not exist in Vite (UE 4.27.2)** —
`find -iname "*IKRig*"` / `*IKRetarget*` under the engine tree return nothing, and
`UControlRig` has no `UModularRig`/module-instance system. Any full-body multi-effector
IK solve (what UE5's Full Body IK solver would do) has to be hand-built as a Control Rig
graph or approximated with `FAnimNode_LegIK` below — there is no drop-in FBIK node.

---

## AnimGraph IK nodes (no Control Rig asset required)

Built-in AnimGraph skeletal control nodes under
`Engine/Source/Runtime/AnimGraphRuntime/Public/BoneControllers/`. These need no external
asset and are cheaper than a full Control Rig solve for single-limb needs.

| Node | Header | Use for |
|---|---|---|
| **Two Bone IK** | `AnimNode_TwoBoneIK.h` | Analytic three-joint solve — single arm/leg reaching a target |
| **FABRIK** | `AnimNode_Fabrik.h` | Iterative, chains of arbitrary length (tails, tentacles, spine) |
| **CCDIK** | `AnimNode_CCDIK.h` | Iterative with per-joint rotation limits |
| **Spline IK** | `AnimNode_SplineIK.h` | Fits a bone chain to a spline (tails, ropes, cables) |
| **Leg IK** | `AnimNode_LegIK.h` | Multi-leg simultaneous solve driven by pre-placed IK foot bones |

Set the effector target each frame from the AnimBP (typically a socket, virtual bone, or
line-trace result fed through a variable pin). Place these nodes after the base pose
blend/state machine, before output.

See [references/animgraph-ik-nodes.md](references/animgraph-ik-nodes.md) for per-node
property details and the foot placement recipe.

---

## Foot placement pattern (common)

Vite has no IK Rig/FBIK, so a robust foot-placement setup is built from line traces plus
either **Two Bone IK per leg** or the built-in **Leg IK** node:

1. In the AnimInstance's `NativeUpdateAnimation` (or `FAnimInstanceProxy::PreUpdate` for
   worker-thread-safe data prep — see `animation-system`), line-trace downward from each
   foot's expected ground position (world space). Store hit location, hit normal, and a
   validity flag as `UPROPERTY` members read by the AnimGraph.
2. Convert each hit into a target for a per-leg **Two Bone IK** node (`EffectorLocation`
   fed from the trace hit, `JointTargetLocation` from a fixed pole-vector offset toward
   the knee/elbow bend direction) — or feed all legs at once into a single
   **Leg IK** node, which reaches each `IKFootBone` toward a driven target while
   preserving foot orientation and correcting knee twist.
3. For pelvis/root height compensation (keep both feet planted on a slope or step), add a
   **Modify (Transform) Bone** node on the pelvis, lowering it by the smaller of the two
   feet's ground-clearance deltas so both legs can still reach — there is no dedicated
   "Set Transform pelvis solver" without IK Rig, so this offset is computed and applied by
   hand in the AnimBP.
4. Blend `Alpha` on the IK node(s) in/out based on locomotion state (falling, in-air) so
   feet don't snap to a trace result mid-jump.

See [references/animgraph-ik-nodes.md](references/animgraph-ik-nodes.md) for the "IK
foot bone" virtual-bone offset convention `FAnimNode_LegIK` is built around, and a fuller
worked example.

---

## Retargeting reality in 4.27

There is no cross-skeleton chain retargeting (no IK Rig/IK Retargeter). What Vite has is
the **classic Retarget Manager** on `USkeleton`
(`Engine/Source/Runtime/Engine/Classes/Animation/Skeleton.h`):

- `EBoneTranslationRetargetingMode` per bone (`Animation`, `Skeleton`,
  `AnimationScaled`, `AnimationRelative`) controls whether a bone's *translation* comes
  from the animation or is locked to the skeleton's reference pose — this is how a single
  animation set plays correctly across meshes with slightly different bone-length
  proportions sharing one `USkeleton`.
- `AnimRetargetSources` (`TMap<FName, FReferencePose>`) lets you register an alternate
  reference pose ("retarget source") per source mesh, retrieved via
  `GetRetargetSourceForMesh(USkeletalMesh*)`, so animations authored against one mesh's
  proportions retarget correctly onto another mesh using the same skeleton asset.
- Configure per-bone modes in the Skeleton editor's **Retarget Manager** tab, or at
  runtime with `USkeleton::SetBoneTranslationRetargetingMode()`.

This only works **within one shared `USkeleton` asset** — it is proportional retargeting
between meshes rigged to a common skeleton, not the fuzzy chain-name matching between two
*different* skeletons that the IK Retargeter does in later engine versions. For
hand-specific pose correction when characters hold shared weapon animations,
`FAnimNode_HandIKRetargeting`
(`Engine/Source/Runtime/AnimGraphRuntime/Public/BoneControllers/AnimNode_HandIKRetargeting.h`)
blends one hand's IK-derived transform onto the other to fix up grip contact — a
narrow, hand-only tool, unrelated to full-body retargeting.

See [references/classic-retargeting.md](references/classic-retargeting.md) for the
Retarget Manager workflow and `FAnimNode_HandIKRetargeting` details.

---

## Gotchas & edge cases

- **Node order** — Control Rig / IK nodes must appear *after* the base pose they modify.
  Putting IK before the state machine produces zero-pose artifacts.
- **Invalid goal position** — a trace that misses (or a socket at the origin) snaps limbs
  to `FVector::ZeroVector`. Always validate trace results before feeding them as effector
  locations.
- **Effector/joint-target space mismatch** — `EffectorLocationSpace` /
  `JointTargetLocationSpace` on Two Bone IK (and the equivalent on FABRIK/CCDIK) must
  match how you computed the target (bone, component, world, parent space); this is the
  single most common cause of limbs snapping to the wrong place.
- **Missing joint target** — Two Bone IK without a `JointTargetLocation` bends the middle
  joint arbitrarily; always set it, typically from a fixed local offset or a
  hip/shoulder-relative pole vector.
- **`UControlRigComponent::ControlRigClass` has no setter function** — assign the
  `UPROPERTY` directly (`CRC->ControlRigClass = ...`); calling a nonexistent
  `SetControlRigClass()` will not compile.
- **Deprecated rig units still compile** — `RigUnit_Control`, `RigUnit_AddBoneTransform`,
  `RigUnit_TwoBoneIKFK` are marked deprecated (4.23–4.25) but present for asset backward
  compatibility; don't build new rig graphs around them.
- **Control Rig is a Beta plugin** — `ControlRig.uplugin` has `"IsBetaVersion": true` and
  `"EnabledByDefault": false`. Treat its editor tooling as less polished than a shipped
  UE5 feature and budget extra QA time.
- **FABRIK/CCDIK cost scales with chain length × iterations** — prefer analytic Two Bone
  IK for a simple 3-joint limb; reserve iterative solvers for longer or constrained
  chains, and reduce `MaxIterations`/`Precision` tolerance at distance/LOD.
- **Retarget Manager only spans one `USkeleton`** — it cannot retarget between two
  different skeleton assets; that requires either shared-skeleton proportional
  retargeting (above) or hand-authoring/export per skeleton.

## Version notes

- IK Rig, the IK Retargeter, and Modular Rig (`UModularRig`) do not exist in Vite —
  they were introduced starting UE 5.0 (IK Rig/Retargeter) and 5.5 (Modular Rig).
- Vite's RigVM execution engine (`Engine/Source/Runtime/RigVM`) already exists and
  already drives Control Rig graphs as compiled bytecode — the gap from later engine
  versions is specifically the hierarchy/host rewrite (`URigHierarchy`, `URigVMHost`,
  `UModularRig`), not the VM itself.
- `FControlRigExecuteContext` (mutable hierarchy access for `FRigUnitMutable` units)
  already exists in 4.27 alongside the older, read-only `FRigUnitContext` passed to every
  `FRigUnit::Execute` — both coexist here, unlike the later engine versions where
  `FRigUnitContext` was fully retired.

## References & source material

Engine source (Vite 4.27.2):
- `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/Public/ControlRig.h` —
  `UControlRig`, `GetHierarchy()`, `Execute(EControlRigState, FName)`,
  `SetControlValue<T>()`, `GetGlobalTransform`/`SetGlobalTransform` convenience wrappers.
- `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/Public/ControlRigDefines.h` —
  `FControlRigExecuteContext`, `EControlRigState`.
- `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/Public/Units/RigUnit.h` —
  `FRigUnit`, `FRigUnitMutable`.
- `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/Public/Units/RigUnitContext.h`
  — `FRigUnitContext`.
- `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/Public/Rigs/RigHierarchyContainer.h`
  — `FRigHierarchyContainer`.
- `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/Public/Rigs/RigHierarchyDefines.h`
  — `ERigElementType`, `FRigElementKey`.
- `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/Public/Rigs/RigBoneHierarchy.h`
  — `FRigBoneHierarchy` (`GetGlobalTransform`/`SetGlobalTransform`/`GetLocalTransform`/`SetLocalTransform`).
- `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/Public/Rigs/RigControlHierarchy.h`
  — `FRigControlHierarchy`, `ERigControlType`.
- `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/Public/Units/Hierarchy/RigUnit_SetTransform.h`
  — `FRigUnit_SetTransform`.
- `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/Public/AnimNode_ControlRig.h`
  — `FAnimNode_ControlRig`.
- `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/Public/AnimNode_ControlRigBase.h`
  — `FAnimNode_ControlRigBase`, `FControlRigIOSettings`.
- `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/Public/ControlRigComponent.h`
  — `UControlRigComponent`, `FControlRigComponentMappedElement`.
- `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/Public/Rigs/FKControlRig.h` —
  `UFKControlRig`, `EControlRigFKRigExecuteMode`.
- `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/Public/Sequencer/MovieSceneControlRigParameterTrack.h`
  — `UMovieSceneControlRigParameterTrack`.
- `Engine/Plugins/Experimental/ControlRig/ControlRig.uplugin` — plugin metadata
  (`IsBetaVersion`, `EnabledByDefault`).
- `Engine/Source/Runtime/AnimGraphRuntime/Public/BoneControllers/AnimNode_TwoBoneIK.h`,
  `AnimNode_Fabrik.h`, `AnimNode_CCDIK.h`, `AnimNode_SplineIK.h`, `AnimNode_LegIK.h`,
  `AnimNode_HandIKRetargeting.h`.
- `Engine/Source/Runtime/Engine/Classes/Animation/Skeleton.h` — `USkeleton`,
  `EBoneTranslationRetargetingMode`, `AnimRetargetSources`,
  `SetBoneTranslationRetargetingMode`, `GetRetargetSourceForMesh`.

Official docs (describe later engine versions by default — verify anything IK-Rig/
Retargeter-shaped against the "Not in this engine version" note above before trusting it
for Vite):
- Control Rig overview — <https://dev.epicgames.com/documentation/unreal-engine/control-rig-in-unreal-engine>
- Skeletal Mesh Retargeting (classic Retarget Manager) — <https://dev.epicgames.com/documentation/unreal-engine/skeletal-mesh-retargeting-in-unreal-engine>

Deep-dive references in this skill:
- [references/legacy-control-rig.md](references/legacy-control-rig.md) — the RigVM
  execution model, `FRigHierarchyContainer` element types, `FRigUnit` authoring in depth,
  `UFKControlRig`, and performance guidance.
- [references/animgraph-ik-nodes.md](references/animgraph-ik-nodes.md) — Two Bone IK,
  FABRIK, CCDIK, Spline IK, Leg IK node properties and the foot placement recipe worked
  in detail.
- [references/classic-retargeting.md](references/classic-retargeting.md) — Retarget
  Manager workflow, `AnimRetargetSources`, and `FAnimNode_HandIKRetargeting`.

Related skills: `animation-system`, `physics-and-collision` (line traces used for foot
placement), `sequencer-and-cinematics`.
