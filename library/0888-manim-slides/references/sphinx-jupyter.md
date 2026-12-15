# Sphinx directive and Jupyter / IPython magic

Both extras work only with Manim CE (not ManimGL).

## Sphinx directive

Render Manim Slides scenes inside Sphinx documentation.

### Install

```bash
pip install "manim-slides[sphinx-directive]"
```

### Configure

In `conf.py`:

```python
extensions = [
    # ... your other extensions ...
    "manim_slides.docs.manim_slides_directive",
]
```

### Use

```rst
.. manim-slides:: BasicExample
   :quality: low
   :config_options: controls=true slide_number=true
```

Or render from an external file:

```rst
.. manim-slides:: example.py:BasicExample
```

Inline content (defining the class within the rst block):

```rst
.. manim-slides:: BasicExample

   from manim import *
   from manim_slides import Slide

   class BasicExample(Slide):
       def construct(self):
           self.play(Write(Text("Hi")))
           self.next_slide()
           self.play(FadeOut(self.mobjects[0]))
```

### Options

| Option             | Default     | Effect                                                            |
|--------------------|-------------|-------------------------------------------------------------------|
| `:hide_source:`    | absent      | Hide the source code block.                                       |
| `:quality:`        | `low`       | `low` / `medium` / `high` / `fourk`.                              |
| `:ref_modules:`    | none        | Cross-reference module names.                                     |
| `:ref_classes:`    | none        | Cross-reference class names.                                      |
| `:ref_functions:`  | none        | Cross-reference function names.                                   |
| `:ref_methods:`    | none        | Cross-reference methods.                                          |
| `:template:`       | none        | Custom Jinja2 RevealJS template for this directive only.          |
| `:config_options:` | empty       | Space-separated `key=value` pairs (no `-c` prefix).               |

### Skipping renders

Set the Sphinx tag `skip-manim-slides` (e.g. `make html SPHINXOPTS="-t skip-manim-slides"`) or the `SKIP_MANIM_SLIDES` env var to skip all directive renders during a doc build.

## Jupyter / IPython magic

Run Manim Slides inside a notebook cell.

### Install

```bash
pip install "manim-slides[magic]"
```

### Activate

```python
%load_ext manim_slides.ipython.ipython_magic
```

(The package's `__getattr__` also auto-registers the magic when you import `from manim_slides import ManimSlidesMagic`.)

### Use

```python
%%manim_slides -ql BasicExample --manim-slides controls=true slide_number=true
from manim import *
from manim_slides import Slide

class BasicExample(Slide):
    def construct(self):
        self.play(Write(Text("Hi")))
        self.next_slide()
        self.play(FadeOut(self.mobjects[0]))
```

Anything before `--manim-slides` is forwarded to Manim CE as CLI flags. Anything after is forwarded to the RevealJS converter as `-c key=value` pairs.

### Embedded vs iframe

By default the deck is embedded as an `<iframe>`. Force data-URI embed (single HTML inlined):

```python
%%manim_slides --embed BasicExample --manim-slides ...
```

In Google Colab, embed mode is auto-enabled because Colab's iframe sandboxing breaks the default approach.

### Caveats

- Magic and Sphinx directive both require Manim CE; they fail with ManimGL.
- The notebook cell must define the `Slide` subclass from scratch each time (cells don't share namespace with the magic).
