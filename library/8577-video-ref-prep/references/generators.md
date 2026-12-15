# Generator notes (verify against the tool's current UI — these change often)

| Generator | Aspect ratios to export | How to use the refs |
|---|---|---|
| Kling 3.0 | 9:16, 16:9, 1:1 | Character/element refs: a clear front-facing cutout, plus optional extra angles as separate elements. Use the kept-background ref as the start frame for image-to-video. |
| Google Veo 3.1 | 16:9 or 9:16 | Start frame for image-to-video. A kept-background ref locks in real light and colour, so describe the motion in the prompt rather than the look. |
| Runway (Gen-4 family) | 16:9, 9:16, 1:1 and more | A single reference image or first frame. A clean single subject on a simple background keeps identity best. |
| Grok Imagine | 9:16 or 16:9 | Image-to-video from one still. Same rules: one subject, no text. |
| Higgsfield | per model | Can upload the PNG directly (`media_upload`). The same account offers `upscale_image` (paid). |
| Invideo AI | 16:9 / 9:16 | Use real photos from your own shoot to keep real-world colour and contrast. |

## General rules (why)
- **One subject per ref.** Models struggle to keep two unrelated people distinct when animating, so
  build multi-person shots from separate clean refs, or composite a still first.
- **Front-facing plus extra angles** for characters. A busy group shot gives the model a blurred identity.
- **Neutral, even light.** Strong colour casts carry into every frame (water turns cyan, skin turns green). Leave a cast in only on purpose.
- **≥1080p and no recompression.** Low-res input makes the "plastic skin" texture worse. Export PNG.
- **No text or UI.** Leftover letters turn into garbled text that flickers through the clip.

## When a different tool is better than cleaning a photo
- You need a new aesthetic still or a consistent character across shots: Midjourney with `--cref`.
- The ref must contain legible typography, posters or packaging: Ideogram.
- The source is too small, blurry or covered: generate a new still from the cleaned ref instead.
