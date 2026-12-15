# Quick Reference: Parameter Types

| Element | GLSL | JS | Value | UI |
|---------|------|----|-------|----|
| `<texture>` | sampler2D | — | — | — |
| `<spinner>` | float | number | number | text+slider |
| `<slider>` | float | number | number | slider |
| `<switch>` | float (0/1) | boolean | true/false | toggle |
| `<point>` | vec2 | {x,y} | "x,y" | draggable |
| `<color>` | vec4 | {r,g,b,a} | #AARRGGBB | picker |
| `<selector>` | float (int) | number | int | dropdown |
| `<int>` | int | number | int | text |
| `<section>` | — | — | — | divider |

## Color format

`#AARRGGBB` — alpha FIRST (opposite of CSS).

| Example | Meaning |
|---------|---------|
| `#FFFF8800` | Opaque orange |
| `#80FF8800` | 50% transparent orange |
| `#FF000000` | Opaque black |

## Spinner type values

| `type` | Display |
|--------|---------|
| (omitted) | Plain number |
| `angle` | With ° suffix |
| `percent` | ×100 with % |
| `integer` | No decimals |

## Selector value access in GLSL

```glsl
int mode = int(mySelector + 0.5);
if (mode == 0) { /* first option */ }
```

## Switch in GLSL

```glsl
if (mySwitch > 0.5) { /* enabled */ }
```

## Point in JS (shape script)

```js
function getPath(params) {
    let x = params.position.x;
    let y = params.position.y;
    // ...
}
```
