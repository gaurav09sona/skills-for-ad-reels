# Asset preparation and character rigging

## Order of operations

1. Approve palette, character sheet, and style anchor.
2. Generate one anchor frame, review it, lock it.
3. Generate background plates (no characters) per scene at 3840×2160, referencing the anchor.
4. Generate character sheets, then pose/expression variants from the approved sheet.
5. Generate individual props, referencing the anchor.
6. Cut out sprites, inspect every one, then rig.
7. Only approved sprites enter `timeline/`.

Naming: `art/plates/bg-<scene>.png`, `art/sprites/<char>/<part>-<pose>.png`,
`art/props/<prop>-<variant>.png`. Keep the manifest in sync.

## Batch generation

- Write every prompt to `prompts.log` before sending it, with an id, scene, target path, model, and
  seed. Reproducibility beats speed.
- Submit independent generations concurrently, then review as a batch. Do not serialize slow jobs.
- Regenerate only the failing asset; never reroll the whole set.
- Budget for roughly 15% regeneration. If a model cannot hold style, stop and fix the anchor first.
- Record every paid call and its cost in `costs.md`; quote the total before gate 5.

## Transparency

Prefer native alpha from the image model. When alpha is unreliable, render on chroma green `#00B140`
with flat lighting, no green spill on the character, and no shadows.

## Chroma cutout

Use `scripts/chroma_cutout.py`. It implements this spec:

1. Candidate background pixels: `G - max(R, B) > 40`.
2. Compare against the median border green; reject candidates far from it.
3. Flood-fill candidates from the image border only. Interior green stays opaque (eyes, glass, props).
4. Alpha = inverse of the border-connected background.
5. Erode 1 px, then feather the edge by 2 px.
6. Suppress green spill on semi-transparent and edge pixels by pulling green toward `max(R, B)`.

```bash
python scripts/chroma_cutout.py raw/guide-pose.png art/sprites/guide/body.png --feather 2
python scripts/chroma_cutout.py raw/guide-pose.png art/sprites/guide/head.png --crop 640,120,900,900
```

Inspect the result on three backgrounds: near-black, mid-violet, and warm orange. Reject any sprite
with a green halo, transparent holes, eaten edges, or lost interior detail.

## Rig parts

Separate at natural joints, keeping overlap for rotation:

- body, head, eyes (left/right), eyelids, mouth/beak, wings/arms (upper + tip), hands, legs (thigh +
  shin + foot), accessories.
- Pivot every part at the joint, not the visual center. Store pivot coordinates in the rig JSON.
- Keep a 10 px overlap beyond the joint so rotation never exposes a seam.
- If separation leaves a hole, reconstruct the hidden area with inpainting or a matching flat shape.
  Never leave transparency where skin or feathers should be.

Suggested rig JSON:

```json
{
  "character": "guide",
  "canvas": [2048, 2048],
  "parts": {
    "body":  { "file": "body.png",  "pivot": [1024, 1500], "z": 10 },
    "head":  { "file": "head.png",  "pivot": [1024, 980],  "z": 20, "attach": "body" },
    "eyeL":  { "file": "eye-l.png", "pivot": [860, 860],   "z": 30, "attach": "head" },
    "wingL": { "file": "wing-l.png","pivot": [760, 1150],  "z": 15, "attach": "body" }
  }
}
```

## Sprite QC checklist

- Bounding box tight but not clipped.
- No halo at 100% zoom on dark and light backgrounds.
- Interior colors unchanged by spill suppression.
- Part pivots correct: rotate ±15° in isolation and check for gaps.
- Consistent scale across poses: same head width in pixels.
- File size and dimensions recorded in the manifest.

## Environment plates

- Full 3840×2160, central action stage clear.
- No baked shadows from missing characters.
- No baked text, logos, or UI glyphs.
- Edge detail so camera moves never show empty borders.
- Separate midground props when the plan calls for independent motion; otherwise plate them in.

## Resumability

Store `state.json` with one entry per asset: status, prompt id, seed, reviewer, timestamp. On resume,
skip anything already `approved` or `rigged`; regenerate only `draft` and `rejected` items. Never
re-cut or re-generate approved assets just because a later stage re-runs.
