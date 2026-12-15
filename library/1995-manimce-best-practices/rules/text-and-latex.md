---
name: text-and-latex
description: Text, MathTex, Tex, MarkupText — with the fragile bits called out.
metadata:
  tags: text, latex, mathtex, tex, markup, write, font
---

# Text and LaTeX

Two different rendering stacks:
- **`Text`, `MarkupText`** — rendered via Pango/Cairo. System fonts. For UI text, labels, narration.
- **`Tex`, `MathTex`** — rendered via LaTeX. For math, formulas, anything requiring real typesetting.

You cannot mix math syntax into `Text`. Use `MathTex` (math only) or `Tex` (mixed prose + math).

## Text basics

```python
Text("Hello", font_size=48, color=BLUE, weight=BOLD, slant=ITALIC)
```

Animate with `Write` (not `Create` — `Create` traces glyph outlines and looks ugly).

```python
self.play(Write(title))
self.play(FadeOut(title))
```

Font fallback is silent: if `font="Arial"` isn't installed, you get Pango's default with no warning. Verify your renderer has the font.

## MarkupText — multi-style in one mobject

Pango markup for mixed styles inline:

```python
MarkupText('regular <b>bold</b> <i>italic</i> <span fgcolor="yellow">colored</span>')
MarkupText('H<sub>2</sub>O and x<sup>2</sup>')
MarkupText("5 &gt; 3 and 2 &lt; 4")   # escape <, >, &
```

Use `MarkupText` when one chunk of text needs multiple styles. For all-one-style text, `Text` is simpler.

## MathTex vs Tex

- **`MathTex(r"E = mc^2")`** — content goes in math mode. **Default for all math.**
- **`Tex(r"The area is $A = \pi r^2$")`** — you control the mode with `$...$`. Use for prose that contains math.

**Always use raw strings (`r"..."`)** so Python doesn't swallow backslashes.

### Single-string vs multi-string MathTex

```python
# Single-string: plain math mode.
MathTex(r"x^2 + y^2 = z^2")

# Multi-string: wrapped in align*. Use & for alignment.
MathTex(
    r"a &= b + c \\",
    r"d &= e + f",
)
```

Don't mix them — putting `&` inside a single-string `MathTex` will fail to compile.

### Multi-fragment MathTex for coloring and animation

When you need to color or animate part of an equation, split it into fragments:

```python
eq = MathTex("a", "^2", "+", "b", "^2", "=", "c", "^2")
eq[0].set_color(RED)    # a
eq[3].set_color(BLUE)   # b
eq[6].set_color(GREEN)  # c
self.play(Write(eq))
```

Each string is a separate submobject (indexable via `eq[0]`, `eq[1]`, …).

### Coloring existing MathTex

Three approaches, from least to most reliable:

```python
# 1. By substring match — brittle when the substring appears multiple times.
eq = MathTex(r"e^{i\pi} + 1 = 0")
eq.set_color_by_tex(r"\pi", BLUE)

# 2. With explicit isolation — robust for repeated tokens.
eq = MathTex(
    r"e^x = x^0 + x^1 + \frac{1}{2}x^2",
    substrings_to_isolate=["x"],
)
eq.set_color_by_tex("x", YELLOW)

# 3. Pre-split fragments — most reliable; pairs well with TransformMatchingTex.
eq = MathTex(r"e^{", r"x", r"} = ", r"x", r"^0 + \cdots")
```

To debug which index is what, use `index_labels`:

```python
self.add(index_labels(eq[0]))
```

## Animating equation changes

Use `TransformMatchingTex` to morph shared glyphs between equations. Works best when both source and target are multi-fragment `MathTex` with matching fragment counts, or when `substrings_to_isolate` pre-splits common tokens on both sides.

```python
src = MathTex("a", "+", "b", "=", "c")
dst = MathTex("c", "=", "a", "+", "b")
self.play(TransformMatchingTex(src, dst))
```

If glyphs fly to seemingly random places, your fragments don't line up — see `pitfalls.md` #3.

## Custom LaTeX packages

```python
template = TexTemplate()
template.add_to_preamble(r"\usepackage{mathrsfs}\usepackage{physics}")
eq = MathTex(r"\mathscr{L}", tex_template=template)
```

Common packages worth adding: `amsmath`, `amssymb`, `mathtools`, `physics`, `bm`, `mathrsfs`.

## Sizing

```python
MathTex(r"E = mc^2", font_size=72)
MathTex(r"E = mc^2").scale(2)   # equivalent-ish; scale also affects stroke
```

Prefer `font_size` for initial creation; use `.scale()` for runtime adjustments.

## Best practices

1. Text → `Write`, not `Create`.
2. Math → `MathTex` with raw strings.
3. If you'll color or animate parts → pre-split into fragments.
4. Mixed prose + math → `Tex`.
5. Mixed styles in one block of prose → `MarkupText`.
6. For anything that will `TransformMatchingTex`, design both sides with matching fragments from the start.
