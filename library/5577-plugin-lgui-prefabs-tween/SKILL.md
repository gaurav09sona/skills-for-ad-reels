---
name: plugin-lgui-prefabs-tween
description: "Use when LGUI UI is assembled from prefabs and animated with LTween: prefab Awake/EditorAwake interface, prefab sequence components, LTweener ease/loop/delay, pause and time-dilation flags, and cleaning up tweens."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, technical-artist, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin LGUI (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [LGUI]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [ui/ux, programming]
  content_kinds: [blueprint]
  engine_574: "plugin installed (3.4.24); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (3.4.25); workflow NOT ASSESSED until run"
  trigger_keywords: ["LGUI prefab", "LTween", "tweener", "prefab sequence", "UI animation", "KillAllTweens"]
  stream: skille-wtyczek-20261117
---

> **Source:** own CCGS skill (`wlasny_PP`), stream "skills from plugins 5.7" (2026-11-17). Source plugin(s): `LGUI`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LGUI3DUI740fa10bd9f6V7`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# LGUI: prefab workflow, prefab sequences and LTween animation

LGUI prefabs are reusable actor hierarchies; LTween animates them. Leaked tweens and pause-insensitive animation are the usual bugs.

## What the plugin contains (read-only analysis)

- `ILGUIPrefabInterface` (`Awake`, `EditorAwake`), `ULGUIPrefabManager`, `ULGUIPrefabSequenceComponent` (`SetSequenceByDisplayName`, `GetSequencePlayer`).
- `ULTweener`: `SetEase`, `SetDelay`, `SetLoop*`, `SetAffectByGamePause`, `SetAffectByTimeDilation`, `Pause`/`Resume`/`Kill`/`ForceComplete`; `ULTweenManager`: `KillAllTweens`, `ManualTick`.
- Modules `LGUI`, `LGUIEditor`, `LGUIComponentVisualizer`, `LGUIK2Nodes`, `LTween` (runtime on Win64, Mac, Linux, iOS, Android). LGUI is a separate UI system from UMG with its own canvas, batching and event system.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | LGUI 3.4.24 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LGUI3DUI740fa10bd9f6V7/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | LGUI 3.4.25 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/LGUI3DUI1e96f9daaf2aV8/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Reusable LGUI panels and their animations are built.

## When not to use

UMG animations (`ue-umg-commonui`), Sequencer cinematics (`ue-cpp-sequencer-cinematics`).

## Workflow

1. Build panels as prefabs; initialise in `Awake`, not in constructors.
2. Use prefab sequences for authored animation and LTween for code-driven motion.
3. Decide per tween whether it ignores game pause and time dilation (menus usually do).
4. Kill tweens when their target is destroyed; check for leaks with a stress test.
5. Profile tween counts on the busiest screen.

## Verify

- Stress-test log showing no leaked tweens and pause behaviour.

## Gotchas found in the plugin

- Tweens on destroyed actors log errors or crash.
- Pause menu animations freeze if they follow game pause.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LGUI3DUI740fa10bd9f6V7/` (read-only; never copied into the project)

## Related skills

- `plugin-lgui-canvas-3d-ui`
- `ue-umg-commonui`
- `ue-ui-perf-budgets`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when LGUI prefabs or tweens are used. Do NOT use it for: UMG animations (`ue-umg-commonui`), Sequencer cinematics (`ue-cpp-sequencer-cinematics`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Build panels as prefabs.
3. Use prefab sequences for authored animation and LTween for code-driven motion.
4. Decide per tween whether it ignores game pause and time dilation (menus usually do).
5. Kill tweens when their target is destroyed.
6. Profile tween counts on the busiest screen.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); LGUI is installed for both pins (3.4.24 on 5.7.4, 3.4.25 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER leave tweens running on destroyed objects.
- NEVER edit prefab instances so they drift from the prefab without intent.
- NEVER animate layout every frame without profiling.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: stress-test log on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Prefabs
- [ ] Sequence vs tween
- [ ] Pause flags
- [ ] Cleanup
- [ ] Profile

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | LGUI 3.4.24 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LGUI3DUI740fa10bd9f6V7/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | LGUI 3.4.25 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/LGUI3DUI1e96f9daaf2aV8/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: same API as 5.8 copy.
- 5.8.4: same API as 5.7 copy.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) LGUI tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
