---
name: html-2-video
description: Render a browser animation (HTML/CSS/JS) to a PNG frame sequence with transparent background, then encode to video with FFmpeg.
disable-model-invocation: true
allowed-tools: Bash(node *) Bash(npm *) Bash(npx *) Bash(ffmpeg *)
argument-hint: [html-file]
---

# Render Animation

Render a browser animation to a transparent PNG frame sequence, then encode to video. 

The render script is bundled at `${CLAUDE_SKILL_DIR}/render.js`.

## Step 0: Make animation

Maybe there's already an animation, if not, my preferred way of doing it is just a html file with CSS and JS in it + the images you need. SVGs can be generated as separate files if they are more complex than a simple pictogram. AI can easily make SVG for simple often-used vector graphics like desktop icons or shapes or symbols, and geometric shapes and stuff can be HTML elements often.

## Step 1: Render setup

Read the render script and animation HTML file and help user determine:

- **SELECTOR**: The outermost element containing the animation (e.g. `.scene`, `.container`). This crops output to just the animation.
- **DURATION**: When the last visual change ends. Look at CSS animation durations, setTimeout delays, sequencing logic. Add 200-500ms buffer.
- **WIDTH / HEIGHT**: Large enough that the SELECTOR element isn't clipped. Match the element's natural size.
- **SCALE**: Default 2 (retina). Use 1 for pixel art or if size matters.
- **FPS**: Default 60. Use 30 for simpler animations.
- **Artifacts to hide**: Look for replay buttons, debug overlays, cursors, watermarks — anything that shouldn't be in the final output. Remove or hide them in the HTML before rendering. The script already forces transparent background.

  For complex cases copy `render.js` and `package.json` from `${CLAUDE_SKILL_DIR}` into the working directory and edit them directly. Run `npm install && npx playwright install chromium` in the new location.

## Step 2: Render frames

```bash
cd "${CLAUDE_SKILL_DIR}"
SELECTOR=".scene" DURATION=3000 FPS=60 WIDTH=400 HEIGHT=500 SCALE=2 \
  node render.js /path/to/animation.html /path/to/output-frames
```

Verify the output looks correct — check an early, middle, and late frame.

## Step 3: Encode with FFmpeg

Ask the user what format they want. Use the FPS from Step 2 as the framerate. Common formats: WebM VP9 with alpha (web), ProRes 4444 with alpha (After Effects/Final Cut), MP4 without alpha (general use).

## Additional resources
- setup: node and ffmpeg, playwright and npm install[install-guide.md](install-guide.md)

