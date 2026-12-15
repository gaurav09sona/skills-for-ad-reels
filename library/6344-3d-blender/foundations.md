# 3D Foundations — Cross-Cutting Cheat Sheet

Shared knowledge base for the 3D/Blender skill suite. Every discipline skill (`3d-character`, `3d-hard-surface`, `3d-environment`, `3d-material`, `3d-lighting-render`, `3d-automation`, `3d-design-brief`, `3d-web-assets`) treats this file as load-bearing context.

Full theory lives in `~/.claude/3d-modeling/3d_foundational_theory.agent.final.md`. This file is the actionable distillation: rules, checklists, color-space tables, failure modes, naming conventions, and the routing dependency order.

---

## 1. The Four Universal Rules (apply to every mesh)

| # | Rule | One-line | Violation symptom |
|---|---|---|---|
| 1 | **Quad-first topology** | Use quads for deformable meshes. Minimize triangles. N-gons only on flat, non-deforming, non-subdivided faces. | Pinching at subdivision; unpredictable joint deformation; edge-loop selection breaks. |
| 2 | **Real-world scale + applied transforms** | Model at 1 unit = 1 meter. Apply transforms (`Ctrl+A`) before any precision operation. | Sheared geometry; broken physics; flipped normals; engine import errors. |
| 3 | **Non-destructive: prefer modifiers** | Keep Subdivision Surface, Bevel, Mirror, etc. live in the stack. Apply only at export. Stack order: Mirror → Bevel → Subsurf → Weighted Normal. Multires must be first. | Locked-in density; impossible to iterate. |
| 4 | **Move poles to low-deformation, low-curvature zones** | E-poles (3) and N-poles (5) only. No 6+ poles. Place poles on flat or rarely-deforming areas. | Dents in reflections; shading breaks; "black holes" on curved surfaces. |

These four are mutually reinforcing — violating one usually surfaces as a downstream failure of another.

---

## 2. Seven-Step Pre-Action Checklist

Run this **before any operation that modifies geometry, topology, materials, rigging, or scene structure.** A "no" answer must be resolved before proceeding.

1. **Real-world scale, transforms applied?** N-panel shows Scale 1,1,1; Rotation 0,0,0 (or intended).
2. **Mesh passes solid/manifold validation?** 3D Print Toolbox > Solid Check, or Select > Select Non Manifold returns empty.
3. **Correct mode for this operation?** Check `bpy.context.mode`; use `bpy.context.temp_override()` for headless scripting.
4. **Will this change affect UVs, normals, or vertex indices?** Edge slide preserves UVs; dissolve does not. When in doubt, duplicate first and diff.
5. **Downstream dependencies?** Drivers, constraints, shape keys, vertex groups. Check the Outliner + driver editor.
6. **Backup or non-destructive alternative?** Duplicate before destructive ops; prefer modifiers.
7. **Does the result pass discipline-specific validation?** Character → deformation test at extreme poses. Hard-surface → glossy MatCap reflection. Environment → poly budget. Material → MatCap + color-space verify.

Step 4 is the most commonly neglected and the most consequential.

---

## 3. Cross-Discipline Dependency Order

Work in this order. Working in reverse forces full revalidation of every downstream stage.

```
design-brief → geometry → topology → UVs → materials → rigging → animation → lighting → render
```

A geometry change after rigging requires revalidating rigging, materials, UVs, and animation — not just one of them. Classify every change as **local** (one element), **adjacent** (neighborhood in one discipline), or **global** (crosses disciplines). Default to "adjacent" unless you can prove "local."

---

## 4. Color Space Table (most-violated rule in PBR)

| Map type | Image Texture Color Space |
|---|---|
| Albedo / Base Color / Diffuse | **sRGB** |
| Emission | **sRGB** |
| Roughness | **Non-Color** |
| Metallic | **Non-Color** |
| Normal (tangent) | **Non-Color** (then through Normal Map node, Tangent space) |
| Ambient Occlusion (AO) | **Non-Color** (multiply in shader; do NOT bake into albedo) |
| Displacement / Height | **Non-Color** |
| Opacity / Alpha mask | **Non-Color** |

DirectX-format normal maps require **Invert G** on the Normal Map node.

---

## 5. PBR Parameter Ranges

| Parameter | Non-metals | Metals |
|---|---|---|
| Base Color (sRGB 0–255) | 60–240 | 180–250 |
| Metallic | **0.0** (intermediate only for transitional surfaces like dust on metal) | **1.0** |
| Roughness | 0.3–0.9 | 0.1–0.4 |
| Specular (legacy) | 0.5 | n/a (controlled by Metallic+BaseColor) |
| Distribution | Multiscatter GGX | Multiscatter GGX |
| IOR (glass) | 1.45 | n/a |

**Mix Shader** for material blending (preserves energy conservation). **Add Shader** for emission only.

---

## 6. Lighting / Rendering Defaults

- **View transform:** AgX. Never Standard for photorealistic output. Filmic only for legacy.
- **Key light alone first.** If the single-light scene does not read with good light/dark balance, no amount of fill/rim will save it.
- **Three-point ratios:** 2:1 (soft), 4:1 (moderate contrast), 8:1 (dramatic).
- **HDRI:** 16K+ OpenEXR equirectangular, 18+ EV span.
- **Cycles adaptive sampling:** Min 128–256, Max 512–2048, Noise Threshold 0.01.
- **Bounce limits:** Total 8–12; Diffuse 4–8; Glossy 4–8; Transmission 0–2 (opaque) or 8+ (glass).
- **Denoiser:** OIDN for stills (geometry detail), OptiX for animation (temporal stability).
- **Fireflies hierarchy:** Clamp Indirect 3.0–10.0 → Filter Glossy 1.0–2.0 → disable caustics. Never just "more samples."

---

## 7. Naming Conventions

| Domain | Pattern | Example |
|---|---|---|
| Bones (deformation) | `DEF_<name>.L` / `DEF_<name>.R` | `DEF_upper_arm.L` |
| Bones (animator control) | `CTRL_<name>` | `CTRL_hand_ik.L` |
| Bones (helper/mechanical) | `MCH_<name>` | `MCH_eye_target` |
| Bones (meta-rig original) | `ORG_<name>` | `ORG_spine.003` |
| Files / objects | lowercase, underscores, functional prefix | `chr_hero_main`, `prop_barrel_a`, `env_wall_01`, `veh_apc` |
| Mesh state suffixes | `_high`, `_low`, `_coll`, `_lod0..3` | `prop_barrel_low`, `prop_barrel_lod2` |
| Materials | trace to parent mesh | `m_prop_barrel_main` (NOT `red_shiny_metal`) |

Functional naming survives art direction changes; descriptive naming does not.

---

## 8. Top Failure Modes (quick diagnostic)

Symptom-first lookup. For full library see theory §13.

| Symptom | Likely cause | Detect | Fix |
|---|---|---|---|
| Dark patches on mesh | Inverted normals | Overlay > Face Orientation (red = back) | `Shift+N` Recalculate Outside |
| Boolean fails or produces holes | Non-manifold input | 3D Print Toolbox > Solid; Select Non Manifold | Merge by Distance → Fill Holes → Delete Loose → Degenerate Dissolve |
| Pinching at subdivision on curved surface | 6+ pole | Mesh Analysis Overlay; reflection inspection | Redistribute edge flow; reduce to E/N poles |
| Bright lines along edges in baked normal map | Hard edge not on UV seam | Compare hard edges vs UV seams | Add UV seam at every hard edge |
| Normal map looks wrong (washed / not blue) | Color space = sRGB | Inspect Image Texture node | Set to Non-Color; route through Normal Map node |
| Material looks dark / reflective on wood | Metallic > 0 on dielectric | Inspect Principled BSDF | Metallic = 0.0 for non-metals |
| Magenta / cyan highlights | View transform = Standard | Color Management panel | AgX (or Filmic for legacy) |
| Glossy reflection has waviness | Edge loops crossing curvature perpendicularly | Glossy MatCap test | Redirect loops to follow curvature |
| Skinning pinches at elbow | Triangles/n-gons in joint zone, or missing support loops | Edit mode inspection at joint | Add 3 loops per joint (bend + 2 supports) |
| Render full of fireflies | Unclamped specular paths | Light Paths panel | Clamp Indirect 3.0–10.0; Filter Glossy 1.0–2.0 |

---

## 9. Discipline Validation Methods

| Discipline | Primary validation | Tool |
|---|---|---|
| Character | Deformation test at extreme poses | Bind simple armature; pose through range of motion |
| Hard-surface | Reflection quality | Glossy MatCap material; rotate viewport |
| Environment | Performance + scale consistency | Triangle count vs platform budget; grid-snap verification at module joins |
| Material | MatCap + color-space audit | Glossy MatCap; programmatic check of every Image Texture node |
| Lighting | Key-light-alone readability | Solo key; verify form reads before adding fill/rim |
| Rigging | Weight sum = 1.0 per vertex; range-of-motion test | Auto Normalize on; pose through extremes |
| Animation | Spacing curves + arc analysis | Graph Editor; ghost frames |

Applying the wrong validation (reflection-testing a character, deformation-testing a building) produces false confidence.

---

## 10. Export Quick Reference

| Target | Forward / Up | Apply | Special |
|---|---|---|---|
| Unity (FBX) | -Z forward, Y up | All transforms, Modifiers, Triangulate (Beauty/Fixed) | Apply Scalings = "FBX All" or "FBX Unit Scale" |
| Unreal (FBX) | -Y forward, Z up | All transforms, smoothing = Face | Disable leaf bones; consider USD for UE5+ iterative |
| glTF / GLB (web) | Y up (right-handed) | All transforms, Draco compression | <50k tris, <5MB target, ORM packed |
| Render farm (.blend) | n/a | Pack all external data (`File > External Data > Pack All`) | Bake all simulations to cache first |

Two UV maps required for most game engines: channel 0 for material textures, channel 1 for lightmaps (with adequate padding).

---

## 11. Blender Python API (bpy) — Cardinal Rules

1. **Prefer `bpy.data` over `bpy.ops`.** Data API is context-independent, fast, headless-safe.
2. **Minimize mode switches** inside loops. Batch object-mode work, then a single switch to edit mode.
3. **Validate context** before every operator: `obj.type == 'MESH'`, correct mode, target selected and active.
4. **Use `bpy.context.temp_override()`** (Blender 3.2+) for context management in headless scripts.
5. **Always call `mesh.validate(verbose=True)`** after `from_pydata` or any programmatic construction.
6. **Composition order is SRT:** `M = T · R · S` (right-to-left). Scale first, then rotate, then translate.

```python
# Canonical safe mesh construction
import bpy
mesh = bpy.data.meshes.new(name="thing_Mesh")
mesh.from_pydata(verts, [], faces)
mesh.update()
mesh.validate(verbose=True)
obj = bpy.data.objects.new(name="thing", object_data=mesh)
bpy.context.scene.collection.objects.link(obj)
```

### 11.1 MCP Safety Hook — what is hard-blocked

The `PreToolUse` hook at `~/.claude/hooks/blender_mcp_safety.py` (registered in `~/.claude/settings.json`) blocks `mcp__blender__execute_blender_code` calls containing any of these patterns. Hard block, no override.

| Class | Blocked patterns | One-line reason |
|---|---|---|
| **Kills MCP** | `read_factory_settings`, `addon_disable`, `addon_remove`, `addon_install`, `quit_blender` | Disables / uninstalls the BlenderMCP addon hosting the session |
| **Overwrites files** | `save_mainfile`, `save_as_mainfile`, `save_userpref`, `open_mainfile`, `bpy.data.libraries.write` | Silently mutates the user's .blend or preferences |
| **OS access** | `subprocess`, `os.system`, `os.popen`, `os.remove`, `os.unlink`, `os.rmdir`, `shutil.rmtree`, `shutil.move`, `shutil.copy*` | Reaches outside Blender's Python sandbox |
| **Network** | `urllib.request`, `requests.{get,post,put,delete,patch,head}` | Network egress from Blender |
| **File writes** | `open(..., 'w' \| 'a' \| 'x' \| 'wb' \| 'ab' \| 'xb')` | Direct file write from Blender |

**Scene reset under MCP** uses data-API purge, not `read_factory_settings`:

```python
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
for coll in list(bpy.data.collections):
    bpy.data.collections.remove(coll)
for mesh in list(bpy.data.meshes):
    bpy.data.meshes.remove(mesh)
for mat in list(bpy.data.materials):
    bpy.data.materials.remove(mat)
```

If a blocked operation is genuinely required, do it from Claude Code's own tools (Bash, Write, WebFetch) — or stop and ask the user to perform it manually in Blender's UI. Never obfuscate around the block.

**Workflow implication - rebuild scripts as the save substitute.** Because `save_mainfile` is hard-blocked, any non-trivial MCP session has no automatic recovery path if Blender crashes mid-session. The compensating pattern: for every coherent batch of changes, write (or extend) a re-runnable Python rebuild script using Claude Code's Write tool and store it alongside the project (e.g., `3d-modeling/demos/<scene>/rebuild_<pass>.py`). The script captures all changes made so far so the session can be reproduced from scratch. After each coherent batch, prompt the user to `Ctrl+S` in Blender's UI to save the .blend manually. This pattern applies to all non-trivial Blender MCP sessions, not just realism passes.

---

## 12. Source Material Pointers

When you need depth beyond this cheat sheet:

| Topic | Read |
|---|---|
| Full theory (mesh / topology / normals / UV / subdivision / rigging / PBR / lighting / animation / math / bpy) | `~/.claude/3d-modeling/3d_foundational_theory.agent.final.md` |
| Design-side (shape, proportion, color, art bibles, AI clarification) | `~/.claude/3d-modeling/design_translation_report.agent.final.md` |
| Skill module playbooks (§15.1 character … §15.6 automation) | theory ch. 15 |
| Practical rules (universal / discipline / PBR / pipeline) | theory ch. 12 |
| Failure case library (topology / UV / rigging / material / sim / API) | theory ch. 13 |
| Glossary | theory ch. 14 |
| Data sources (training data, asset libraries) | `~/.claude/3d-modeling/Data Sources for a Blender-Capable 3D Creation Model.pdf` |
| Procedural / systems thinking (Geometry Nodes, scattering, modularity) | `~/.claude/3d-modeling/Procedural & Systems Thinking.pdf` |
| Spatial reasoning framework | `~/.claude/3d-modeling/Spatial Reasoning Framework for AI-Driven 3D Creation.pdf` |
| AI skill architecture (the meta-design behind this skill suite) | `~/.claude/3d-modeling/AI Skill Architecture for Natural-Language 3D Creation.pdf` |
| Diagrams (proportion, shape-emotion, PAD, edge flow, workflow) | `~/.claude/3d-modeling/*.png` and `~/.claude/3d-modeling/diagrams/` |
