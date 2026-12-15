# Export presets

The renderer always exports H.264 video in an MP4 container at 30 fps with
square pixels, `yuv420p`, and `+faststart`. Source audio is optional AAC at
192 kb/s. The workflow never adds, downloads, generates, or mixes background
music.

| Timeline preset | Final | Preview |
| --- | --- | --- |
| `landscape-1080p` | 1920×1080, CRF 20 | 640×360, CRF 30 |
| `portrait-1080p` | 1080×1920, CRF 20 | 360×640, CRF 30 |
| `square-1080p` | 1080×1080, CRF 20 | 540×540, CRF 30 |

Use preview output for review and iteration. Render the final preset only after
the user approves the preview, then pass it through `qa_output.py` before
promotion to the final deliverable path.
