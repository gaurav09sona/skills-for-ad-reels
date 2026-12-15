---
name: ue-cine-perf-budgets
description: "MUST use when a cinematic render or playback is gated on written frame and millisecond budgets with a CCGS_CINE PERF line. Job proof: ue-cine-mrq-mrg; whole-frame capture: ue-frame-budget-gates. Needs a real RHI."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, tools-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Sequencer, Movie Render Pipeline and the other official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance analysis (written cinematic frame/time gates). Complements `ue-cine-mrq-mrg`, `ue-movie-render-graph` and `ue-frame-budget-gates`.

# Cinematic render and playback performance budgets

Whole-frame CSV/Insights capture stays in `ue-frame-budget-gates` and related profiling skills. Graph-modifier authoring stays in `ue-movie-render-graph`. The headless job launch stays in `ue-cine-mrq-mrg`. This skill is the budget gate: written `frames` and `budget_ms` compared to a measured `time_ms`.

Use official Movie Render Pipeline types already confirmed on both pins (`UMoviePipeline` or `UMovieGraphPipeline`) when the brief is a render, or official Level Sequence playback when the brief is in-game cutscene cost. Do not invent a `stat` token that is not sourced on this pin.

Renderer rules are the same as `ue-cine-mrq-mrg`: never `-nullrhi`; commandlets need `-AllowCommandletRendering`; use `-RenderOffScreen` on both pins. On 5.8.4 both pipeline Initialize functions abort when `FApp::CanEverRender()` is false. Plugin `AccumulationDOF` is 5.8-only — do not require it on 5.7.4, and if it is used on 5.8.4 the written `budget_ms` must include its sample cost.

The host must print:

`CCGS_CINE PERF pin=<5.7.4|5.8.4> frames=<int> time_ms=<float> budget_ms=<float>`

FAIL if the line is missing, if `frames` is 0, or if `time_ms` exceeds `budget_ms`.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UMoviePipeline`, `UMovieGraphPipeline`; `-AllowCommandletRendering`; `FApp::CanEverRender()` | available | available |
| Early `CanEverRender` abort in Movie Pipeline Initialize | not in those functions | available (5.8-only) |
| Plugin `AccumulationDOF` | absent | available (5.8-only) |

## Related skills

- `ue-cine-mrq-mrg`
- `ue-movie-render-graph`
- `ue-frame-budget-gates`

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a cinematic render or cutscene playback must be gated with `CCGS_CINE PERF` against a written `budget_ms`. Do NOT use it for: choosing MRQ versus MRG and launching the job (`ue-cine-mrq-mrg`); graph-config authoring (`ue-movie-render-graph`); whole-frame CSV gates (`ue-frame-budget-gates`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the written `budget_ms` and minimum `frames`, whether the load is a Movie Render job or in-game playback, and whether 5.8 Accumulation DOF is in scope.
3. Confirm official pipeline or player types on this pin. Do not require `AccumulationDOF` on 5.7.4. Do not invent unsourced stat commands.
4. Run the load on a real-RHI host (no `-nullrhi`; commandlets use `-AllowCommandletRendering`; `-RenderOffScreen` on both pins).
5. Capture `CCGS_CINE PERF` and compare `time_ms` to `budget_ms`. FAIL if `frames` is 0 or `time_ms` exceeds the cap.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on either pin; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_CINE PERF` line is missing or when a written FAIL threshold is crossed.
- NEVER pass `-nullrhi` on a cinematic perf pass.
- NEVER require `AccumulationDOF` on 5.7.4.
- NEVER invent a `stat` token that is not sourced on this pin.
- NEVER treat a graph-config review or a CSV capture as a substitute for the `CCGS_CINE PERF` line.

### 4. Definition of Done (evidence required)

- Required evidence: the written budgets, the official pipeline or player used, the launch command with RHI flags, and a `CCGS_CINE PERF pin=... frames=... time_ms=... budget_ms=...` line compared to the cap.
- FAIL if the line is missing, if `frames` is 0, if `time_ms` exceeds `budget_ms`, if `-nullrhi` was used, or if a 5.8-only feature was required on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Written `budget_ms` and frame floor existed before the run
- [ ] Host used a real RHI (no `-nullrhi`); commandlets used `-AllowCommandletRendering`
- [ ] Host used `-RenderOffScreen` (both pins)
- [ ] `AccumulationDOF` was not required on 5.7.4
- [ ] No unsourced stat command was treated as evidence
- [ ] `CCGS_CINE PERF` `time_ms` is under `budget_ms`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Movie Render Pipeline types and `-AllowCommandletRendering` are present. `AccumulationDOF` is absent. A live budgeted cinematic run was not executed in this staging pass. |
| 5.8.4 | The same pipeline types are present, plus the official `CanEverRender` early abort and optional `AccumulationDOF`. A live budgeted cinematic run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` yields no honest render-time number. Do not call Accumulation DOF.
- 5.8.4: Accumulation DOF time grows with samples — raise the written cap explicitly, or do not enable it.
- Both pins: this gate is not a substitute for `ue-frame-budget-gates` on the game thread, and not a substitute for choosing MRQ versus MRG.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- Movie Render Pipeline Initialize checks (5.8.4 `FApp::CanEverRender` abort), `LaunchEngineLoop.cpp` (`-AllowCommandletRendering`), plugin `AccumulationDOF` (5.8-only).
<!-- skill-contract:end -->
