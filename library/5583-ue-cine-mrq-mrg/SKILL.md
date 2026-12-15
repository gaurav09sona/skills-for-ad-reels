---
name: ue-cine-mrq-mrg
description: "MUST use when a batch cinematic render chooses Movie Render Queue or Movie Render Graph and emits a CCGS_CINE RENDER line. Needs a real RHI (-RenderOffScreen, never -nullrhi). Graph features: ue-movie-render-graph. AccumulationDOF is 5.8-only."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, qa-lead, release-manager]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Sequencer, Movie Render Pipeline and the other official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools / QA (official MRQ vs MRG choice and a headless frame proof). Complements `ue-movie-render-graph` and `ue-cpp-sequencer-cinematics`.

# Movie Render Queue vs Movie Render Graph (headless render)

`ue-movie-render-graph` describes graph-config features (modifiers, burn-in, naming tokens) and prefers graphs for new work. This skill is the job proof: pick the official path, launch a host that can actually render, and emit frame/time evidence.

Both paths live in plugin `MovieRenderPipeline` (`Engine/Plugins/MovieScene/MovieRenderPipeline/MovieRenderPipeline.uplugin`): `EnabledByDefault` false, not marked beta, on both pins. Enable it only after sign-off, a lock, and "May I write this to [path]?".

- Legacy / preset queue: `UMoviePipeline` executing a `UMoviePipelinePrimaryConfig` via `UMoviePipelineQueue`, `UMoviePipelineExecutorJob`, and `UMoviePipelineQueueEngineSubsystem`. Official executors on both pins include `UMoviePipelineInProcessExecutor`, `UMoviePipelineNewProcessExecutor` and `UMoviePipelinePIEExecutor`.
- Graph: `UMovieGraphConfig` of `UMovieGraphNode` subclasses (`UMovieGraphSettingNode`, `UMovieGraphRenderPassNode`) executed by `UMovieGraphPipeline`.

The official new-process argument built in `MoviePipelineNewProcessExecutor.cpp` on both pins is `-MoviePipelineConfig="<path>"`.

Renderer rule (cite this, do not guess):

- `FApp::CanEverRender()` is false with `-nullrhi` on both pins (`Core/Public/Misc/App.h`).
- On 5.8.4, both `UMoviePipeline::Initialize` and `UMovieGraphPipeline::Initialize` abort when `FApp::CanEverRender()` is false, with an official comment that `-nullrhi` or a commandlet without rendering allowed cannot create render targets. That early abort text is 5.8-only; on 5.7.4 still never pass `-nullrhi`.
- Commandlets need `-AllowCommandletRendering` (`LaunchEngineLoop.cpp`, both pins).
- On both pins use `-RenderOffScreen` (off-screen with a real RHI), never `-nullrhi`; 5.8.4 aborts the job itself under `-nullrhi`, 5.7.4 has no such guard and fails later.

Plugin `AccumulationDOF` is present only on 5.8.4 (`Engine/Plugins/VirtualProduction/AccumulationDOF/`). It is forbidden as a required feature on 5.7.4.

The host must print:

`CCGS_CINE RENDER pin=<5.7.4|5.8.4> kind=<mrq|mrg> frames=<int> time_ms=<float>`

FAIL if the line is missing, if `frames` is 0, if `time_ms` exceeds the written cap, or if the host had no renderer (`-nullrhi` or a commandlet without `-AllowCommandletRendering`).

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `MovieRenderPipeline` (`EnabledByDefault` false) | available | available |
| `UMoviePipeline`, `UMoviePipelinePrimaryConfig`, `UMoviePipelineQueue`, `-MoviePipelineConfig` | available | available |
| `UMovieGraphConfig`, `UMovieGraphPipeline` | available | available |
| Early `FApp::CanEverRender()` abort in `MoviePipeline.cpp` / `MovieGraphPipeline.cpp` | not in those Initialize functions | available (5.8-only early abort) |
| Plugin `AccumulationDOF` | absent | available (5.8-only) |

## Related skills

- `ue-movie-render-graph`
- `ue-cpp-sequencer-cinematics`
- `ue-headless-tests`
- `ue-cine-perf-budgets`

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a headless or batch cinematic render must choose Movie Render Queue versus Movie Render Graph and must emit `CCGS_CINE RENDER`. Do NOT use it for: graph-modifier/token authoring only (`ue-movie-render-graph`); C++ subsystem snippets without a frame proof (`ue-cpp-sequencer-cinematics`); requiring `AccumulationDOF` on 5.7.4; passing `-nullrhi`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the sequence or queue, the path kind (`mrq` preset config vs `mrg` graph), the written frame count and `time_ms` cap, and whether the host is an editor or a commandlet.
3. Confirm plugin `MovieRenderPipeline` on this pin and enable it after sign-off and a lock. On 5.7.4 do not require `AccumulationDOF` or other 5.8-only graph features.
4. Build the host command with a real RHI: never `-nullrhi`; use `-RenderOffScreen` on both pins; commandlets include `-AllowCommandletRendering`. Use the official `-MoviePipelineConfig` token when launching a new-process job.
5. Capture `CCGS_CINE RENDER` and compare `frames` and `time_ms` to the written thresholds. FAIL if `frames` is 0 or `time_ms` exceeds the cap.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on either pin; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_CINE RENDER` line is missing or when a written FAIL threshold is crossed.
- NEVER pass `-nullrhi`. Official comments on 5.8.4 abort both `UMoviePipeline` and `UMovieGraphPipeline` when `FApp::CanEverRender()` is false; 5.7.4 still forbids `-nullrhi`.
- NEVER omit `-AllowCommandletRendering` when the host is a commandlet.
- NEVER require plugin `AccumulationDOF` or other 5.8-only render features on 5.7.4.
- NEVER report PASS on a missing `CCGS_CINE RENDER` line or zero frames.

### 4. Definition of Done (evidence required)

- Required evidence: plugin enable state, the path kind (`mrq` or `mrg`), the launch command (RHI flags visible), output paths, and a `CCGS_CINE RENDER pin=... kind=... frames=... time_ms=...` line compared to written thresholds.
- FAIL if the line is missing, if `frames` is 0, if `time_ms` exceeds the cap, if `-nullrhi` was used, if a commandlet lacked `-AllowCommandletRendering`, or if a 5.8-only feature was required on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin `MovieRenderPipeline` is enabled
- [ ] Kind is `mrq` (`UMoviePipeline` / primary config) or `mrg` (`UMovieGraphConfig`)
- [ ] Host used a real RHI (no `-nullrhi`); commandlets used `-AllowCommandletRendering`
- [ ] Host used `-RenderOffScreen` (both pins)
- [ ] `AccumulationDOF` was not required on 5.7.4
- [ ] `CCGS_CINE RENDER` `frames` and `time_ms` meet the written cap

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `MovieRenderPipeline`, MRQ and MRG types, and `-MoviePipelineConfig` are present. The 5.8 `CanEverRender` early abort is not in these Initialize functions. `AccumulationDOF` is absent. A live render was not executed in this staging pass. |
| 5.8.4 | The same plugin and types are present, plus an official early abort when `FApp::CanEverRender()` is false. `AccumulationDOF` exists on this pin only. A live render was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` is still forbidden even without the 5.8 early-abort lines. Use `-RenderOffScreen`. Do not require Accumulation DOF.
- 5.8.4: both pipeline classes abort at Initialize without a renderer. A commandlet still needs `-AllowCommandletRendering`.
- Both pins: `ue-movie-render-graph` covers graph modifiers; this skill is the frame/time proof and the MRQ-versus-MRG choice.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `MovieRenderPipeline.uplugin`; `MoviePipeline.cpp` / `MovieGraphPipeline.cpp` (5.8.4 `CanEverRender` abort); `MoviePipelineNewProcessExecutor.cpp` (`-MoviePipelineConfig`); `LaunchEngineLoop.cpp` (`-AllowCommandletRendering`); `App.h`.
<!-- skill-contract:end -->
