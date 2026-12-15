---
name: lego-rig-mcp
description: "Use this skill for LEGO minifigure rigging and ANIMATION through the lego-rig MCP server: spawning/coloring/face-printing MecaFig characters, applying animation presets (walk, sit, wave, nod), facial expressions, camera framing, and rendering previews. Also for the photo-to-animated-LEGO-character pipeline. Triggers on: 'animate LEGO', 'walk cycle', 'minifig animation', 'lego rig', 'LegoRigMCP', 'make my character walk/wave/sit', 'render lego preview'."
---

# LegoRigMCP — AI LEGO Animation Copilot

A bounded, validated MCP facade over the official Blender Lab MCP (port 9876).
Server: `~/.claude/skills/lego-rig-mcp/server/server.py` (registered as MCP `lego-rig`, user scope).
Companion knowledge: the living **blender** skill (MecaFig bone reference, UV maps, scene building).

## Prerequisites

- Blender 5.1+ open with Blender Lab MCP addon running on port 9876
- MecaFig addon enabled (primary rig backend)
- EpicFigRig addon installed at `...\5.1\scripts\addons\epicfigrig` (secondary backend; enable via `enable_addon`)
- MecaFace: **paid addon** (mecabricks.com shop — GitHub copy was DMCA'd 2024). Until installed,
  facial animation automatically uses the print-swap backend. Check with `inspect_addons` → `face_backend`.
- System ffmpeg on PATH (Blender 5.1 has NO built-in video output; render_preview stitches PNG→mp4)

## Tool surface (21 tools)

| Group | Tools |
|---|---|
| Introspection | `inspect_scene`, `inspect_addons`, `enable_addon`, `list_minifigs`, `list_rig_bones`, `verify_bone_axis`, `validate_scene` |
| Character | `spawn_minifig`, `list_character_library`, `import_minifig_from_file` (.zmbx path or library name), `list_color_ids`, `set_part_colors`, `apply_face_print`, `apply_torso_print` |
| Face | `set_facial_expression` (neutral/smile/frown/angry/surprised/wink/asleep) |
| Rigging | `auto_rig_epicfigrig` (appends FinishedRig via `bpy.ops.auto.rig`) |
| Animation | `list_animation_presets`, `apply_animation_preset`, `pose_minifig`, `clear_animation` |
| Camera/Render | `frame_character`, `render_preview` |

Animation presets: `walk_in_place`, `walk_path` (auto-rotates to face travel direction),
`sit_down`, `head_nod`, `head_shake`, `wave_hand`, `idle_breathing`, `celebrate`.

## Standard workflow

1. `validate_scene` → fix errors/warnings it reports
2. `spawn_minifig` — no file needed, MecaFig ships the base rigged figure
   (or `import_minifig_from_file` with a library name / .zmbx path for custom characters;
   drop saved characters in `assets/characters/`)
3. `set_part_colors` + `set_facial_expression` (or `apply_face_print` with a generated texture)
4. `apply_animation_preset` — chain with `clear_existing=False` to layer (e.g. walk_path then sit_down at a later start_frame)
5. `frame_character` → `render_preview`

## Photo → animated LEGO character pipeline

1. **Analyze reference photo** with vision (Claude or `mcp__openrouter__analyze_image`):
   skin tone, hair, clothing colors, expression. Map skin to color IDs via `list_color_ids` → `skin_tones`.
2. **Generate prints** with `mcp__openrouter__generate_image`
   (model `google/gemini-3.1-flash-image-preview`, see blender skill for prompts):
   face print (1:1, transparent bg) + torso print (973UV front island: y 600–980 of 1024px).
3. `spawn_minifig` → `set_part_colors` (skin on Head/Hand.L/Hand.R, top on Body/Arm.*, bottom on Hip/Leg.*)
4. `apply_face_print` + `apply_torso_print` (Mix Shader bypass — handles the 5.1 head Decoration bug)
5. Animate + render as above.

## Hard-won gotchas (verified during build, 2026-06-09)

- **Workbench renders ignore shader nodes** — face/torso prints are INVISIBLE in
  `render_preview(engine="WORKBENCH")`. Use `engine="EEVEE"` when prints must show.
- **Blender 5.1 removed FFMPEG video output** entirely (enum has image formats only).
  `render_preview` renders a PNG sequence and stitches with system ffmpeg.
- **`DEF_*` objects are material-less helpers** — part lookups must target `MecaFig_N_<Part>`
  meshes (the tools already do this).
- **FK bone Y rotation is a twist along the bone axis** — the bone's own tail never moves;
  the rig's constraints turn the twist into limb swing. `verify_bone_axis` therefore probes
  the world-space bbox center of the matching part MESH, and mutes any action during the
  probe (fcurves override manual pose edits).
- **Animated bones snap back**: while an action is assigned, manual pose changes are
  overridden on depsgraph eval. Clear or mute the action before hand-posing.
- EpicFigRig (bl_info 2.83) **enables fine on 5.1** — only a benign `SMEAR_SLIDER` panel-name warning.
- EpicFigRig does NOT rig arbitrary meshes: `auto.rig` appends its own prebuilt FinishedRig;
  fit imported parts with its snap operators (`snap_head.add`, `snap_left.add`, `snap_right.add`).

## Future (v2)

- Lip sync: viseme face prints swapped on phoneme timing (no MecaFace needed), or
  archfan7411/blender_lipsync once MecaFace is purchased.
- NLA `chain_animations` tool; Rigify MetaRig path; one-shot `full_pipeline` macro.
