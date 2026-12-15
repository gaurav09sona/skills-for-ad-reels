---
name: highschool-math-lecture-development
description: "Use when working on highschool-math Manim lectures, reusable lib code, render.py entrypoints, absolute imports, namespace packages, or lecture/library tests."
argument-hint: "Lecture or library change to make"
---

# High School Math Lecture Development

## Overview

Use this skill to keep lecture work in this repository aligned with its preferred Python layout: namespace packages, lecture entrypoints in `lectures/`, reusable functions in `lib/`, and tests focused on library behavior.

## Non-Negotiables

- Do **not** create `__init__.py` files anywhere. Use namespace packages.
- Put project code only under `lectures/` or `lib/`.
- Use absolute imports only, such as `from lectures...` or `from lib...`.
- Do not put tests inside `lectures/`.
- Test reusable library code only; avoid direct tests of lecture scripts or Manim renders.
- Prefer functions. Use classes only for `dataclass` inputs/configuration objects or when a package convention requires a class.

## Directory Policy

Use this structure for new work:

```text
lectures/
  lecture_1/
    main.py
lib/
  geometry/
    vectors.py
  rendering.py
tests/
  test_vectors.py
render.py
```

Guidelines:

- Each lecture lives in `lectures/<lecture_name>/main.py`.
- Keep lecture folders code-light. Add code files beside `main.py` only when the code is lecture-specific and not reusable.
- Reusable code belongs in `lib/`, grouped by feature.
- Prefer one file per feature, for example `lib/geometry/vectors.py` or `lib/scene_text.py`.
- Do not introduce `src/` or package-name directories for new project code.

## Lecture Entrypoint Contract

Each lecture `main.py` must expose a `render` function. The root `render.py` command should load that function and call it, so a lecture can be rendered with a command shaped like:

```text
python ./render.py lecture_1
```

Expected pattern:

```python
def render() -> None:
    ...
```

If render inputs become complex, group them into a dataclass from `lib/`:

```python
from lib.rendering import RenderOptions


def render(options: RenderOptions) -> None:
    ...
```

The root `render.py` should resolve lecture names with absolute module paths, typically by importing `lectures.<lecture_name>.main` and calling its `render` function.

Keep lecture files thin:

1. Parse or receive render options.
2. Compose lecture-specific scene steps.
3. Delegate reusable calculations, styling, and helpers to `lib/`.

If Manim requires a `Scene` subclass, treat that class as package-convention code and keep the surrounding lecture logic function-first.

## Reusable Library Code

Move code to `lib/` when it is useful to more than one lecture or easy to test independently.

Library functions should be small and focused:

- Prefer at most three inputs.
- If a function needs many related inputs, group them into a `@dataclass` configuration object.
- Name functions by what they return or do.
- Keep feature files cohesive; split a file when it begins covering multiple feature groups.

Example:

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class LabelStyle:
    color: str
    font_size: int


def build_axis_label(text: str, style: LabelStyle) -> str:
    ...
```

## Import Policy

Use absolute imports from repository roots:

```python
from lib.geometry.vectors import normalize_vector
from lectures.line_perpendicular_plane.main import render
```

Avoid:

```python
from .vectors import normalize_vector
from ..lib.geometry import normalize_vector
```

When adding tooling or configuration, ensure `lectures/`, `lib/`, and `tests/` are the import and lint roots instead of `src/`.

## Testing Policy

Tests live only in `tests/` and should target reusable `lib/` behavior.

Do:

- Test math, geometry, layout calculations, configuration builders, and pure helper functions in `lib/`.
- Keep tests deterministic and independent of Manim rendering output.
- Use absolute imports from `lib...`.

Avoid:

- Tests under `lectures/`.
- Direct tests importing lecture `main.py` files.
- Snapshot or pixel tests of rendered videos unless the user explicitly asks for render verification.

## Development Procedure

1. Decide whether the change is lecture-specific or reusable.
2. Put lecture-specific orchestration in `lectures/<lecture_name>/main.py`.
3. Put reusable behavior in a focused `lib/` feature file.
4. Keep function signatures simple; create dataclass inputs for grouped parameters.
5. Use absolute imports from `lectures...` or `lib...`.
6. Add or update tests only for `lib/` behavior.
7. Run the project quality gates relevant to changed files.

## Quality Checklist

- [ ] No `__init__.py` files were added.
- [ ] New project code is under `lectures/` or `lib/` only.
- [ ] Each lecture has `main.py` with a `render` function.
- [ ] Reusable code is extracted to `lib/` by feature.
- [ ] Imports are absolute.
- [ ] Tests are in `tests/` and cover library code only.
- [ ] Classes are limited to dataclasses, configuration objects, or package-required conventions.

## Common Mistakes

| Mistake | Fix |
| --- | --- |
| Adding `__init__.py` to make imports work | Configure roots and rely on namespace packages. |
| Creating `src/highschool_math/...` | Move reusable code to `lib/` and lecture code to `lectures/`. |
| Putting reusable helpers in a lecture file | Extract them to a focused `lib/` feature file. |
| Testing lecture scripts directly | Test the underlying `lib/` functions instead. |
| Using relative imports | Replace with absolute imports from `lectures...` or `lib...`. |
| Creating classes for ordinary helpers | Use functions; use dataclasses only for grouped inputs/config. |