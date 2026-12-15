# Manim setup reference

Verified on April 6, 2026 against:

- Stable documentation: <https://docs.manim.community/en/stable/installation/uv.html>
- GitHub repository: <https://github.com/ManimCommunity/manim>
- Latest GitHub release at verification time: `v0.20.1` on February 27, 2026

## Recommended install path

Manim Community currently recommends a `uv`-managed local project.

Core flow:

```bash
uv python install
uv init manimations
cd manimations
uv add manim
```

For local projects managed by this plugin, prefer a bare project:

```bash
uv init --bare --python 3.12 my-manim-project
cd my-manim-project
uv add manim
uv run manim checkhealth
```

## OS-specific prerequisites

### macOS

The current stable docs call out `cairo` and `pkg-config` as required native utilities before installing Manim:

```bash
brew install cairo pkg-config
```

Optional LaTeX for `MathTex` or `Tex`: install MacTeX.

### Linux

The current stable docs call out native build dependencies for `ManimPango` and `pycairo`.

Debian or Ubuntu:

```bash
sudo apt update
sudo apt install build-essential python3-dev libcairo2-dev libpango1.0-dev
```

Fedora:

```bash
sudo dnf install python3-devel pkg-config cairo-devel pango-devel
```

Arch:

```bash
sudo pacman -Syu base-devel cairo pango
```

Optional LaTeX for `MathTex` or `Tex`: install a TeX Live distribution.

### Windows

The stable docs say the main local project flow is:

```powershell
uv init manimations
cd manimations
uv add manim
```

Optional LaTeX for `MathTex` or `Tex`: install MiKTeX.

## Rendering

The upstream README example remains:

```bash
manim -p -ql example.py SquareToCircle
```

Inside a local `uv` project, prefer:

```bash
uv run manim -ql example.py SquareToCircle
```

## Notes

- Since Manim v0.19.0, the project uses `pyav` instead of requiring an external `ffmpeg` install for normal rendering workflows.
- If the user asks for the latest development version instead of the stable release, the stable docs currently recommend:

```bash
uv add git+https://github.com/ManimCommunity/manim.git@main
```
