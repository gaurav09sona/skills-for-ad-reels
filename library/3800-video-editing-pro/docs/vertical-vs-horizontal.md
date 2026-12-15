# Vertical vs horizontal: one job, both formats

```jsonc
{
  "formats": ["16x9", "9x16"],                       // one render per format (also 1x1, 4x5, 4k, 9x16-4k, 21x9)
  "render": { "file": "out/video-{format}.mp4" },
  "tracks": [
    { "type": "video", "events": [
      { "file": "wide-4k.mp4", "start": 0, "length": 3, "fit": "fill",
        "byFormat": { "9x16": { "focus": [ {"t": 0, "x": 0.45, "y": 0.5}, {"t": 3, "x": 0.55, "y": 0.5} ] } } },
      { "file": "horizontal.mp4", "start": 3, "length": 2, "fit": "fill",
        "byFormat": { "9x16": { "file": "vertical.mp4" } } },          // a different shot for the vertical
      { "file": "scope.mp4", "start": 5, "length": 4, "fit": "fill",
        "byFormat": { "9x16": { "box": [0, 520, 1080, 1080] } } }        // 1:1 window on the vertical
    ]},
    { "type": "titles", "items": [ { "style": "progress", "start": 0, "length": 9, "only": "9x16" } ] }
  ]
}
```

Rules (the reasoning, the failures that motivated them and the master → derivatives workflow are in
[`references/vertical.md`](../references/vertical.md)):

1. **Approve the master (usually 16:9) first; derivatives inherit typography, colours, caption preset, look and
   tone.** They change only duration, framing and rhythm.
2. **Vertical material is recorded or framed for vertical**: native vertical clips, ≥ 4K crops with `focus`,
   `box` windows, websites in a phone viewport. Never a shrunken or upscaled 16:9.
3. **Text is anchored, plated and inside the safe zone**; captions, titles and anchored text do this per format
   automatically; the builder warns on safe-zone invasions, text over text and crossfades between texts.
4. **No permanent bands** (logo strips, letterbox) on verticals.
5. **Review every tile** of the contact sheet (`--sheet`, safe zone drawn in red, centre line in cyan) and watch the
   vertical on a phone before delivering.

| | 16:9 | 9:16 |
|---|---|---|
| Safe area | title safe 10 % | top 290, bottom 680, left 65, right 195 px (universal) |
| Captions | 0.80–0.88 H | 0.585 H, ≤ 690 px wide |
| Hook | 0.22 H | 0.24 H |
| Lower third | bottom-left 0.72 H (0.56 with captions) | top of the safe zone |
| Cinematic letterbox | yes (2.39) | no |
| Progress bar | optional, bottom edge | above the safe zone |
