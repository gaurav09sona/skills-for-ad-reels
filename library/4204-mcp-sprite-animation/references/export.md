# Export helper

Requires Python 3.10+, Pillow, and FFmpeg/ffprobe 5.1+ on PATH. No MCP credentials or network library are used by the helper.

## Inspect

```sh
python scripts/sprite_pipeline.py inspect --video source.mp4 --out work/inspection
```

Creates all decoded PNG frames, numbered contact sheets, and `inspection.json` with presentation timestamps. Labels and indices are zero-based; disk PNG numbering starts at 000001. These are **animation poses**, not codec I-frames. Variable-frame-rate timing uses the probed timestamps, not an assumed FPS. Missing/non-increasing timestamps and changing frame dimensions are rejected. The final frame's duration uses its reported packet duration, or the preceding interval if unavailable.

Options: `--columns`, `--rows`, `--thumb`, and `--max-frames`. The default extraction limit is 2,000 frames to avoid accidentally decoding a long movie. A failed run can leave partial files; choose a fresh output directory on retry.

## Prepare

```sh
python scripts/sprite_pipeline.py prepare \
  --inspection work/inspection/inspection.json \
  --frames 26,28,30,32,35,37,39,41,44,46,48,50 \
  --end-frame 52 --columns 4 --out work/selection
```

Creates `source-sheet.png` and `selection.json`. It requires strictly increasing, unique frame indices and an exclusive end frame after the last selection. The pose duration extends to the next selection, with the final pose held until the exclusive end. Cumulative rounding retains total timing to the nearest millisecond. The final grid row can contain unused transparent cells.

Use actual inspection results, not the example's indices. The helper does not synthesize in-betweens, auto-detect a cycle, or infer limb anatomy.

## Package

```sh
python scripts/sprite_pipeline.py package \
  --manifest work/selection/selection.json \
  --alpha-sheet work/selection/transparent-sheet.png \
  --cell 128 --origin 76,113 --name walk-right --out outputs/walk-right
```

`--cell 128` means 128×128; `--cell 96x128` is also supported. Uniform nearest-neighbor scaling and transparent padding preserve aspect ratio. No per-frame cropping or centering is applied. `--origin` is one shared anchor in output-cell pixels; the example's manually estimated origin is not universal. If omitted, bottom-center is recorded as unverified. Source timing is the default; `--fps 12` sets uniform playback timing. `--no-loop` produces a one-shot preview.

Outputs:

- `frames/`: individual transparent PNGs at the target cell size.
- `frames-native/`: individual transparent PNGs on the original canvas.
- `<name>-sheet.png` and `<name>-sheet-native.png`: row-major grids.
- `<name>.json`: generic atlas rectangles, per-frame milliseconds, frame tag, loop flag, shared origin, and source provenance. This is descriptive atlas JSON, not an engine-specific importer.
- `preview.gif`: a looping preview with a baked checkerboard for viewing.
- `preview-transparent.webp`: a lossless animated preview with alpha.
- `validation.json`: alpha/geometry checks and review warnings.
- A sibling ZIP containing the export folder.

GIF timing is quantized to 10 ms. The JSON and animated WebP retain millisecond timing. Image encoders can coalesce identical preview frames; the PNG sequence and JSON remain authoritative. Existing nonempty output folders and existing ZIPs are never overwritten.

## What validation proves

The helper rejects missing alpha, fully opaque or empty selected cells, changed sheet geometry, and target sizes that erase the subject. It checks each occupied cell, ignores unused padding cells, records alpha statistics, and warns about clipped-edge silhouettes or duplicate poses.

It does **not** prove that all limb gaps are clean, segmentation preserved every tail pixel, the pose sequence is natural, or the animation loops seamlessly. Review the actual atlas and playback over light/dark backgrounds. Keep structural, visual, and game-engine checks separate.

Engine defaults: nearest/point filtering, a consistent pivot, and no automatic per-frame trimming. Tune cadence, collisions, and animation transitions in the target engine. A prototype extraction is not a claim of hand-cleaned or production-approved pixel art.
