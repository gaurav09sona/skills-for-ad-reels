# AnimGraph IK nodes — deep reference

Deep dive for [../SKILL.md](../SKILL.md). Covers the built-in AnimGraph skeletal control
IK nodes (Two Bone IK, FABRIK, CCDIK, Spline IK, Leg IK) and a worked foot placement
recipe built from line traces. Grounded in Vite 4.27.2
(`Engine/Source/Runtime/AnimGraphRuntime/Public/BoneControllers/`).

These nodes live directly in the AnimBP AnimGraph with no external asset dependency —
there is no IK Rig here, so these (plus a hand-authored Control Rig graph) are the whole
IK toolkit for single-limb and whole-leg needs.

---

## Two Bone IK — `FAnimNode_TwoBoneIK`

Analytically solves a three-joint chain (root → mid → end) so the end bone reaches a
target location. Common uses: arm reaching a gun stock, a single leg reaching a step.

Key properties (`AnimNode_TwoBoneIK.h`):
- **IKBone** (`FBoneReference`) — the end bone to solve for.
- **EffectorLocation** / **EffectorTarget** (`FBoneSocketTarget`) — the target position;
  feed from a socket, a bone, or a variable pin (typically a line-trace result).
- **EffectorLocationSpace** (`EBoneControlSpace`) — must match how you computed the
  target: bone-space, component-space, parent-space, or world-space.
- **JointTargetLocation** / **JointTarget** / **JointTargetLocationSpace** — the
  pole-vector hint controlling which way the middle joint (elbow/knee) bends. Always set
  this; without it the joint bends arbitrarily.
- **bAllowStretching**, **StartStretchRatio**, **MaxStretchScale** — let the chain
  overextend past its natural length when the target is out of reach.
- **bTakeRotationFromEffectorSpace**, **bMaintainEffectorRelRot** — end-bone rotation
  behavior relative to the effector target.
- **TwistAxis**, **bAllowTwist** — twist handling along the chain.

## FABRIK — `FAnimNode_Fabrik`

Iterative Forward-And-Backward-Reaching IK for chains of arbitrary length. Suitable for
tails, tentacles, spine lean, or anything with more than three joints.

Key properties (`AnimNode_Fabrik.h`):
- **RootBone**, **TipBone** — chain bounds.
- **EffectorTransform** / **EffectorTarget** — target for the tip; `EffectorRotationSource`
  (`EBoneRotationSource`) controls where the tip's final rotation comes from.
- **Precision** — convergence tolerance; solver stops once the tip is within this
  distance of the target.
- **MaxIterations** — cost/accuracy trade-off; 10–20 covers most cases, reduce at
  distance/LOD.

FABRIK does not support per-joint rotation constraints. For constrained chains
(mechanical rigs, robot arms), use CCDIK instead.

## CCDIK — `FAnimNode_CCDIK`

Cyclic Coordinate Descent, iterative, with per-joint rotation constraints.

Key properties (`AnimNode_CCDIK.h`):
- **RootBone**, **TipBone** — chain bounds.
- **EffectorLocation** / **EffectorTarget** / **EffectorLocationSpace** — target for the
  chain tip.
- **Precision**, **MaxIterations** — same convergence/iteration trade-off as FABRIK.
- **bStartFromTail** — direction the solver iterates the chain.
- **bEnableRotationLimit** + `RotationLimitPerJoints` (`TArray<float>`, one entry per
  bone from root to tip) — per-joint symmetric rotation limits.

CCDIK is heavier per iteration than FABRIK; use it only when joint constraints matter.

## Spline IK — `FAnimNode_SplineIK`

Fits a bone chain to a spline shape (tails, ropes, cables, hoses).

Key properties (`AnimNode_SplineIK.h`):
- **StartBone**, **EndBone** — the chain the spline drives.
- **BoneAxis** (`ESplineBoneAxis`) — which local axis of each bone follows the spline
  direction.
- **bAutoCalculateSpline** / **PointCount** — auto-fit the spline to the reference pose,
  or specify point count manually.
- **ControlPoints** (`TArray<FTransform>`) — the spline's control transforms; set via
  `SetControlPoint`/`SetControlPointLocation`/`SetControlPointRotation`/`SetControlPointScale`.
- **Roll**, **TwistStart**, **TwistEnd**, **TwistBlend** (`FAlphaBlend`) — twist
  distribution along the spline.
- **Stretch** — 0 keeps bone lengths fixed, 1 lets bones stretch to fill the spline
  length; **Offset** — slides the constrained region along the spline.

## Leg IK — `FAnimNode_LegIK`

The closest thing to a "foot IK solver" without an IK Rig. Unlike Two Bone IK (one leg,
one effector, no orientation correction), `FAnimNode_LegIK` drives **multiple legs in one
pass**, each defined by an `FAnimLegIKDefinition` (`AnimNode_LegIK.h`):

- **IKFootBone** — a bone (typically a dedicated, non-skinned "IK foot" bone parented
  under the root, *not* the mesh's real foot bone) whose current transform is the desired
  foot placement for this leg. You drive this bone's transform yourself, e.g. via a
  **Modify (Transform) Bone** node fed from your trace result, *before* the Leg IK node
  runs.
- **FKFootBone** — the real, skinned foot bone whose FK chain (up through the knee/hip)
  gets bent to reach `IKFootBone`'s driven transform.
- **NumBonesInLimb** — chain length above the foot (2 for a standard hip→knee→foot leg).
- **FootBoneForwardAxis**, **HingeRotationAxis** — orientation axes needed to solve and
  constrain the knee bend plane.
- **bEnableRotationLimit** + **MinRotationAngle** — prevents the knee folding backwards
  past a minimum angle.
- **bEnableKneeTwistCorrection** — compares the FK foot's orientation against the IK
  result and corrects knee twist so the foot doesn't look wrenched.
- Node-level: **ReachPrecision**, **MaxIterations** (the node's internal solve blends an
  analytic two-bone solve with an FABRIK fallback per leg, `FIKChain::ReachTarget`).

This "drive a separate IK foot bone, then let a leg-aware node reach for it" pattern is
the standard way legacy UE4 rigs (and Fortnite/Paragon-era content) implement foot IK —
it's the practical substitute for an IK Rig's per-goal FBIK solve.

## Hand IK retargeting — `FAnimNode_HandIKRetargeting`

Not for feet: this node blends left/right hand **IK bone** positions toward the
corresponding **FK bone** positions based on `HandFKWeight`, so characters of different
proportions can share the same weapon-holding animation without their hands sliding off
the grip. See [classic-retargeting.md](classic-retargeting.md).

---

## Foot placement recipe (worked example)

A concrete setup using traces + Leg IK (the closest built-in substitute for an IK Rig's
foot-placement FBIK):

1. **Author an IK foot bone per leg** in the skeleton, e.g. `ik_foot_l` / `ik_foot_r`,
   parented directly under the root (not under the real leg chain) and not skinned to any
   vertices. This is the bone `FAnimNode_LegIK` will read as each leg's target.

2. **Trace in the AnimInstance.** In `NativeUpdateAnimation` (or, for worker-thread-safe
   data prep, override `FAnimInstanceProxy::PreUpdate`/`Update` — see `animation-system`
   for that split), line-trace straight down from above each foot's expected ground
   contact point:

   ```cpp
   FHitResult LeftHit, RightHit;
   FCollisionQueryParams Params(SCENE_QUERY_STAT(FootIK), false, GetOwningActor());
   const float TraceLength = 50.f;

   GetWorld()->LineTraceSingleByChannel(LeftHit,
       LeftFootBoneLocation + FVector(0, 0, TraceLength),
       LeftFootBoneLocation - FVector(0, 0, TraceLength),
       ECC_Visibility, Params);
   // ... same for RightHit ...
   ```

   Store `ImpactPoint`, `ImpactNormal`, and a `bIsValid` flag (from `bBlockingHit`) as
   `UPROPERTY` members the AnimGraph can read.

3. **Drive the IK foot bones from those hits** with a **Modify (Transform) Bone** node
   (or, inside a Control Rig graph, `RigUnit_SetTransform`) per leg, placed *before* the
   Leg IK node: set `ik_foot_l`'s translation to `LeftHit.ImpactPoint` (converted to the
   space the skeleton uses) and its rotation to align with `LeftHit.ImpactNormal` if you
   want the foot to match slope angle.

4. **Add the Leg IK node** after the state machine / locomotion blend, with one
   `FAnimLegIKDefinition` per leg: `IKFootBone = ik_foot_l`, `FKFootBone = foot_l`,
   `NumBonesInLimb = 2`. It reaches each real foot bone's FK chain toward its IK foot
   bone's current transform, preserving knee bend direction and correcting twist.

5. **Pelvis/root compensation.** There is no FBIK "Set Transform pelvis solver" without
   IK Rig, so compute this by hand: after both traces, take the smaller (more negative)
   of the two feet's ground-clearance deltas versus the reference pose, and lower the
   pelvis by that amount with a **Modify (Transform) Bone** node on the pelvis, placed
   before Leg IK so the legs still have room to reach both feet.

6. **Blend in/out.** Drive `Alpha` on the Leg IK node (or fade the pelvis offset and IK
   foot bone drive to 0) based on locomotion state — falling, jumping, or any state where
   the trace result shouldn't apply — so feet don't snap when leaving the ground.

For a single limb with no orientation correction needed (e.g. a hand reaching a fixed
weapon socket, not a multi-leg simultaneous solve), skip Leg IK and use **Two Bone IK**
directly with `EffectorLocation` fed from the socket/trace result and a fixed
`JointTargetLocation` pole vector.

---

## Performance tiers

From cheapest to most expensive:

1. **Two Bone IK** (single analytic solve, O(1)) — single limb, no orientation
   correction needed.
2. **Leg IK** (per-leg analytic/FABRIK hybrid via `FIKChain::ReachTarget`) — multi-leg
   foot placement with knee-twist correction.
3. **FABRIK / CCDIK** (iterative, cost scales with chain length × `MaxIterations`) —
   arbitrary-length chains, tails/tentacles/cables.
4. **A custom Control Rig graph** using `FRigUnit_FABRIKPerItem`/`CCDIKPerItem` or
   hand-written `FRigUnit`s — only when you need something none of the AnimGraph nodes
   above cover (e.g. full-body constraint solving), since there's no built-in FBIK.

Combine node-level `LODThreshold` (on `FAnimNode_ControlRig`) or simply gate these
nodes' `Alpha` by distance/LOD in the AnimGraph — the plain AnimGraph IK nodes above
don't have their own LOD threshold property, so LOD-gating has to be done via Alpha or a
state-machine transition.

---

## Source references (Vite 4.27.2)

All paths under `Engine/Source/Runtime/AnimGraphRuntime/Public/BoneControllers/`:
- `AnimNode_TwoBoneIK.h` — `FAnimNode_TwoBoneIK`.
- `AnimNode_Fabrik.h` — `FAnimNode_Fabrik`.
- `AnimNode_CCDIK.h` — `FAnimNode_CCDIK`.
- `AnimNode_SplineIK.h` — `FAnimNode_SplineIK`, `ESplineBoneAxis`.
- `AnimNode_LegIK.h` — `FAnimNode_LegIK`, `FAnimLegIKDefinition`, `FIKChain`.
- `AnimNode_HandIKRetargeting.h` — `FAnimNode_HandIKRetargeting`.
- `AnimNode_SkeletalControlBase.h` — shared base (`EvaluateSkeletalControl_AnyThread`,
  alpha handling) for all of the above.

Related Control Rig equivalents (inside a rig graph, not the AnimGraph):
- `Engine/Plugins/Experimental/ControlRig/Source/ControlRig/Private/Units/Highlevel/Hierarchy/RigUnit_TwoBoneIKSimple.h`
  — `FRigUnit_TwoBoneIKSimplePerItem`.
- `.../RigUnit_FABRIK.h` — `FRigUnit_FABRIKPerItem`.
- `.../RigUnit_CCDIK.h` — `FRigUnit_CCDIKPerItem`.

See [legacy-control-rig.md](legacy-control-rig.md) for those rig-unit equivalents in
depth.
