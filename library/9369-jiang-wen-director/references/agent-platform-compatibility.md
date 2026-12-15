# Agent Platform Compatibility

Use this file when outputs must work across Claude Code, OpenClaw, Hermes Desktop, Codex Desktop, or other local agent environments.

## Core Principle

Do not assume the chat UI can render every Markdown image format. Treat the filesystem as the source of truth and provide redundant viewing formats.

Default compatibility package for storyboard outputs:

```text
storyboards/
├── 04_分镜表_故事版.md
├── 04_分镜表_故事版_兼容版.md
├── 04_分镜表_故事版.html
├── panels/
│   ├── S001.svg
│   └── ...
└── panels_png/
    ├── S001.png
    └── ...
```

## Image Format Rules

- PNG is the default deliverable image format.
- Final storyboards and video grids should be colored cinematic keyframes unless the user explicitly requests pencil/line art.
- Wireframes, SVG sketches, or black-and-white blocking diagrams are not acceptable as final storyboards.
- SVG may be kept as editable source, but must not be the only image format.
- Markdown storyboards should use PNG paths.
- Compatibility Markdown should use absolute PNG paths.
- HTML should use relative PNG paths, so the project folder remains portable.
- If the environment does not render images inline, the files must still be openable directly from the file browser.

## Markdown Variants

### Standard Markdown

Use relative paths:

```markdown
![S001](panels_png/S001.png)
```

Best for:

- GitHub;
- local Markdown previewers;
- project portability.

### Compatibility Markdown

Use absolute paths:

```markdown
![S001](/absolute/path/to/storyboards/panels_png/S001.png)
```

Best for:

- Codex Desktop;
- agent chat surfaces that resolve absolute local image paths better than relative paths;
- ad hoc preview inside local desktop apps.

### HTML Preview

Create `04_分镜表_故事版.html` with:

```html
<img src="panels_png/S001.png" alt="S001">
```

Best for:

- Hermes Desktop file preview rail;
- browser preview;
- environments where Markdown image rendering is inconsistent.

## Claude Code

Claude Code is primarily a local coding agent using project files for context. Prefer:

- Markdown files with clear relative paths;
- PNG assets checked into the project folder;
- no reliance on chat-only rendering;
- concise directory maps so the agent can find files by path.

Deliver:

- `04_分镜表_故事版.md` with relative PNG paths;
- `panels_png/`;
- optional HTML preview.

## OpenClaw

OpenClaw-style environments often treat skills and memory as local Markdown/YAML files. Prefer:

- plain Markdown;
- local file paths;
- no hidden dependencies;
- no remote-only assets;
- PNG instead of SVG for display.

Deliver:

- portable project folder;
- relative PNG links in standard Markdown;
- absolute-path compatibility Markdown when the workspace path is known.

## Hermes Desktop

Hermes Desktop shares config, sessions, skills, and memory with Hermes CLI, and includes a file browser/preview-oriented workflow. Prefer:

- HTML preview for storyboard tables;
- local PNG assets;
- project-relative paths;
- clear optional gates before CLI/video execution.

Deliver:

- `04_分镜表_故事版.html`;
- `panels_png/`;
- Markdown source files.

## Required Checks

Before final delivery:

1. Count PNG panels and ensure it matches the shot count.
2. Confirm Markdown references `panels_png/*.png`, not only SVG.
3. Confirm storyboards are colored final keyframes, not rough line placeholders.
4. If 九宫格 was requested, confirm it is exactly 3x3: 9 equal tiles, no text, no numbers, no watermark.
5. Confirm compatibility Markdown uses absolute paths when the workspace path is known.
6. Confirm HTML exists and uses relative PNG paths.
7. Mention which file is best for each environment.
