---
name: godot
description: Build, debug and export Godot 4 games in GDScript or C#, including top-down shooters, player controllers, physics, scenes, animation, audio, UI and web export. Routes to GodotPrompter and godogen's engine guides. Use whenever Godot is requested; choose GDScript for a browser target unless verified platform support permits otherwise.
---

No paid key is needed for the engine guides; optional godogen image generation needs your own paid OpenAI key, and optional Tripo/Gemini services need their own keys.

# Godot

Read the plugin's `studio/third_party/USING-THE-LIBRARY.md` (or the studio's `third_party/USING-THE-LIBRARY.md`). Paths below start at `third_party/`.

For **“make a Godot top-down shooter”**, read `skills/godot-prompter/skills/godot-project-setup/SKILL.md`, `skills/godot-prompter/skills/2d-essentials/SKILL.md`, `skills/godot-prompter/skills/player-controller/SKILL.md` and `skills/godot-prompter/skills/physics-system/SKILL.md`. Build a Godot project rather than adapting the three.js starter under the Godot name.

| Need | Library file |
|---|---|
| Engine setup and runtime traps | `skills/godogen/skills/engine-guide/SKILL.md`, then its `godot-gdscript.md` or `godot.md` |
| Input and state | `skills/godot-prompter/skills/input-handling/SKILL.md` and `skills/godot-prompter/skills/state-machine/SKILL.md` |
| C# | `skills/godot-prompter/skills/csharp-godot/SKILL.md` |
| Tests | `skills/godot-prompter/skills/godot-testing/SKILL.md` |
| Browser delivery | `skills/godot-prompter/skills/web-export/SKILL.md` |

Choose other topics from `skills/godot-prompter/INDEX.md`. Check the installed Godot version and toolchain before generating scene files. For web targets choose GDScript by default and verify renderer, threads, hosting headers and export templates against the actual target. Godot web output is a multi-file export; the kit's single-HTML build command does not package it. Run the project, capture it, and verify movement, shooting, damage, win/loss and restart. Use `gamestudio:studio-skills` for optional asset generation and `gamestudio:playtest-bots` for seeded Godot bridges.
