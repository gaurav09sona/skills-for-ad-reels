# textmode.js API Cheatsheet

Quick reference for creating animated ASCII art. The full docs are at
https://code.textmode.art/docs/fundamentals — this covers what you need most.

**CDN**: `https://cdn.jsdelivr.net/npm/textmode.js@latest/dist/textmode.umd.js`

## Grid & Coordinates

The grid uses a **centered coordinate system** — `(0, 0, 0)` is the center.

```javascript
t.grid.cols  // number of character columns
t.grid.rows  // number of character rows
```

At fontSize 14 on 1280x720: ~91 cols, ~51 rows.

## Canvas Control

```javascript
t.background(r, g, b)    // fill entire canvas with an RGB color
t.background(r, g, b, a) // with alpha
t.clear()                 // clear all cells to transparent
```

## Cell Properties

These are **stateful** — they affect all subsequent drawing until changed.

```javascript
t.char(c)                  // set character ('█', '€', '#', etc.)
t.charColor(r, g, b)       // character (foreground) color, 0-255
t.charColor(r, g, b, a)    // with alpha
t.cellColor(r, g, b)       // cell background color
t.cellColor(r, g, b, a)    // with alpha
t.charRotation(degrees)    // rotate individual characters
t.flipX(true)              // flip character horizontally
t.flipY(true)              // flip character vertically
t.invert(true)             // swap char color and cell color
```

## Drawing Primitives

Shapes draw at the **current transform position**, not at absolute coordinates.
Use `translate()` to position them.

```javascript
t.point()                  // draw single cell at current position
t.rect(width, height)      // filled rectangle centered at position
t.line(x1, y1, x2, y2)    // line between two points
t.ellipse(width, height)   // filled ellipse
t.triangle(x1,y1, x2,y2, x3,y3)  // filled triangle
t.arc(width, height, startAngle, endAngle)  // arc segment
t.bezierCurve(x1,y1, cx1,cy1, cx2,cy2, x2,y2)  // cubic Bézier
t.lineWeight(weight)       // line thickness in cells
```

## Transforms

**Angles are in degrees** (not radians).

```javascript
t.push()                // save current state (properties + transforms)
t.pop()                 // restore saved state
t.translate(x, y, z)    // move origin (z for depth)
t.rotate(ax, ay, az)    // rotate around all axes at once (degrees)
t.rotateX(degrees)      // rotate around X axis
t.rotateY(degrees)      // rotate around Y axis
t.rotateZ(degrees)      // rotate around Z axis
```

Always pair `push()/pop()` to avoid transform leaks.

## Common Drawing Pattern

```javascript
const cols = t.grid.cols;
const rows = t.grid.rows;

for (let y = -Math.floor(rows/2); y <= Math.floor(rows/2); y++) {
  for (let x = -Math.floor(cols/2); x <= Math.floor(cols/2); x++) {
    t.push();
    t.translate(x, y, 0);
    t.char('█');
    t.charColor(r, g, b);
    t.cellColor(br, bg, bb);
    t.point();
    t.pop();
  }
}
```

Note: since the coordinate system is centered, loop from `-cols/2` to `cols/2`.

## Animation

In sketch.js, use the `frame` parameter (not `t.frameCount`):

```javascript
const TOTAL_FRAMES = 1800;
const time = frame / fps;                   // seconds elapsed
const progress = frame / TOTAL_FRAMES;      // 0→1 over animation
const wave = Math.sin(time * Math.PI * 2);  // 1Hz oscillation
```

## Framebuffers (Advanced)

Offscreen rendering for multi-pass effects:

```javascript
const fb = t.createFramebuffer({ width: cols, height: rows });
fb.begin();
// draw to framebuffer...
fb.end();
// draw framebuffer to main canvas
t.image(fb);
// or scaled: t.image(fb, width, height)
```

## Custom GLSL Shaders (Advanced)

Post-processing with GPU-accelerated shaders. Shaders output to 3 MRT
attachments: character data, primary color (foreground), secondary color
(background).

```javascript
const shader = t.createFilterShader(`#version 300 es
  precision highp float;
  in vec2 v_uv;
  uniform float u_time;
  layout(location = 0) out vec4 o_character;
  layout(location = 1) out vec4 o_primaryColor;
  layout(location = 2) out vec4 o_secondaryColor;
  void main() {
    float wave = sin(v_uv.x * 10.0 + u_time) * 0.5 + 0.5;
    o_primaryColor = vec4(vec3(wave), 1.0);
  }
`);
t.shader(shader);
shader.setUniform('u_time', time);
t.rect(t.grid.cols, t.grid.rows);
```

## Feedback Loops (Advanced)

Ping-pong between two framebuffers for trails and decay:

```javascript
const fbA = t.createFramebuffer({ width: cols, height: rows });
const fbB = t.createFramebuffer({ width: cols, height: rows });
// Each frame: swap buffers, render to one using the other as input
```

Access previous frame textures in shaders via:
- `u_previousCharTexture`
- `u_previousPrimaryTexture`
- `u_previousSecondaryTexture`

## Useful Unicode Characters

```
Blocks: █ ▓ ▒ ░ ▄ ▀ ▌ ▐ ■ □
Lines:  ─ │ ┌ ┐ └ ┘ ├ ┤ ┬ ┴ ┼
Dots:   · • ● ○ ◉ ◎
Arrows: ← → ↑ ↓ ↗ ↘ ↙ ↖
Stars:  ★ ☆ ✦ ✧ ⁕ ※
Math:   ∞ ∑ ∏ √ ∆ ∇ ≈ ≠
Misc:   ◆ ◇ ♦ ♢ ⬡ ⬢ ☰ ☱ ☲ ◐ ◑ € # % @ &
Braille: ⠁ ⠂ ⠄ ⡀ ⠈ ⠐ ⠠ ⢀ (256 Braille patterns: U+2800-U+28FF)
```

Braille characters give fine-grained "sub-cell" resolution.
Repeating simple characters (`€€€`, `###`, `%%%`) in zones creates
strong visual texture — more effective than mixing many characters randomly.
