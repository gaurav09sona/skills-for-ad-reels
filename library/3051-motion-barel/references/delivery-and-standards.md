# Delivery and standards

## 1. The render

`npx -y hyperframes@0.8.143 render --skill=product-launch-video --quality high --output renders/video.mp4`
(Benchmark: 1 min 42 s rendered in 2 min 20 s on a PC with an Intel Arc graphics card.)

## 2. Versions to deliver

`python -I scripts/livraison.py <video.mp4> <output folder> [--tv] [--whatsapp] [--affiche <second>]`

Loudness: **fixed gain**, never compression (the voice/music mix stays exactly as it was set); no limiter: the true peak is measured on the encoded file (AAC included) and, if it exceeds the target, the gain is lowered by the overshoot and the encode redone. A very peaky mix therefore comes out below -16 LUFS (the script flags it): soften the transients in the mix rather than compressing at delivery. Do not deliver with `loudnorm`: it falls back to dynamic mode as soon as the film's loudness range exceeds its target, and the music then creeps up between sentences.

**The skill's delivery targets.** Web, social and WhatsApp: -16 LUFS integrated, true peak ≤ -1.5 dBTP (a skill choice, applied by `scripts/livraison.py` with fixed gain; this is not a standard). Television: -23.0 LUFS integrated, true peak ≤ -1 dBTP (EBU R 128 v5.0, November 2023; ±1.0 LU allowed when the target is not practically attainable, ±0.2 LU measurement tolerance in quality control), unless the channel's tech spec says otherwise; for an ad or trailer, maximum short-term loudness -18 LUFS (EBU R 128 s1).

**Platform normalization levels** (these are not delivery targets): Spotify brings tracks to -14 LUFS (recommended true peak ≤ -1 dBTP, ≤ -2 dBTP if the master is louder than -14 LUFS); Apple Podcasts recommends -16 LKFS ±1 dB; YouTube: no official public document (the -14 LUFS figure comes from third-party measurements).

| Version | Settings | Notes |
|---|---|---|
| Web master | -16 LUFS integrated, true peak -1.5 dBTP, H.264 1080p, AAC 192 kb/s, `faststart` | Website, YouTube, LinkedIn, trade shows |
| WhatsApp | Under 30 MB (a cap chosen by the skill so the file can be sent as is, without heavy re-encoding; WhatsApp has no stable official public limit: according to third-party sources, about 16 MB for a video sent normally, up to 2 GB as a document): two-pass x264, video bitrate = (28 MB x 8) / duration minus 128 kb/s for audio; 1080p kept | 1 min 42 s → 2 Mb/s, 27.5 MB |
| Vertical 9:16 | A deliberate reframe (not just a center crop): redo the shot layouts or compose at 1080 x 1920 from the storyboard stage | TikTok, Reels, Status |
| TV | See section 3 | Broadcast master control |
| Poster frame | A frame from a settled moment (title and logo visible), as a JPEG; embedded as frame 0 for the web only | Never as frame 0 of a TV master (single-frame flash) |

Always measure every delivered file: `ffmpeg -i <file> -af ebur128=peak=true -f null -` and `ffprobe` (duration, resolution, codecs).

## 3. TV broadcast standards (when the channel provides no tech spec)

Ask for the channel's technical specification first: it takes precedence. Failing that:
- **Picture**: 1920 x 1080, 25 fps progressive (1080p25) or interlaced 1080i50; BT.709 color space; legal levels (black 16, white 235 in 8-bit).
- **Safe areas** (EBU R95): action within 93% of the frame (3.5% margin on each side), titles within 90% (5% margin). Check on a still frame with an overlay template.
- **Sound**: 48 kHz, 24-bit, stereo; loudness -23 LUFS integrated, true peak -1 dBTP (EBU R128), reasonable loudness range.
- **Container**: ProRes 422 HQ (MOV) or XDCAM HD 50 (MXF) master depending on the broadcaster; file names without spaces or accented characters.
- **Head and tail**: preroll and held ending (1 to 2 s of black or a title card) if master control asks for it.
- Converting a 30 fps render to 25 fps changes the pacing: render directly at 25 fps for TV whenever possible (set the frame rate in the HyperFrames project before building the shots).

## 4. What is handed to the user

1. The video files (master and versions) and the poster frame.
2. The contact sheets.
3. The readable storyboard (`02-STORYBOARD.md`), the voice script, the brief, `REFERENCE.md`, `BRAND.md`.
4. A reusable prompt (`03-PROMPT-<project>.md`).
5. Points to confirm before release: approval from the organizations mentioned, an "AI-generated voice" disclosure if the voice tool requires one, music licensing, pronunciation of proper names.
6. A short share text (see `tones-and-laws.md`) if the video is going out on social media.

Handoff: the files are presented to the user; nothing is published online without their approval.
