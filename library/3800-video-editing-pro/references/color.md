# Colour

SDR delivery = **BT.709 primaries/transfer/matrix, limited ("tv") range, yuv420p 8-bit**. Most "washed out" or
"crushed" complaints are range/matrix mistakes, not grading.

## Range and matrix (fix first)

| Symptom | Cause | Fix |
|---|---|---|
| Washed out, greys instead of black (blacks ~16) | full-range data shown as limited… twice; or limited source expanded wrongly | make the chain explicit: `scale=in_range=pc:out_range=tv` (full source) or tag correctly |
| Crushed blacks, clipped whites | limited source treated as full | `scale=in_range=tv:out_range=pc` only for RGB/PNG outputs; video stays tv |
| Slight hue shift (reds orange, greens shift) | BT.601 vs BT.709 matrix mismatch (untagged HD) | `scale=in_color_matrix=bt709:out_color_matrix=bt709` + tag output |
| Different look in browser vs player | untagged file | always tag: `-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv` |

- ffbuild converts every YUV source to RGB with the **probed** matrix/range (untagged HD → BT.709, `yuvj*`/`pc` → full),
  composites in RGB, and writes BT.709 limited with tags set on the frames (`setparams`), so tags really land in the
  stream (plain `-color_*` options were not enough with ffmpeg 9 — verified: primaries stayed unset).
- VEGAS 19: *Project Properties → Pixel format*: 8-bit (video levels) for normal SDR work; 32-bit floating point
  (full range) only for HDR/ACES. In 8-bit projects, studio-RGB/computer-RGB issues appear with some sources:
  use the *Levels* FX presets "Computer RGB to Studio RGB" / "Studio RGB to Computer RGB" only when the preview
  clearly shows the shift (check with the video scopes: View → Window → Video Scopes).
- Phones: iPhone HDR (HLG / Dolby Vision, `color_transfer=arib-std-b67`) looks grey/washed in SDR timelines →
  tone-map: `zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`
  (needs zscale; present in this build).

## Correction order (per shot)

1. Exposure / levels: blacks just touching 0–2 %, whites ≤ 100 % on the waveform; don't clip skin highlights.
2. White balance: neutral greys neutral (vectorscope centre).
3. Contrast: gentle S-curve.
4. Saturation: +0–15 %; skin on the skin-tone line.
5. Match shots of the same scene to a hero shot (VEGAS *Color Match* FX or side-by-side scopes).
6. Look/LUT last, at 30–70 % strength, same for the whole piece.

ffmpeg equivalents: `eq=brightness=0.02:contrast=1.06:saturation=1.1:gamma=1.0`, `colorbalance=rs=.03:bs=-.03`,
`curves=preset=medium_contrast` or `curves=all='0/0 0.25/0.22 0.75/0.8 1/1'`, `lut3d=file=look.cube:interp=tetrahedral`,
`colortemperature=temperature=5600`. VEGAS: *Color Grading* FX/panel (wheels, curves, HSL, LUT), *Color Corrector*,
*Levels*, *Color Curves*, *White Balance*, *LUT Filter*, *Broadcast Colors* (all present on this install).

## Screen recordings: do not grade

UI captures are already exactly the intended colours. **No** contrast, saturation, LUT, sharpening, or noise.
Only: correct range/matrix, scale with `lanczos` (or integer factors), keep `resample: disable` (default) to avoid
frame blending, and encode with enough bitrate/low CRF (text edges). If a capture looks washed, it is a range
problem (above), not a grading problem.

## Consistency checklist

- Same skin tone in every talking-head shot; same white point across a scene.
- Graphics (logos, brand colours) are sRGB: overlaying them on BT.709 video in ffbuild keeps them exact.
- Compare the final render frame against the source frame (`qc.py --sheet` + a source still) before delivery.
