# PPTX / PDF / ZIP export

Manim Slides supports four export targets: HTML (RevealJS), PPTX, PDF, and a ZIP wrapper around HTML.

## Choosing a target

| Target | Use when                                                                                  |
|--------|-------------------------------------------------------------------------------------------|
| HTML   | Default. Web-deliverable, supports loops/auto-play/notes. Use `--one-file` to share.      |
| PPTX   | Audience requires PowerPoint or LibreOffice Impress.                                      |
| PDF    | Static fallback (no animations). Useful for sharing as a paper handout.                   |
| ZIP    | HTML + assets wrapped into a single archive. All RevealJS options apply.                  |

## PPTX

```bash
manim-slides convert SceneName out.pptx --to=pptx
```

| `-c` key             | Default                        | Notes                                                                                       |
|----------------------|--------------------------------|---------------------------------------------------------------------------------------------|
| `left`               | `0`                            | Slide offset (EMUs; 9525 EMUs/pixel).                                                       |
| `top`                | `0`                            | Slide offset.                                                                               |
| `width`              | `1280`                         | Slide width in pixels. Should match the rendered video resolution.                          |
| `height`             | `720`                          | Slide height in pixels.                                                                     |
| `auto_play_media`    | `true`                         | Auto-play videos on slide entry.                                                            |
| `poster_frame_image` | `null`                         | Path to an image used as the poster for every slide. Default = first frame of each slide.   |

Behavior:

- Notes are inserted as **plain text** into the PPTX `notes_text_frame` (Markdown is NOT rendered by PowerPoint).
- `loop=True` segments use `repeatCount="indefinite"` on the underlying timing element.
- `src=image_path` slides become static `add_picture` calls (no video).
- Long-running PPTX presentations have a known PowerPoint memory issue (#392 upstream); workarounds: lower video quality, fewer slides, disable hardware acceleration in PowerPoint.

## PDF

```bash
manim-slides convert SceneName out.pdf --to=pdf
```

| `-c` key       | Default        | Notes                                                                          |
|----------------|----------------|--------------------------------------------------------------------------------|
| `frame_index`  | `last`         | `last` or `first`. Which video frame to capture per slide.                     |
| `resolution`   | `100.0`        | DPI used by Pillow when saving.                                                |

Behavior:

- One static page per slide (no animation, no looping).
- Speaker notes are NOT included.
- Use this only as a static fallback (e.g., handout). For an animated PDF-like flow, render to HTML and use the browser's print-to-PDF.

## ZIP

```bash
manim-slides convert SceneName out.zip --to=zip
```

`HtmlZip` extends `RevealJS`, so all the HTML `-c` options apply (`reveal_theme`, `transition`, etc.). The output is a `.zip` archive of the HTML + assets dir.

## Discovering options

Each target has its own `--show-config`:

```bash
manim-slides convert --to=pptx --show-config
manim-slides convert --to=pdf --show-config
manim-slides convert --to=zip --show-config
```

## `build.py` and non-HTML targets

`build.py` is RevealJS-specific. For PPTX / PDF / ZIP, call `manim-slides convert` directly (the SKILL.md `Makefile` template includes `make pptx` and `make pdf` targets).
