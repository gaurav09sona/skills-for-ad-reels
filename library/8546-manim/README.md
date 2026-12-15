# Manim Skill for OpenCode

This skill helps OpenCode write code for the Manim Community animation library. Manim is a Python library that makes mathematical animations. It renders Python scene files to video.

## What the skill does

The skill gives OpenCode context about Manim. When you ask OpenCode to make a manim animation, the skill loads and guides the response. It covers the common APIs, the scene structure, and the mistakes that cause bugs.

The skill does not run manim. It does not install manim. It only helps OpenCode write correct manim code.

## When the skill triggers

The skill starts when you ask about:

- manim or ManimCommunity
- mathematical animations
- animating equations or figures
- rendering Python scene files to mp4 or gif
- Scene, Mobject, VMobject, Tex, MathTex
- ThreeDScene, MovingCameraScene
- Axes, NumberPlane, ValueTracker, updaters
- the `manim` command line tool

You do not have to say the word "manim". If your request matches the list above, the skill starts.

## Structure

The skill uses three layers. This keeps the main file short and loads detail only when needed.

```
manim/
├── SKILL.md
└── references/
    ├── core_concepts.md
    ├── mobjects_animations.md
    └── advanced.md
```

### SKILL.md

The entry point. It has the mental model, the minimal scene, the common APIs, and the top mistakes. Read this first.

### references/core_concepts.md

Installation, the scene lifecycle, Mobject and VMobject, the animation basics, the command line, and the config system. Read this when you set up a project or configure output.

### references/mobjects_animations.md

The mobject hierarchy, positioning, text and math, the animation classes, rate functions, and composition. Read this when you build visuals or animate mobjects.

### references/advanced.md

The camera, 3D scenes, graphing, updaters, custom mobjects, output formats, caching, and gotchas. Read this for 3D, plots, dynamic scenes, or output issues.

## Install

Copy the `manim` directory to one of these locations:

- Global: `~/.config/opencode/skills/manim/`
- Project: `.opencode/skills/manim/`

The directory name must match the `name` field in the SKILL.md front matter.

## Validate

Run the OpenCode skill validator:

```bash
skill_validate C:/Users/tommy/.config/opencode/skills/manim
```

The validator checks the front matter, the required fields, and the naming rules.

## Contents

The skill has 1492 lines across four files. The research came from the Manim Community documentation in the GitHub repository. The source files include the tutorials, the guides, the reference index, and the Python source for API signatures.

## License

This skill is a set of instructions for an AI agent. The Manim library itself has its own license. See the Manim Community repository for details.