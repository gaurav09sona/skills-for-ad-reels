---
name: ue-cine-template-sequences
description: "MUST use when a Template Sequence or Camera Animation Sequence (UTemplateSequence, UCameraAnimationSequence) is authored or played with a CCGS_CINE TPL line. TemplateSequence is beta and off by default on both pins."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [systems-designer, unreal-specialist, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Sequencer, Movie Render Pipeline and the other official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Systems / cinematic (official template and camera-animation sequences). Complements `ue-cine-sequencer-authoring` and `ue-cine-camera-rigs`.

# Template Sequences and Camera Animation Sequences

A Level Sequence with shots is `ue-cine-sequencer-authoring`. A cine camera actor is `ue-cine-camera-rigs`. This skill is the official template-sequence plugin and the camera-animation sequence type that lives with it.

The official plugin is `TemplateSequence` (`Engine/Plugins/MovieScene/TemplateSequence/TemplateSequence.uplugin`): beta and `EnabledByDefault` false on both 5.7.4 and 5.8.4. Enable it only after sign-off, a lock, and "May I write this to [path]?".

Official types on both pins:

- `UTemplateSequence`, `ATemplateSequenceActor`, `UTemplateSequencePlayer`
- `UCameraAnimationSequence`, `UCameraAnimationSequencePlayer`

On both pins use `-RenderOffScreen` (real RHI, off-screen), never `-nullrhi`.

The host must print:

`CCGS_CINE TPL pin=<5.7.4|5.8.4> kind=<template|cameraanim> played=<0|1>`

FAIL if the line is missing, if the plugin was not enabled, if `kind` is not one of those two values, or if `played` is 0 when play was required.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `TemplateSequence` (beta, `EnabledByDefault` false) | available | available |
| `UTemplateSequence`, `ATemplateSequenceActor`, `UTemplateSequencePlayer` | available | available |
| `UCameraAnimationSequence`, `UCameraAnimationSequencePlayer` | available | available |

## Related skills

- `ue-cine-sequencer-authoring`
- `ue-cine-camera-rigs`

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a Template Sequence or Camera Animation Sequence must be authored or played and must emit `CCGS_CINE TPL`. Do NOT use it for: ordinary Level Sequence shots (`ue-cine-sequencer-authoring`); cine camera placement (`ue-cine-camera-rigs`); gameplay cutscene playback of a `ULevelSequence` (`ue-cine-gameplay-cutscenes`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: whether the asset is a template or a camera-animation sequence, the actor or player to use, and whether play must be proven.
3. Confirm plugin `TemplateSequence` on this pin (beta, not default). Enable it only after sign-off and a lock.
4. Use `UTemplateSequence` / `ATemplateSequenceActor` / `UTemplateSequencePlayer`, or `UCameraAnimationSequence` / `UCameraAnimationSequencePlayer`. Do not treat a regular `ULevelSequence` as this proof.
5. Capture `CCGS_CINE TPL`. Use `-RenderOffScreen` on both pins. FAIL if `kind` is wrong or `played` is 0 when required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on either pin; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_CINE TPL` line is missing or when a written FAIL threshold is crossed.
- NEVER treat a regular `ULevelSequence` as a Template Sequence proof.
- NEVER enable this beta plugin without sign-off.
- NEVER invent a camera-animation type outside `UCameraAnimationSequence` / `UCameraAnimationSequencePlayer`.

### 4. Definition of Done (evidence required)

- Required evidence: plugin enable state (beta noted), the official asset and player types, the launch command, and a `CCGS_CINE TPL pin=... kind=... played=...` line.
- FAIL if the line is missing, if the plugin was not enabled, if `kind` is not `template` or `cameraanim`, or if `played` is 0 when required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin `TemplateSequence` is enabled after beta sign-off
- [ ] Kind is `template` or `cameraanim` with official types
- [ ] This is not a regular Level Sequence shot pass
- [ ] Host used `-RenderOffScreen` (both pins)
- [ ] `CCGS_CINE TPL` matches the written kind and play expectation

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `TemplateSequence` is present (beta, off by default). Template and camera-animation types were found. A live play was not executed in this staging pass. |
| 5.8.4 | The same beta plugin and types are present. A live play was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: playing a Level Sequence with a cine camera is not this proof.
- 5.8.4: do not require 5.8-only experimental Sequencer mixers to accept a template sequence.
- Both pins: the plugin is beta — shipping it needs an explicit project decision.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/MovieScene/TemplateSequence/TemplateSequence.uplugin` and TemplateSequence runtime/editor sources for the listed types.
<!-- skill-contract:end -->
