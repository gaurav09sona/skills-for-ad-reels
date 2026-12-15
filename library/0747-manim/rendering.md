# Rendering

Manim's CLI takes a Python file and a scene name, then writes a video (or image) to the `media/` directory. This skill never shells out to `manim` itself — it always **emits code and prints the command** so the user can run it in their own environment.

## Invocation

```bash
uv run manim [flags] <file.py> [SceneName ...]
```

If only one `Scene` is defined in the file, the name is optional. With multiple scenes, pass one or more names, or use `-a` to render all.

Prefer `uv run manim` over a bare `manim`: it works regardless of whether a venv is active, and matches `uv`-first Python project conventions.

Alternatives if `uv` isn't in play:

- `python -m manim ...` — works with any active venv.
- `manim ...` — if `manim` is on `PATH` (global install or activated venv).

## Quality presets

| Flag | Resolution | FPS | Folder |
|---|---|---|---|
| `-ql` (low) | 854×480 | 15 | `480p15` |
| `-qm` (medium) | 1280×720 | 30 | `720p30` |
| `-qh` (high) **← default** | 1920×1080 | 60 | `1080p60` |
| `-qp` (production) | 2560×1440 | 60 | `1440p60` |
| `-qk` (4K) | 3840×2160 | 60 | `2160p60` |

**Iteration workflow:** always use `-ql` while writing/debugging — it's an order of magnitude faster than the default `-qh`. Switch to `-qh` or `-qk` only for final output.

## Format

```bash
--format=mp4          # default
--format=gif
--format=webm
--format=mov          # implied by -t / --transparent
--format=png          # single-frame (implied by -s)
```

`-s` / `--save_last_frame` renders one frame (the last one) as a PNG — much faster than a full video when you just want a still.

## Preview

```bash
-p, --preview         # open the output in the default player after rendering
```

Combined with `-ql`: `uv run manim -pql scene.py MyScene` renders low-quality and plays it immediately. This is the "hot-reload" form.

## Output paths

Manim writes to `./media/` relative to where you run the command:

```
media/
├── videos/
│   └── <file_stem>/
│       └── <resolution>p<fps>/
│           ├── <SceneName>.mp4
│           └── partial_movie_files/...     # per-animation fragments (cached)
├── images/
│   └── <file_stem>/
│       └── <SceneName>.png
└── Tex/                                     # LaTeX intermediates
```

For `uv run manim -qh scene.py MyScene`, the output is `media/videos/scene/1080p60/MyScene.mp4`.

Override paths:

```bash
-o, --output_file=name.mp4         # just the filename (still in media/...)
--media_dir=./out                   # override the media/ root entirely
```

## Useful flags

| Flag | Purpose |
|---|---|
| `-p` | Preview (open player after rendering). |
| `-s` | Save last frame as PNG (skip video). |
| `-a` | Render **all** scenes in the file. |
| `-w` | Write to video file (default yes; only need this flag to override `-s`). |
| `-o NAME` | Custom output filename. |
| `-t` / `--transparent` | Transparent background (forces `.mov` output; or use `--format=webm`/`gif`). |
| `-c COLOR` / `--background_color COLOR` | Background color (e.g. `-c WHITE`, `-c "#1e1e2e"`). |
| `--renderer=cairo` (default) / `--renderer=opengl` | Backend. Cairo is default and more stable; OpenGL is faster but has known rough edges. |
| `--disable_caching` | Re-render every animation (bypasses `partial_movie_files` cache). |
| `--fps N` | Override FPS. |
| `-r W,H` / `--resolution W,H` | Custom resolution (when 16:9 doesn't fit). |
| `-n FROM,TO` | Render only animations in index range `FROM..TO`. |
| `--save_sections` | Write each `self.next_section(...)` block as its own file. |

## Common commands

```bash
# Iteration (fastest, playback after render):
uv run manim -pql scene.py MyScene

# Final video at 1080p60:
uv run manim -qh scene.py MyScene

# 4K with custom output name:
uv run manim -qk -o final.mp4 scene.py MyScene

# Animated GIF, medium quality:
uv run manim -qm --format=gif scene.py MyScene

# Just the last frame, as a PNG:
uv run manim -s -qh scene.py MyScene

# Transparent background (webm works everywhere; .mov is macOS-friendly):
uv run manim -t --format=webm scene.py MyScene

# Re-render without cache (debug stale frames):
uv run manim -ql --disable_caching scene.py MyScene
```

## Configuration

Three ways to configure (in order of precedence):

1. **Command-line flags.** Override everything.
2. **`manim.cfg`** in the project directory:

   ```ini
   [CLI]
   quality = high_quality
   preview = True
   background_color = WHITE
   media_dir = ./out
   ```
3. **In-code via the `config` object:**

   ```python
   from manim import config
   config.pixel_height = 2160
   config.pixel_width = 3840
   config.frame_rate = 60
   config.background_color = BLACK
   ```

   Set these at module top-level (or early in `construct`) for them to take effect.

## Transparent backgrounds

```bash
uv run manim -t scene.py MyScene             # writes .mov
uv run manim -t --format=webm scene.py MyScene
uv run manim -t --format=gif scene.py MyScene
```

`.mp4` does not support alpha channel; Manim silently switches to `.mov` when `-t` is used without an explicit format override.

## Jupyter

```python
%%manim -qm -v WARNING MyScene
class MyScene(Scene):
    def construct(self):
        self.play(Create(Circle()))
```

`%%manim` is the IPython magic — see `manim.utils.ipython_magic.ManimMagic.manim`. It supports the same flags as the CLI.

## Caching

Manim caches per-animation video fragments in `media/videos/<stem>/<res>/partial_movie_files/`. Identical animation calls reuse the cached clip. If you're seeing stale output, `--disable_caching` forces a fresh render.

## Common failures

- **"There are no scenes inside that module"** — see [gotchas.md](gotchas.md) (usually `construct` typo or a `manimgl` shadow install).
- **LaTeX errors** (`Tex` / `MathTex`) — see [gotchas.md](gotchas.md#tex--mathtex-failures).
- **Rendering is unexpectedly slow** — drop to `-ql` for iteration; `-qh` is the default but 10× slower.
- **"I changed my code but the output hasn't changed"** — likely a cache hit on an animation that still has the same signature. Pass `--disable_caching`.
