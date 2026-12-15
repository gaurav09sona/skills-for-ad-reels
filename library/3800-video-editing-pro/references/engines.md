# Engines (pointer)

The ffmpeg ↔ VEGAS field table and the rules for shared jobs moved to [`../docs/engines.md`](../docs/engines.md)
(it is also public documentation). History: on 22-11-2026 a VEGAS smoke job and a real 69 s production job
rendered with ffbuild matched the VEGAS renders frame by frame (layout, timing, motion, captions, fades,
colours; text ~5 % larger in ffmpeg) and with the same loudness (−16.3 LUFS) and true peak (−4.4 vs −4.3 dBTP).

Performance: ffbuild composites every layer in RGBA over the full timeline: cost grows with events × frames
(≈ 0.4–1× real time on a desktop CPU for 1080p; 9:16 4K-source jobs ≈ 0.5×). VEGAS needs ~15–45 s to start, then
~1–2× real time. `render.start/length` trims after compositing (split long jobs into sections to preview fast).
