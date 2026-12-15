---
name: ue-movie-render-graph
description: "Movie Render Graph (Production Ready 5.8; plugin MovieRenderPipeline): graph configs, 5.7 MPC modifier, per-output burn-in, naming tokens, EXR metadata; 5.8 Light Modifier. MUST use when renders are produced with the Movie Render Graph."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, release-manager]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Owners:** technical-artist, release-manager
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Movie Render Graph / Movie Render Queue

Movie Render Graph is the graph-based configuration for Movie Render Queue renders (trailers, marketing, cinematics). In 5.8 graph configs support all major legacy preset features; future features are graph-only.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Movie Render Graph available (MPC Modifier, burn-in per output, naming control, EXR metadata per layer). |
| UE 5.8.4 | Production Ready; new features are graph-only; Light Modifier, Accumulation DOF, basic-config Queue window. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `MovieRenderPipeline` | Movie Render Queue | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `AccumulationDOF` | Accumulation Depth of Field | 5.8.4 | 5.8.4: not set |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Trailer/cinematic renders, multi-layer outputs for compositing.

## When not to use

Real-time captures for QA - use automation/Insights.

## Workflow

1. Enable Movie Render Queue; build a graph config (prefer graphs over legacy presets).
2. 5.7: MPC Modifier per render layer; burn-in per output type; naming tokens incl. `{renderer_name}`/`{renderer_sub_name}`; EXR metadata per layer.
3. 5.8: Light Modifier per layer (Light Actor Type Condition on Collection); Accumulation DOF (render time grows linearly with samples); new Queue window basic config savable as a graph.
4. Render outputs are generated assets - store outside Content/ and log provenance.

## Verify

- Render a 2-second test; check EXR layers/metadata in the comp tool; audio submix if needed (5.8).

## Gotchas

- Accumulation DOF is costly per sample.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - Movie Render Graph](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#materialparametercollectionmodifier)
- [UE 5.8 release notes - Movie Render Graph](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#movierendergraph(productionready))

## Related skills

- `ue-cine-mrq-mrg` (MRQ versus MRG choice and the headless render proof)
- `ue-cine-perf-budgets`
- `ue-sequencer-anim-tools`
- `ue-composure`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when renders are produced with the Movie Render Graph. Do NOT use it for: Real-time captures for QA - use automation/Insights.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Enable Movie Render Queue; build a graph config (prefer graphs over legacy presets).
3. 5.7: MPC Modifier per render layer; burn-in per output type; naming tokens incl. `{renderer_name}`/`{renderer_sub_name}`; EXR metadata per layer.
4. 5.8: Light Modifier per layer (Light Actor Type Condition on Collection); Accumulation DOF (render time grows linearly with samples); new Queue ...
5. Render outputs are generated assets - store outside Content/ and log provenance.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER deliver renders without recording the graph and settings used.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the Movie Render Graph output frames and the render log with exit code 0.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Output format and colour space are defined
- [ ] Render passes are documented
- [ ] Settings are reproducible
- [ ] Render a 2-second test; check EXR layers/metadata in the comp tool; audio submix if needed (5.8).
- [ ] Accumulation DOF is costly per sample.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Movie Render Graph available (MPC Modifier, burn-in per output, naming control, EXR metadata per layer). |
| 5.8.4 | Production Ready; new features are graph-only; Light Modifier, Accumulation DOF, basic-config Queue window. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `MovieRenderPipeline` (Movie Render Queue): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `AccumulationDOF` (Accumulation Depth of Field): present in 5.8.4; EnabledByDefault 5.8.4: not set - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#materialparametercollectionmodifier
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#movierendergraph(productionready)
<!-- skill-contract:end -->
