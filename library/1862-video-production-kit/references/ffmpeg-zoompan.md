# ffmpeg `zoompan` — expression cookbook

The `zoompan` filter is fiddly. These notes cover what bites you.

## Core parameters

- `z` — zoom factor per output frame. Starts at `1.0` by default.
- `x`, `y` — top-left of the crop window in *source* coordinates.
- `d` — total output frames to produce.
- `s` — output WxH.
- `fps` — output frame rate.

`on` is the current output frame index (0-based). Use it for predictable linear interpolation instead of incrementing `zoom` state per frame.

## Aspect ratio — `zoompan` will stretch silently

`zoompan` resizes its sliding window to fill `s=WxH`. If the source AR differs from the target AR, every frame gets a non-uniform stretch — most visible on faces (subtly widened or compressed). The stretch is constant in time, so it's easy to miss on quick playback.

**Fix:** between `scale=...` and `zoompan=...`, insert a `crop` or `pad` that matches the source to the target AR first.

Generalized expressions (replace `W` and `H` with target output dimensions, e.g. `1920` and `1080`):

```
crop='if(gt(iw/ih,W/H),ih*W/H,iw)':'if(gt(iw/ih,W/H),ih,iw*H/W)':OFFSET_X:OFFSET_Y
pad='if(gt(iw/ih,W/H),iw,ih*W/H)':'if(gt(iw/ih,W/H),iw*H/W,ih)':(ow-iw)/2:(oh-ih)/2:black
```

Crop anchor (`OFFSET_X:OFFSET_Y`):

| Anchor | Offset | When to use |
|---|---|---|
| Center | `(iw-ow)/2:(ih-oh)/2` | Landscapes, general default. |
| Top    | `0:0`                 | Portraits / group shots — keep faces, drop torsos. |
| Bottom | `0:ih-oh`             | Captions or signatures at the bottom edge. |

Crop discards pixels but preserves AR perfectly. Pad preserves every pixel but adds pillarbox/letterbox bars that stay fixed-size while the content zooms — usually awkward. Pick crop unless you have a "preserve every pixel" brief.

## Linear zoom in/out (preferred)

```
zoom-in:  z='1+0.15*on/${FRAMES}'
zoom-out: z='1.15-0.15*on/${FRAMES}'
```

Centered crop, regardless of zoom direction:

```
x='iw/2-(iw/zoom/2)'
y='ih/2-(ih/zoom/2)'
```

The `0.15` total zoom delta (15% over the clip) is the classic documentary feel. Bump to `0.3` for more aggressive motion.

## Focal-point zoom

To zoom *toward* a specific point in the image instead of the center, given normalized focal coords `(fx, fy)` in `[0, 1]` and total frame count `FRAMES`:

```
x='max(0,min(iw-iw/zoom,iw*(0.5+(on/FRAMES)*(fx-0.5))-iw/zoom/2))'
y='max(0,min(ih-ih/zoom,ih*(0.5+(on/FRAMES)*(fy-0.5))-ih/zoom/2))'
```

What this expresses: the visible window's effective focal **lerps** from image-center at frame 0 (`on=0`) to `(fx, fy)` at the last frame. The `max/min` clamps then keep the window inside the image as a safety net for extreme focals near `0` or `1` at high zoom.

### Why not the naive clamp form

A simpler-looking expression is:

```
x='max(0,min(iw-iw/zoom,iw*fx-iw/zoom/2))'  # BUGGY for off-center focal
```

This zooms toward `(fx, fy)` at the end of the clip, but it produces a **visible direction change mid-clip**. The cause: at `zoom=1` the active band `[1/(2z), 1−1/(2z)]` collapses to a single point at `0.5`. Any off-center focal point sits outside the band at low zoom, so the clamp pins X to the image edge. As zoom rises, the band widens; once the focal point enters it, X stops being pinned and starts sliding toward the target. That release is perceived as the camera "switching" from zoom-only to zoom-plus-pan.

The lerp form replaces the discontinuous clamp release with a continuous interpolation — the window's center smoothly drifts from image-center toward the focal point as the clip progresses, regardless of zoom range. The end-frame position is identical to the clamp form (for moderate focals where neither clamps).

`max` / `min` are valid in ffmpeg's eval engine (libavutil ≥ 56).

## Linear pan at fixed zoom

Pan right (left edge → right edge):

```
z='1.15'
x='(iw-iw/zoom)*(on/${FRAMES})'
y='ih/2-(ih/zoom/2)'
```

Pan left: replace `(on/${FRAMES})` with `(1-on/${FRAMES})`.

Travel distance equals `1 - 1/zoom`, so pan range scales with the zoom factor. At `zoom=1.0` the window covers the full image and the pan is invisible — keep zoom ≥ ~1.1.

## Pixel jitter — why pre-scale

Without pre-scaling, zoompan computes crop windows at the source resolution and rounds to integers each frame. The result is a visible 1-pixel "shimmer." Fix by upscaling first with lanczos:

```
scale=8000:-2:flags=lanczos,zoompan=...
```

`-2` keeps the aspect ratio while forcing an even height (libx264 requirement). 8000px is generous; anything ≥ 4× the output width works. For very small sources (under 1000px) the 12× lanczos enlargement is heavy but acceptable for stills.

## State-based zoom-out (legacy pattern, avoid)

The classic "zoom-out via decrement" expression:

```
z='if(lte(zoom,1.0),1.3,max(1.001,zoom-0.0015))'
```

Works, but the decrement rate is hard-coded and doesn't scale with duration. Prefer the linear `on/${FRAMES}` form.

## Quality gotchas

- Always end the filter chain with `format=yuv420p` so the H.264 encoder accepts it.
- Use `-crf 18` for high-quality H.264 output; `crf 23` is fine for drafts.
- `-movflags +faststart` puts the moov atom at the front so players can start streaming before the full file is downloaded.
- Pass `-framerate ${FPS}` on the input (`-loop 1 -framerate 30 -i image.jpg`) so the looped still input matches the target fps. Otherwise ffmpeg generates 25 fps and zoompan upsamples — wasted frames.

## References

- Official docs: <https://ffmpeg.org/ffmpeg-filters.html#zoompan>
