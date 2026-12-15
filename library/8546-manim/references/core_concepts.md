# Manim Core Concepts: Installation, Scene, Mobject, Animation, CLI, Config

> Read this when: setting up a project, structuring a scene, configuring output, or understanding the render pipeline.

## Table of Contents
1. [Installation](#1-installation)
2. [Scene & the Render Pipeline](#2-scene--the-render-pipeline)
3. [Mobject & VMobject](#3-mobject--vmobject)
4. [Animation Fundamentals](#4-animation-fundamentals)
5. [The CLI](#5-the-cli)
6. [Configuration (ManimConfig & manim.cfg)](#6-configuration-manimconfig--manimcfg)
7. [Sections](#7-sections)
8. [Output & Media Directory](#8-output--media-directory)

---

## 1. Installation

### System dependencies
- **ffmpeg** (required) — video encoding
- **Cairo** + its Python bindings (required) — vector graphics rendering
- **LaTeX** (optional, only for `Tex`/`MathTex`) — MiKTeX (Windows), MacTeX (macOS), TeX Live (Linux)
- **Pango** (required for `Text`/`MarkupText`) — bundled with the pip package on most platforms
- **Typst** (optional, for `Typst`/`TypstMath`)

### Recommended: pip via uv
```bash
# Install uv (https://docs.astral.sh/uv/)
# Windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create a project
uv init manimations
cd manimations
uv add manim
uv run manim checkhealth   # verify install
```

### Conda / mamba / pixi
```bash
conda create -n manim && conda activate manim
conda install -c conda-forge manim
# or: pixi init && pixi add manim
```

### Docker
```bash
docker run --rm -it -v "$PWD:/manim" manimcommunity/manim manim -qm scene.py SceneName
# Jupyter in Docker
docker run -it -p 8888:8888 manimcommunity/manim jupyter lab --ip=0.0.0.0
```
Image tags: `latest` (main), `stable`, `vX.Y.Z`. Note: `-p`/`-f` flags unsupported in Docker.

### Jupyter / Google Colab
```python
!sudo apt update && !sudo apt install libcairo2-dev texlive texlive-latex-extra texlive-fonts-extra texlive-latex-recommended texlive-science tipa libpango1.0-dev
!pip install manim
```
Use the `%%manim` cell magic:
```python
from manim import *
%%manim -qm -v WARNING SquareToCircle
class SquareToCircle(Scene):
    def construct(self):
        self.play(Create(Square()))
        self.play(Transform(Square(), Circle()))
```

### Verify
```bash
manim checkhealth
```

---

## 2. Scene & the Render Pipeline

### Scene lifecycle
Every animation lives in a `Scene` subclass with a `construct(self)` method. Manim calls, in order:
1. `setup()` — pre-construct hook (override for custom setup)
2. `construct()` — your code
3. `tear_down()` — post-construct cleanup

### Scene API
```python
self.add(*mobjects)            # place instantly (no animation)
self.remove(*mobjects)         # remove instantly
self.play(*animations, run_time=1, rate_func=smooth)  # animate
self.wait(duration=1)          # pause
self.wait_until(condition)     # pause until a function returns True
self.next_section(name=None)   # mark a section boundary
self.render(preview=False)     # render programmatically
```

### Scene constructor options
```python
Scene(
    renderer=None,
    camera_class=Camera,
    always_update_mobjects=False,  # re-run updaters even while waiting
    random_seed=None,             # deterministic randomness
    skip_animations=False,
)
```

### The render pipeline (what happens per `play`)
1. Manim computes the animation's start and end mobject states.
2. It interpolates between them over `frame_rate * run_time` frames.
3. Each frame is rendered to an image (Cairo) and written to a **partial movie file**.
4. After `construct()` finishes, all partials are concatenated via ffmpeg into the final video.

This is why caching works at the `play()` granularity — each play call is independently re-renderable.

### Programmatic rendering
```python
from manim import *
with tempconfig({"quality": "high", "background_color": WHITE}):
    scene = MyScene()
    scene.render()
```

---

## 3. Mobject & VMobject

### Hierarchy
```
Mobject (abstract — no visual shape)
├── VMobject (vectorized — Bézier curves, supports fill/stroke)
│   ├── Circle, Square, Rectangle, Triangle, Line, Dot, Arrow, ...
│   ├── Text, Tex, MathTex, MarkupText, Typst
│   ├── SVGMobject
│   └── VGroup (container of VMobjects)
├── ImageMobject (raster)
├── PMobject (point cloud — rarely used)
└── Group (generic container)
```

**Key rule:** only `VMobject` (and subclasses) support `set_fill` / `set_stroke`. Plain `Mobject` only has `set_color`.

### Creating & displaying
```python
circle = Circle()
self.add(circle)        # instant
self.remove(circle)     # instant
self.play(Create(circle))   # animated
```

### Styling (VMobject)
```python
mob.set_fill(color=RED, opacity=0.5)
mob.set_stroke(color=GREEN, width=3, opacity=1.0)
mob.set_color(BLUE)            # sets both fill and stroke
mob.set_sheen(factor=-0.3, direction=DR)  # directional gradient
mob.set_z_index(5)             # layering (higher = front)
```

### Transformations
```python
mob.shift(RIGHT * 2)
mob.move_to([1, 2, 0])
mob.next_to(other, LEFT, buff=0.5)
mob.to_edge(UP)
mob.to_corner(UL)
mob.scale(2, about_point=ORIGIN)
mob.scale(0.5, about_edge=RIGHT)
mob.rotate(PI / 4)                       # radians, about center
mob.rotate(PI / 4, axis=UP)              # 3D rotation
mob.rotate(45 * DEGREES)                 # degrees helper
mob.flip(LEFT)                           # mirror
```

### Coordinate getters
```python
mob.get_center(), get_top(), get_bottom(), get_left(), get_right()
mob.get_start(), get_end()               # for Line/Arrow
mob.get_boundary_point(direction)
mob.point_from_proportion(0.5)           # point along path
```

### Method chaining
Most mutators return `self`, so you can chain:
```python
square = Square().shift(RIGHT).rotate(PI/4).set_fill(RED, opacity=0.5)
```

---

## 4. Animation Fundamentals

### `.play()` vs `.add()` vs `.wait()`
| Method | Effect | Animated? |
|--------|--------|-----------|
| `self.add(mob)` | place mobject | no |
| `self.remove(mob)` | remove mobject | no |
| `self.play(anim)` | run animation | yes |
| `self.wait(n)` | pause n seconds | n/a |

### `.animate` syntax
Animates any mutating method call:
```python
self.play(square.animate.shift(RIGHT * 2))
self.play(square.animate.rotate(PI / 4))
self.play(text.animate.set_color(RED))
self.play(square.animate.shift(UP).rotate(PI / 2))   # chained
```
**Caveat:** `.animate` linearly interpolates point positions. For rotations this can distort shapes — prefer `Rotate(mob, angle)`. For path-following, use `MoveAlongPath` or `Transform(..., path_arc=...)`.

### `run_time` and `rate_func`
```python
self.play(Create(square), run_time=2, rate_func=linear)
```
- `run_time` — seconds (default 1)
- `rate_func` — easing function (default `smooth`). See `references/mobjects_animations.md` for the full list.

### Custom animations
Subclass `Animation` and implement `interpolate_mobject(alpha)` where `alpha` goes 0→1:
```python
class Count(Animation):
    def __init__(self, number: DecimalNumber, start: float, end: float, **kwargs):
        super().__init__(number, **kwargs)
        self.start, self.end = start, end

    def interpolate_mobject(self, alpha: float) -> None:
        value = self.start + (self.rate_func(alpha) * (self.end - self.start))
        self.mobject.set_value(value)
```

---

## 5. The CLI

### Basic form
```bash
manim [OPTIONS] FILE [SCENES...]
```

### Most-used flags
| Flag | Meaning |
|------|---------|
| `-p` | preview (open after render) |
| `-ql` `-qm` `-qh` `-qp` `-qk` | low/medium/high/2K/4K quality |
| `-o NAME` | output filename |
| `--format png\|mp4\|gif\|webm` | output format |
| `-t` | transparent background |
| `-s` | save last frame as PNG only (no video) |
| `-n A,B` | render only animations A..B (0-indexed) |
| `-a` | render all Scene classes in the file |
| `-c COLOR` | background color |
| `--disable_caching` | re-render everything |
| `--flush_cache` | delete cached partials first |
| `--save_sections` | output each section as a separate file |
| `-f` | open file browser at output location |
| `--verbosity DEBUG\|INFO\|WARNING\|ERROR` | log level |
| `--dry_run` | don't write files |

### Quality → resolution/fps
| Flag | Resolution | FPS |
|------|-----------|-----|
| `-ql` | 854×480 | 15 |
| `-qm` | 1280×720 | 30 |
| `-qh` | 1920×1080 | 60 |
| `-qp` | 2560×1440 | 60 |
| `-qk` | 3840×2160 | 60 |

### Subcommands
```bash
manim cfg write [--level user|cwd]   # write a config file
manim cfg show                        # show active config
manim init                            # scaffold a project
manim new [scene|project]             # create a scene/project
manim plugins                         # manage plugins
manim checkhealth                     # verify install
```

---

## 6. Configuration (ManimConfig & manim.cfg)

### Programmatic config
```python
from manim import config
config.background_color = WHITE
config.quality = "high"
config["frame_rate"] = 60
```

### Temporary config
```python
from manim import tempconfig
with tempconfig({"quality": "high", "background_color": WHITE}):
    MyScene().render()
```

### Config file (`manim.cfg`)
Place in your script's directory:
```ini
[CLI]
output_file = myscene
quality = high
background_color = WHITE
preview = True
save_as_gif = False
```

Precedence (low → high): library default → user-wide (`~/.config/manim/manim.cfg` or `%APPDATA%/Manim/manim.cfg`) → folder (`./manim.cfg`) → CLI flags.

### Notable config keys
`background_color`, `background_opacity`, `frame_height` (8), `frame_width` (~14.22), `frame_rate`, `pixel_width`, `pixel_height`, `quality`, `media_dir`, `video_dir`, `images_dir`, `tex_dir`, `disable_caching`, `flush_cache`, `transparent`, `output_file`, `save_as_gif`, `save_last_frame`, `from_animation_number`, `upto_animation_number`, `write_all`, `plugins`, `tex_template`, `tex_template_file`, `use_opengl_renderer`, `verbosity`.

---

## 7. Sections

Split a long video into chapters with `self.next_section(name)`:
```python
class MyScene(Scene):
    def construct(self):
        self.play(Create(Square()))
        self.next_section("intro")
        self.play(Transform(Square(), Circle()))
        self.next_section()
        self.play(FadeOut(Square()))
```
Render with `--save_sections` to get one file per section:
```
media/videos/.../sections/
  MyScene_0000.mp4
  MyScene_0001.mp4
  MyScene.json
```

---

## 8. Output & Media Directory

Default layout:
```
project/
├── scene.py
└── media/
    ├── videos/
    │   └── scene/
    │       ├── 480p15/SceneName.mp4
    │       ├── 720p30/SceneName.mp4
    │       └── 1080p60/SceneName.mp4
    ├── images/
    ├── text/
    └── Tex/
```

- **Single mp4**: default behavior — the final concatenated file is the mp4.
- **GIF**: `manim --format gif scene.py SceneName`
- **PNG last frame**: `manim -s scene.py SceneName`
- **Transparent background**: `manim -t scene.py SceneName` (outputs `.mov`/`.webm`, since mp4 doesn't support alpha).
- **Custom filename**: `manim -o myvideo scene.py SceneName`
- **Custom media dir**: set `config.media_dir` or use `--media_dir`.

### Caching
Each `play()` call is cached by a hash of its mobjects + params + config. On re-render, unchanged plays are skipped. Partial files live in `partial_movie_files/`.

- `--disable_caching` — force re-render of every play
- `--flush_cache` — delete cached partials before rendering
- `-n A,B` — render only plays A..B (useful for iterating on one section)

If output looks stale after edits, run with `--flush_cache` or `--disable_caching`.