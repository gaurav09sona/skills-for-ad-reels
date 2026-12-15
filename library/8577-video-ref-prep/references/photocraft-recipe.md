# PhotoCraft recipe and lessons (v0.13, tested 2026-10-30)

Run steps via `scripts/pcrun.py` (`--steps file.json` takes `[[tool,{args}],…]`) or the
`mcp__photocraft__*` tools. Coordinates are document pixels. Selection and `bounds` replies are
`[x, y, width, height]`.

## Headless pattern
```json
[["doc_open",{"path":"src.jpg"}],
 ["command_run",{"id":"image.crop","params":{"x":238,"y":700,"width":380,"height":676}}],
 ["doc_save",{"path":"work-kid.pcraft"}],
 ["render_preview",{"max_side":900}]]
```
`python3 -I scripts/pcrun.py --headless <root> --steps s.json --png preview.png`. `<root>` must
contain both the source and the outputs. Paths are relative to it. Then Read `preview.png`.

## Crop to an aspect around a box
For a subject box (bx, by, bw, bh) and target aspect W:H: take crop height = bh × 1.15 (headroom
and footroom) and width = height × W/H. If the subject is wider than that, size from the width instead.
Center it on the box and shift it to stay inside the image and above any overlay band. One call can also
resample: `image.crop {x,y,width,height,targetWidth,targetHeight,resample:"preserveDetails"}`. Do this
after cleanup, because cleanup works better at native resolution.

## Selection — what worked
- `select.object {"rect":[x,y,w,h]}` around the subject works well. `select.object {"point":[x,y]}`
  often returns `selected:false`, so don't rely on it.
- Thin parts (ears, arms, a hat brim) get missed. Add each with a second
  `select.object {"rect":[…], "mode":"add"}` over that part.
- `select.subject` on the full frame picked a vague region spanning both people. On a tight crop
  holding only the subject, it gave a good mask.
- `select.refineEdge {}` exists. It made little difference to cotton/hair edges in testing.

## Removal — what worked and what didn't
| Tool | Good for | Fails on |
|---|---|---|
| `paint.remove {size, strokes:[[[x,y],…]]}` one long stroke per text row, size ≈ 1.2× text height | caption and hashtag rows and icon columns over pavement, grass or wall | copies nearby text when strokes are short or repeated. A big closed loop (`closeLoops`) around a person **cloned the main subject** into the hole |
| `paint.remove` many narrow passes | the lower part of a person standing on pavement | patterned clothing stays (it samples itself) |
| `edit.contentAwareFill` with a lasso selection and `samplingStrokes` subtract | small holes | large areas came out as blurry blocks |

Conclusion: crop rather than remove. Remove only thin overlays. Never inpaint over the subject.

## Colour, detail, size
```json
["command_run",{"id":"filter.noise.reduceNoise","params":{"strength":4,"preserveDetails":70,"reduceColorNoise":45,"sharpenDetails":10,"removeJpegArtifact":true}}],
["command_run",{"id":"image.autoColor","params":{}}],
["command_run",{"id":"image.adjustments.shadowsHighlights","params":{"shadowAmount":20,"highlightAmount":10}}],
["command_run",{"id":"image.imageSize","params":{"width":1080,"height":1920,"resample":"preserveDetails"}}],
["command_run",{"id":"filter.sharpen.smartSharpen","params":{"amount":60,"radius":1.2,"reduceNoise":20}}]
```
Measured on a 380×676 Instagram crop: cast 15→3.7, and qc sharpness 76 after a 2.8× upscale (soft but OK).
`filter.cameraRaw {temperature, tint, exposure, shadows, highlights, clarity, …}` (−100..100) is
the manual alternative to autoColor. Keep `clarity`/`texture` ≤ 10 on faces.

## Cutout on neutral
```json
["command_run",{"id":"select.object","params":{"rect":[105,195,275,560]}}],
["command_run",{"id":"select.object","params":{"rect":[105,270,70,120],"mode":"add"}}],
["command_run",{"id":"layer.new.layerViaCopy","params":{}}],
["command_run",{"id":"layer.newFillLayer.solidColor","params":{"color":"#8a8a8a"}}],
["command_run",{"id":"layer.arrange.sendToBack","params":{}}]
```
`layer.new.layerViaCopy` drops the selection, so `select.deselect` afterwards errors harmlessly. `doc_save` to
`.png` flattens. Look for background wedges that stay inside the mask (e.g. between an ear and the
head) and subtract them with `select.lasso {points, mode:"subtract"}` before copying.

## Live-app specifics
- `image.duplicate {}` first, then work on the duplicate (it becomes active).
- Save with `doc_save {"path":"Pictures/video-refs/x.png"}` (relative to `$HOME`).
- Close the duplicates you made with `file.close` only after saving them.

## Lessons from the Hugo/Nathan run (2026-10-31)
- **PNG sources open as a normal layer, not a locked Background.** `layerViaCopy` + fill +
  `sendToBack` then leaves the original full image *above* the grey fill, so the "cutout" shows
  the whole photo. After copying, `layer.selectBottom` + `layer.delete` the original (works for
  JPEG Backgrounds too), or start from an alpha PNG.
- Filters fail with "active layer is a Fill layer" after adding the fill: `layer.selectTop` first.
- Run `select.*` **before** `filter.noise.reduceNoise`: denoising first changed `select.subject`
  output drastically (dropped the lower torso).
- `select.object {rect}` / `select.subject` on busy outdoor/indoor photos: selected whole trees,
  doors, curtains; `select.colorRange … mode:"subtract"` made the subject semi-transparent.
  → Use `scripts/segment.py cut` (rembg `isnet-general-use`, crisp edges). `u2net_human_seg`
  left visible soft halos, so don't use it.
- `image.autoColor` wrecked a blue-hour portrait (skin went yellow-green). For scenes with a deliberate
  colour of light use `filter.cameraRaw` on the cutout layer only, e.g. dusk `temperature:10,
  exposure:0.25, shadows:20`; tungsten bathroom `temperature:-18, highlights:-15`.
- 16:9 cutout from a portrait crop:
```json
[["doc_open",{"path":"Hugo/refs/work/x-alpha.png"}],
 ["command_run",{"id":"filter.noise.reduceNoise","params":{"strength":3,"preserveDetails":75,"reduceColorNoise":45,"sharpenDetails":10,"removeJpegArtifact":true}}],
 ["command_run",{"id":"filter.cameraRaw","params":{"temperature":10}}],
 ["command_run",{"id":"layer.newFillLayer.solidColor","params":{"color":"#8a8a8a"}}],
 ["command_run",{"id":"layer.arrange.sendToBack","params":{}}],
 ["command_run",{"id":"layer.selectTop","params":{}}],
 ["command_run",{"id":"image.imageSize","params":{"width":1497,"height":1080,"resample":"preserveDetails"}}],
 ["command_run",{"id":"image.canvasSize","params":{"width":1920,"height":1080,"anchor":"center","extensionColor":"#8a8a8a"}}],
 ["command_run",{"id":"filter.sharpen.smartSharpen","params":{"amount":50,"radius":1.0,"reduceNoise":20}}],
 ["doc_save",{"path":"Hugo/refs/work/x-cutout.pcraft"}],
 ["doc_save",{"path":"Hugo/refs/x-cutout.png"}]]
```
