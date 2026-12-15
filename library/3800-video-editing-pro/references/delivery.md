# Delivery: render recipes per destination

Principles: **render from the timeline at the destination's size/fps**; keep the source frame rate (never invent
frames silently); final files are H.264 yuv420p 8-bit BT.709 limited + AAC 48 kHz unless noted; `+faststart`; then
`qc.py --profile <dest>`. Exception: **YouTube gets 4K by default** (`render.destination: "youtube"` → 2160p,
upscaled from a smaller edit when needed): YouTube gives 4K uploads far more bitrate on playback (VP9/AV1), so
foliage, particles, grain and fast gaming motion survive. Not for Discord, messaging or any size-capped upload.

## Quality levels × resolution × fps (`render.quality`, `render.resolution`, `render.fps`)

`scripts/quality.py` (also `vep.py` has no subcommand for it: run `python scripts/quality.py --table`) turns a level
into a target bitrate for the output size and fps and into encoder settings for x264, x265, NVENC (H.264/HEVC/AV1),
AMF, QSV and VideoToolbox; ffbuild uses it, vegas_prep derives the VEGAS template bitrate from it and the QC checks
that the measured bitrate falls in the level's range.

| Level | Use | x264 / x265 | NVENC | Bits/pixel · floor at 1080p |
|---|---|---|---|---|
| `draft` | previews | ultrafast CRF 28 / 30 | p1 CQ 30 | 0.035 |
| `standard` | streaming, socials | medium CRF 20 / 22, VBV cap 1.5× | p5 CQ 22 VBR | 0.09 · 8 Mbps |
| `high` | **default for deliveries**: clean at full screen, grain kept | slow CRF 16 / 18 + `aq-mode=3` (dark gradients), cap 1.5× | p6 CQ 19, spatial+temporal AQ, lookahead 32 | 0.16 · 16 Mbps |
| `max` | archive-grade delivery; `tenBit: true` → HEVC/AV1 10-bit against banding | slower CRF 13 / 15 + `aq-mode=3` | p7 CQ 15, multipass fullres | 0.28 · 24 Mbps |
| `master` | work file | ProRes 422 HQ (4444 with alpha), PCM 24-bit, `.mov` | — | ~176 Mbps at 1080p30 |

Bitrate · size per minute (video only), output of `python scripts/quality.py --table` (ProRes column: Apple
ProRes white paper figures for 422 HQ, scaled by fps):

| Resolution (16:9 / 9:16) | fps | standard | high | max | master (ProRes HQ) |
|---|---|---|---|---|---|
| 720p 1280x720 / 720x1280 | 24 | 4 Mbps · 27 MB/min | 7 Mbps · 53 MB/min | 11 Mbps · 80 MB/min | 56 Mbps · 0.4 GB/min |
| 720p 1280x720 / 720x1280 | 30 | 4 Mbps · 27 MB/min | 7 Mbps · 53 MB/min | 11 Mbps · 80 MB/min | 70 Mbps · 0.5 GB/min |
| 720p 1280x720 / 720x1280 | 60 | 5 Mbps · 38 MB/min | 9 Mbps · 66 MB/min | 16 Mbps · 116 MB/min | 140 Mbps · 1.1 GB/min |
| 720p 1280x720 / 720x1280 | 120 | 7 Mbps · 52 MB/min | 12 Mbps · 94 MB/min | 22 Mbps · 164 MB/min | 280 Mbps · 2.1 GB/min |
| 720p 1280x720 / 720x1280 | 144 | 8 Mbps · 58 MB/min | 14 Mbps · 103 MB/min | 24 Mbps · 180 MB/min | 336 Mbps · 2.5 GB/min |
| 1080p 1920x1080 / 1080x1920 | 24 | 8 Mbps · 60 MB/min | 16 Mbps · 120 MB/min | 24 Mbps · 180 MB/min | 141 Mbps · 1.1 GB/min |
| 1080p 1920x1080 / 1080x1920 | 30 | 8 Mbps · 60 MB/min | 16 Mbps · 120 MB/min | 24 Mbps · 180 MB/min | 176 Mbps · 1.3 GB/min |
| 1080p 1920x1080 / 1080x1920 | 60 | 11 Mbps · 84 MB/min | 20 Mbps · 149 MB/min | 35 Mbps · 261 MB/min | 352 Mbps · 2.6 GB/min |
| 1080p 1920x1080 / 1080x1920 | 120 | 16 Mbps · 118 MB/min | 28 Mbps · 212 MB/min | 49 Mbps · 370 MB/min | 705 Mbps · 5.3 GB/min |
| 1080p 1920x1080 / 1080x1920 | 144 | 17 Mbps · 130 MB/min | 31 Mbps · 231 MB/min | 54 Mbps · 405 MB/min | 846 Mbps · 6.3 GB/min |
| 1440p 2560x1440 / 1440x2560 | 24 | 14 Mbps · 106 MB/min | 28 Mbps · 213 MB/min | 43 Mbps · 320 MB/min | 252 Mbps · 1.9 GB/min |
| 1440p 2560x1440 / 1440x2560 | 30 | 14 Mbps · 106 MB/min | 28 Mbps · 213 MB/min | 43 Mbps · 320 MB/min | 315 Mbps · 2.4 GB/min |
| 1440p 2560x1440 / 1440x2560 | 60 | 20 Mbps · 149 MB/min | 35 Mbps · 266 MB/min | 62 Mbps · 464 MB/min | 631 Mbps · 4.7 GB/min |
| 1440p 2560x1440 / 1440x2560 | 120 | 28 Mbps · 212 MB/min | 50 Mbps · 375 MB/min | 88 Mbps · 657 MB/min | 1261 Mbps · 9.5 GB/min |
| 1440p 2560x1440 / 1440x2560 | 144 | 31 Mbps · 231 MB/min | 55 Mbps · 411 MB/min | 96 Mbps · 719 MB/min | 1514 Mbps · 11.4 GB/min |
| 2160p 3840x2160 / 2160x3840 | 24 | 32 Mbps · 240 MB/min | 64 Mbps · 480 MB/min | 96 Mbps · 720 MB/min | 566 Mbps · 4.2 GB/min |
| 2160p 3840x2160 / 2160x3840 | 30 | 32 Mbps · 240 MB/min | 64 Mbps · 480 MB/min | 96 Mbps · 720 MB/min | 708 Mbps · 5.3 GB/min |
| 2160p 3840x2160 / 2160x3840 | 60 | 45 Mbps · 336 MB/min | 80 Mbps · 597 MB/min | 139 Mbps · 1045 MB/min | 1415 Mbps · 10.6 GB/min |
| 2160p 3840x2160 / 2160x3840 | 120 | 63 Mbps · 475 MB/min | 113 Mbps · 844 MB/min | 197 Mbps · 1478 MB/min | 2831 Mbps · 21.2 GB/min |
| 2160p 3840x2160 / 2160x3840 | 144 | 69 Mbps · 520 MB/min | 123 Mbps · 926 MB/min | 216 Mbps · 1619 MB/min | 3397 Mbps · 25.5 GB/min |

Video only; add ~1.9 MB/min for AAC 256 kb/s. Sizes are targets (VBR, capped at 1.5x); easy content (static UI, flat colours) comes out smaller, grain and foliage at the cap.

Add ~1.9 MB/min for AAC 256 kb/s. VBR with CRF/CQ anchors: easy content (UI, flat colour) comes out smaller;
grain, foliage and particles reach the cap. YouTube's own table (support.google.com/youtube/answer/1722171,
fetched 22-11-2026): 1080p 8 / 12, 1440p 16 / 24, 2160p 35–45 / 53–68 Mbps (24–30 / 48–60 fps) — `standard` sits
at or above it, `high` above it.

## Frame rates (24, 25, 30, 50, 60, 120, 144)

- The project fps is the timeline fps; `render.fps` changes only the output. Sources slower than the project are
  **flagged** (frames would repeat). Interpolation only when asked: `project.interpolate` or event `interpolate`:
  `"mci"` (minterpolate, motion-compensated: real new frames, warping on fast motion/edges/text — the builder warns)
  or `"blend"` (frame blending, ghosting). Slow motion (`rate` < 1, `speedRamp` below 1) from 24/30 fps footage needs
  `interpolate: "mci"` or high-frame-rate sources.
- QC: `--fps` checks the nominal rate; `--motion` (or any ≥ 50 fps output) counts unique frames with mpdecimate and
  fails when < 80 % are unique (duplicated frames = fake 60/120 fps).
- 120/144 fps: YouTube plays up to 60 fps; high-frame-rate files are for local playback, Discord clips, slow-motion
  intermediates and monitors that show them. H.264 level 5.2 is needed for 1080p120 (x264 picks it automatically).

## YouTube upload upscale (1440p / 2160p) and gaming

- Why: YouTube re-encodes everything; 1440p/2160p uploads get more bitrate and (on most videos) VP9/AV1 streams.
  That last part is **community observation, not documented by YouTube** (OBS forum threads, VideoHelp, 2022–2025);
  results vary and processing of high resolutions can take hours. YouTube's documented part: upload at the recorded
  frame rate and its bitrate table above.
- How: `render.resolution: "2160p"` (or `"1440p"`; `destination: "youtube"` does 2160p automatically), lanczos
  (default) or `scaler: "spline36"`, optional `sharpen: 0.2–0.3` (very light, luma only), fps kept, quality `high`
  → 2160p60 ≈ 80 Mbps (above YouTube's 53–68 range). GPU: `--encoder h264_nvenc` (p6/p7, `-tune hq`, VBR, AQ) or
  `hevc_nvenc`; CPU: x264 slow.
- Worth it: gaming with fast motion, foliage (Minecraft!), particles, grain, confetti, water. Not worth it: static
  screen recordings and talking heads (1080p60 is enough), Discord/WhatsApp, anything with a size cap or slow upload.
- Example: `examples/gaming-montage` format `youtube-4k-upload` (QC checks 3840×2160, 60 fps, bitrate range).

## Platform specs (checked 22-11-2026)

| Platform | What the platform says | Source (fetched 22-11-2026) |
|---|---|---|
| YouTube | MP4, moov at front, no edit lists; H.264 High, progressive, 2 B-frames, closed GOP of half the frame rate, CABAC, VBR, 4:2:0; AAC-LC/Opus 48 kHz, stereo 384 kbps; SDR bitrates 1080p 8 Mbps (24–30 fps) / 12 Mbps (48–60), 1440p 16/24, 2160p 35–45 / 53–68 Mbps; BT.709 | support.google.com/youtube/answer/1722171 |
| YouTube Shorts | square or vertical, **up to 3 min** (uploads from 15-10-2024; Official Artist Channels from 08-12-2025). Shorts > 1 min with a Content ID claim are blocked. Audio-library tracks usually max 90 s inside a Short | support.google.com/youtube/answer/15424877 |
| TikTok | ads: 9:16 recommended (min 540×960), mp4/mov, ≤ 10 min, ≤ 500 MB, bitrate ≥ 516 kbps; safe-zone overlay files, no pixel numbers. Organic: 1080×1920, re-encoded by TikTok (third-party guides; file caps vary by app/web) | ads.tiktok.com/help/article/video-ads-specifications (updated June 2026) |
| Instagram Reels | ads: 9:16, 1440×2560 recommended, MP4/MOV, H.264, square pixels, fixed fps, progressive, AAC stereo ≥ 128 kbps, ≤ 4 GB, 0 s–15 min; safe zone top 14 % / bottom 35 % / sides 6 %. Organic Reels: up to 3 min (third-party consensus), 1080×1920 | facebook.com/business/ads-guide (Instagram Reels video, page © 2026) |
| Instagram feed | 4:5 1080×1350 recommended for feed video (third-party consensus) | kapwing / hopperhq 2026 guides |
| Discord | free uploads **20 MB** (raised from 10 MB on 13-08-2026), Nitro Basic 50 MB, Nitro 500 MB. Inline playback reliable for H.264/AAC MP4 and VP9/Opus WebM; HEVC often not | dexerto.com news 13-08-2026 (support.discord.com returned 403 to the fetch) |

Re-check these when older than ~6 months; numbers drift (Discord changed twice in two years).

## Recipe table — ffmpeg (ffbuild `render.ffmpeg` / CLI) and VEGAS (renderer + template)

VEGAS renderer names/templates below are the **real ones on this install** (from `vegas-run.ps1 -Inspect`,
22-11-2026). VEGAS has no stock 9:16, no exact 60.000 fps and no 4:5 template → use a **derived template**
(`render.template` object in the job, verified for `MAGIX AVC/AAC MP4` only).

| Destination | Size / fps | ffmpeg video | Audio | GPU? | VEGAS 19 equivalent |
|---|---|---|---|---|---|
| **YouTube 1080p** | 1920×1080, source fps (30 or 60) | `libx264 -preset slow -crf 16 -profile:v high -g <fps/2> -bf 2` (≈ 15–25 Mbps; ≥ YouTube's 8/12 Mbps) | AAC 384k 48 kHz | CPU for final; `h264_nvenc -preset p5 -tune hq -rc vbr -cq 18` OK when in a hurry | `MAGIX AVC/AAC MP4` / `Internet HD 1080p 59.94 fps` (20 Mbps) or `… 29.97 fps` (12 Mbps); exact 60/30 → derived `{base:"Internet HD 1080p 59.94 fps", fps:60, videoKbps:20000, maxKbps:40000}` |
| **YouTube 4K** | 3840×2160, 30/60 | `libx264 -crf 18 -preset slow` (slow) or `hevc_nvenc -preset p6 -tune hq -rc vbr -cq 20 -tag:v hvc1` (≈ 50–80 Mbps at 60) | AAC 384k | **GPU recommended** (4K x264 slow ≈ 0.2–0.5× real time) | `MAGIX AVC/AAC MP4` / `Internet UHD 2160p 59.94 fps` (40 Mbps) or `… (NVENC)`; HEVC: `MAGIX HEVC/AAC MP4` / `Internet UHD 2160p 59.94 fps (NVENC)` — NVENC templates **not verified** |
| **YouTube Shorts** | 1080×1920, 30/60, ≤ 180 s | `libx264 -crf 16 -preset slow` | AAC 256–384k | CPU | derived `{base:"Internet HD 1080p 59.94 fps", width:1080, height:1920, fps:60, videoKbps:16000, maxKbps:32000}` (verified, smoke test) |
| **TikTok** | 1080×1920, 30 (60 accepted) | `libx264 -crf 18 -preset slow -maxrate 15M -bufsize 30M` | AAC 256k | CPU | same derived template, `fps:30, videoKbps:12000, maxKbps:20000` |
| **Instagram Reels** | 1080×1920, 30 | `libx264 -crf 18 -preset slow -maxrate 12M -bufsize 24M` (Meta recompresses hard; clean source matters more) | AAC 256k (≥ 128k) | CPU | derived, `fps:30, videoKbps:12000` |
| **Instagram feed** | 1080×1350 (4:5), 30 | as Reels | AAC 256k | CPU | derived, `width:1080, height:1350, fps:30` (not verified) |
| **Discord** (size cap) | ≤ 1080p; 720p/540p when the bitrate is low | `python scripts/fit_size.py in.mp4 out.mp4 --mb 20` (2-pass x264; formula below) | AAC 96–128k | CPU 2-pass for exact size; `--gpu` (NVENC multipass) is faster, slightly less exact | render a master, then `fit_size.py`; or derived template with `videoKbps` = formula (VEGAS is 1-pass VBR → aim 10 % lower) |
| **Master / intermediate** | timeline size/fps | `prores_ks -profile:v 3` (422 HQ) `-pix_fmt yuv422p10le -vendor apl0`, `.mov`; or DNxHR HQ (`dnxhd -profile:v dnxhr_hq`) | PCM s24le 48k | CPU | `Apple ProRes` / `ProRes HQ - 1920x1080-59.94p` (also 25p/29.97p/50p, 3840x2160 and 4096x2160 variants) |
| **Alpha (titles, lower thirds)** | timeline size/fps | ffbuild `render.ffmpeg: {encoder:"prores_ks", alpha:true}` → ProRes 4444 `yuva444p` .mov (verified); web: `{encoder:"libvpx-vp9", alpha:true}` → `.webm` yuva420p (verified, `alpha_mode=1`); or PNG sequence (`-c:v png out_%05d.png`) | none / PCM | CPU | VEGAS: no 4444 stock template listed; `Video for Windows` / `Default Template (uncompressed)` + alpha option, or ProRes XQ custom — **not verified**; prefer ffmpeg |
| **GIF** | 480–640 wide, 12–15 fps, ≤ 10 s | palette 2-step (`ffmpeg.md` → GIF, verified) | — | CPU | none (no GIF renderer) → ffmpeg |
| **WebM** | as source | `libvpx-vp9 -crf 31 -b:v 0 -row-mt 1` (or `av1_nvenc -cq 30`, verified works) | `libopus 128k` | VP9 CPU; AV1 GPU | none → ffmpeg |
| **Audio only** | — | WAV `-c:a pcm_s24le -ar 48000`; M4A `-c:a aac -b:a 256k`; MP3 `-c:a libmp3lame -b:a 320k`; Opus `-c:a libopus -b:a 128k` | | — | renderers `Wave (Microsoft)`, `FLAC Audio`, `MP3 Audio`, `AAC Audio` (templates e.g. `44,100 Hz, 16 Bit, 256 Kbps, Stereo, AAC LC` — 44.1 kHz only in the list); Wave/MP3 template names **not listed** by the builder's inspect (it only lists video renderers' templates) |

Notes:
- YouTube upload trick (common practice, not official): uploading 1440p+ gets a better codec ladder; for 1080p
  sources it can be worth a `scale=2560:1440:flags=lanczos` render. Only for content where it matters (gaming, fine UI).
- `-g <fps/2>` follows YouTube's closed-GOP recommendation; harmless elsewhere.
- Lower CRF = higher quality. x264: 16 near-transparent, 18 visually transparent for most, 23 default. x265 ≈ x264 CRF + 2–4.
- 10-bit HEVC only for HDR or masters; phones/Discord/Instagram play 8-bit H.264 best.

## Discord / size-capped bitrate

```
total_kbps = MB_limit × 8000 × (1 - 0.04 margin) / duration_s
video_kbps = total_kbps - audio_kbps
```
Example 60 s for 20 MB: 20×8000×0.96/60 = 2560 kbps total → 128 k audio → **2432 kbps video → 720p30**.
Resolution guide for H.264 (30 fps): 1080p ≥ 4.5 Mbps, 720p ≥ 2.2, 540p ≥ 1.3, 480p ≥ 0.9, 360p ≥ 0.5.
Below ~150 kbps video: shorten or split. `fit_size.py` applies this and checks the final size (verified: 2 MB cap →
1.82 MB with x264 2-pass, 1.96 MB with NVENC).

## Naming

`<project>_<variant>_<dest>_<WxH>_<fps>_v<NN>.mp4` → `acme-docs_es_shorts_1080x1920_60_v03.mp4`.
Never overwrite a delivered version; bump `vNN`.
