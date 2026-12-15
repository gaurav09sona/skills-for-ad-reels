---
name: manimce-best-practices
description: |
  Trigger when: (1) User mentions "manim", "Manim Community", "ManimCE", "3b1b style", (2) Code contains `from manim import *`, (3) User runs `manim` CLI commands, (4) User asks to "animate", "explain visually", "make an explainer video", or "visualize" a math/science concept in Python, (5) Working with Scene, MathTex, Create(), ValueTracker, or ManimCE-specific classes.

  Best practices for Manim Community Edition — pinned to v0.19. Front-loaded with the 15+ pitfalls that silently break scenes. Not for ManimGL/3b1b (`manimlib` imports, `manimgl` CLI).
---

## How to use this skill

**Always start by reading `rules/pitfalls.md`.** It covers the failures that eat hours and aren't in the docs. Then load only the rules relevant to the task.

### Decision tree — which rules to load

```
Any Manim work                   → rules/pitfalls.md   (ALWAYS)
Any scene at all                 → rules/core.md
Placing/arranging mobjects       → rules/layout.md
Labels, titles, equations        → rules/text-and-latex.md
Animated parameters / tangents   → rules/updaters.md
Plotting functions, axes         → rules/graphing.md
Anything with a Z axis           → rules/3d.md
Rendering / CLI questions        → rules/cli.md
```

For a typical 2D explainer with text and math: `pitfalls` + `core` + `layout` + `text-and-latex`.
For a 3D visualization: add `3d`.
For a graph/function video: add `graphing` + `updaters`.

### Rules

- [rules/pitfalls.md](rules/pitfalls.md) — The 15+ traps. Read first.
- [rules/core.md](rules/core.md) — Scene lifecycle, play/animate, timing, groups.
- [rules/layout.md](rules/layout.md) — Positioning, VGroup, arrange.
- [rules/text-and-latex.md](rules/text-and-latex.md) — Text, MathTex, Tex, MarkupText.
- [rules/updaters.md](rules/updaters.md) — Updaters, ValueTracker, always_redraw.
- [rules/graphing.md](rules/graphing.md) — Axes, NumberPlane, plots, parametric curves.
- [rules/3d.md](rules/3d.md) — ThreeDScene, camera, surfaces, 3D primitives.
- [rules/cli.md](rules/cli.md) — Render workflow, quality flags, sections, caching.

### Working examples (local `.py` files only)

Runnable scenes live under `examples/` and `templates/` as **`.py` files** for you to open in the repo or run with `manim`. They are **not** skill resources: `read_skill_resource` only serves text assets (same list as `load_skill` — e.g. `rules/*.md`, `LICENSE.txt`). **Never** call `read_skill_resource` for a `.py` path; it will fail.

Use the rules above for patterns; use these files on disk when you need full reference implementations:

- `examples/basic_animations.py` — Shapes, text, lagged animations, path movement. (~200 lines)
- `examples/math_visualization.py` — LaTeX equations, color-coded math, derivations. (~300 lines)
- `examples/updater_patterns.py` — ValueTracker, physics simulations. (~370 lines)
- `examples/graph_plotting.py` — Axes, functions, areas, Riemann sums, polar plots. (~400 lines)
- `examples/3d_visualization.py` — ThreeDScene, surfaces, 3D camera. (~370 lines)
- `examples/lorenz_attractor.py` — 3D parametric curve / attractor. (~170 lines)
- `examples/attention/` — **1,300-line 3b1b transformer port.** Relevant only for transformer / attention / embedding visualizations. Not a general reference.

### Templates (local `.py` files only)

Same as examples: copy from disk into your scene file; do not use `read_skill_resource` for these paths.

- `templates/basic_scene.py` — 2D scene. Default choice.
- `templates/camera_scene.py` — `MovingCameraScene` with zoom/pan.
- `templates/threed_scene.py` — 3D scene with camera rotation.

---

## Quick reference

### Minimal scene

```python
from manim import *

class MyScene(Scene):
    def construct(self):
        circle = Circle()
        self.play(Create(circle))
        self.wait()
```

### Render

```bash
manim -pql scene.py MyScene     # dev: 480p, preview, fast
manim -qh scene.py MyScene      # final: 1080p60
```

### ManimCE vs ManimGL disambiguation

This skill is for **Manim Community Edition** only.

| Feature | ManimCE (this skill) | 3b1b/ManimGL |
|---------|----------------------|--------------|
| Import | `from manim import *` | `from manimlib import *` |
| CLI | `manim` | `manimgl` |
| Scene | `Scene`, `ThreeDScene`, `MovingCameraScene` | `InteractiveScene` |
| Package | `manim` (PyPI) | `manimgl` (PyPI) |

If you see `from manimlib import *` — this is NOT the right skill. They share concepts but diverge on many APIs.

---

## Verification step

After generating a scene, verify it before claiming success:

```bash
# Fastest check — render just the last frame as PNG
manim -sql scene.py SceneName

# If that succeeds, timing check with preview
manim -pql scene.py SceneName
```

If either fails:
1. Read the error. Most "MathTex failed" = raw string issue or missing LaTeX package.
2. Check `rules/pitfalls.md` for the symptom.
3. Add `--disable_caching` once to rule out stale cache.

---

## Version & environment

- **Pinned to ManimCE 0.19.x** (verified against this version). Earlier releases (0.17, 0.18) have minor API drift — particularly around `Surface`, `plot_surface`, and some axes kwargs.
- Install: `pip install manim`
- Health check: `manim checkhealth` (verifies ffmpeg + TeX + fonts).
- LaTeX errors are almost always missing packages. On Debian/Ubuntu: `apt install texlive-latex-extra texlive-fonts-extra dvisvgm`. On macOS: install MacTeX.

## Common install/runtime traps

1. **`manim` not found (Windows)** — use `python -m manim` or add `%APPDATA%\Python\Scripts` to PATH.
2. **TeX compile errors on first math** — check `manim checkhealth` shows TeX = OK. Otherwise install `texlive-latex-extra`.
3. **Text fonts render as default** — Manim silently falls back when a `font=` isn't installed. Verify with `manim checkhealth` or pick from `fc-list` output (Linux/macOS).
4. **`manimpango` install errors** — typically needs system Pango (`apt install libpango1.0-dev` / `brew install pango`).
