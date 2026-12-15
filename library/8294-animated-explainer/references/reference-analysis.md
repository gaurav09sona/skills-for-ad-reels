# Reference analysis

Run only when a reference video is supplied. If none, derive the visual language from the style
preset in `film.config.json` and say so instead of inventing observations.

## 1. Probe, do not guess

```bash
ffprobe -v error -show_format -show_streams -of json reference.mp4
```

Record: duration, resolution, fps, codec, audio streams (present or not), bitrate. If there is no
audio track, state that visual analysis only is possible. Never invent narration or sound design
attributed to the reference.

## 2. Extract evidence

```bash
mkdir -p ref/frames
ffmpeg -i reference.mp4 -vf "fps=2" ref/frames/f_%04d.png
ffmpeg -i reference.mp4 -vf "fps=1,scale=320:-1,tile=6x6" -frames:v 1 ref/contact-all.jpg
```

Scene boundaries:

```bash
ffmpeg -i reference.mp4 -filter:v "select='gt(scene,0.35)',showinfo" -f null - 2>&1 | findstr pts_time
```

Palette sampling (Python, PIL + NumPy):

```python
from PIL import Image
import numpy as np
from collections import Counter

img = Image.open("ref/frames/f_0040.png").convert("RGB").resize((240, 135))
q = img.quantize(colors=8, method=Image.MEDIANCUT).convert("RGB")
counts = Counter(q.getdata())
for (r, g, b), n in counts.most_common(8):
    print(f"#{r:02X}{g:02X}{b:02X}", n)
```

Motion reading: view 2–3 second clips at 0.25× speed, not just stills. Note camera direction, layer
speeds, easing, and whether characters move or only the camera does.

## 3. Deliver exactly these six artifacts

Store under `art/style/`.

1. **Visual style analysis** — shape language, line policy, shading model, texture, depth model,
   detail level, character expressiveness. Describe principles, never "copy frame 42".
2. **Color palette** — role-named swatches with approximate HEX, one dominant color per segment, and
   the transition logic between segments.
3. **Reference contact sheet** — at least 24 frames, 2–4 sheets, timestamps burned in.
4. **Scene and transition breakdown** — table: segment, in/out, purpose, dominant color, transition
   into next segment.
5. **Motion and camera summary** — camera moves, parallax factors, average shot length, transition
   types, secondary motion inventory, pacing curve.
6. **Character design system** — silhouette family, head/body ratio, feature set, expression range,
   motion vocabulary. Produce an original system, not a copy.

## 4. Adaptation rules

- Keep: density, color relationships, shot rhythm, layer separation, camera grammar.
- Change: characters, props, environments, exact compositions, logos, type treatments.
- A promo reference's live-action segment does not transfer to an explainer. Replace it with an
  explanation sequence of equal energy.
- If the reference is 16:9 at 60 fps, match it unless the config overrides. Do not silently change
  aspect ratio or frame rate.
- Record the reference's average shot length and use it as a pacing bound, ±25%.

## 5. Contact-sheet rule

A contact sheet is evidence, not decoration. Every delivered sheet carries timestamps, and every
frame on it must be from the actual film. Never reuse reference frames in a delivery sheet.
