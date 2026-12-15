# Remotion Integration Guide

How the pre-built Remotion template works. You should not need to modify the
template — just provide `sketch.js` and `vision.json`.

## Video Specifications

- **Resolution**: 1280x720
- **FPS**: 60
- **Duration**: ~2 minutes (varies with text length)
- **Audio**: Silent
- **Format**: mp4 (H.264)

## Frame Budget

| Scene | Frames | Duration | Notes |
|-------|--------|----------|-------|
| VisionScene | dynamic | varies | Typewriter effect + 3s hold (computed from text length) |
| Fade transition | 90 | 1.5s | Overlaps adjacent scenes |
| ArtScene | 3600 | 60s | Your textmode.js art |
| Fade-to-black | 60 | 1s | Overlaps adjacent scenes |
| Black hold | 180 | 3s | Clean loop point |

Your sketch gets exactly 3600 frames (60 seconds). Design your animation
to fill this duration.

## Scene Architecture

### VisionScene

- Black background, Caveat Google Font (loaded via @remotion/google-fonts)
- Typewriter effect: characters appear one at a time
- First vision sentence types out, brief pause, second sentence below
- Blinking block cursor during typing
- Retro terminal aesthetic with artsy warmth

### ArtScene (iframe bridge)

The template renders your art via an iframe containing `art-bridge.html`:

1. `ArtScene.tsx` renders an `<iframe>` pointing to `public/art-bridge.html`
2. `art-bridge.html` loads textmode.js from CDN and your `sketch.js` from `public/`
3. It creates a textmode instance in `noLoop()` mode
4. For each Remotion frame, `ArtScene.tsx` sends `postMessage({type:"render-frame", frame})`
5. The iframe calls `draw(t, frame, fps)`, triggers `t.redraw()`
6. The iframe posts back `{type:"frame-rendered"}`
7. `ArtScene.tsx` uses `delayRender()`/`continueRender()` to wait for each frame

### FadeToBlack

Simple black `AbsoluteFill`. Combined with the fade transition, this creates
a smooth fade-out for clean looping.

### TransitionSeries

Scenes are composed with Remotion's `TransitionSeries` using `fade()` transitions
and `linearTiming()`.

## Render Pipeline

The `scripts/render.sh` script handles everything:

1. Runs `scripts/ensure-remotion.sh` to install deps if needed
2. Copies `sketch.js` from the gallery run folder to `assets/remotion-template/public/`
3. Reads `vision.json` and constructs Remotion props JSON
4. Runs `npx remotion render ClawDrawsClaw <output-path> --props=<json>`

## Troubleshooting

**Render hangs**: The iframe bridge might not be responding. Check that sketch.js
has valid ES module exports and no syntax errors.

**Black frames in art section**: sketch.js might be throwing an error. Test in
the browser preview first.

**WebGL2 errors**: Remotion's headless Chromium should support WebGL2. If not,
try adding `--gl=angle` to the render command.

**Font not loading**: VisionScene uses @remotion/google-fonts which bundles fonts
locally — no network needed during render.
