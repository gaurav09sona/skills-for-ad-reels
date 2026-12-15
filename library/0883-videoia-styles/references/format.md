# Animation format

A scene is a JSON with the drawing (SVG) and keyframe tracks. There is no code: only shapes and numbers.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#1b2133",
  "svg": "<rect width='1080' height='1400' fill='#3a4258'/><g id='doorknob'><circle cx='610' cy='980' r='26' fill='#f3dfb0'/></g>",
  "tracks": [
    { "target": "doorknob", "origin": [610, 980], "easing": "ease-in-out",
      "keyframes": [ { "t": 0.4, "rotate": 0 }, { "t": 1.0, "rotate": 28 }, { "t": 1.6, "rotate": 0 } ] }
  ],
  "grain": true,
  "vignette": true,
  "sons": [ { "t": 1.0, "som": "clique" } ]
}
```

| Field | What it is |
|---|---|
| `version` | Always `1`. |
| `duration` | Seconds the animation was designed for (1 to 120). If the final scene is shorter or longer, the player stretches or shrinks time proportionally. |
| `background` | Background color `#rrggbb` (6 digits). |
| `svg` | The elements **inside** the `<svg>` (without the `<svg>` tag itself). Up to 300,000 characters. |
| `tracks` | Up to 60 tracks; each one moves a `<g id>` of the drawing. |
| `grain` | Film grain on top (default `true`). Each style says whether to turn it on or off. |
| `vignette` | Darkened corners (default `true`). |
| `sons` | Optional: up to 24 sound effects on the animation's timeline (see below). Players without sound ignore it. |

The field names `sons` / `som` are Portuguese because the format comes from VídeoIA; keep them as they are.

## Screen

- Vertical 9:16 (Shorts, Reels, TikTok): viewBox `0 0 1080 1920`.
- Horizontal 16:9: viewBox `0 0 1920 1080`.
- (0,0) is the top-left corner; y grows downward.
- The player draws a screen-sized `<rect>` with the `background`, then your `svg`, then the vignette and grain.
- In vertical video, captions usually take the bottom band (y from 1450 to 1750): keep it free of anything
  important. Styles with a caption label (adesivos, caderno) reserve y from 1300 to 1600.

## Tracks and keyframes

```json
{ "target": "arm", "origin": [420, 980], "easing": "ease-out", "repeatUntil": 3.2,
  "keyframes": [ { "t": 0, "rotate": 0, "opacity": 1 }, { "t": 0.4, "rotate": -30 } ] }
```

- `target`: id of a `<g>` that appears **exactly once** in the drawing. Letters, digits, `-` and `_`,
  starting with a letter, up to 41 characters. Two tracks cannot move the same group: put the second action on
  an inner group.
- The animated `<g id>` **must not have `transform` or `opacity`** (the track controls them). To position it,
  put the `transform` on an inner or outer `<g>`.
- Keyframe properties (all optional except `t`):
  - `t`: second of the scene (0 to 120).
  - `x`, `y`: offset in viewBox units (−5000 to 5000).
  - `rotate`: degrees around `origin` (−3600 to 3600).
  - `scale` (0 to 20), `scaleX`, `scaleY` (−20 to 20; negative mirrors): around `origin`.
  - `opacity`: 0 to 1.
- Each property is interpolated only between the keyframes that define it. Before the first one it holds the
  first value; after the last one it holds the last value. A property no keyframe defines stays at its default
  (0 for x, y, rotate; 1 for scale, scaleX, scaleY, opacity).
- `origin` `[x, y]`: the fixed point for rotation and scale (the hinge, the shoulder, the hip, the scene's
  center), in the coordinates outside the group. If the group sits inside another group with a `transform`,
  use the coordinates inside that other group. Without `origin`, it pivots around (0, 0).
- `easing`: `linear`, `ease-in`, `ease-out` or `ease-in-out` (default; cubic curves).
- `repeatUntil` (s): the keyframes become a cycle (from the first to the last `t`) that repeats until that
  second; then the piece returns to the pose of the first keyframe. This is how you walk, blink in a loop or
  make rain. Start and end the cycle on the same pose so it doesn't jump.
- Animated groups can be nested: the motion adds up (the body walks, the leg rotates at the hip).
- The `origin` follows the offset: if the group moved `x: 300`, it still pivots around the same point of the
  drawing, now 300 px to the right. Don't add `x` to the `origin`.
- Everything inside the animated group moves with it, including a `pattern` or `clipPath` with
  `userSpaceOnUse` used in there (the halftone and the clip follow the character).
- One `easing` per track applies to all of its properties. For different curves on x and y (a jump arc), use
  two nested groups, one per axis (see `motion.md`).

The transform applied to the group at each moment is, in this order:

```
translate(x y) translate(ox oy) rotate(rotate) scale(scale·scaleX  scale·scaleY) translate(−ox −oy)
```

## Allowed elements (closed list)

`svg`, `g`, `defs`, `symbol`, `use`, `path`, `rect`, `circle`, `ellipse`, `line`, `polyline`, `polygon`,
`text`, `tspan`, `textPath`, `linearGradient`, `radialGradient`, `stop`, `pattern`, `clipPath`, `mask`, `marker`,
`filter`, `feBlend`, `feColorMatrix`, `feComponentTransfer`, `feComposite`, `feConvolveMatrix`,
`feDiffuseLighting`, `feDisplacementMap`, `feDistantLight`, `feDropShadow`, `feFlood`, `feFuncA`, `feFuncB`,
`feFuncG`, `feFuncR`, `feGaussianBlur`, `feMerge`, `feMergeNode`, `feMorphology`, `feOffset`, `fePointLight`,
`feSpecularLighting`, `feSpotLight`, `feTile`, `feTurbulence`.

Any other element (including HTML tags like `<p>` or `<div>`, `title`, `desc`, `feImage`) rejects the scene.

## Forbidden (the validator rejects)

- `script`, `style`, `foreignObject`, `image`, `img`, `iframe`, `object`, `embed`, `audio`, `video`, `a`,
  `animate`, `animateTransform`, `animateMotion`, `set`.
- Event attributes (`onclick`, `onload`, any `on…`), `javascript:`.
- `href` / `xlink:href` that isn't a quoted `#id` (`<use href='#tree'/>` is fine; an external link is not).
- `url(...)` that isn't `url(#id)` (`fill='url(#sky)'` is fine; a file or a website is not).
- `<!-- -->` comments, `<!DOCTYPE>`, `<![CDATA[`, `<?…?>`.
- ids starting with `__` (reserved for the player's finish).
- Malformed XML: an attribute without quotes or without a value, a tag never closed or closed out of order,
  a stray `&` or `<` in text (write `&amp;`, `&lt;`, `&gt;`).

Good habits that avoid trouble:

- Use presentation attributes (`fill`, `stroke`, `opacity`, `font-family`) instead of the `style` attribute.
- Text only when it belongs to the scene (a sign, a clock, the style's title). Fonts: `sans-serif`, `serif`
  and `monospace` exist everywhere; special fonts may be missing in the player.
- Heavy filters (feTurbulence + feDisplacementMap) over large areas make rendering slow: apply them to the
  group that needs them, not to the whole scene, when possible.

## Sounds (optional)

`sons: [ { "t": 0.6, "som": "pop", "volume": 0.8 } ]`, on the exact frame of the action. The format accepts up
to 24; 1 to 4 per scene is recommended so they don't cover the narration. The names are format values (from
VídeoIA) and stay as they are:

| `som` | Use it when |
|---|---|
| `pop` | something appears |
| `pop-agudo` | a small object or a bubble appears (high-pitched pop) |
| `whoosh` | fast motion, something crosses the frame |
| `papel` | paper: something slides, unfolds or flips |
| `carimbo` | stamp: a dry impact, a door slamming, a strong reveal |
| `ding` | an idea, the answer, a success |
| `tique` | tick: a clock, a countdown, a small step |
| `glitch` | a glitch, interference, an abrupt change |
| `brilho` | sparkle: something magical or valuable appears |
| `clique` | click: a button, a switch, a choice |
| `confete` | confetti: a celebration, a shower of small things |

## Tools in this skill

```bash
node scripts/validate.mjs scene.json             # errors and warnings; exit code 1 on error
node scripts/validate.mjs styles/*.md            # checks the examples inside the .md files
node scripts/preview.mjs scene.json --out /tmp/scene.html                  # player with play and a slider
node scripts/preview.mjs scene.json --format 16:9 --t 1.5 --out /tmp/f.svg  # one still frame
```

The preview is only generated if the scene passes the validator.
