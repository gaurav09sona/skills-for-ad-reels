# Technical Notes & Edge-Case Reference

## 1. Color Space & HDR Preservation on macOS

iPhone 12–16 Pro videos frequently use **10-bit BT.2020 HLG HDR (`arib-std-b67`)** or **Display P3 (`smpte432` + `bt709` transfer)**. Passing them through naive OpenCV or default 8-bit ffmpeg pipelines causes washed-out highlights, color clipping, or muted reds/greens.

`render_masked.swift` handles all three common color pipelines natively on Metal GPU:

| Input Colorimetry | Reader Pixel Format | CIContext Working Space | Writer Codec & Profile | Output Color Properties |
|---|---|---|---|---|
| **HLG HDR** (`arib-std-b67`) | `420YpCbCr10BiPlanarVideoRange` | `RGBAh` + `extendedLinearITUR_2020` | HEVC Main 10 (`hvc1`) | ITU-R 2020 / ITU-R 2100 HLG / ITU-R 2020 |
| **Display P3 SDR** (`smpte432`) | `32BGRA` | `RGBA8` + `displayP3` | H.264 High (`avc1`) | P3 D65 / ITU-R 709-2 / ITU-R 709-2 |
| **Standard SDR** (`bt709`) | `32BGRA` | `RGBA8` + `itur_709` | H.264 High (`avc1`) | ITU-R 709-2 / ITU-R 709-2 / ITU-R 709-2 |

When compositing an sRGB PNG sticker (like `🤗`) in `RGBAh` extended-linear BT.2020, CoreImage automatically maps sRGB reference white to `1.0` linear, keeping the sticker vivid and natural without clipping into nuclear HDR brightness.

## 2. Exact VFR Frame Synchronization

iPhone `.mov` recordings are **Variable Frame Rate (VFR)** (e.g., `avg_frame_rate = 59.776` instead of constant `60.0`).
- During Pass 1 (`track_qr.py`), always pass `-fps_mode passthrough` to `ffmpeg` so it outputs the exact stored frames `0 .. N-1` with **zero frame drops or duplicates**.
- During Pass 2 (`render_masked.swift`), read sequential `CMSampleBuffer`s from `AVAssetReaderTrackOutput` and write each frame with its **original `CMSampleBufferGetPresentationTimeStamp`**. Frame `i` in `track_qr.py` corresponds 1-to-1 with frame `i` in `render_masked.swift`, guaranteeing zero A/V drift and frame-exact mask alignment.

## 3. Reverse-SIFT for Multiple Identical Mirror Reflections

When a room has glossy walls or mirrored ceilings, the same QR code can appear 2–5 times simultaneously (1 direct + N horizontally or vertically flipped reflections).
- **Forward matching** `knnMatch(template -> image, k=2)` fails Lowe's ratio test whenever ≥2 identical copies exist in the image, because the 1st and 2nd nearest neighbors belong to two different copies of the same QR module (`d1 ≈ d2`).
- **Reverse matching** `knnMatch(image -> template, k=2)` succeeds because each QR module appears only **once** in the template, giving every reflection copy an unambiguous ratio-test match.
- Iterative RANSAC + inlier reprojection suppression cleanly extracts every visible copy without suppressing adjacent mirror panels.

## 4. Handling Occlusions (Hair, Hands, Frame Edges, Autofocus Blur)

- **Foreground Person Occlusion**: `VNGeneratePersonSegmentationRequest` returns a soft matte `[0..1]`. Under strong KTV/stage spotlights, hair edges can acquire a soft 15–30px halo (`matte ≈ 0.25–0.55`). Applying a high-contrast threshold (`slope=3.5, bias=-1.85`, clamping `[0.53..0.81] -> [0..1]`) followed by morphological erosion (`radius ≈ 0.0045 * W`) keeps solid hair razor-sharp in front while guaranteeing zero QR leakage around the crown.
- **Temporal Occlusion Bridging**: When a subject's head or autofocus blur obscures >80% of the QR code for 1–6 seconds, forward-backward pyramidal Lucas-Kanade optical flow computed over rigid background features (excluding dynamic screen/MV areas) bridges between confident SIFT anchors with cosine blending, eliminating drift at both ends.

## 5. Platform Anti-Throttling (限流) Checklist

Short-video platforms (Douyin / Xiaohongshu / WeChat Channels / Bilibili) run frame-level vision classifiers that detect QR finder patterns and QR-like high-frequency textures even when:
- The QR code is blurred slightly (blur radius must be ≥ 5× module size; `sigma = 0.032 * W` completely eliminates all module structure).
- Only 1–2 corner finder squares peek out from behind a circular sticker or hair edge (solved by always applying frosted under-blur beneath circular emoji stickers!).
- The QR code appears flipped/skewed in a wall mirror or ceiling reflection (solved by `--detect-reflections`).

## 6. Apple Photos / iCloud Photos Sync Notes

- Importing via `osascript` `tell application "Photos" to import {POSIX file ...} into targetAlbum` adds the processed `.mov` files to the user's system Photos Library.
- Preserving `asset.metadata` in `AVAssetWriter` keeps original `com.apple.quicktime.creationdate` and GPS coordinates, placing the videos alongside the originals by date while the dedicated album makes them immediately accessible in both macOS Photos and iOS Photos once `cloudphotod` finishes syncing.
