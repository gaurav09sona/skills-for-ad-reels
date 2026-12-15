---
name: ue-audio-subtitles
description: "Subtitles And Closed Captions plugin (5.7 improvements; Beta 5.8): SoundBase-driven timing, multiple subtitles per asset, UEngine::bSubtitlesEnabled. MUST use when subtitles or closed captions are added or changed."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, audio-director, sound-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Owners:** ui-programmer, audio-director, sound-designer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Audio subtitles and closed captions

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Epic's subtitle plugin serves accessibility needs - dialogue, closed captions and voice chat.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin (Experimental per 5.8 notes) with SoundCue/MetaSound timing, duration enum, multiple subtitles per asset, global toggle. |
| UE 5.8.4 | Beta: nested MetaSound support, per-platform display overrides, Level Sequence preview without PIE, per-locale duration, new queue functions, Comment field. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `SubtitlesAndClosedCaptions` | Subtitles and Closed Captions | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Implementing subtitles/captions (accessibility requirement in `/ux-review`).

## When not to use

General UI text -> `/ue-umg-commonui`.

## Workflow

1. Enable the plugin; attach subtitle user data to sounds (one asset can hold multiple subtitles since 5.7).
2. Toggle globally with `UEngine::bSubtitlesEnabled`.
3. 5.8 code/BP: use `QueueSingleSubtitle` (replaces deprecated `QueueSubtitle`) and `QueueSubtitlesFromAsset`.
4. 5.8: per-platform display overrides; per-locale duration from localized sound waves.

## Verify

- Play every dialogue line with subtitles on in each shipped locale; captions for non-dialogue SFX per accessibility spec.

## Gotchas

- Do not call the deprecated `QueueSubtitle` in new 5.8 code; on 5.7.4 the new functions do not exist - branch by pin.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - Audio Subtitle Plugin](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#audiosubtitleplugin)
- [UE 5.8 release notes - Audio Subtitles (Beta)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#audiosubtitles(beta))

## Related skills

- `ue-cine-dialogue-subtitles` (dialogue text and audio on a Sequencer timeline)
- `ue-umg-commonui`
- `ue-audio-insights`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when subtitles or closed captions are added or changed. Do NOT use it for: General UI text -> `/ue-umg-commonui`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Enable the plugin; attach subtitle user data to sounds (one asset can hold multiple subtitles since 5.7).
3. Toggle globally with `UEngine::bSubtitlesEnabled`.
4. 5.8 code/BP: use `QueueSingleSubtitle` (replaces deprecated `QueueSubtitle`) and `QueueSubtitlesFromAsset`.
5. 5.8: per-platform display overrides; per-locale duration from localized sound waves.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER ship subtitles without timing and localisation checks.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets and a PIE capture showing the subtitle on screen at the cue time.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Subtitles are timed to the audio
- [ ] Speaker and sound captions follow accessibility rules
- [ ] Every line has a localisation key
- [ ] Play every dialogue line with subtitles on in each shipped locale; captions for non-dialogue SFX per accessibility spec.
- [ ] Do not call the deprecated `QueueSubtitle` in new 5.8 code; on 5.7.4 the new functions do not exist - branch by pin.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin (Experimental per 5.8 notes) with SoundCue/MetaSound timing, duration enum, multiple subtitles per asset, global toggle. |
| 5.8.4 | Beta: nested MetaSound support, per-platform display overrides, Level Sequence preview without PIE, per-locale duration, new queue functions, Comment field. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `SubtitlesAndClosedCaptions` (Subtitles and Closed Captions): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#audiosubtitleplugin
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#audiosubtitles(beta)
<!-- skill-contract:end -->
