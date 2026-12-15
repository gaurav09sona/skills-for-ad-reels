# Gotchas

Expanded version of the top-5 from [SKILL.md](SKILL.md) plus debugging hints for less common failure modes. When a Manim scene misbehaves, read this file first.

## Black frame / "no scenes found"

If your render produces a black frame or Manim complains *"there are no scenes inside that module"*:

1. **Typo in `construct`.** The entry point is spelled exactly `construct`, takes `self`, and lives on a class that inherits from `Scene` (or a subclass like `ThreeDScene`):

   ```python
   class MyScene(Scene):
       def construct(self):   # NOT Construct, setup, build, run, main
           ...
   ```
   Manim silently renders nothing when the method isn't there.

2. **Missing `self.play` / `self.add`.** An empty `construct` body renders a valid-but-empty scene.

3. **Wrong `manim` executable.** If you previously had `manimgl` (3b1b's version) installed, its `manim` binary may shadow the Community one. Run `manim --version` — the output should start with `Manim Community v…`. If not, reinstall, use `manimce` instead of `manim`, or invoke `python -m manim` directly.

4. **File not saved.** Obvious but common: unsaved edits = old code rendered.

## `Tex` / `MathTex` failures

These classes shell out to LaTeX to render SVG. They have the largest surface area for environment-related failures.

- **"LaTeX not installed"** — install a TeX distribution (TeX Live, MiKTeX, MacTeX). The `manim` install does *not* bundle LaTeX.
- **"PDF→SVG conversion failed"** — your `dvisvgm` needs PostScript specials support:
  ```bash
  dvisvgm --version    # must be ≥ 2.4
  dvisvgm -l            # output must include "ps  dvips  PostScript specials"
  ```
  On macOS with MacTeX this usually works out of the box. On Linux you may need to point `dvisvgm` at Ghostscript via `export LIBGS=/path/to/libgs.so`.
- **Missing fonts / characters** — `fmtutil-sys --all` rebuilds LaTeX font tables; often fixes "letter missing from output" issues.
- **Extra LaTeX packages** — wrap with a custom `TexTemplate`:
  ```python
  t = TexTemplate()
  t.add_to_preamble(r"\usepackage{mathrsfs}")
  Tex(r"$\mathscr{H}$", tex_template=t)
  ```
- **Always use raw strings.** `Tex(r"\LaTeX")` not `Tex("\LaTeX")` — the second is a syntax bug waiting to happen.

**When LaTeX is unavailable:** switch to `Text(...)` (Pango renderer, ships with `manimpango`, zero LaTeX dependencies). You lose math typesetting but gain full Unicode support.

## `.animate` composition rules

`obj.animate` is a magic property that captures subsequent method calls and replays them as an animation. It has sharp edges:

- **One `.animate` per mobject per `play()`.** This fails quietly:
  ```python
  self.play(sq.animate.shift(UP), sq.animate.rotate(PI/4))   # BAD
  ```
  Chain instead:
  ```python
  self.play(sq.animate.shift(UP).rotate(PI/4))               # GOOD
  ```

- **`.animate` interpolates endpoints, not the path.** Rotating 180° with `.animate.rotate(PI)` produces the same start and end state — so Manim sees no change and the square "contracts" instead of rotating. For genuine rotation, use the explicit `Rotate(obj, PI)` animation.

- **`.animate` with method chains runs each method in the final state only.** `sq.animate.shift(UP).scale(2)` scales the already-shifted square — this is usually what you want, but be aware.

## Mobject aliasing — `.copy()` matters

```python
square = Square()
self.play(Transform(square, Circle()))   # `square` now HAS the circle's points
self.play(square.animate.shift(UP))      # shifts the (now-circular) `square`
```

After `Transform(a, b)`, `a` is the scene-displayed object — `b` was merged into it. To keep the original shape for reuse, always `.copy()`:

```python
square = Square()
self.play(Transform(square.copy(), Circle()))   # original `square` unchanged
```

Same applies when stashing references in containers — `VGroup(obj, obj)` holds two references to the same mobject, not two independent copies.

## Z-order / layering

- The draw order follows `self.add` call order: the **last** `add` sits on top.
- Rearrange with `mobj.bring_to_front()`, `mobj.send_to_back()`, or `mobj.set_z_index(n)` (higher z = in front).
- For `ThreeDScene` heads-up display (labels that should not rotate with the scene), use `self.add_fixed_in_frame_mobjects(label)` — otherwise the label spins with the 3D camera.

## Updaters

`obj.add_updater(fn)` runs `fn(obj)` (or `fn(obj, dt)`) every frame. Notes:

- **Signature depends on arity.** `add_updater(lambda m: ...)` is called with the mobject; `add_updater(lambda m, dt: ...)` also receives the frame delta (use `dt` when you want time-based behaviour, which also prevents Manim from caching the frame).
- **Updaters keep running during animations.** If an updater fights the animation (e.g. a `next_to` updater while you're explicitly moving the object), call `obj.suspend_updating()` before the `play()` and `obj.resume_updating()` after, or `obj.clear_updaters()` when done.
- **Time-based updaters trigger non-static waits.** `self.wait()` normally freezes a single frame; if any visible mobject has a `dt`-updater, the wait renders real frames — expect larger output files.

## `Text` vs. `Tex` vs. `MathTex` vs. `MarkupText`

| Need | Class | Requires LaTeX? |
|---|---|---|
| Plain text, Unicode | `Text("Hello 你好")` | No |
| Text with inline color spans, underline, etc. | `MarkupText('<span fgcolor="red">red</span> text')` | No |
| Prose mixed with math | `Tex(r"Let $x \in \mathbb{R}$.")` | Yes |
| Pure math | `MathTex(r"\int_0^1 x^2\,dx")` | Yes |

Mixing them in a `VGroup(...)` is fine — they're all mobjects.

## `manimgl` vs. `manim` (ManimCE)

Two unrelated projects share the name "Manim":

- **ManimCE** (this skill) — Community-maintained fork, `pip install manim`, imported via `from manim import *`.
- **manimgl** — 3b1b's personal version, `pip install manimgl`, different imports and API.

Tutorials and videos may target either. Symptoms of mixup: `CONFIG = {...}` dictionaries (manimgl style, removed from ManimCE in v0.2.0), unfamiliar class names, or `manim --version` not starting with `Manim Community`.

This skill targets **ManimCE only**. If the user explicitly wants manimgl, point them at 3b1b's docs.

## Colors

- Named constants: `RED`, `BLUE`, `GREEN`, `YELLOW`, `PINK`, `PURPLE`, `ORANGE`, `WHITE`, `BLACK`, `GRAY`, plus shade variants (`RED_A`…`RED_E`, where `_A` is lightest and `_E` darkest). Full list in `manim.utils.color.manim_colors`.
- Hex strings work: `Circle(color="#81b29a")`.
- Gradients: `VGroup.set_color_by_gradient(RED, BLUE)` or `Text("...", gradient=(RED, BLUE))`.

## Coordinate space defaults

- Scene is **8 units tall, ~14.22 units wide** (16:9 ratio). Origin is the center of the frame.
- `UP = [0, 1, 0]`, `RIGHT = [1, 0, 0]`, `OUT = [0, 0, 1]` (out of screen). Diagonals: `UL`, `UR`, `DL`, `DR`.
- Top-left corner is at `[-14.22/2, 4, 0]`.

When `.get_center()`, `.get_top()`, etc. return coordinates, they're 3-element arrays even in 2D scenes (the z-component is 0).
