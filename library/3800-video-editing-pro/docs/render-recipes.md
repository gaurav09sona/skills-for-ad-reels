# Render recipes

The complete table per destination (YouTube, Shorts, TikTok, Reels, Instagram feed, Discord size caps, masters,
alpha, GIF) with ffmpeg settings, VEGAS renderer/template and sourced platform specs is in
[`references/delivery.md`](../references/delivery.md); raw ffmpeg recipes in [`references/ffmpeg.md`](../references/ffmpeg.md).

Most used with this skill:

| Goal | Command / job |
|---|---|
| Final, both formats | `python scripts/vep.py build job.json --qc` with `"render": {"quality": "high"}` (x264 slow, ≥ 16 Mbps at 1080p, AAC 256k, BT.709, −14 LUFS / −1 dBTP) |
| Any size × fps × level | `"render": {"resolution": "1440p", "fps": 60, "quality": "max", "tenBit": true}` — table with Mbps and MB/min in `references/delivery.md` (`python scripts/quality.py --table`) |
| YouTube | `"render": {"destination": "youtube"}` → 2160p (upscaled if needed) at `high`; gaming upload variant in `examples/gaming-montage` |
| 60/120 fps | keep `project.fps` = capture fps; `render.qc.motion: true`; interpolation only with `interpolate: "mci"` (warned) |
| Low memory | `"render": {"memory": "low"}` or `--max-ram 3` (segments + proxies) |
| Fast preview | `--draft` (ultrafast CRF 28) and/or `--encoder auto` (NVENC / QSV / AMF / VideoToolbox when present) |
| One format | `--format 9x16` |
| Master with alpha | `"render": {"file": "x.mov", "ffmpeg": {"encoder": "prores_ks", "alpha": true}, "loudness": false}` |
| HEVC / 10-bit | `"ffmpeg": {"encoder": "libx265", "tenBit": true}` |
| Size cap (Discord 20 MB) | `python scripts/vep.py fit in.mp4 out.mp4 --mb 20` |
| Loudness only | `python scripts/vep.py loudnorm in.mp4 out.mp4 --target youtube` (video copied) |
| Broadcast | `"render": {"loudness": {"i": -23, "tp": -1}}`, QC `--profile broadcast` |
| Editable VEGAS project | `python scripts/vep.py vegas job.json --run` |
| Captions file for platforms | `python scripts/vep.py captions srt words.json -o video.srt` |
