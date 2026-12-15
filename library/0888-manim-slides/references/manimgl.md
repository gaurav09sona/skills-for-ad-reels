# ManimGL backend reference

Manim Slides supports two animation engines: Manim CE (default) and 3blue1brown's ManimGL. Manim CE is recommended for most users; ManimGL is best-effort.

This skill was last verified against `manim-slides==5.6.0` with `manimgl==1.7.2`.

## When to choose ManimGL

Prefer ManimGL only if:

- You are already authoring in ManimGL.
- You need a feature that exists only in ManimGL (interactive scene mode, certain camera tricks).

Otherwise, prefer Manim CE — it has a richer ecosystem (Sphinx directive, IPython magic, broader documentation).

## Install

```bash
pip install "manim-slides[manimgl]"
```

This pins `manimgl>=1.7.2` and `setuptools<81` (a hard constraint of older ManimGL releases).

## Imports

```python
from manimlib import *                   # was: from manim import *
from manim_slides import Slide           # unchanged
```

## Render

```bash
manim-slides render --GL slides.py SceneName
```

`manim-slides render` is a thin subprocess wrapper that auto-detects the backend by looking for `manim` / `manimlib` in `sys.modules`. Override with environment variables:

```bash
MANIM_API=manimlib FORCE_MANIM_API=1 manim-slides render slides.py SceneName
```

Valid values for `MANIM_API`: `manim`, `manimce`, `manimlib`, `manimgl`.

## Caveats

| Feature                         | CE  | ManimGL |
|---------------------------------|-----|---------|
| Sphinx `.. manim-slides::`      | ✅  | ❌      |
| IPython `%%manim_slides` magic  | ✅  | ❌      |
| `Scene.next_section()`          | ✅  | ❌      |
| Upstream `ConvertExample`       | ✅  | ❌      |
| Auto-split on `wait()`          | ✅  | ❌      |

### `wait()` is not animation-splitting on ManimGL

In Manim CE, `self.wait()` registers a no-op animation and Manim Slides treats it as a slide boundary candidate. ManimGL does NOT consider `wait()` an animation, so a slide that ends with `wait()` may collapse into the next.

**Workaround:** always end a segment with `self.play(...)` before `self.next_slide()`:

```python
# CE: works
self.wait(2)
self.next_slide()

# ManimGL: does NOT work — wait() doesn't count
self.wait(2)              # silently merged into next slide
self.next_slide()

# ManimGL: works
self.play(Wait(2))        # explicit Wait animation
self.next_slide()
```

### NumPy version

ManimGL `<1.7.1` requires an older NumPy. The `[manimgl]` extra avoids this by pinning `manimgl>=1.7.2`. If you must use older ManimGL, pin NumPy to `<1.25` in your environment.

## Reverse rendering

ManimGL's video pipeline differs from Manim CE's. Reverse rendering still works, but the deadlock workaround applies the same way:

```python
class MyTalk(Slide):
    max_duration_before_split_reverse = None
    skip_reversing = True
```

## CLI behaviour

ManimGL parses `sys.argv` on import (an unfortunate design choice). Manim Slides patches around this so that `manim-slides render --GL ...` works correctly. If you import ManimGL directly in your own scripts, you may need to clear `sys.argv` first.

## Diagnostics

```bash
manim-slides checkhealth
```

Prints the detected backends, Qt version, and Python paths.
