# Delivery: platforms, checks, exports

One table per destination (`vedit delivery platforms`): frame, length limit, accepted aspects, frame rate,
codecs, size limit, loudness target and true-peak ceiling, and the **safe zones** the app's own UI covers.

| Platform | Frame | Max length | Loudness | UI covers (top / bottom / left / right) |
|---|---|---|---|---|
| tiktok | 1080x1920 | 10 min | -14 LUFS ±2 | 10 / 22 / 5 / 14 % |
| reels | 1080x1920 | 90 s | -14 ±2 | 8 / 20 / 5 / 12 % |
| shorts | 1080x1920 | 3 min | -14 ±2 | 6 / 18 / 5 / 12 % |
| youtube | 1920x1080 (keeps source size) | 12 h | -14 ±2 | 5 % title-safe |
| x, linkedin, facebook | 1280x720 / 1080x1080 / 1920x1080 | 140 s / 10 min / 4 h | -14 ±3 | 5 % |
| podcast | audio-first | - | -16 ±1 | - |
| broadcast | 1920x1080 | - | -23 ±1 (EBU R128) | 5 % |

Set the destination on the edit (`output.platform` in edit.json) and QA checks it on every render and
draws the safe zones on a frame (`qa/safe_<platform>.png`): look at it. Text, captions and faces belong
inside the clear area.

```
vedit delivery check <file> --platform reels [--compare master.mp4]
vedit delivery export <file> --preset reels [--fit pad|crop|blur] [--max-mb 25] [--out x.mp4] [--dry-run]
vedit delivery compare <a> <b>        # SSIM (mean, worst) and PSNR
vedit delivery repair <file>          # remux what is readable, count the damage
vedit delivery safe <file> --platform tiktok --at 3 [--guides action,title,4:3]
vedit delivery check <file> --platform broadcast --levels bt709|ebu-r103 [--levels-tolerance 1]
vedit delivery export <file> --preset youtube --legalize bt709
vedit delivery loudness <file> --versions streaming,podcast,ebu-r128,-16/-1.5
```
Presets: tiktok, reels, shorts, x, linkedin, facebook, youtube, youtube-hdr (keeps HDR, HEVC 10-bit),
h265, prores (editing master), gif, podcast. `export` tone-maps HDR for SDR-only places, normalises
loudness with a measured two-pass loudnorm (ambience or near-silence under -40 LUFS is never pushed up to
a speech target), and checks the result. `--max-mb` runs a two-pass x264 encode at the bitrate that fits.
After an AAC encode the true peak is measured again; while it is over the ceiling the sound is encoded again with
the ceiling lowered by the overshoot (picture copied, up to 3 times; `true_peak_passes` in the result).

**Masters for editors and compositors** (no loudness change, picture kept as it is):
- `prores` (422 HQ) and `dnxhr-lb|sq|hq|hqx|444` (.mov, PCM): opaque editing masters; the written codec is
  read back.
- `prores4444`, `prores4444xq`, `qtrle` and `vp9-alpha` keep alpha. A source without alpha is refused, and the
  alpha is read back from the written file (`alpha.kept`). VP9 alpha is read with libvpx-vp9, because FFmpeg's
  own decoder drops it.
- `key-fill` writes `<name>_fill.mov` (the picture) and `<name>_key.mov` (its alpha as a luma matte), ProRes
  422 HQ with the source's timecode, for switchers and broadcast graphics. Both are checked to hold the same
  frames.
- `youtube-hdr` passes the source's HDR10 mastering display and content light level to x265, and checks they
  survived (`hdr10.kept`).

**Broadcast legal range** (`--levels`): the share of luma and of chroma samples outside it, counted in every
frame at 8 bits.
- bt709: Y 16–235, C 16–240.
- ebu-r103: Y 14–241.
- A frame over `--levels-tolerance` % fails the row.
- `--legalize` clamps an H.264 export into the range as the last filter and measures what the encode left.

**Loudness versions**: one master, one file per target, picture copied. Targets: streaming −14, spotify-loud −11,
podcast/apple −16, ebu-r128 −23, atsc-a85 −24/−2 dBTP, broadcast-jp −24, or any `LUFS/TP`. Each file is
measured after; `verified` holds only when all meet their own targets.

`--guides` draws broadcast action-safe (93 %) and title-safe (90 %) outlines, and the 4:3 centre cut with its
own, on the preview still, never into a video. The masters, legal levels, loudness versions and guides follow
kajisho5/ffmpeg-skill 3.2 (MIT).

## Reading a check
Rows are PASS / WARN / FAIL. **Format rows** (codec, pixel format, colour tags, true peak, file size,
frame timing) are safe to fix by re-exporting. **Judgement rows** change the content: duration (cut loses
words, speed-up changes motion), aspect (crop loses edges), frame rate (drops motion), loudness of quiet
ambience. Fix those only when the request already implies the answer; otherwise say what it would cost and
let the owner choose.

## Repair
`repair` saves what a damaged recording still holds (cut-off downloads, recordings with a damaged middle).
A camera file whose index was never written (battery died) needs `untrunc` and a healthy file from the same
camera: say so, don't promise.

Platform numbers are the platforms' published limits as of Oct 2026 and conventional loudness targets;
check the platform's help page when something is rejected. The single-table design follows
kajisho5/ffmpeg-skill (MIT).
