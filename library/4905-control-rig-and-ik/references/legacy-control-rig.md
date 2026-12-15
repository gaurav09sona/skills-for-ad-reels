# Legacy Control Rig — deep reference

Deep dive for [../SKILL.md](../SKILL.md). Covers the RigVM execution model,
`FRigHierarchyContainer` element types, `FRigUnit` authoring in depth, the built-in
IK rig units, `UFKControlRig`, and performance guidance. Grounded in Vite 4.27.2
(`Engine/Plugins/Experimental/ControlRig/Source/ControlRig/`).

---

## RigVM already runs the graph; the hierarchy predates the rewrite

It's easy to assume "legacy Control Rig" means no RigVM at all — that's not true in Vite.
`Engine/Source/Runtime/RigVM` is a real engine module here, and every `UControlRig`
owns a `URigVM*` (`ControlRig.h`) that compiles the node graph into bytecode and executes
it with no per-node UObject allocation, same execution philosophy as later engine
versions.

What's missing is the **hierarchy/host rewrite**:
- `UControlRig` is a plain `UObject` (plus `INodeMappingProviderInterface`,
  `IInterface_AssetUserData`) — it does **not** derive from `URigVMHost`.
- `GetHierarchy()` returns `FRigHierarchyContainer*`, a struct bundling four separate
  typed containers, not a unified `URigHierarchy`.
- There is no `UModularRig` / `FRigModuleInstance` — one `UControlRig` is always a
  single monolithic rig.

## FRigHierarchyContainer — the four sub-hierarchies

```cpp
USTRUCT(BlueprintType)
struct CONTROLRIG_API FRigHierarchyContainer
{
    FRigBoneHierarchy BoneHierarchy;
    FRigSpaceHierarchy SpaceHierarchy;
    FRigControlHierarchy ControlHierarchy;
    FRigCurveContainer CurveContainer;
    // ...
};
```

`ERigElementType` (`Rigs/RigHierarchyDefines.h`) is a bitmask enum with four values in
Vite: `Bone`, `Space`, `Control`, `Curve` (`All` = all four combined). There is no
`Physics` element type — that arrived later. "Space" here is the same concept as UE5's
"Null" element: a transform-only pivot/parent with no mesh counterpart.

Each sub-hierarchy is its own typed container with its own transform API:

```cpp
// FRigBoneHierarchy (Rigs/RigBoneHierarchy.h)
FTransform GetGlobalTransform(const FName& InName) const;
void SetGlobalTransform(const FName& InName, const FTransform& InTransform, bool bPropagateTransform = true);
FTransform GetLocalTransform(const FName& InName) const;
void SetLocalTransform(const FName& InName, const FTransform& InTransform, bool bPropagateTransform = true);
int32 GetIndex(const FName& InName) const;   // cache this for hot paths
```

`FRigControlHierarchy` (`Rigs/RigControlHierarchy.h`) carries `ERigControlType` (`Bool`,
`Float`, `Vector`, `Transform`, `EulerTransform`, …) per control and its own
`GetLocalTransform`/`SetLocalTransform` overloads.

There is no single call that spans all element types by `FRigElementKey` the way UE5's
`URigHierarchy::GetGlobalTransform(FRigElementKey)` does — index into `BoneHierarchy`,
`ControlHierarchy`, etc. directly for the element type you're working with, or use the
convenience wrappers on `UControlRig` itself for bones specifically
(`UControlRig::GetGlobalTransform(FName)`/`SetGlobalTransform(FName, FTransform, bool)`,
which just forward to `Hierarchy.BoneHierarchy`).

## FRigUnit and FRigUnitMutable

```cpp
/** Base class for all rig units */
USTRUCT(BlueprintType, meta=(Abstract))
struct CONTROLRIG_API FRigUnit : public FRigVMStruct
{
    virtual void Execute(const FRigUnitContext& Context) {}
    // ...
};

/** Base class for all rig units that can change data */
USTRUCT(BlueprintType, meta = (Abstract))
struct CONTROLRIG_API FRigUnitMutable : public FRigUnit
{
    UPROPERTY(DisplayName = "Execute", Transient, meta = (Input, Output))
    FControlRigExecuteContext ExecuteContext;
};
```

`FRigUnit` already subclasses `FRigVMStruct` from the RigVM module — the RigVM
compiler/registry infrastructure recognizes it the same way it will in later engine
versions. The signature difference that matters for porting code from a later engine's
Control Rig sample: **`Execute` takes `const FRigUnitContext& Context`**, not a
parameterless `Execute()` — that parameterless form belongs to the post-4.27 hierarchy
rewrite.

`FRigUnitContext` (`Units/RigUnitContext.h`) carries:
- `Hierarchy` — `const FRigHierarchyContainer*` (read-only for every `FRigUnit`).
- `State` (`EControlRigState::Init`/`Update`/`Invalid`), `DeltaTime`, `AbsoluteTime`.
- `DrawInterface`/`DrawContainer` for debug drawing, `OwningComponent`, `OwningActor`,
  `World`.
- Convenience accessors `GetBones()`/`GetSpaces()`/`GetControls()`/`GetCurves()` that
  return the const sub-hierarchy pointers from `Hierarchy`.

`FControlRigExecuteContext` (`ControlRigDefines.h`) — the type of the `ExecuteContext`
member every `FRigUnitMutable` inherits — carries a **mutable** `FRigHierarchyContainer*
Hierarchy`. This is how the engine's own mutable units write to the hierarchy; e.g.
`RigUnit_SetTransform.cpp`:

```cpp
FRigUnit_SetTransform_Execute()
{
    if (FRigHierarchyContainer* Hierarchy = ExecuteContext.Hierarchy)
    {
        // ... CachedIndex.UpdateCache(Item, Hierarchy) ...
        Hierarchy->SetGlobalTransform(Item, Transform, bPropagateToChildren);
    }
}
```

(`FRigUnit_X_Execute()` is the macro-expanded function name `RIGVM_METHOD()` generates
for `FRigUnit_X::Execute`; you still declare and call it as
`virtual void Execute(const FRigUnitContext& Context) override` from outside.)

**Rule of thumb**: non-mutable `FRigUnit` (getters, math, debug draw) only ever reads
`Context.Hierarchy`. Anything that writes bone/control/space transforms must derive from
`FRigUnitMutable` and go through `ExecuteContext.Hierarchy`.

## Authoring a custom FRigUnit — full example

```cpp
// MyFootIKUnit.h  (module Build.cs must depend on "ControlRig" and "RigVM")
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

    UPROPERTY(meta=(Output))
    FTransform OutTransform;
};
```

```cpp
// MyFootIKUnit.cpp
#include "MyFootIKUnit.h"
#include "Units/RigUnitContext.h"

void FRigUnit_MyFootIK::Execute(const FRigUnitContext& Context)
{
    FRigHierarchyContainer* Hierarchy = ExecuteContext.Hierarchy;
    if (!Hierarchy) { return; }

    FRigElementKey Key(BoneName, ERigElementType::Bone);
    OutTransform = Hierarchy->GetGlobalTransform(Key);
    OutTransform.SetTranslation(GoalLocation);
    Hierarchy->SetGlobalTransform(Key, OutTransform);
}
```

Key rules:
- `RIGVM_METHOD()` marks the method the VM calls each evaluation.
- `meta=(Input)`/`meta=(Output)` on `UPROPERTY` members determine pin direction.
- The struct must live in a module depending on `ControlRig` (and `RigVM` for direct
  RigVM-type usage).
- Cache `FCachedRigElement`/index lookups across frames instead of re-resolving
  `FRigElementKey` → index by name every evaluation — see `RigUnit_SetTransform`'s
  `CachedIndex` member for the pattern the engine itself uses.

## Deprecated rig units already in 4.27

Several built-in rig units carry `meta=(Deprecated="4.23.0"/"4.24.0"/"4.25")` on their
`USTRUCT` in Vite — they compile and run (for old assets) but the editor hides them from
the new-node picker:

| Deprecated unit | Header | Non-deprecated replacement |
|---|---|---|
| `FRigUnit_Control` | `Units/Control/RigUnit_Control.h` | Use the `ControlHierarchy` directly; author controls on the rig, not via this math utility struct |
| `FRigUnit_AddBoneTransform` | `Units/Hierarchy/RigUnit_AddBoneTransform.h` | `FRigUnit_SetTransform` (compute the new transform yourself) |
| `FRigUnit_TwoBoneIKFK` | `Units/Deprecated/RigUnit_TwoBoneIKFK.h` | `FRigUnit_TwoBoneIKSimplePerItem` |
| `FRigUnit_TwoBoneIKSimple` | `Units/Highlevel/Hierarchy/RigUnit_TwoBoneIKSimple.h` | `FRigUnit_TwoBoneIKSimplePerItem` (same file) |
| `FRigUnit_FABRIK` | `Units/Highlevel/Hierarchy/RigUnit_FABRIK.h` | `FRigUnit_FABRIKPerItem` (same file) |
| `FRigUnit_CCDIK` | `Units/Highlevel/Hierarchy/RigUnit_CCDIK.h` | `FRigUnit_CCDIKPerItem` (same file) |

The `...PerItem` pattern is a single migration playing out across the rig unit library:
older units addressed a single bone by plain `FName`; the replacement units take an
`FRigElementKeyCollection Items` (or a single `FRigElementKey Item`) so a rig unit can
operate on bones, controls, or nulls interchangeably. Always reach for the `...PerItem`
variant in new work.

`FRigUnit_CCDIKPerItem` and `FRigUnit_FABRIKPerItem` (both `FRigUnit_HighlevelBaseMutable`)
share the same shape: `Items` (`FRigElementKeyCollection`), `EffectorTransform` (global
space), `Precision`, `Weight`, `MaxIterations`, `bPropagateToChildren`. `CCDIKPerItem`
additionally exposes `bStartFromTail`, `BaseRotationLimit`, and per-bone
`RotationLimits` (`TArray<FRigUnit_CCDIK_RotationLimitPerItem>`).

## Execution model — one forward event, one inverse event

```cpp
// UControlRig.cpp — the actual runtime drive:
Execute(EControlRigState::Update, EventName);          // per-frame forward evaluation
Execute(EControlRigState::Init, InEventName);           // one-time init
```

The default runtime event is `FRigUnit_BeginExecution::EventName` (display name
"Forwards Solve" in the graph, string value `"Update"`) — declared in
`Units/Execution/RigUnit_BeginExecution.h`. There is also `FRigUnit_InverseExecution`
(`Units/Execution/RigUnit_InverseExecution.h`), used when Sequencer or the rig editor
needs to solve control values back from a manipulated pose (the closest equivalent to
UE5's "Backwards Solve"). Compared to later engine versions' richer named event set
(Construction, Forward Solve, Backwards Solve as first-class graph concepts), 4.27
exposes this more directly as begin/inverse execution rig units you wire explicitly.

## ControlRigComponent vs AnimBP node

| Approach | When to use |
|---|---|
| `FAnimNode_ControlRig` in AnimBP | Character with a full animation pipeline; rig is one step in the AnimGraph |
| `UControlRigComponent` on actor | Props, vehicles, non-character objects; rig runs independently of AnimBP |

`UControlRigComponent::ControlRigClass` is a plain `UPROPERTY(EditAnywhere)`
`TSubclassOf<UControlRig>` — assign it directly, there is no `SetControlRigClass()`
function in Vite. Call `Initialize()` to build the rig's memory and run the setup event,
and `Update(DeltaTime)` to tick the solve if you're driving it manually outside the
component's own `TickComponent`. `FControlRigComponentMappedElement`
(`MappedElements` array) binds arbitrary scene components or socket transforms as rig
inputs or outputs without per-frame manual pin wiring.

## UFKControlRig — a ready-made override rig

`UFKControlRig` (`Rigs/FKControlRig.h`, `UCLASS(NotBlueprintable, Meta = (DisplayName =
"FK Control Rig"))`) exposes one control per skeleton bone. `EControlRigFKRigExecuteMode`
picks between:
- **Replace** — the authored control pose fully replaces the incoming pose.
- **Additive** — the authored control pose layers on top of incoming animation.

`GetControlNames()`, `GetControlActive(Index)`/`SetControlActive(Index, bool)`, and
`ToggleApplyMode()`/`IsApplyModeAdditive()` manage which bones are active and which mode
is in effect. This is the fastest way to get a per-bone animator override layer without
writing a rig graph — assign it as the `ControlRigClass` on `FAnimNode_ControlRig` or a
`UControlRigComponent` directly.

## Performance guidance

- **LOD threshold** — set `LODThreshold` on `FAnimNode_ControlRig` to stop the rig above
  a character LOD level.
- **Prefer analytic over iterative** — `FRigUnit_TwoBoneIKSimplePerItem` is a closed-form
  solve; `FABRIKPerItem`/`CCDIKPerItem` are iterative and cost scales with chain length ×
  `MaxIterations`. Use the analytic one for a plain 3-joint limb.
- **Cache element indices** — `FRigBoneHierarchy::GetIndex(FName)` does a name lookup;
  cache the returned index (or use `FCachedRigElement`, as `RigUnit_SetTransform` does)
  instead of resolving by name every evaluation.
- **Control Rig is a Beta plugin** (`ControlRig.uplugin`: `"IsBetaVersion": true`,
  `"EnabledByDefault": false`) — budget extra QA time versus a stable, shipped feature.

## Source references (Vite 4.27.2)

All paths under `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/`:
- `Public/ControlRig.h` — `UControlRig`, `GetHierarchy()`, `Execute(EControlRigState, FName)`,
  `GetGlobalTransform`/`SetGlobalTransform` bone convenience wrappers, `SetControlValue<T>()`.
- `Public/ControlRigDefines.h` — `FControlRigExecuteContext`, `EControlRigState`.
- `Public/Units/RigUnit.h` — `FRigUnit`, `FRigUnitMutable`.
- `Public/Units/RigUnitContext.h` — `FRigUnitContext`.
- `Public/Rigs/RigHierarchyContainer.h` — `FRigHierarchyContainer`.
- `Public/Rigs/RigHierarchyDefines.h` — `ERigElementType`, `FRigElementKey`,
  `FRigElementKeyCollection`.
- `Public/Rigs/RigBoneHierarchy.h` — `FRigBoneHierarchy`.
- `Public/Rigs/RigControlHierarchy.h` — `FRigControlHierarchy`, `ERigControlType`.
- `Public/Units/Hierarchy/RigUnit_SetTransform.h` — `FRigUnit_SetTransform`.
- `Public/Units/Hierarchy/RigUnit_AddBoneTransform.h` — deprecated (4.25).
- `Public/Units/Control/RigUnit_Control.h` — deprecated (4.24.0).
- `Public/Units/Deprecated/RigUnit_TwoBoneIKFK.h` — deprecated (4.23.0).
- `Private/Units/Execution/RigUnit_BeginExecution.h` — `FRigUnit_BeginExecution`.
- `Private/Units/Execution/RigUnit_InverseExecution.h` — `FRigUnit_InverseExecution`.
- `Private/Units/Highlevel/Hierarchy/RigUnit_TwoBoneIKSimple.h` —
  `FRigUnit_TwoBoneIKSimple` (deprecated), `FRigUnit_TwoBoneIKSimplePerItem`.
- `Private/Units/Highlevel/Hierarchy/RigUnit_FABRIK.h` — `FRigUnit_FABRIK` (deprecated),
  `FRigUnit_FABRIKPerItem`.
- `Private/Units/Highlevel/Hierarchy/RigUnit_CCDIK.h` — `FRigUnit_CCDIK` (deprecated),
  `FRigUnit_CCDIKPerItem`.
- `Public/Units/Highlevel/RigUnit_HighlevelBase.h` — `FRigUnit_HighlevelBase`,
  `FRigUnit_HighlevelBaseMutable`.
- `Public/ControlRigComponent.h` — `UControlRigComponent`, `FControlRigComponentMappedElement`.
- `Public/Rigs/FKControlRig.h` — `UFKControlRig`, `EControlRigFKRigExecuteMode`.
- `Public/AnimNode_ControlRig.h` / `Public/AnimNode_ControlRigBase.h` —
  `FAnimNode_ControlRig`, `FAnimNode_ControlRigBase`, `FControlRigIOSettings`.
- `Public/Sequencer/MovieSceneControlRigParameterTrack.h` —
  `UMovieSceneControlRigParameterTrack`.
- `../../ControlRig.uplugin` — plugin metadata.
- `Engine/Source/Runtime/RigVM/Public/RigVMCore/` — `RigVMStruct.h`, `RigVM.h`
  (the execution engine `FRigUnit` builds on).

Official docs (describe later engine versions; verify architecture claims against this
file before trusting them for Vite):
- Control Rig overview — <https://dev.epicgames.com/documentation/unreal-engine/control-rig-in-unreal-engine>
