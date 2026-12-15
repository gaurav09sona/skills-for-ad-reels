# Classic retargeting — deep reference

Deep dive for [../SKILL.md](../SKILL.md). Covers the Retarget Manager
(`EBoneTranslationRetargetingMode`, `AnimRetargetSources`) on `USkeleton`, and
`FAnimNode_HandIKRetargeting`. Grounded in Vite 4.27.2
(`Engine/Source/Runtime/Engine/Classes/Animation/Skeleton.h`,
`Engine/Source/Runtime/AnimGraphRuntime/Public/BoneControllers/AnimNode_HandIKRetargeting.h`).

There is no IK Rig/IK Retargeter in this engine version — retargeting between two
*different* skeleton assets with fuzzy chain-name matching does not exist. What does
exist is proportional retargeting **within one shared `USkeleton`**, for meshes rigged to
that skeleton with different bone-length proportions.

---

## The problem this solves

Two `USkeletalMesh` assets share one `USkeleton` (same bone names/hierarchy topology) but
have different limb lengths or a different reference pose (e.g. a child character and an
adult character using the same rig, or a mesh imported in a slightly different bind
pose). Playing the same `UAnimSequence` on both naively would either misplace root motion
translation or slide feet, because raw bone translations from the animation don't scale
with the target mesh's proportions.

## Per-bone translation retargeting mode

`EBoneTranslationRetargetingMode::Type` (`Skeleton.h`) is set per bone in the **Retarget
Manager** tab of the Skeleton editor, or at runtime via
`USkeleton::SetBoneTranslationRetargetingMode(BoneIndex, NewMode, bChildrenToo)`:

| Mode | Behavior |
|---|---|
| `Animation` | Use the translation baked into the animation data as-is (default for most bones) |
| `Skeleton` | Ignore animated translation; always use the skeleton's fixed reference-pose translation (typical for the root/pelvis bone chain that must not scale) |
| `AnimationScaled` | Use animated translation, but scale its length by the ratio between this mesh's and the skeleton's reference bone length |
| `AnimationRelative` | Use animated translation, but play back only the *difference* from the retarget pose, applied as an additive on top of the mesh's own reference pose |
| `OrientAndScale` | Apply delta orientation and scale from the reference pose (tightest fidelity option, most expensive) |

Read the current mode with `USkeleton::GetBoneTranslationRetargetingMode(BoneTreeIdx)`.
The now-deprecated `GetBoneTree()` (`UE_DEPRECATED(4.14, ...)`) used to expose the whole
`TArray<FBoneNode>` directly — use the getter/setter pair instead, per the deprecation
message in the header itself.

Typical setup for a humanoid: root and pelvis bones set to `Skeleton` or
`AnimationScaled` (so root motion doesn't warp), most other bones left at the default
`Animation`.

## Retarget sources — alternate reference poses

`USkeleton::AnimRetargetSources` (`TMap<FName, FReferencePose>`) stores named alternate
reference poses ("retarget sources") in addition to the skeleton's own reference pose.
This handles meshes whose bind pose genuinely differs (not just proportions) from the
skeleton's default:

- `GetRefLocalPoses(FName RetargetSource = NAME_None)` returns either the skeleton's
  default reference pose, or a named retarget source's pose if one is passed.
- `GetRetargetSourceForMesh(USkeletalMesh* InMesh)` (editor-only) looks up which named
  retarget source, if any, a given mesh asset is configured to use.
- `UpdateRetargetSource(FName InName)` (editor-only) rebuilds a named source's stored
  pose from the current mesh assignment.

Configure retarget sources per mesh in the mesh import settings / Skeleton editor; there
is no runtime API to register a brand-new named source at runtime, only to query/update
existing ones.

## What this does *not* do

- No cross-skeleton retargeting — both meshes must share the exact same `USkeleton`
  asset and bone-name hierarchy. There's no fuzzy chain matching between differently
  named/organized rigs.
- No goal-based IK contact preservation during retargeting (the IK Retargeter's "Speed
  Plant"/"Stride Warping" operations have no equivalent here).
- No T-pose/A-pose reconciliation workflow — retarget sources handle differing bind
  poses, but there's no dedicated "retarget pose" editing mode; you register a whole
  alternate reference pose per source mesh instead.

---

## FAnimNode_HandIKRetargeting — a narrow, hand-specific tool

`FAnimNode_HandIKRetargeting` (`AnimNode_HandIKRetargeting.h`) is unrelated to the
skeleton-level retargeting above — it's an AnimGraph skeletal control node that blends
**IK hand bones** toward **FK hand bones** so characters of different arm proportions can
share the same two-handed weapon/prop grip animation without a hand sliding off the grip
point:

- `RightHandFK` / `LeftHandFK` (`FBoneReference`) — the real, animated hand bones.
- `RightHandIK` / `LeftHandIK` — dedicated IK-only bones (same convention as a foot IK
  bone: not skinned, exist purely as a target reference).
- `IKBonesToMove` (`TArray<FBoneReference>`) — the bones (typically weapon/prop
  attachment bones parented to a hand) that get moved to follow the blended result.
- `HandFKWeight` — 0 favors the left hand's position, 1 favors the right hand's, 0.5
  blends evenly. Drive this from which hand is treated as the "anchor" hand for a given
  weapon animation.

Use this only for the specific problem of two-handed prop/weapon grip consistency across
differently-proportioned characters — it does not retarget a whole animation set, and it
has nothing to do with `USkeleton`'s Retarget Manager.

---

## Source references (Vite 4.27.2)

- `Engine/Source/Runtime/Engine/Classes/Animation/Skeleton.h` — `USkeleton`,
  `EBoneTranslationRetargetingMode`, `FBoneNode::TranslationRetargetingMode`,
  `AnimRetargetSources`, `FReferencePose`, `GetRefLocalPoses`,
  `GetRetargetSourceForMesh`, `GetBoneTranslationRetargetingMode`,
  `SetBoneTranslationRetargetingMode`, `UpdateRetargetSource`.
- `Engine/Source/Runtime/AnimGraphRuntime/Public/BoneControllers/AnimNode_HandIKRetargeting.h`
  — `FAnimNode_HandIKRetargeting`.

Official docs (describe the same underlying mechanism, though newer doc revisions may
lead with IK Retargeter content that doesn't apply to Vite):
- Skeletal Mesh Retargeting — <https://dev.epicgames.com/documentation/unreal-engine/skeletal-mesh-retargeting-in-unreal-engine>
