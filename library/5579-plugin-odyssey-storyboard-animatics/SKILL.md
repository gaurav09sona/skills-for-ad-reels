---
name: plugin-odyssey-storyboard-animatics
description: "Use when storyboards or animatics are made with Odyssey's Epos tools: board sequences, cinematic board and note tracks, single camera cut track, naming conventions, lighttable, PDF and image-sequence export for review."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [creative-director, narrative-director, producer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin Odyssey (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [Odyssey]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [narrative, art]
  content_kinds: [level, docs]
  engine_574: "plugin installed (4.6.57); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (5.0.58); workflow NOT ASSESSED until run"
  trigger_keywords: ["Odyssey", "storyboard", "animatic", "Epos", "board sequence", "PDF export", "note track"]
  stream: skille-wtyczek-20261117
---

> **Source:** own CCGS skill (`wlasny_PP`), stream "skills from plugins 5.7" (2026-11-17). Source plugin(s): `Odyssey`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Odysseyb3bb18e4ae3fV2`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Odyssey (Epos): storyboards and animatics in Sequencer with PDF and image export

Epos turns Sequencer into a storyboard tool: boards are sections, notes are tracks, and the result exports to PDF for review. Naming and export settings make boards traceable to shots.

## What the plugin contains (read-only analysis)

- `UBoardSequence`, `UMovieSceneCinematicBoardTrack`/`Section` (`SetBoardDisplayName`), `UMovieSceneNoteTrack`/`Section` (`SetNote`), `UMovieSceneSingleCameraCutTrack`; `UEposSequenceEditorBlueprintLibrary` (`CreateAnimation`, `CreateAnimationCut`, `ActivateLighttable`, `CloneSection`).
- Export: `UExportPDFSettings`, `ExportPDFBlueprintLibrary` (`GetNumberOfPanels`, `GetPanelDuration`, `GetPanelNotes`), `UExportImageSequenceSettings`, `UImportImageSequenceSettings`; naming: `UEposNamingConventionBlueprintLibrary`, `UNamingFormatterBoard`/`Shot`.
- Almost all modules are Editor type (Win64, Mac); runtime modules are `OdysseyCore`, `OdysseyAnimation`, `OdysseyLayerStack`, `OdysseyPalette`, `OdysseyRendering`, and the Epos sequence/track modules. Depends on Paper2D, StylusInput, MovieRenderPipeline, SequencerScripting, ControlRig and more.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Odyssey (Praxinos) 4.6.57 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Odysseyb3bb18e4ae3fV2/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Odyssey (Praxinos) 5.0.58 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Odysseyf3773c20b462V3/`. Header comparison with 5.7 (2026-11-17): the 5.8 copy drops the public `OdysseyPainterEditorRasterDrawingTool.h` header; everything else matches by name. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A cutscene or trailer is planned with boards before production.

## When not to use

final cinematics (`ue-cine-sequencer-authoring`), camera rigs (`ue-cine-camera-rigs`).

## Workflow

1. Set naming conventions for boards and shots first.
2. Draw boards and add notes per panel; keep timing in the board sequence.
3. Export a PDF and an image sequence for review; store with the date.
4. Hand over shot names and durations to the cinematic team.
5. Keep boards as reference, not as shipping content.

## Verify

- Review PDF and the shot list derived from it.

## Gotchas found in the plugin

- Renaming boards after review breaks references in notes.
- Board assets are editor-heavy and should not be cooked.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Odysseyb3bb18e4ae3fV2/` (read-only; never copied into the project)

## Related skills

- `ue-cine-sequencer-authoring`
- `ue-cine-camera-rigs`
- `ue-cpp-sequencer-cinematics`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when storyboards or animatics are made with Odyssey. Do NOT use it for: final cinematics (`ue-cine-sequencer-authoring`), camera rigs (`ue-cine-camera-rigs`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Set naming conventions for boards and shots first.
3. Draw boards and add notes per panel.
4. Export a PDF and an image sequence for review.
5. Hand over shot names and durations to the cinematic team.
6. Keep boards as reference, not as shipping content.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Odyssey (Praxinos) is installed for both pins (4.6.57 on 5.7.4, 5.0.58 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER cook storyboard assets into the game.
- NEVER rename shots after hand-over without updating the list.
- NEVER skip notes on panels with open questions.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: review PDF and shot list on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Naming
- [ ] Boards and notes
- [ ] PDF/image export
- [ ] Shot hand-over
- [ ] Not cooked

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Odyssey (Praxinos) 4.6.57 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Odysseyb3bb18e4ae3fV2/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Odyssey (Praxinos) 5.0.58 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Odysseyf3773c20b462V3/`. Header comparison with 5.7 (2026-11-17): the 5.8 copy drops the public `OdysseyPainterEditorRasterDrawingTool.h` header; everything else matches by name. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: same Epos API as 5.8 copy.
- 5.8.4: same Epos API as 5.7 copy.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) Odyssey tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
