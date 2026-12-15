---
name: video-qr-mask
description: >-
  Precision QR code tracking and masking toolkit for macOS videos (4K 60fps 10-bit HLG HDR,
  Display P3, or BT.709 SDR) to avoid social-media traffic throttling / platform限流 (Douyin,
  Xiaohongshu, WeChat Channels, Bilibili). Produces high-resolution emoji/PNG sticker overlays
  and smooth frosted-glass blur masks with Metal GPU acceleration, Apple Vision person/hair
  foreground occlusion (rotoscoping so heads/hair stay naturally in front of background QR masks),
  multi-reflection mirror/ceiling QR tracking via reverse-SIFT + bidirectional optical flow,
  lossless AAC audio & VFR metadata preservation, and optional Apple Photos / iCloud Photos
  import. Make sure to use this skill whenever the user wants to mask, blur, mosaic, cover with
  emoji/stickers, or remove QR codes, mirror-reflected QR codes, or static on-screen codes from
  videos—especially iPhone/4K HDR videos or batches exported from Photos/iCloud that need to be
  synced back to iCloud Photos—even if they don't explicitly mention tracking or Metal.
---

# Video QR Mask Toolkit (`video-qr-mask`)

Precision multi-QR tracking and masking pipeline for macOS (Apple Silicon recommended). Designed so handheld/tilted/HDR/out-of-focus videos—including videos with mirror reflections, ceiling reflections, partial edge cropping, lighting color shifts, and people walking/singing in front of the QR code—achieve **zero QR leakage** while preserving native 4K 10-bit HLG HDR / Display P3 quality, exact VFR timing, lossless AAC audio, and QuickTime metadata.

## Why This Architecture Matters

Naive QR masking scripts fail in real-world phone videos for five predictable reasons:
1. **Standard QR decoders (`VNDetectBarcodesRequest` / `pyzbar` / `QRCodeDetector`) miss 40%–100% of frames** when a QR code on a bright LED/TV screen is slightly out of focus, HDR-bloomed, cropped at the frame edge, or partially behind someone's head. Tracking the QR as a rigid planar texture using CLAHE + highlight-restoring SIFT + bidirectional optical flow achieves ~100% lock.
2. **Mirrored/glass reflections trigger platform throttling (限流)** even though standard decoders ignore flipped or half-occluded reflections. Matching a horizontally flipped template with **reverse `knnMatch(image -> template)`** avoids Lowe's ratio-test collision when multiple identical reflections appear in the same frame.
3. **Naively pasting a sticker or blur box on top of the frame covers foreground people's hair/heads.** Running Apple Vision `VNGeneratePersonSegmentationRequest` (with bright-halo thresholding + slight erosion) places foreground people cleanly *in front* of background QR masks while preventing edge leakage.
4. **OpenCV/ffmpeg 8-bit conversions wash out iPhone 10-bit BT.2020 HLG HDR footage** and break VFR timestamps. Rendering through native Swift `AVAssetReader` + `CoreImage` (Metal `RGBAh` extended-linear BT.2020) + `AVAssetWriter` preserves authentic HDR, Display P3, VFR PTS, AAC audio, and QuickTime creation date / GPS metadata.
5. **Circular emoji stickers (like `🤗`) leave square QR corners peeking out** unless the exact QR polygon is under-blurred first. Always apply the tight frosted under-blur before compositing the perspective-warped sticker on top.

---

## Prerequisites

- **macOS** (Apple Silicon strongly recommended for Metal + Neural Engine)
- System tools: `swiftc`, `osascript` (built-in), `ffmpeg` / `ffprobe` (`brew install ffmpeg`)
- Python 3.10+ with `opencv-contrib-python-headless`, `numpy`, `scipy`, `pillow` (fast install via `uv venv` + `uv pip install`)

Quick environment setup (once per machine or scratch workspace):
```bash
uv venv /tmp/video-qr-mask-venv
uv pip install --python /tmp/video-qr-mask-venv/bin/python \
  opencv-contrib-python-headless numpy scipy pillow
```

Compile the Swift tools once (fast, ~3s):
```bash
SKILL_DIR="$(dirname "<path-to-SKILL.md>")"
mkdir -p /tmp/video-qr-mask-bin
swiftc -O "$SKILL_DIR/scripts/make_emoji_sticker.swift" -o /tmp/video-qr-mask-bin/make_emoji_sticker
swiftc -O "$SKILL_DIR/scripts/render_masked.swift"      -o /tmp/video-qr-mask-bin/render_masked
```

---

## End-to-End Workflow

### Step 1: Verify Exports Are Finished & Inspect Visually

If the user is still exporting from Photos/AirDrop/CapCut, check for active file locks before touching the video (`inspect_video.py` runs `lsof` automatically):

```bash
PY=/tmp/video-qr-mask-venv/bin/python
"$PY" "$SKILL_DIR/scripts/inspect_video.py" \
  --video "/path/to/video.mov" \
  --out-dir "/tmp/qr_work/inspect"
```

Always inspect the generated 4x4 contact sheet (`*_sheet.jpg`) with your own eyes before tracking:
- Check exact resolution (`2160x3840` 4K vs `1080x1920`), HDR transfer (`arib-std-b67` HLG vs Display P3 vs BT.709), and confirm you have the right source file (not a lower-res duplicate).
- Look for **all secondary QR instances**: mirror walls, glass panels, glossy ceilings, table reflections, secondary screens, or partially cropped edge appearances.
- Note whether lighting color changes across the video (e.g., KTV/stage lights turning green/red/blue) and whether a person's head/hand passes in front of the QR code.

### Step 2: Prepare High-Res Sticker Asset (If Making a Sticker Version)

Generate a crisp, artifact-free 1024x1024 transparent PNG for any Unicode emoji (e.g., `🤗`, `😎`, `✨`):

```bash
/tmp/video-qr-mask-bin/make_emoji_sticker \
  --emoji "🤗" \
  --size 1024 \
  --out "/tmp/qr_work/sticker_hug_1024.png"
```

The script renders from native `AppleColorEmoji` via CoreText, strips 1–2px disconnected font-atlas corner artifacts via alpha connected-component filtering, tight-crops with uniform padding, and applies mild Lanczos + unsharp refinement. You can also pass any custom transparent PNG directly to `render_masked`.

### Step 3: Build Rectified QR Template(s)

If the QR code is crisp and decodable on a clear frame, auto-extract the canonical `520x680` template card:

```bash
"$PY" "$SKILL_DIR/scripts/build_template.py" \
  --video "/path/to/video.mov" \
  --time 15.0 \
  --auto \
  --out "/tmp/qr_work/template_main.png"
```

If the QR code is slightly out-of-focus or HDR-bloomed so auto-detection fails (very common on bright LED/KTV screens), generate a coordinate grid at a clean timestamp (`inspect_video.py --grid-times 15,108`), read the 4 pixel corners `[TL, TR, BR, BL]` of the QR square from the grid image, and rectify directly:

```bash
"$PY" "$SKILL_DIR/scripts/build_template.py" \
  --video "/path/to/video.mov" \
  --time 154.0 \
  --corners "360,86,534,68,552,244,380,260" \
  --out "/tmp/qr_work/template_sdr.png"
```

**Tip for multi-video batches mixing HDR + SDR**: Extract one sharp SDR template plus one HDR template from an HDR clip, and pass both `--template` flags to `track_qr.py`. Combined templates routinely boost HDR SIFT inliers by 3x–4x.

### Step 4: Full-Frame Multi-QR + Reflection Tracking

Run `track_qr.py` on each video (multiple videos can run in parallel):

```bash
"$PY" "$SKILL_DIR/scripts/track_qr.py" \
  --video "/path/to/video.mov" \
  --template "/tmp/qr_work/template_sdr.png" \
  --template "/tmp/qr_work/template_hdr.png" \
  --roi-top-ratio 0.55 \
  --detect-reflections \
  --out-json "/tmp/qr_work/tracks/video.json" \
  --debug-sheet "/tmp/qr_work/debug/track_verify_video.jpg"
```

Key flags:
- `--roi-top-ratio 0.55`: Restricts scanning to the top 55% of the frame for ~2x speedup when all QR codes live in the upper region; use `1.0` (default) if QR codes can appear anywhere in the frame.
- `--detect-reflections`: Uses reverse-SIFT (`image -> template`) on horizontally flipped (and optionally vertically foreshortened) templates, automatically clusters reflections in `main`-relative `(α, β)` coordinates, and **prunes any reflection slot that has no real detections in that video** so clean background elements are never blurred unnecessarily.
- `--slot-priors <json>`: Optional JSON defining expected `(α, β)` reflection offsets when you also want to track a partially occluded intermediate mirror strip between two directly detected reflections.
- Always **visually inspect `--debug-sheet`** (`track_verify_*.jpg`), which automatically includes both evenly spaced timestamps and the midpoints of the longest occlusion bridges!

### Step 5: Preview Key Frames Before Full Render

Before encoding 4K 60fps footage, render 3–5 edge-case preview PNGs (takes ~5–10 seconds) covering full visibility, partial top-edge crop, heavy hair overlap, and bright stage lighting:

```bash
/tmp/video-qr-mask-bin/render_masked \
  --video "/path/to/video.mov" \
  --track-json "/tmp/qr_work/tracks/video.json" \
  --mode both \
  --sticker "/tmp/qr_work/sticker_hug_1024.png" \
  --person-seg accurate \
  --preview-frames "720,2100,2740" \
  --preview-dir "/tmp/qr_work/preview"
```

Inspect every preview PNG carefully:
- Confirm **zero QR corner or finder-square leakage** on `main` and every reflection.
- Confirm the singer/subject's hair/head looks clean in front of the mask (if bright stage lighting creates a soft hair halo that uncovers QR pixels, increase `--person-erode-ratio`, default `0.0045`).
- Confirm no unnecessary blur covers clean signage or UI elements.

### Step 6: Dual-Output Metal GPU Production Render

Render **both** the precise blur version and the high-res sticker version in a **single pass** (one decode + one Apple Neural Engine person segmentation -> two Metal GPU composites + two VideoToolbox hardware encodes simultaneously):

```bash
/tmp/video-qr-mask-bin/render_masked \
  --video "/path/to/video.mov" \
  --track-json "/tmp/qr_work/tracks/video.json" \
  --mode both \
  --sticker "/tmp/qr_work/sticker_hug_1024.png" \
  --sticker-slots "main" \
  --sticker-scale 1.44 \
  --person-seg accurate \
  --out-blur "/path/to/out/video_精确模糊.mov" \
  --out-sticker "/path/to/out/video_贴纸遮罩.mov"
```

Useful tuning flags:
- `--mode blur | sticker | both`
- `--person-seg accurate | balanced | off` (`accurate` gives cinema-grade hair edges; `balanced` is ~3x faster; `off` if nobody ever walks in front of the QR code!)
- `--sticker-slots main` (comma-separated list of slot names that receive the sticker; all other slots in the track JSON receive smooth frosted blur automatically)
- `--sticker-scale 1.44` (multiplier relative to the tracked QR square; `1.40–1.50` nicely covers a square QR with a circular emoji while under-blur seals the tiny corner notches)
- `--blur-sigma-ratio 0.032` (Gaussian blur sigma as a fraction of video width: `~69px` at 4K, `~35px` at 1080p)

### Step 7: Final QA & Import Back to iCloud Photos

1. Verify every output `.mov` with `ffprobe` (resolution, 10-bit HLG HDR / Display P3 tags, duration, frame count, AAC audio stream, creation date metadata) and generate a final post-render contact sheet to confirm zero QR leakage across the timeline.
2. Import finished videos back into Apple Photos (automatically triggers iCloud Photos upload and creates a dedicated synced album so the user finds them immediately on Mac & iPhone):

```bash
bash "$SKILL_DIR/scripts/import_photos.sh" \
  --album "二维码遮罩_已处理" \
  "/path/to/out/video_精确模糊.mov" \
  "/path/to/out/video_贴纸遮罩.mov"
```

---

## Reference Documentation

Read `references/workflow-notes.md` when troubleshooting edge cases such as:
- 10-bit BT.2020 HLG HDR vs Display P3 vs BT.709 color pipeline settings
- VFR frame-sync guarantees (`-fps_mode passthrough` vs `AVAssetReader`)
- Multi-reflection mirror/ceiling math and anti-throttling tips for Douyin / Xiaohongshu / WeChat Channels
