# Performance and large-presentation tips

Cribbed from manim-slides' [`large_presentation_tips`](https://manim-slides.eertmans.be/latest/reference/large_presentation_tips.html) and from `Slide` class internals. Apply when iteration becomes painful (>30s renders, >100 slides, multi-minute reverse renders).

## Class-level knobs

```python
class MyTalk(Slide):
    skip_reversing = True                    # don't render reversed video
    max_duration_before_split_reverse = None # disable parallel reverse split
    disable_caching = False                  # leave True for iteration; disable for reproducible CI renders
    flush_cache = False                      # flush Manim's cache every render
    num_processes = None                     # override CPU parallelism
```

- **`skip_reversing = True`** — set this if you only export to RevealJS HTML, PPTX, or PDF (none of those replay video in reverse). Halves the render time of every animation.
- **`max_duration_before_split_reverse = None`** — set this if reverse rendering hangs or deadlocks. The default 4-second split tries to parallelize reversal of long videos, which is the source of the deadlock.

## Render flags

```bash
# Fast iteration: low quality, low frame rate, no caching surprises
manim-slides render -ql --fps=10 --disable_caching slides.py MyTalk

# Render only animations 0..5 (debug a specific section)
manim-slides render -ql -n 0,5 slides.py MyTalk
```

## Splitting one big presentation into many `Slide` subclasses

The render time of a single class scales superlinearly because Manim re-parses everything. Split your deck:

```python
class Intro(Slide):
    def construct(self):
        ...
        # last next_slide() omitted; class boundary acts as one

class Methods(Slide):
    def construct(self):
        ...

class Results(Slide):
    def construct(self):
        ...
```

Then render and concatenate at convert time:

```bash
manim-slides render slides.py Intro Methods Results
manim-slides convert Intro Methods Results out.html
```

`build.py` handles this directly — pass multiple scene names:

```bash
python3 scripts/build.py slides.py Intro Methods Results
```

## Parallel render across classes

`manim-slides render` does not parallelize across classes natively. Run them in parallel processes with separate media dirs to avoid file collisions:

```bash
manim-slides render slides.py Intro --media_dir media_intro &
manim-slides render slides.py Methods --media_dir media_methods &
manim-slides render slides.py Results --media_dir media_results &
wait
```

Then convert. The default `--folder` is `./slides`, which all three writes to without collision (each scene has its own `<scene>.json`).

## TeX vs Text while iterating

LaTeX rendering dominates iteration time. Use plain `Text` while iterating; switch to `Tex` / `MathTex` only for the final render.

```python
# Iteration mode
title = Text("E = m c^2")

# Final mode
title = MathTex(r"E = m c^2")
```

## Caching gotchas

- `disable_caching = True` forces a full re-render every time. Avoid during iteration; turn on only for reproducible builds.
- `flush_cache = True` clears Manim's cache on each invocation. Use sparingly.

## Reverse-rendering deadlock

Symptom: `manim-slides render` hangs at "Reversing animation N/M" indefinitely on long videos. Two fixes:

1. **`max_duration_before_split_reverse = None`** — disables the parallel split that causes the deadlock.
2. **`skip_reversing = True`** — never reverse-render at all (safe if you don't use the Qt presenter's reverse key, or if you only export to HTML/PPTX/PDF).

## Background music / large media

If the deck is dominated by long external videos (`src=Path(...)`), use `--no-one-file` so the videos are not base64-inlined. The HTML stays small; ship the `<output>_assets/` directory next to the HTML.
