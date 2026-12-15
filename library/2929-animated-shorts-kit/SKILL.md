---
name: animated-shorts-kit
description: Make viral-style animated story shorts (YouTube Shorts, TikTok, Reels) with Claude, Three.js and Remotion, in two styles - Ricks Clips style (flat 2D characters in a 3D toon world) and Roblox "In this town..." lore shorts (Roblox-style characters, town, house, shops, ice-cream truck, day/night light). Use when someone wants to plan, write, build, check or improve an animated short, or a Roblox story short.
---

# Animated Shorts Kit — version 3 (Version Six)

Built during the Version Six videos 1-4: a shopping-cart story and a parking-meter story (Ricks Clips style),
and "Midnight Ice Cream" (Roblox style). It gets you a working base on day one. Your story and your own fixes do the rest.

## Step 0 — always ask the style first
"Which style do you want to make? ① **Ricks Clips style** (flat 2D characters in a 3D toon world, true/strange-fact stories, 45-65 s)
② **Roblox 'In this town…'** (Roblox-style characters in a Roblox town, lore story with one strange rule, 1-2.5 min)."
Then read ONLY that style's files. **The two styles never mix** (light, characters, sets, story rules are different).

| | Ricks Clips style | Roblox style |
|---|---|---|
| Story | `references/02_STORY_FORMULA.md` | `references/roblox/R1_STORY.md` |
| Camera / directing | `references/03_CAMERA_GRAMMAR.md` | `references/03_CAMERA_GRAMMAR.md` + `references/roblox/R2_DIRECTING.md` |
| Characters | `references/04_SHAPE_GUIDE.md`, `library/ricks-clips/characters/` (20) | `references/roblox/R3_CHARACTERS.md`, `library/roblox/` (10 × 12 expressions) |
| Light | `references/07_BASIC_LIGHT.md`, `references/08_PREMIUM_LIGHT.md` (Lite / Full) | `references/roblox/R4_LIGHT.md` (day street, day rooms, night) |
| World / sets | `library/ricks-clips/environments/` (grocery store, 1930s downtown) | `references/roblox/R5_TOWN.md` (400 m street, houses, full house, shops, truck) |
| Voice + sound | `02_STORY_FORMULA.md` (sound section) | `references/roblox/R6_VOICE_SOUND.md` (pitch ×1.36, speed ×1.25, lip sync) |
| Example video | `code/src/videos/01_example` | `02_roblox_midnight` (night, final film) · `03_roblox_10s` (10 s starter) · `04_roblox_day_house` (day, full house, shops) |

Shared by both: `references/01_WORKFLOW.md`, `05_AGENT_TEAM.md`, `06_CHECKS.md`, `references/roblox/R7_BUILD_YOUR_WORLD.md` (how to grow the kit), `code/` (one engine, `code/CODE_README.md`).

## How to work with the user
1. Style first (Step 0). Then the language.
2. Story first, always. Help the user find a story that would shock them; fact-check true stories; check nobody made the same short.
   Ricks Clips: 45-65 s. **Roblox: at least 60 s (hits are 1:45-2:40)** with every rule in `R1_STORY.md`.
   The user must read the story and feel it. If it does nothing to them, change it before building anything.
3. Plan: reuse what the kit has (characters, sets, props, light) **as long as the story stays strong**.
   Never bend the story to fit the kit. If the story needs a school, a forest or a shop interior, build it in the same style (R7).
4. **Build only the first ~10 s first** (start from `03_roblox_10s` or `01_example`). Check characters, light and camera. Then the rest.
5. Run the gates (`06_CHECKS.md`) with code. Render on the user's own computer (`code/render.command`), never long renders in a cloud sandbox.
6. Watch the WHOLE preview (contact sheets every ~0.5 s) before saying "done". Measure against reference frames with numbers.
7. Keep every version (v1, v2, v3…). A "final polish" can make it worse; then go back.
8. The user is the final judge.
