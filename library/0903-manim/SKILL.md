---
name: manim
description: Create and edit programmatic explanatory animations, code walkthroughs, terminal/CLI demonstrations, data structure visualizations (n-ary trees, binary/B-trees, graphs, queues/stacks, linked structures), videos, and GIFs with Manim Community Edition in headless mode (preferring uv when available). Use whenever the user asks for code animations, line-by-line code explanations, terminal output demos, tree or graph visualizations, algorithm animations, animated technical diagrams, mathematical animations, or any Manim rendering/editing request. Static diagrams, ordinary charts, and interactive web UI do not need this skill unless the user chooses Manim.
metadata:
  version: "2.4.0"
---

# Manim animations

Use Manim Community Edition (CE), not `manimgl` / `manimlib`, unless the user explicitly requests that engine. Preserve an existing project's engine and dependency constraints; migration is a separate choice.

This edition targets **ManimCE 0.22.x, Python 3.11+**, optimized for **headless rendering** and **code/terminal demonstrations**.

## Environment and uv-first execution

Prefer `uv` whenever it is installed (`command -v uv`); fall back to the active project's `python` when `uv` is unavailable or another virtual environment is already pinned. Check versions before writing version-sensitive code:

```bash
# Prefer uv when available; otherwise use `python -m manim ...`
uv run python --version
uv run python -m manim --version
```

For an older project, read the matching official docs rather than silently upgrading it. Before rendering custom or CJK fonts, confirm font resolution with `fc-match "<font>"` (or `fc-match ":lang=zh"`). See [setup and migration](references/setup-and-migration.md) for installation, optional math backends, output changes, and troubleshooting.

## Workflow

1. Establish the explanation: what changes over time, what the viewer should understand, and the requested output (video/GIF/still, duration, fps, aspect ratio, language). Infer sensible defaults for unspecified presentation choices; ask only when the answer changes the work materially.
2. Read the matching reference before coding:
   - For **code walkthroughs, line highlights, camera zoom on code, or terminal/CLI demos**, read [code walkthroughs](references/code-walkthrough.md) first.
   - For **data structures (n-ary trees, graphs, traversals, or code + structure split views)**, read [data structures](references/data-structures.md) first.
   - Before coding a new visual explanation or improving appearance, read [visual direction](references/visual-direction.md). Choose a focal object and sketch a short shot list: question, visible action, insight, timing. Use explicit labels as well as color to convey state.
   - For object transfers, continuous plots, causal flows, timing choices or portrait composition, read [animation recipes](references/animation-recipes.md).
3. Write a runnable scene in the user's project, keeping output media separate from source. Use public scene APIs. Configure resolution, renderer, frame rate, and output **before** constructing a scene; use CLI flags or `tempconfig` rather than changing global config after `super().__init__()`.
4. Render a low-quality **video** headlessly first (`env -u DISPLAY`, no `-p` or `-l`, explicit `--media_dir`, and `--frame_rate 30` when pacing at 30 fps). Probe the output video (excluding `partial_movie_files/`) and extract a multi-frame contact sheet to inspect opening, intermediate, and final frames. Check essential labels and code legibility at the intended display width, not only in enlarged frames. A last-frame PNG or a zero exit code alone does not verify an animation. Fix clipping, missing glyphs, overlaps, wrong states, and unexpected jumps before increasing quality.
5. Render the requested artifact headlessly and verify it exists, decodes, and has the intended dimensions, frame rate, duration, and format. Deliver the source path, artifact path, exact render command, environment version, and any verification limits. Do not claim visual acceptance when only syntax or rendering was checked.

For a blog embed, a short 16:9 MP4 is a reasonable starting point; GIF is useful when required but can be larger and less efficient. Follow the user's duration and style rather than imposing a fixed length or banning titles.

## Headless render and verification commands

Prefer `uv run python -m manim ...` when `uv` is available; substitute `python -m manim ...` otherwise. Always render without a display server and omit preview flags (`-p`, `-l`):

```bash
# Low-quality headless preview (30 fps pacing requires --frame_rate 30 because -ql defaults to 15 fps)
env -u DISPLAY uv run python -m manim render -ql --frame_rate 30 --disable_caching \
    --media_dir media scene.py Walkthrough

# Production MP4 / GIF / last-frame PNG (headless)
env -u DISPLAY uv run python -m manim render -qh --format mp4 --media_dir media scene.py Walkthrough
env -u DISPLAY uv run python -m manim render -qm --format gif --media_dir media scene.py Walkthrough
env -u DISPLAY uv run python -m manim render -ql --format png --media_dir media scene.py Walkthrough
```

Verify the final video (always exclude `partial_movie_files/` when locating the rendered MP4):

```bash
# Probe stream metadata
ffprobe -v error -select_streams v:0 \
    -show_entries stream=width,height,r_frame_rate,nb_frames:format=duration \
    -of json media/videos/scene/480p30/Walkthrough.mp4

# Extract frames and build a 3x2 contact sheet (or use scripts/video_inspection.py when ffmpeg is absent)
ffmpeg -y -ss 1.0 -i media/videos/scene/480p30/Walkthrough.mp4 -frames:v 1 f00.png
ffmpeg -y -pattern_type glob -i 'f*.png' \
    -vf "scale=640:-2,tile=3x2:padding=6:margin=6" -frames:v 1 sheet.jpg
```

`--format png` writes only the last frame; use `png-sequence` for all frames or `none` to evaluate without writing media. Standard presets: `-ql` 480p15, `-qm` 720p30, `-qh` 1080p60, `-qk` 2160p60. See [setup and migration](references/setup-and-migration.md) for 0.22 output semantics.

## Read only what the scene needs

| Need | Reference / runnable starting point |
|---|---|
| **Code walkthroughs, line highlights, code zoom, terminal/CLI demos** | [code walkthroughs](references/code-walkthrough.md); `examples/code_walkthrough.py`: `CodeWalkthrough`, `TerminalDemo` |
| **Data structures (n-ary trees, graphs, traversals, code + structure split view)** | [data structures](references/data-structures.md); `examples/data_structures.py`: `NaryTreeTraversal`, `GraphBFS` |
| Composition, visual storytelling, choreography, appearance review | [visual direction](references/visual-direction.md); `examples/visual_story.py`: `VectorStory` |
| Refined / beautiful / premium appearance | [aesthetic refinement](references/aesthetic-refinement.md); `examples/interference_study.py`, `examples/area_scale_story.py` |
| Visual language, item transfers, continuous state, causal timing, portrait | [animation recipes](references/animation-recipes.md); `merge_step.py`, `wave_superposition.py`, `packet_journey.py` in `examples/` |
| Labels, formulas, code, axes, graphs, layout | [mobjects](references/mobjects.md); `examples/basic_scene.py` |
| Easing choices and equal-time motion comparison | [motion clock](references/animation-recipes.md#separate-the-clock-from-the-motion-curve); `examples/motion_timing.py` |
| Transforms, timing, live values, object identity | [animations](references/animations.md) |
| Camera-led focus, local/global comparison | [camera-led explanation](references/advanced.md#camera-led-explanation); `examples/local_linearity.py` |
| Continuous handoff between representations | [visual anchor](references/animation-recipes.md#carry-a-visual-anchor-across-scenes); `examples/circle_to_wave.py` |
| Multi-beat physical explanation | [aesthetic refinement](references/aesthetic-refinement.md); `examples/damping_story.py` |
| Bézier construction, curve parameters and path speed | [continuous state](references/animation-recipes.md#continuous-state-derive-the-whole-frame-from-one-value); `examples/bezier_construction.py` |
| Explanatory 3D, exploded views and camera-safe labels | [3D](references/advanced.md#3d); `examples/exploded_layers.py` |
| Camera, 3D, updaters, programmatic rendering | [advanced](references/advanced.md); `examples/advanced_scene.py` |
| Formula without a TeX installation, including labeled derivations | [mobjects: math backends](references/mobjects.md#math-backends); `examples/typst_scene.py`, `examples/typst_derivation.py` |
| Records becoming counts / visible aggregation | [animation recipes](references/animation-recipes.md#data-becoming-a-summary); `examples/data_to_decision.py` |
| Process, state, comparison, algorithm explanation | [storytelling patterns](references/blog-patterns.md); `examples/flowchart.py`, `examples/state_diagram.py`, `examples/quicksort.py` |
| Installation, uv/headless workflow, or older Manim code | [setup and migration](references/setup-and-migration.md) |

## Reliability notes (ManimCE 0.22.x)

- **Code ligatures & 0.22 API**: `Code` defaults to `disable_ligatures=True`, which throws `rendered fewer glyph(s)` on `--` or `->` in 0.22.1; always pass `paragraph_config={"disable_ligatures": False, ...}`. Access lines with `block.code_lines[i]` (0-based; `.code` was removed in 0.22). Do not pass `line_spacing` to `Code(...)` (`TypeError`). Syntax and line-number colors come from Pygments `formatter_style`, not `paragraph_config["color"]`.
- **Camera zoom safety**: `self.camera.frame` requires `MovingCameraScene`. Always call `self.camera.frame.save_state()` before calling `restore()`, or Manim raises an exception. Clamp zoom targets with `min(line.width * 1.8, config.frame_width * 0.8)` because `camera.frame.width` is in absolute scene units (~14.22 for 16:9) and a wider value zooms out.
- **Subtitle & text transitions**: Do not `Transform` one `Text` caption into another — glyphs overlap and tangle mid-transition. Use `FadeOut(old)` followed by `FadeIn(new)`.
- **Fonts & CJK glyphs**: Text uses Pango and installed fonts. Missing CJK or symbol glyphs only emit a warning and render blank; verify fonts with `fc-match` before rendering and inspect extracted frames. `Text` does not require TeX; pass `Text` labels explicitly when avoiding TeX.
- **Math backends**: In 0.22, formulas can use `Tex`/`MathTex` (external TeX) or `Typst`/`MathTypst` (optional `manim[typst]`, Typst syntax).
- **Transform identity**: `Transform(source, target)` mutates `source` in place (useful for sliding a `SurroundingRectangle` across code lines without flickering); `ReplacementTransform` swaps to `target`. Never run two simultaneous animations mutating the same mobject.
- **Headless renderer**: Use Cairo as the default portable headless renderer. OpenGL requires a display/graphics context and has different camera APIs; do not use `-p` or `-l` in headless workflows.

## Repository checks

For changes to this skill or its examples, follow [the contributing checks](README.md#development-and-verification). The smoke runner renders examples headlessly, probes media, and extracts contact sheets. Its report distinguishes skipped optional backends and rendering success from human visual review.

Official references: [versioned 0.22 docs](https://docs.manim.community/en/v0.22.0/), [changelog](https://docs.manim.community/en/stable/changelog.html), [source](https://github.com/ManimCommunity/manim).
