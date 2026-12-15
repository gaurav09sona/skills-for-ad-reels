# Sketch Contract

This defines the interface between your art code and the rendering pipeline.
Your `sketch.js` must follow this contract exactly to work in both the browser
preview and the Remotion video renderer.

## Exports

Your sketch.js must export exactly two things using ES module syntax:

```javascript
export const config = {
  width: 1280,       // Canvas width in pixels (match video dimensions)
  height: 720,       // Canvas height in pixels
  fontSize: 14,      // Cell size in pixels (determines grid dimensions)
  frameRate: 60,     // Frames per second
};

export function draw(t, frame, fps) {
  // t     = textmode.js instance (already created and configured)
  // frame = integer frame number, 0-based (controlled externally)
  // fps   = frames per second (matches config.frameRate)

  t.background(32); // clear with space character
  // ... your art here
}
```

## Frame Budget

**You have exactly 3600 frames (60 seconds at 60fps).** `frame` ranges from
0 to 3599. Design your animation to fill this duration — calibrate all timing
(gravity, ramps, delays, transitions) against 3600 total frames.

## Rules

1. **Always use `frame`, never `t.frameCount`**. The frame number is controlled
   externally — by the browser preview loop or by Remotion's renderer.

2. **`frame` ranges from 0 to 5399.** Design your animation to look good across
   the full 60 seconds, and to look good frozen at frame 3599 (the final frame
   may be held briefly during the fade-to-black transition).

3. **No side effects on import**. Do not create a textmode instance, start a
   loop, or manipulate the DOM. You only define `config` and `draw`. The host
   environment handles setup.

4. **`draw` is called once per frame**. Do not set up your own animation loop.

5. **Stateful animation is encouraged.** Your draw function can and should
   mutate state between frames — particle positions, velocities, accumulated
   trails, feedback buffers. This is how you create animations with memory,
   emergence, and narrative arc. Note: since draw is called at exactly 60fps,
   tune your physics/accumulation constants to resolve within 3600 steps.

5. **All textmode.js methods are available on `t`**. See textmode-api.md for
   the full API reference.

6. **Grid dimensions** depend on fontSize. At fontSize 14 on a 1280x720 canvas,
   expect approximately 91 columns and 51 rows. Access via `t.grid.cols` and
   `t.grid.rows`.

## Animation Timing Helpers

```javascript
const TOTAL_FRAMES = 3600;

// Time in seconds since start
const time = frame / fps;

// 1Hz oscillation (one full cycle per second)
const wave = Math.sin(time * Math.PI * 2);

// Normalized progress through entire animation (0 to 1)
const progress = frame / TOTAL_FRAMES;

// Ping-pong (0→1→0) over the animation
const pingPong = 1 - Math.abs(2 * progress - 1);
```

## Quality Baseline Example

This example demonstrates the minimum quality bar: every cell has both
charColor and cellColor, colors are bold and multi-hued, characters vary
by zone, and animation is smooth.

**This is a technical quality reference, not a compositional template.**
Do not copy this structure. See art-guidelines.md for the full range of
rendering approaches — field-based math is only one of many.

```javascript
export const config = {
  width: 1280,
  height: 720,
  fontSize: 14,
  frameRate: 60,
};

const TOTAL_FRAMES = 3600;
const CHARS = ['€', '#', '%', '●', '○'];

export function draw(t, frame, fps) {
  t.background(0, 0, 0);
  const time = frame / fps;
  const halfCols = Math.floor(t.grid.cols / 2);
  const halfRows = Math.floor(t.grid.rows / 2);

  for (let y = -halfRows; y <= halfRows; y++) {
    for (let x = -halfCols; x <= halfCols; x++) {
      const dist = Math.sqrt(x * x + y * y);
      const angle = Math.atan2(y, x);

      // Layered sine waves for smooth color gradients
      const w1 = Math.sin(dist * 0.2 - time * 2);
      const w2 = Math.sin(angle * 3 + time * 1.5);
      const w3 = Math.sin(x * 0.15 + y * 0.1 + time);

      // Multi-hue palette: green → cyan → purple → orange
      const hue = (w1 + w2) * 0.5;
      const r = Math.floor(180 + hue * 60 + w3 * 30);
      const g = Math.floor(200 + w2 * 55 - w1 * 30);
      const b = Math.floor(220 + w1 * 35 + w2 * 20);

      // Cell background: darker version of foreground
      const bgR = Math.floor(r * 0.15);
      const bgG = Math.floor(g * 0.15);
      const bgB = Math.floor(b * 0.15);

      // Character zones based on wave phase
      const charIdx = Math.floor((w1 + 1) * 2.5) % CHARS.length;

      t.push();
      t.translate(x, y, 0);
      t.char(CHARS[charIdx]);
      t.charColor(r, g, b);
      t.cellColor(bgR, bgG, bgB);
      t.point();
      t.pop();
    }
  }
}
```

## Why This Contract Exists

In **preview mode**, the HTML wrapper uses wall-clock time to compute the frame
number at 60fps, ensuring consistent playback speed regardless of display
refresh rate.

In **Remotion mode**, the renderer creates a textmode instance in `noLoop()` mode
and calls `draw(t, remotionFrame, 60)` for each video frame, then captures it.
This ensures frame-accurate rendering for the final mp4.

By using the `frame` parameter instead of `t.frameCount`, the same sketch.js
works perfectly in both contexts.
