# Living Presentations

**An agent skill for presentations that feel directed, not templated.**

Living Presentations teaches compatible AI agents to approach a deck as a *single visual narrative*: discover the story, invent a subject-specific visual language, prototype it, storyboard adjacent slides, implement editable layers and meaningful motion, then review actual renders before delivery.

> **A slide is a viewport, not the unit of design. The whole presentation is the unit of design.**

## What makes it different

- **Narrative-first art direction** — establish a visual language that communicates before the title is read.
- **Infinite Canvas** — spatial, object, camera, directional and transformational continuity across consecutive slides.
- **Visual Proof** — prototype competing concepts, critique visible evidence, reconstruct editable objects, and compare rendered output with the intended composition.
- **PowerPoint toolbox** — Morph, native animations (entrance/emphasis/exit), line drawing, motion paths, Animation Pane timing and triggers, SmartArt, Merge Shapes, shape formatting, layered imagery, SVGs, masks, Zoom and more when relevant.
- **Editable and evidence-aware** — protect claims, numbers, diagrams, scientific sources and technical figures.
- **QA before claims** — inspect the entire contact sheet and slideshow; never confuse animation records with successfully rendered motion.

**No particular effect is mandatory.** Choose the simplest combination of techniques that achieves the intended narrative result. A static slide may be the right answer.

## Installation

See **[Installation guide](docs/INSTALL.md)** for Windows, macOS, Linux, Codex, Claude Code, ZIP-based setup, updating and verification.

Quick start for Codex-compatible agents that discover personal skills in `~/.agents/skills`:

```bash
mkdir -p ~/.agents/skills
git clone https://github.com/aihamawd/living-presentations.git ~/.agents/skills/living-presentations
```

Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force "$HOME/.agents/skills" | Out-Null
git clone https://github.com/aihamawd/living-presentations.git "$HOME/.agents/skills/living-presentations"
```

Restart/reload your agent after installation if it caches its skills list. Invoke **`$living-presentations`** in agents that support explicit skill invocation; otherwise ask the agent to read `SKILL.md` and the linked reference files.

## Workflow

1. Determine audience, evidence, constraints and narrative arc.
2. Develop three different art directions, not mere palette variants.
3. Produce and critique **visual prototypes**; reject weak directions.
4. Storyboard the **entire deck** as sequences of related scenes.
5. Decompose complex visuals into layers, stable objects and continuity states.
6. Construct actual editable slides and appropriate native animations/transitions.
7. Render still frames and *play back motion*, compare to the concept and iterate.
8. Deliver the deck with accurate limitations and source/asset information.

The main skill loads five operating references:

| Guide | Focus |
| --- | --- |
| [Art Direction](references/art-direction.md) | Visual language, emotional arc, visual hierarchy |
| [Visual Proof](references/visual-proof.md) | Concept prototypes, critique, decomposition, comparison |
| [Infinite Canvas & Motion](references/continuity-and-motion.md) | Cross-slide space, object continuity, movement |
| [Advanced PowerPoint Toolbox](references/advanced-powerpoint-toolbox.md) | SmartArt, Morph, animations, lines and shape operations |
| [Construction & QA](references/construction-and-qa.md) | Native file creation, inspection and verification |

## Example prompts

**Academic / engineering:** “Use `$living-presentations` to build a 15-minute defense from these reports. Preserve every source-backed engineering claim, design the mechanical chapter around the CAD models, and verify all native PowerPoint animations.”

**Pitch:** “Use `$living-presentations` to develop a 12-slide investor pitch. Create three visual directions and prototype the cover and one explanatory scene before deciding.”

**Redesign:** “Use `$living-presentations` to redesign this existing PPTX. Preserve all facts. Replace repetitive layouts with visual storytelling and keep the content editable.”

## Important limitations

This repository is **a skill (instructions and reference guides)**, not a PowerPoint rendering engine, animation plugin, installed font package, or a guarantee that every tool can author each effect. Actual editing and effects depend on the host agent, presentation tools, and Microsoft PowerPoint capabilities. To claim Morph or other animations work, test real PowerPoint playback; an XML tag or static PDF preview is insufficient.

**ChatGPT cloud:** Cloning into a local Codex/Claude skills folder does *not* automatically install the skill into ChatGPT's cloud skill registry. Use a supported ChatGPT skill/plugin publishing workflow where available, or supply the files as project instructions.

## Contributing

Issues and pull requests are welcome for reproducible examples, clearer authoring instructions, QA improvements and cross-platform installation guides. Please do not include private documents, proprietary decks or unlicensed assets in contributions.

## License

MIT — see [LICENSE](LICENSE).
