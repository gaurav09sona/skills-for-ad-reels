---
name: ue-motion-design
description: "Motion Design toolset (plugin Avalanche; Production Ready in 5.7): Text3D rich text, Transition Logic default scene, Remote Control UX, Scene State, Data Link. MUST use when motion graphics are built with Motion Design (Avalanche) tools."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, technical-artist, art-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Owners:** ui-programmer, technical-artist, art-director
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Motion Design (Avalanche)

Motion Design is Epic's 2D/3D motion-graphics toolset (broadcast graphics, title cards); 5.7 hardened packaging, Text3D rich text and masking, Transition Logic, Remote Control, Scene State and Material Designer.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Production Ready. |
| UE 5.8.4 | Available (plugin present). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `Avalanche` | Motion Design | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Title sequences, trailers' graphics, stylized 3D menus.

## When not to use

Gameplay UI -> `/ue-umg-commonui`.

## Workflow

1. Enable Motion Design; use Text3D style sets for rich text sections.
2. Use *Create Transition Logic Default Scene* to generate In/Out/Layer Change sequences.
3. Remote Control: categories and String List controllers.

## Verify

- Package a test build containing the motion design level (packaging was hardened in 5.7).

## Gotchas

- Broadcast-oriented; check performance before using in-game.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - Motion Design](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#motiondesignproductionready)

## Related skills

- `ue-umg-commonui`
- `ue-sequencer-anim-tools`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when motion graphics are built with Motion Design (Avalanche) tools. Do NOT use it for: Gameplay UI -> `/ue-umg-commonui`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Enable Motion Design; use Text3D style sets for rich text sections.
3. Use *Create Transition Logic Default Scene* to generate In/Out/Layer Change sequences.
4. Remote Control: categories and String List controllers.
5. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER use Motion Design features without recording their status on the active pin.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a rendered Motion Design output (Movie Render Queue) and the asset list, labelled with pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Feature status per pin is recorded
- [ ] Output is rendered and reviewed
- [ ] Assets are reusable templates
- [ ] Package a test build containing the motion design level (packaging was hardened in 5.7).
- [ ] Broadcast-oriented; check performance before using in-game.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Production Ready. |
| 5.8.4 | Available (plugin present). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `Avalanche` (Motion Design): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#motiondesignproductionready
<!-- skill-contract:end -->
