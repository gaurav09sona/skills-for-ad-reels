# Performance and memory

Video editing uses RAM; the goal is to use it **predictably** and never starve the machine the editor is using.

## ffbuild (ffmpeg engine)

Always on:
- **Few decoder threads per input** (`render.ffmpeg.decodeThreads`, default 2). Frame-threaded decoders keep one
  full frame per thread: 16 inputs × 24 threads × a 4K frame was the main cause of a 12 GB render.
- **Crop and scale at the input**: a `fill` shot with a fixed framing is cropped to the visible window in source
  pixels and scaled to the frame size *before* conversion to RGBA; big sources with moving framings are pre-scaled
  to the size they need (fit × punch × zoom × margin). No 4K frames travel through the graph of a 1080p render.
- **Trim at the source** (`-ss`/`-t` per input) and `-stream_loop` only when a clip is really shorter than its use.
- **Hardware decoding** for sources ≥ 2560 px (`render.ffmpeg.hwaccel`: `auto` default, `cuda`, `d3d11va`,
  `videotoolbox`, `vaapi`, `none`); unsupported codecs fall back to software.
- **Thread limits**: `-filter_complex_threads` = half the cores, max 6 (`render.ffmpeg.filterThreads`).

Memory strategy (`render.memory`: `auto` | `low` | `high`, or `--max-ram GB` / `render.maxRamGB`):
- `auto` (default): limit = 50 % of the free RAM at launch, and never leave less than 4 GB free.
  `low`: 2 GB and proxies for every heavy source. `high`: free RAM minus 4 GB.
- ffbuild estimates the peak and also counts the simultaneous video inputs: ffmpeg queues frames of events that
  start later in the timeline, so a single graph with many inputs grows with the timeline even when every input is
  small (measured: a 43 s, 16-input 1080×1920 trailer passed 7 GB and kept growing). Above the limit or above 8
  inputs (6 when any source is 4K: `render.maxInputs`) it renders in **segments**: windows cut where no event,
  title or whip/zoom/flash transition spans the boundary, each window rendered with the final encoder settings
  (sources ≥ 2.2× the frame first decoded to small proxies), the audio rendered once for the whole timeline, then
  the windows joined by stream copy (no re-encode) and the audio muxed. Peak ≈ one window. Each window is
  estimated again before it renders and split at the cut nearest its middle while it would not fit (dense
  montages, many optical-flow `interpolate` events: each `mci` instance holds several frames and motion-vector
  planes, measured 7–8 GB for 60 fps 1080p windows with 4–5 of them).
- `--segments` forces it, `--no-segments` disables it; `--dry-run` prints the estimate and the choice.
- The result JSON records `memory: {mode, estimateGB, limitGB, freeAtStartGB, videoInputs, peakGB}` (peak working set
  of the ffmpeg process, max over segments) and `seconds`.

Typical peaks measured on this kind of PC (Windows 11, 12-core CPU, 39 GB RAM), H.264 `high`, with the optimisations
above — see the table in `docs/performance.md` (filled from the example renders' result JSON).

Rules of thumb: one heavy render at a time on a machine someone is using; 4K/120 fps or > 8 sources → segments;
interpolation (`minterpolate` mci) is CPU-heavy (~1–2 fps at 1080p60 output on 12 cores) and holds ~1.4 GB per instance.

## VEGAS Pro 19

- **Proxies**: right-click media → *Create Video Proxy* (or Preferences → General → *Automatically create proxies*
  for 4K+); the timeline uses `.sfvp0` proxies, renders use the originals. For unattended builds, `vegas_prep.py`
  bakes heavy ffmpeg-only parts into ProRes files; reuse those instead of re-baking.
- **Dynamic RAM preview** (Options → Preferences → Video → *Dynamic RAM Preview max (MB)*): 200–500 MB is enough for
  scripted renders; large values only help interactive RAM previews and take memory from the render.
- **Render by regions** for long or heavy timelines: `regions` in the job + one `renders[]` entry per region
  (`start`/`length`), then join with ffmpeg concat (stream copy) — the same idea as ffbuild's segments.
- Close other projects; one VEGAS instance per render (the wrapper refuses a second one by default).
