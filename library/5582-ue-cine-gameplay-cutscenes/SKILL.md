---
name: ue-cine-gameplay-cutscenes
description: "MUST use when an in-game cutscene plays through ALevelSequenceActor / ULevelSequencePlayer with bindings and event tracks and must be proven with a CCGS_CINE CUT line. C++ API cookbook: ue-cpp-sequencer-cinematics. Bind before Play."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, unreal-specialist, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Sequencer, Movie Render Pipeline and the other official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Gameplay (official Level Sequence Actor playback, bindings and events). Complements `ue-cpp-sequencer-cinematics`.

# Gameplay cutscenes: Level Sequence Actor, bindings and events

`ue-cpp-sequencer-cinematics` is the C++ module and API cookbook (play, bind, events, Movie Render Graph snippets). This skill does not retell those Build.cs lists. It proves a gameplay cutscene on the active pin: a `ULevelSequence` played by `ALevelSequenceActor` / `ULevelSequencePlayer`, with official bindings and optional event tracks, emitting `CCGS_CINE CUT`.

Official types on both pins:

- `ULevelSequence`, `ALevelSequenceActor`, `ULevelSequencePlayer`, `CreateLevelSequencePlayer`
- Bindings: `SetBindingByTag` on `ALevelSequenceActor` (`LevelSequenceActor.cpp`)
- Events: `UMovieSceneEventTrack`, `UMovieSceneEventTriggerSection`

Set bindings before `Play()`. A missing actor reference after `CreateLevelSequencePlayer` can be garbage-collected — keep official references as the project already does for other actors; do not invent a new manager class.

On both pins use `-RenderOffScreen` (real RHI, off-screen), never `-nullrhi`.

The host must print:

`CCGS_CINE CUT pin=<5.7.4|5.8.4> actor=<name> bindings=<int> events=<int> played=<0|1>`

FAIL if the line is missing, if `played` is 0, or if `bindings` is 0 when the brief required a runtime binding.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `ULevelSequence`, `ALevelSequenceActor`, `ULevelSequencePlayer`, `CreateLevelSequencePlayer` | available | available |
| `SetBindingByTag` | available | available |
| `UMovieSceneEventTrack`, `UMovieSceneEventTriggerSection` | available | available |

## Related skills

- `ue-cpp-sequencer-cinematics`
- `ue-cine-sequencer-authoring`

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a gameplay cutscene must be played through `ALevelSequenceActor` / `ULevelSequencePlayer` and must emit `CCGS_CINE CUT`. Do NOT use it for: the C++ cookbook without a play proof (`ue-cpp-sequencer-cinematics`); sequence authoring of shots (`ue-cine-sequencer-authoring`); Movie Render jobs (`ue-cine-mrq-mrg`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the sequence, the `ALevelSequenceActor` or the `CreateLevelSequencePlayer` path, required binding tags, and whether event tracks must fire.
3. Confirm official types on this pin. Do not invent project manager class names as if they were engine types.
4. Apply `SetBindingByTag` (or the official binding API in scope) *before* play. Start the player and, if required, confirm `UMovieSceneEventTrack` / `UMovieSceneEventTriggerSection` activity.
5. Capture `CCGS_CINE CUT`. Use `-RenderOffScreen` on both pins. FAIL if `played` is 0 or required bindings are missing.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on either pin; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_CINE CUT` line is missing or when a written FAIL threshold is crossed.
- NEVER call play and then bind; official evaluation of frame 0 uses the binding already on the actor.
- NEVER treat a UBT compile of the C++ cookbook as this play proof.
- NEVER invent engine manager classes that were not found in the official trees.

### 4. Definition of Done (evidence required)

- Required evidence: the actor and sequence paths, binding tags, event-track types if used, the launch command, and a `CCGS_CINE CUT pin=... actor=... bindings=... events=... played=...` line.
- FAIL if the line is missing, if `played` is 0, if required `bindings` is 0, or if bindings were applied only after play without a re-run.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Playback used `ALevelSequenceActor` / `ULevelSequencePlayer`
- [ ] Bindings were set before play
- [ ] Event tracks used official `UMovieSceneEventTrack` types when required
- [ ] This is not only a compile of `ue-cpp-sequencer-cinematics`
- [ ] Host used `-RenderOffScreen` (both pins)
- [ ] `CCGS_CINE CUT` shows `played=1`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Level Sequence actor, player, `SetBindingByTag` and event-track types are present. A live cutscene play was not executed in this staging pass. |
| 5.8.4 | The same official playback and binding types are present. A live cutscene play was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can hide visual and camera cuts even if `played=1` is logged from a player callback — still do not use it; the proof host needs `-RenderOffScreen`.
- 5.8.4: do not require 5.8-only experimental Sequencer toolsets to play a cutscene.
- Both pins: this skill is the play proof. API lists and Build.cs modules stay in `ue-cpp-sequencer-cinematics`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/LevelSequence/` (`LevelSequenceActor.cpp` for `SetBindingByTag`), Level Sequence player types, MovieScene event track / trigger section headers.
<!-- skill-contract:end -->
