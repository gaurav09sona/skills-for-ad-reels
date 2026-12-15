---
name: plugin-odyssey-2d-animation-flipbooks
description: "Use when 2D frame animation is drawn with Odyssey: animation layer stacks and cells, timeline tracks, export via ExportAsFlipbook/ExportAsImageSequence/ExportAsTextureSequence, import of image sequences, frame-rate rules."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [art-director, technical-artist, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin Odyssey (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [Odyssey]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [animation, art]
  content_kinds: [animation, texture]
  engine_574: "plugin installed (4.6.57); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (5.0.58); workflow NOT ASSESSED until run"
  trigger_keywords: ["Odyssey", "2D animation", "flipbook", "onion skin", "image sequence", "pegs"]
  stream: skille-wtyczek-20261117
---

> **Source:** own CCGS skill (`wlasny_PP`), stream "skills from plugins 5.7" (2026-11-17). Source plugin(s): `Odyssey`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Odysseyb3bb18e4ae3fV2`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Odyssey: frame-by-frame 2D animation and export to flipbooks or image sequences

Odyssey can draw frame-by-frame animation and export it as Paper2D flipbooks or image sequences. Frame rate, canvas size and export target have to match the game's 2D pipeline.

## What the plugin contains (read-only analysis)

- `UOdysseyAnimationLayerStack`, `UOdysseyAnimationCell`, `UOdysseyAnimationCellImageRaster`/`Vector`, `UOdysseyAnimationTimelineTrack`, `UOdysseyAnimationPlayer`, `UOdysseyFlipbook`.
- `OdysseyPainterEditorAnimationFunctionLibrary`: `ExportAsFlipbook`, `ExportAsImageSequence`, `ExportAsTextureSequence`, `ExportFrameAsImage`, `ExportFrameAsTexture`, image-sequence import.
- Almost all modules are Editor type (Win64, Mac); runtime modules are `OdysseyCore`, `OdysseyAnimation`, `OdysseyLayerStack`, `OdysseyPalette`, `OdysseyRendering`, and the Epos sequence/track modules. Depends on Paper2D, StylusInput, MovieRenderPipeline, SequencerScripting, ControlRig and more.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Odyssey (Praxinos) 4.6.57 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Odysseyb3bb18e4ae3fV2/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Odyssey (Praxinos) 5.0.58 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Odysseyf3773c20b462V3/`. Header comparison with 5.7 (2026-11-17): the 5.8 copy drops the public `OdysseyPainterEditorRasterDrawingTool.h` header; everything else matches by name. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Sprites or effects are animated frame by frame in the editor.

## When not to use

PaperZD state machines (`plugin-paperzd-anim-blueprints`), painting (`plugin-odyssey-painting-brushes`).

## Workflow

1. Fix the frame rate and canvas size to the game's sprite spec before drawing.
2. Draw in cells on animation layers; keep one source per animation.
3. Export to flipbooks for Paper2D/PaperZD or to image sequences for VFX.
4. Check pivot and frame count after export.
5. Re-export from the source instead of editing exported frames.

## Verify

- Export record (fps, frames, target) and a playback capture in game.

## Gotchas found in the plugin

- Exported flipbooks inherit sprite settings; pixel art needs nearest filtering.
- Frame rates mismatching PaperZD sequences cause timing drift.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Odysseyb3bb18e4ae3fV2/` (read-only; never copied into the project)

## Related skills

- `plugin-paperzd-anim-blueprints`
- `plugin-odyssey-painting-brushes`
- `ue-niagara-sequenced-effects`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Odyssey 2D animation is exported. Do NOT use it for: PaperZD state machines (`plugin-paperzd-anim-blueprints`), painting (`plugin-odyssey-painting-brushes`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Fix the frame rate and canvas size to the game's sprite spec before drawing.
3. Draw in cells on animation layers.
4. Export to flipbooks for Paper2D/PaperZD or to image sequences for VFX.
5. Check pivot and frame count after export.
6. Re-export from the source instead of editing exported frames.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Odyssey (Praxinos) is installed for both pins (4.6.57 on 5.7.4, 5.0.58 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER edit exported frames by hand.
- NEVER change frame rate after export without re-exporting.
- NEVER mix filtering settings within one character.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: export record and capture on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] fps fixed
- [ ] Cell sources
- [ ] Export target
- [ ] Pivot/frames
- [ ] Re-export rule

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Odyssey (Praxinos) 4.6.57 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Odysseyb3bb18e4ae3fV2/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Odyssey (Praxinos) 5.0.58 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Odysseyf3773c20b462V3/`. Header comparison with 5.7 (2026-11-17): the 5.8 copy drops the public `OdysseyPainterEditorRasterDrawingTool.h` header; everything else matches by name. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: same export functions as 5.8 copy.
- 5.8.4: same export functions as 5.7 copy.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) Odyssey tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
