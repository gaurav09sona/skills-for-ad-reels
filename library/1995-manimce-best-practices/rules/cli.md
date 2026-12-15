---
name: cli
description: Render workflow, quality flags, sections, caching — the commands you actually use.
metadata:
  tags: cli, render, quality, preview, sections, caching, workflow
---

# CLI — Rendering Workflow

## The three commands you'll run 95% of the time

```bash
# Fast dev loop (480p, 15fps, open result)
manim -pql file.py SceneName

# Mid-fidelity check (720p, 30fps)
manim -pqm file.py SceneName

# Final render (1080p, 60fps)
manim -qh file.py SceneName
```

- `-p` — preview (open when done)
- `-q{l,m,h,p,k}` — quality preset

## Quality presets

| Flag | Resolution | FPS | Use |
|------|------------|-----|-----|
| `-ql` | 854×480 | 15 | Iteration |
| `-qm` | 1280×720 | 30 | Final check of layout |
| `-qh` | 1920×1080 | 60 | Standard final render |
| `-qp` | 2560×1440 | 60 | "Production" — rare |
| `-qk` | 3840×2160 | 60 | 4K — very slow |

Don't render at `-qh` or higher while iterating. Each minute at `-qh` is ~5–10× the render cost of `-ql`.

## Save just the last frame (thumbnails & layout debugging)

```bash
manim -sql file.py SceneName
```

`-s` skips animation and dumps the final frame as PNG. Fantastic for checking composition without waiting on animations.

## Sections — iterate on long scenes

If your scene has `self.next_section("name")` calls, use `--save_sections` to render each section to its own file, cached independently:

```bash
manim --save_sections -pql file.py SceneName
```

Edit section 3 of 10 → only section 3 re-renders on the next run. This is the single highest-leverage flag in the CLI and almost nobody uses it.

## Caching

Manim caches partial movie files by default. Normally invisible, but sometimes you'll see stale output:

```bash
# One-off force re-render
manim --disable_caching -pql file.py SceneName
```

If you're constantly fighting the cache, prefer using sections (above) over disabling caching — caching is correct when section boundaries are right.

## Output formats

```bash
manim --format gif -qm file.py SceneName   # GIF for sharing
manim --format webm -qh file.py SceneName  # smaller than mp4
manim --format png -qh file.py SceneName   # PNG sequence
```

Default is MP4.

## Transparency

```bash
manim -t -qh file.py SceneName
```

Renders with alpha channel (output is .mov). Use for overlaying Manim onto other video.

## Render multiple / all scenes

```bash
manim file.py Scene1 Scene2 Scene3     # specific scenes
manim -a file.py                       # all scenes in file
```

`-a` is convenient but slow — avoid on large files.

## Verbosity

```bash
manim -v WARNING file.py Scene    # quiet (only warnings/errors)
manim -v DEBUG file.py Scene      # loud (for debugging)
```

Default is `INFO`. Drop to `WARNING` in CI or scripts; raise to `DEBUG` when fighting TeX or renderer errors.

## Renderer choice

```bash
manim --renderer cairo file.py Scene    # default, stable
manim --renderer opengl file.py Scene   # faster preview, 3D quirks
```

Cairo for final. OpenGL for interactive iteration on 2D scenes. For 3D with `Surface` or `set_shade_in_3d`, stick with Cairo.

## Health checks

```bash
manim checkhealth        # verify install + ffmpeg + TeX + fonts
manim cfg show           # current config
manim plugins -l         # installed plugins
```

## Typical dev workflow

```bash
# 1. Layout pass — last frame only
manim -sql file.py SceneName

# 2. Timing pass — fast preview
manim -pql file.py SceneName

# 3. Polish pass — higher fidelity
manim -pqm file.py SceneName

# 4. Final
manim -qh file.py SceneName
```

If scene is long, split with `self.next_section(...)` and render with `--save_sections` from step 2 onward.

## Jupyter

```python
%%manim -qm -v WARNING MyScene
class MyScene(Scene):
    def construct(self):
        self.play(Create(Circle()))
```

Same flags as CLI.

## Config file (`manim.cfg`)

Create a `manim.cfg` in your project root for team-wide defaults:

```ini
[CLI]
quality = medium_quality
preview = True
frame_rate = 30

[renderer]
background_color = #0e0e14

[output]
media_dir = ./renders
```

`config` values are also accessible in code (`from manim import config`), but mutate them **before** scene instantiation:

```python
from manim import config
config.background_color = "#0e0e14"
```

Changing `config` inside `construct()` is too late for most settings.
