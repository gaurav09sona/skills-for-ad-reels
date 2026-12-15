# video-qr-mask

**Precision QR code tracking & masking Agent Skill + macOS Metal GPU toolkit** — built to accurately mask QR codes (including mirror/ceiling reflections and partially occluded/HDR-bloomed codes) in iPhone 4K HDR & SDR videos so uploads don't trigger social-platform traffic throttling (抖音 / 小红书 / 视频号 / B 站防限流).

> 专为 macOS（推荐 Apple Silicon）打造的**视频二维码精确追踪遮罩工具包 & Agent Skill**，支持 **🤗 高清表情贴纸版** 与 **精确磨砂模糊版** 双路同步输出、Apple Vision 人像头发前景遮罩（发丝自然压在贴纸/模糊层前方）、多处镜面/天花板反光二维码自动追踪、原生 4K 60fps 10-bit HLG HDR / Display P3 色彩保留与无损 AAC 音轨直通，以及一键导入 macOS 照片 / iCloud 相册同步。

---

## Core Capabilities / 核心特性

- **Multi-QR & Mirror Reflection Tracking (`track_qr.py`)**
  - Uses highlight-restoring CLAHE + multi-template SIFT + **reverse `knnMatch(image → template)`** so multiple identical mirror/glass/ceiling reflections never collide in Lowe's ratio test.
  - Bridges hair/hand/edge/autofocus occlusions with **bidirectional Lucas-Kanade optical flow** and Savitzky-Golay smoothing.
  - Streams via `ffmpeg -hwaccel videotoolbox -fps_mode passthrough` for exact 1-to-1 VFR frame sync, and automatically prunes inactive reflection slots so clean background signage is never blurred.
- **Native Metal GPU Single-Pass Dual Renderer (`render_masked.swift`)**
  - Outputs **both** the frosted-glass blur version and high-res sticker version in a **single decode + single Neural Engine pass**.
  - Preserves **10-bit BT.2020 HLG HDR**, **Display P3**, and **BT.709 SDR** colorimetry natively (`CIFormat.RGBAh` + `extendedLinearITUR_2020`), plus exact VFR PTS, lossless AAC pass-through, and QuickTime metadata (`creationdate`, GPS, device model).
  - Runs **Apple Vision `VNGeneratePersonSegmentationRequest`** (with spotlight-halo thresholding + erosion) so foreground people/hair remain sharp in front of background QR masks with zero edge leakage.
  - Always under-blurs the exact QR polygon beneath circular emoji stickers so corner finder squares can never peek out.
- **Artifact-Free High-Res Emoji Sticker Generator (`make_emoji_sticker.swift`)**
  - Renders any Unicode emoji (`🤗`, `😎`, `✨`, etc.) from macOS `AppleColorEmoji` into a clean, stray-dot-free `1024×1024` transparent PNG.
- **macOS Photos / iCloud Photos Batch Importer (`import_photos.sh`)**
  - Imports outputs into a dedicated Photos album and automatically clicks「现在同步 / Sync Now → 继续 / Continue」if macOS pauses iCloud sync for "Optimizing System Performance".

---

## Installation / 安装与复用

### Option 1: Install as an Agent Skill (Claude Code / Antigravity / Codex)

```bash
# Clone directly into your global skills directory
git clone https://github.com/Ciward/video-qr-mask.git ~/.agents/skills/video-qr-mask
```

Or download the packaged `video-qr-mask.skill` archive from [Releases](https://github.com/Ciward/video-qr-mask/releases).

### Option 2: Prerequisites for Running Scripts Directly

- **macOS** (Apple Silicon recommended for Metal GPU + Neural Engine)
- Built-in macOS tools: `swiftc`, `osascript`
- `ffmpeg` / `ffprobe`: `brew install ffmpeg`
- Python 3.10+ dependencies (fast setup with [`uv`](https://docs.astral.sh/uv/)):

```bash
uv venv /tmp/video-qr-mask-venv
uv pip install --python /tmp/video-qr-mask-venv/bin/python \
  opencv-contrib-python-headless numpy scipy pillow

mkdir -p /tmp/video-qr-mask-bin
swiftc -O scripts/make_emoji_sticker.swift -o /tmp/video-qr-mask-bin/make_emoji_sticker
swiftc -O scripts/render_masked.swift      -o /tmp/video-qr-mask-bin/render_masked
```

---

## Quick Start / 快速上手

```bash
PY=/tmp/video-qr-mask-venv/bin/python
BIN=/tmp/video-qr-mask-bin

# 1. Inspect video specs, export lock, and generate a 4x4 contact sheet (+ optional coordinate grid)
"$PY" scripts/inspect_video.py \
  --video "/path/to/input.mov" \
  --out-dir "/tmp/qr_work/inspect" \
  --grid-times 15

# 2. Generate a clean 1024x1024 🤗 emoji sticker PNG
"$BIN/make_emoji_sticker" --emoji "🤗" --size 1024 --out "/tmp/qr_work/hug_1024.png"

# 3. Extract canonical QR template (--auto for sharp QRs, or --corners from grid for HDR/soft QRs)
"$PY" scripts/build_template.py \
  --video "/path/to/input.mov" --time 15 --auto \
  --out "/tmp/qr_work/template.png"

# 4. Track main QR + any mirror/ceiling reflections across all frames
"$PY" scripts/track_qr.py \
  --video "/path/to/input.mov" \
  --template "/tmp/qr_work/template.png" \
  --detect-reflections \
  --out-json "/tmp/qr_work/tracks.json" \
  --debug-sheet "/tmp/qr_work/track_verify.jpg"

# 5. Preview key frames before full encode
"$BIN/render_masked" \
  --video "/path/to/input.mov" --track-json "/tmp/qr_work/tracks.json" \
  --mode both --sticker "/tmp/qr_work/hug_1024.png" \
  --person-seg accurate \
  --preview-frames "300,1200,2400" --preview-dir "/tmp/qr_work/preview"

# 6. Single-pass dual Metal GPU render (blur + sticker versions simultaneously)
"$BIN/render_masked" \
  --video "/path/to/input.mov" --track-json "/tmp/qr_work/tracks.json" \
  --mode both --sticker "/tmp/qr_work/hug_1024.png" \
  --person-seg accurate \
  --out-blur "/tmp/qr_work/output_blur.mov" \
  --out-sticker "/tmp/qr_work/output_sticker.mov"

# 7. Import into Apple Photos / iCloud Photos in a dedicated album
bash scripts/import_photos.sh \
  --album "QR_Masked" \
  "/tmp/qr_work/output_blur.mov" "/tmp/qr_work/output_sticker.mov"
```

---

## Repository Structure / 目录结构

```text
video-qr-mask/
├── SKILL.md                         # Agent Skill entry point & full workflow instructions
├── README.md                        # Project overview & CLI quick start
├── LICENSE                          # MIT License
├── references/
│   └── workflow-notes.md            # HDR colorimetry, VFR sync, reverse-SIFT & anti-throttling notes
└── scripts/
    ├── inspect_video.py             # ffprobe + lsof export check + contact sheet & coordinate grid
    ├── make_emoji_sticker.swift     # Native CoreText AppleColorEmoji 1024px artifact-free PNG builder
    ├── build_template.py            # Auto or 4-corner perspective rectification into canonical template
    ├── track_qr.py                  # Reverse-SIFT + bidirectional LK optical-flow multi-QR tracker
    ├── render_masked.swift          # Metal GPU + AVFoundation + Vision HDR/P3/SDR dual renderer
    └── import_photos.sh             # Apple Photos / iCloud album importer with auto-resume sync
```

## License

MIT License — see [LICENSE](./LICENSE).
