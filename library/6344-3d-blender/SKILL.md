---
name: 3d-blender
description: Front-door router for 3D / Blender work. Triage an incoming 3D request, decide which discipline skill applies (design-brief, character, hard-surface, environment, material, lighting-render, automation, web-assets), and dispatch. Use when the user asks anything about modeling, sculpting, rigging, texturing, materials, PBR, lighting, rendering, Blender scripting, shipping renders to web/UI, or natural-language 3D creation — and you do not yet know which specialist to load.
---

# 3D / Blender — Router

Front-door skill for everything 3D. Routes incoming requests to one of nine specialist skills, all of which share a common knowledge base in `foundations.md` and the curated research bundle under `~/.claude/3d-modeling/`.

## When to use

- The user mentions Blender, mesh, sculpt, retopo, rig, UV, texture, PBR, material, shader, lighting, render, bake, simulation, or asset export.
- The user asks for help interpreting a natural-language design prompt into something modelable.
- A previous turn finished in one discipline (e.g. character modeling) and the next turn moves to an adjacent one (e.g. materials, lighting). Re-route rather than guessing.
- You do not yet know which sub-skill applies.

## When NOT to use

- The task is purely 2D image generation, vector art, or static graphic design. Use the appropriate image-gen skill instead.
- The task is video editing, NLE work, or motion graphics outside of Blender. Out of scope.

## Skill map

| Sub-skill | Triggers on | Source chapter |
|---|---|---|
| `3d-design-brief` | "I want a character/prop/scene that…", "translate this prompt", "design a hero asset", anything pre-modeling | `design_translation_report.agent.final.md` |
| `3d-character` | sculpt, retopo, rig, weight paint, facial topology, body joints, anatomy | theory §15.1 + ch.3 + ch.5 + ch.6 |
| `3d-hard-surface` | Boolean, mechanical, vehicle, weapon, prop with sharp edges, bevels, sub-D | theory §15.2 |
| `3d-environment` | scene, level, modular kit, terrain, foliage, scatter, LOD | theory §15.3 + ch.8 |
| `3d-material` | shader, PBR, Principled BSDF, texture maps, baking, color space, ORM | theory §15.4 + ch.7 |
| `3d-lighting-render` | three-point, HDRI, Cycles, Eevee, samples, denoise, compositing, passes | theory §15.5 + ch.8 |
| `3d-automation` | bpy, Python script, batch process, headless render, generate via code | theory §15.6 + ch.10–11 |
| `3d-web-assets` | hero image, OG card, app icon, glTF/GLB, AVIF/WebP, R3F, runtime 3D, web delivery, perf budget, LCP | web-delivery research |

## Routing protocol

1. **Read the request once.** Identify nouns (character / prop / scene / shader / light / script) and verbs (sculpt / bake / render / generate).
2. **Pick the first matching row** in the Skill map. If the request spans multiple disciplines, route in **dependency order** (see `foundations.md` §"Cross-discipline order"): design-brief → character/hard-surface/environment → material → lighting-render → web-assets. `automation` cross-cuts; load it when the user wants the work scripted. `web-assets` is the delivery leg — load when the final destination is a browser, app, marketing site, social post, email, or interactive canvas.
3. **Pre-load `foundations.md`.** Every discipline skill assumes the universal rules and seven-step pre-action checklist from `foundations.md` are in force. Read it before invoking the specialist.
4. **Dispatch.** Invoke the chosen sub-skill via the Skill tool, or — if Skill dispatch is unavailable — read `~/.claude/skills/<sub-skill>/SKILL.md` directly and follow its protocol.
5. **Confirm scope before executing destructive operations.** Modeling, baking, and rendering are not free — confirm with the user before kicking off long Blender jobs, render farms, or `bpy.ops` batches.

## Execution modes

Every sub-skill supports two modes:

- **Playbook mode** — produce step-by-step instructions a human follows in Blender's UI. Default when no live Blender instance is detected.
- **MCP mode** — drive a live Blender via `mcp__blender__*` tools (load schemas via `ToolSearch select:mcp__blender__execute_blender_code,...`). Use when the user has the Blender MCP server running and wants the work performed for them.

The sub-skill decides which mode applies based on a single check: try `mcp__blender__get_scene_info`; if it returns a scene, MCP mode is available. Otherwise fall back to playbook mode and tell the user how to enable MCP if they want live execution.

**Safety hook in force for MCP mode.** A `PreToolUse` hook (`~/.claude/hooks/blender_mcp_safety.py`) hard-blocks `mcp__blender__execute_blender_code` payloads containing patterns that can kill the MCP addon, overwrite the user's .blend, mutate preferences, or escape to the OS shell. See `foundations.md` §11.1 for the full danger list. If a call is blocked, do NOT try to obfuscate around it — rewrite without the pattern, or stop and ask the user to perform the operation manually.

## Cross-discipline routing examples

| Request | Route to |
|---|---|
| "Design a stylized samurai character." | `3d-design-brief` → then `3d-character` |
| "Model a worn brass lantern." | `3d-design-brief` (silhouette + wear story) → `3d-hard-surface` → `3d-material` |
| "Build a forest clearing scene at golden hour." | `3d-design-brief` → `3d-environment` → `3d-lighting-render` |
| "Write a script that batch-renders every .blend in this folder." | `3d-automation` directly |
| "Why is my normal map showing bright seams?" | `3d-material` (color space + UV seam diagnostic) |
| "My character pinches at the elbow when I bend it." | `3d-character` (topology + weight paint diagnostic) |
| "I have this Blender render — how do I put it on the landing page?" | `3d-web-assets` (asset spec + format cascade + optimization) |
| "I want a 3D hero people can rotate on the homepage." | `3d-design-brief` → `3d-hard-surface`/`3d-character` → `3d-material` → `3d-lighting-render` → `3d-web-assets` (runtime glTF + R3F handoff) |
| "Generate an OG image for this blog post using a 3D render." | `3d-design-brief` (if intent vague) → `3d-web-assets` (1200×630 spec + render + AVIF cascade) |

## Shared knowledge base

- **`foundations.md`** — universal rules, pre-action checklist, naming conventions, color-space table, failure-mode quick reference. Every sub-skill references this. Read it before doing anything else.
- **`~/.claude/3d-modeling/`** — full curated research bundle:
  - `3d_foundational_theory.agent.final.md` — 3,000-line theory reference (mesh, topology, normals, subdivision, rigging, PBR, lighting, animation, math, bpy API, rules, failures, glossary, skill modules).
  - `design_translation_report.agent.final.md` — design-translation framework (shape language, proportion, color, art bibles, AI clarification).
  - `Foundational 3D Theory for Blender AI Agents.pdf`, `AI Skill Architecture for Natural-Language 3D Creation.pdf`, `Data Sources for a Blender-Capable 3D Creation Model.pdf`, `Procedural & Systems Thinking.pdf`, `Spatial Reasoning Framework for AI-Driven 3D Creation.pdf` — supporting PDFs.
  - `diagrams/`, plus standalone figures: `fig2_1_shape_emotion.png`, `fig_3_1_age_proportion_progression.png`, `fig_pad_model.png`, etc.
