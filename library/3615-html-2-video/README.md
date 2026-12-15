# html-2-video

Claude Code skill that renders browser animations to video with alpha channel transparency.

Captures any HTML/CSS/JS animation as a PNG frame sequence by spoofing the browser's clock, then encodes with FFmpeg.

## Install

```bash
git clone https://github.com/gherghett/html-2-video.git ~/.claude/skills/html-2-video
```

### Prerequisites

- Node.js 18+ (recommend [nvm](https://github.com/nvm-sh/nvm))
- FFmpeg (`brew install ffmpeg` / `apt install ffmpeg`)

Dependencies are installed automatically on first use.

## Usage

In Claude Code:

```
/html-2-video ./my-animation.html
```

Claude will analyze the animation, determine capture settings, render frames, and help you encode to video.
