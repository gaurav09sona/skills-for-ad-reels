# Performance and memory

ffbuild renders a whole timeline with one ffmpeg process. Without care, a graph with many inputs grows with the
timeline (ffmpeg buffers frames of events that start later) and a 43 s trailer can pass 10 GB. The builder now
keeps memory predictable; the details and the VEGAS equivalents are in
[`references/performance.md`](../references/performance.md).

## Controls

| Job / CLI | Effect |
|---|---|
| `"render": {"memory": "auto"}` (default) | budget = 50 % of the free RAM at launch, never leaving < 4 GB free |
| `"memory": "low"` | 2 GB budget, proxies for every heavy source, segments early |
| `"memory": "high"` | budget = free RAM − 4 GB (dedicated render machine) |
| `--max-ram 3` / `"maxRamGB": 3` | explicit budget in GB |
| `--segments` / `--no-segments` | force / forbid the segmented render |
| `"maxInputs": 8` | simultaneous video inputs before segmenting (6 when any source is 4K) |
| `"ffmpeg": {"decodeThreads": 2, "filterThreads": 6, "hwaccel": "auto"}` | per-input decoder threads, filter threads, hardware decoding for ≥ 2560 px sources |
| `--dry-run` | prints the estimate and the strategy without rendering |

The result JSON (`<job>.ffbuild.result.json`) records, per format,
`memory: {mode, estimateGB, limitGB, freeAtStartGB, videoInputs, peakGB, ffmpegSeconds}`.

## Measured

Windows 11 desktop, 12-core CPU, 39 GB RAM, software decoding of 1080p and hardware decoding of 4K sources,
libx264 `high`. Peak = peak working set of the ffmpeg process (max over segments).

| Render | Sources | Strategy | Peak RAM | Time |
|---|---|---|---|---|
| epic-trailer 9:16, 1080×1920@24, 43.6 s, 20 video inputs, 5 optical-flow ramps | 4K + 1080p | 5 segments | 4.0–4.4 GB | 252–299 s |
| epic-trailer 16:9, 1920×1080@24, same timeline | 4K + 1080p | 5 segments | 4.0 GB | 270–294 s |
| gaming-montage 16:9, 1920×1080@60, 16.9 s, 15 inputs, every 24 fps 4K shot interpolated (`mci`) | 4K | 4 segments | 8.0 GB (over the 6.3 GB budget → `mci` cost recalibrated to ~1.4 GB per instance at 1080p; such windows are now split further) | 820 s |
| same, after the recalibration | 4K | 5 segments ≤ 4.9 s | 4.5 GB | 760 s |
| same, 9:16 / YouTube 2160p60 upload (upscaled at the end) | 4K | 5 / 4 segments | 4.0 / 8.2 GB (the 4K encoder was not in the estimate → added) | 770 / 800 s |
| 60 fps gameplay montage from 1440p60 captures, 35 s, 34 shots, no interpolation: 16:9 / 9:16 1080p60 | 1440p | 6 segments | 2.5 GB | 160–200 s |
| same montage, YouTube upload 3840×2160@60 (upscaled at the end) | 1440p | 6 segments | 5.9 GB | 300–355 s |
| quality test 1440p60, 8 s, 2 shots | 1440p | single graph | — | 33 s |
| quality test 1080p30, 10 s, 2 shots, dark storm gradients (18 Mbps, no banding in the 1:1 crops) | 1080p | single graph | — | 27 s |
| quality test 1080p120 from 60 fps captures (`interpolate: "mci"`), 8 s | 1440p | single graph | — | 585 s (visible warping on fast camera turns: capture at 120 fps instead) |
| same 9:16 timeline before the optimisations (single graph, 24 decoder threads per input) | | single graph | > 10 GB, still growing (stopped) | — |

Rules of thumb from these renders:
- A 1080p segment with 4–6 inputs peaks at 2–4.5 GB; a 4K output roughly 3× that.
- Optical-flow interpolation (`interpolate: "mci"`) is the most expensive thing in a render: ~50× slower than
  real time at 1080p60 and ~1.4 GB per simultaneous instance. Record at the delivery frame rate instead.
- Segments add almost nothing to the total time (stream copy join, audio rendered once).
- On a machine someone is using: one heavy render at a time and `memory: auto`.

## GPU encoding and CPU cap

- **Drafts and previews use the hardware encoder by default** (NVENC on NVIDIA, AMF on AMD, QSV on Intel,
  VideoToolbox on macOS; probed once per run, CPU x264 when none works): the CPU stays free for the filter graph.
  `vep.py preview` and `--draft` therefore leave the GPU doing the encode.
- **Deliveries** (`standard`/`high`/`max`) stay on x264 unless asked: `"render": {"gpu": true}` (or `VEP_GPU=1`, or
  `render.ffmpeg.encoder: "auto" | "auto-hevc" | "auto-av1"`). NVENC is tuned per level: `-preset p7 -tune hq
  -multipass fullres -rc vbr -cq 19 -spatial-aq 1 -temporal-aq 1 -rc-lookahead 32 -bf 3 -b_ref_mode middle` at
  `high` (B-frames as references on h264/hevc), capped by the level's bitrate. Compare the QC 1:1 crops: NVENC can
  band in dark smooth gradients and soften fine HUD text a little more than x264 `slow` at the same bitrate; the
  builder notes it whenever a hardware encoder is used.
- **Decoding** on the GPU: `render.ffmpeg.hwaccel` = `auto` (default: sources >= `hwaccelMinSize`, 2560 px) | `cuda` |
  `d3d11va` | `qsv` | `none`; an explicit value applies to every source. Frames come back to system memory: it
  helps 4K / high-bitrate 240 fps sources more than 1080p ones.
- **CPU cap**: filters and the CPU encoder use at most 75 % of the logical cores by default; set
  `render.ffmpeg.maxThreads` or `VEP_MAX_THREADS=4` when two renders run in parallel or the PC is in use.
- **Headless Chrome captures** (UI recordings rendered frame by frame): start Chrome with the GPU, otherwise it
  falls back to SwiftShader (software GL: slow, sometimes different colours): `--use-angle=d3d11 --enable-gpu
  --ignore-gpu-blocklist --enable-gpu-rasterization --enable-zero-copy` on Windows (`--use-angle=metal` on macOS,
  `--use-gl=egl` on Linux) and check `chrome://gpu` in the same profile (GL_RENDERER must not say SwiftShader).
  Never pass `--disable-gpu` / `--enable-unsafe-swiftshader` for captures.
