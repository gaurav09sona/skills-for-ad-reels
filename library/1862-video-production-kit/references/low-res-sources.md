# Handling low-resolution sources

Documentary projects frequently pull from archive footage that only exists at sub-HD resolution — YouTube uploads of 1940s newsreels capped at 240p, scanned newspapers from a microfilm reader, period TV recordings. The kit's defaults assume a 1920×1080 canvas, so any source below ~720p needs an intentional treatment, not just a stretch.

This doc covers the four moves that show up repeatedly: framing a low-res inset, deciding between `crop` and `pad-blur` in Ken Burns, composing multiple stills onto one frame, and the slow-pan-plus-spotlight reveal for long text imagery.

## When to frame vs full-bleed

If the source resolution exceeds the canvas (or is within ~15% of it), upscale and full-bleed. Lanczos at modest zooms looks fine.

If the source is **noticeably below** the canvas — 320×240 → 1920×1080 is a 6× upscale — full-bleed becomes a problem. Soft edges, pixelation, mosquito noise. Three options in increasing visual cost:

1. **Pillarbox** with black bars. Cheap, but reads as a TV from the 1970s.
2. **Blurred-background fill** (the source upscaled past the canvas, heavily blurred, with the sharp inset on top). Period-appropriate when the background hue/motion is unobtrusive — distracting when the background has hard edges (maps, newspaper text).
3. **Frame as inset** on a solid canvas with a thin paper-mount border. Reads as a curated archive photo. This is the kit's recommended treatment for archive footage and is what `lowres_frame.sh` produces.

`lowres_frame.sh archive.mp4 framed.mp4` defaults to a 1120×840 (4:3) inset with a 10px cream `#E8E1C9` border on a 1920×1080 black canvas — sized to give comfortable breathing room around the inset and leave space at the bottom for subtitles or captions.

**Windowing low-res video — two looks.** The three options above describe stills, but the same "don't magnify it full-frame" rule applies to a low-res *video* clip (a 320×240 newsreel to full 1080 is a ~4.5× blow-up). Two windowing treatments:

- [`lowres_frame.sh`](../scripts/lowres_frame.sh) — option 3: inset on solid black with a paper-mount **border**. The crisp "old footage in a photo frame" look.
- [`scale_canvas.sh`](../scripts/scale_canvas.sh) with **`WINDOW_H=<px>`** — option 2: the clip scaled to that pixel height, centered, on a blurred `pad-blur` background (or black `letterbox` bars), **no border**. Use this when you want the windowed clip to sit in the same blurred-fill aesthetic as the rest of the reel — e.g. `WINDOW_H=756` (≈70% of 1080) for a 320×240 source. (`WINDOW_H` is ignored with `fit=cover`, which fills by design.)

## `crop` vs `pad-blur` in `ken_burns.sh`

`ken_burns.sh`'s `FIT` argument determines how non-target-aspect sources are reconciled with the target canvas:

- `crop` (default): center-crop the source to the target aspect, then animate. Loses information at the edges.
- `crop-top` / `crop-bottom`: bias the crop to keep the top or bottom of the source.
- `pad`: scale to fit; fill the bars with black.
- `pad-blur`: scale to fit; fill the bars with a heavily-blurred, darkened copy of the source.

`pad-blur` is the documentary go-to for portrait-into-landscape (a 400×523 photo into 1920×1080). The result keeps the photo's full composition visible while the blur fills the rest with mood matching the photo.

**Watch the duration.** `pad-blur` builds a heavy filter graph (split → cover-scale → boxblur → overlay motion) that can run out of memory mid-encode at long durations. Observed failure on a 400×523 portrait at 1080p for 30s. `ken_burns.sh` now warns when `pad-blur` duration > 20s.

Workarounds when `pad-blur` OOMs:

- **Shorten** the sub-clip. Split a 30s cue into two 15s sub-clips that crossfade.
- **Switch to `crop`**. Center-crop the portrait so its main subject fills the canvas. Loses sides; the motion still reads as Ken Burns.
- **Pre-scale to a smaller intermediate** before the filter graph (see below for the static-PNG pattern).

## Composing two stills on one frame

The "this is from X newspaper" attribution pattern — a masthead pinned at top, the actual article centered below — does the work of two cues in one held frame. The viewer reads "San Mateo Times" once, then the article underneath, then moves on.

`static_composite.sh OUTPUT DURATION TOP_IMAGE MID_IMAGE [TOP_H] [MID_H]` produces this layout. Defaults: top image scaled to 280px tall, centered at y=30; middle image scaled to 720px tall, vertically centered in the remaining space below the top.

For a delayed reveal (the article fades in partway through), set `MID_DELAY` and `MID_FADE` env vars:

```sh
MID_DELAY=10 MID_FADE=1 static_composite.sh out.mp4 20 masthead.jpg article.jpg
```

That's useful when one narration spans both halves of a cue and the visual transition should land at the topic change in the narration.

## Slow-pan + spotlight on long text imagery

Newspaper articles scanned at high resolution are tall and narrow — 642×4780 for a single LA Times column. Standard Ken Burns either crops most of the article away or pans too fast for a reader to track. Two-phase reveal works better:

1. **Slow pan-down** through the column at ~100–150 px/s — slow enough that a viewer can skim the text as it scrolls past.
2. **Feathered spotlight** reveal on the target paragraph at the end of the pan: the rest of the column dims to ~85% black, the target paragraph stays at full brightness. Held 3–4s.

`text_spotlight.sh INPUT OUTPUT TARGET_Y TARGET_H` produces this. The hard part is measuring `TARGET_Y` and `TARGET_H` — see the script's docstring for the "measure from a rendered frame, don't estimate from line heights" technique.

## ffmpeg gotchas with low-res workflows

A handful of pitfalls that keep coming up:

### Static PNG `-loop 1` inputs require explicit termination

A `-loop 1 -i still.png` input has infinite duration. ffmpeg keeps the output stream open until **every** input stream reaches EOF, so a looped PNG keeps encoding forever unless something stops it. Two ways:

- Put `shortest=1` on **every** `overlay` filter that consumes the looped PNG (or on its downstream chain). Missing this on a multi-overlay graph = runaway encoder.
- Add `-t DURATION` to the output. Belt-and-braces — bounds the output even if a filter forgets `shortest=1`.

This bit us mid-build once when the first of two chained overlays lacked `shortest=1` — the encoder ran for ~20 minutes producing a 200 MB partial mp4 before being killed.

### Pre-scale huge images to PNG before `-filter_complex`

`scale=` inside `-filter_complex` against a 642×4780 source with a target of 1920×14292 can OOM mid-encode (the intermediate uncompressed buffer is huge). Pre-scaling via a standalone ffmpeg call to a PNG, then using `-loop 1 -i scaled.png`, sidesteps the issue and is no slower overall (the standalone scale runs once; the filter graph just consumes the result).

```sh
ffmpeg -y -i source.jpg -vf "scale=1920:14292:flags=lanczos" tmp/scaled.png
# Now use tmp/scaled.png as the -loop 1 -i input to your real filter graph.
```

### macOS Homebrew ffmpeg ships without libass

The `subtitles` / `ass` / `drawtext` filters that are in most Linux ffmpeg builds are absent in Homebrew's macOS build. SRT-based burning via those filters fails with "no such filter".

The kit's workaround: render subtitle text to PNG plates via Pillow (PIL) and `overlay` them. `subtitle_burn.sh` does this for one cue; `srt_burn.sh` does it for a whole SRT in one pass.

If you ever do need libass for an existing workflow, install via `brew install ffmpeg --HEAD --with-libass` — but every kit subtitle script avoids it on principle so projects don't depend on a non-default build.

### macOS fontconfig doesn't auto-resolve CJK font names

`subtitles=…force_style='FontName=Songti SC'` doesn't find the font on a vanilla macOS, even though the font is installed. The kit's PIL-overlay path uses an explicit font path (`/System/Library/Fonts/Supplemental/Songti.ttc` by default; override via `SUBTITLE_FONT` env var) and avoids fontconfig entirely.
