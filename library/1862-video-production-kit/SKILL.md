---
name: video-production-kit
author: Mai
description: Toolbox and pipeline for compiling storytelling videos from stills, narration, and music. Use when the user wants to start a new video project, bootstrap a documentary, apply Ken Burns motion to stills, build narrated cue chains from a script.md cue-sheet, overlay captions and subtitles, chain clips with crossfades, layer a background music bed, or generate documentary-style title/closing/bibliography cards. Run `tools/init_project.sh` when the user describes a new video project (a clip, short doc, standalone documentary, or multi-episode series) and infer scope from their stated duration. Current focus: informal documentary.
---

# Video Production Kit

A **toolbox and pipeline** for compiling storytelling videos from stills, scripts, and audio. Usable two ways — both are first-class:

- **Toolbox mode** — invoke individual recipes (`scripts/ken_burns.sh`, `scripts/caption_overlay.sh`, etc.) directly. Each recipe is independent and works standalone; no project structure, no folder hierarchy, no workflow buy-in required. Use this for one-off video work, quick experiments, or pulling a single capability (Ken Burns, captioning, crossfading) into an existing project.
- **Pipeline mode** — bootstrap a full project with `tools/init_project.sh`, follow the cue-format spec, and use the hierarchical workflow ([`references/workflow.md`](references/workflow.md)) to scale from a single 2-min clip to a 10-episode series. Includes per-level review gates, build scripts at clip/chapter/episode level, and music-as-metadata declarations.

When a user mentions a single recipe-level need ("add Ken Burns to this photo", "crossfade these three clips"), use toolbox mode — don't push them toward init unless they're starting a new multi-clip project. When a user describes a new video project of any scale, use pipeline mode and run `init_project.sh`.

Current focus: informal documentary; the same shape applies to any storytelling video whose source material is stills + voice + score.

Generated artifacts go in `./tmp/` (per-cue intermediates) and `./output/` (reel-level finals) at the project root (the convention is enforced via memory; never write to `/tmp`).

For raw footage editing (vlog cutdowns, screen recordings, social reframing, Remotion-based composition, TTS generation) see the companion `video-editing` skill, which covers the broader AI-assisted editing pipeline.

## Start a new project

To bootstrap a runnable project against the kit:

```sh
bash tools/init_project.sh <project-name> <scope> [<title>]
```

- `<project-name>` — directory name for the new project (e.g. `hump-airlift-1942`).
- `<scope>` ∈ `clip | chapter | episode` — the deepest non-singular layer the project will have (see [scope mapping](#scope-mapping) below).
- `<title>` — optional human-readable title (defaults to `<project-name>`).

The script creates the canonical folder tree from [`references/workflow.md`](references/workflow.md), copies `outline.md` / `script.md` / `build_*.sh` templates, drops in a pre-generated placeholder image + silent narration mp3 so the example clip builds out of the box, creates an absolute-path symlink at `.claude/skills/video-production-kit/` (so the project is self-aware of the skill it depends on), and runs `git init` + first commit.

### Scope mapping

When the user describes a new video project, infer `<scope>` from what they say — typically duration-based:

| User intent | Scope | Resulting tree |
|---|---|---|
| "2–3 min clip" / "TikTok" / "Reels" / "Shorts" | `clip` | `<root>/clip01-example/` (single clip; user can duplicate for more) |
| "10–20 min short documentary" | `clip` | Same as above — user duplicates `clip01-example/` into sibling clips at root |
| "1–2 hr standalone documentary" / "100 min film" | `chapter` | `<root>/chapter01-example/clip01-example/, ...` (chapters under root; no episode layer) |
| "multi-episode series" / "10 episodes" / "season" | `episode` | `<root>/episode01-example/chapter01-example/clip01-example/, ...` |

The rule (per workflow.md §1's skip-when-singular logic): a level only appears in the tree when there will be **multiple siblings** at that level. A single 100-min episode = no episode layer (chapters go directly under root). A series with 10 episodes = the full hierarchy.

After init runs, the script prints scope-appropriate next-step guidance: how to test the example clip end-to-end, how to build the chapter or episode, and how to start authoring real content.

### Example invocation

User says: *"I want to make a 100-min documentary about the Hump airlift in 1942."*

Claude infers: scope=`chapter`, slug=`hump-airlift-1942`, title=`"The Hump Airlift, 1942"`. Invokes:

```sh
bash tools/init_project.sh hump-airlift-1942 chapter "The Hump Airlift, 1942"
```

Then post-edits `hump-airlift-1942/outline.md` and `chapter01-example/outline.md` to replace `<TODO: ...>` placeholders with content-specific text.

## Recipes

### Image preparation (crop to AR around focal point)
`scripts/image_prep.sh INPUT OUTPUT [TARGET_AR] [FOCAL]`

Crops a source image to a target aspect ratio with the crop window anchored on a chosen point. Useful upstream of Ken Burns when the source AR is far from the output (vertical photo → 16:9 video) and you want more control over the crop region than `ken_burns.sh`'s coarse FIT anchors (`crop` / `crop-top` / `crop-bottom`) give you.

- `TARGET_AR`: `W:H` integers, default `16:9`. Examples: `16:9`, `4:3`, `1:1`, `9:16`, `21:9`.
- `FOCAL`: `fx,fy` in `[0..1]` source coords, default `0.5,0.5`. The crop window is centered on `(fx, fy)` and clamped to stay inside the image.

Output format is inferred from the OUTPUT extension. JPEGs are written near-lossless (`-q:v 2`); PNG/WebP are lossless by default.

Example:
```sh
scripts/image_prep.sh vertical.jpg tmp/prepped.jpg 16:9 0.42,0.35
scripts/ken_burns.sh  tmp/prepped.jpg tmp/clip.mp4 6 zoom-in:0.42,0.5 1920x1080 30 crop 1.5
```

This pair — prep then animate — is the standard pattern for tall sources where the auto-AR-fit inside `ken_burns.sh` would crop the wrong band.

### Ken Burns (still → video)
`scripts/ken_burns.sh INPUT OUTPUT [DURATION_SEC] [DIRECTION] [RESOLUTION] [FPS] [FIT] [ZOOM]`

Animates a still image with a slow zoom or pan (ffmpeg `zoompan`).

- `DIRECTION`:
  - `zoom-in` (default), `zoom-out` — centered.
  - `zoom-in:fx,fy`, `zoom-out:fx,fy` — toward a focal point in source coords `[0..1]`.
  - `pan-left`, `pan-right` — horizontal pan at fixed zoom.
  - `pan-up`, `pan-down` — vertical pan at fixed zoom. `pan-up` reveals the sky / top of the image (window starts at bottom, ends at top); `pan-down` is the reverse. Useful for "tilt from ground to sky" beats.
  - `hold` — no animation. Pins zoom to `1.0` and recenters, producing a still frame for `DURATION` seconds at `FPS`. Use for paced beats inside a chain so `crossfade.sh` sees a clip of the right length instead of having to `tpad` a trailing held frame.
- `DURATION_SEC`: default `5`.
- `RESOLUTION`: default `1920x1080`.
- `FPS`: default `30`.
- `FIT`: `crop` (default, centered) | `crop-top` | `crop-bottom` | `pad` | `pad-blur`. Matches source AR to target before zoompan runs — without this, zoompan silently stretches every frame. `pad-blur` fills the bars with a blurred + darkened copy of the source — the documentary "blurred background" treatment for portrait images dropped into landscape video.
- `ZOOM`: end-zoom multiplier, default `1.15` (subtle). `1.3` = clear push-in; `1.5+` = aggressive punch-in. The window's effective focal lerps from image-center at frame 0 to your requested `(fx, fy)` at the last frame, so the camera move is one coherent drift+zoom. Extreme focals (close to `0` or `1`) at high `ZOOM` may still clamp to the image edge — the focal is reached as far as the crop window can travel without leaving the image.

Override the internal pre-scale width with `KB_PRESCALE_W` (default `8000`). The default suppresses pixel jitter on integer-rounded crop windows, but blows up RAM on very tall portrait sources (e.g. a 1210×3487 stele scaled to 8000-wide becomes ~23052 tall ≈ 737 MB RGBA per buffer → OOM). Drop to `3000`–`4000` for huge sources:
```sh
KB_PRESCALE_W=3000 scripts/ken_burns.sh tall_stele.jpg out.mp4 5 pan-down 1920x1080 30 pad-blur 2.0
```

Examples:
```sh
scripts/ken_burns.sh photo.jpg tmp/out.mp4
scripts/ken_burns.sh portrait.jpg tmp/out.mp4 6 zoom-in:0.23,0.25 1920x1080 30 crop-top
scripts/ken_burns.sh group.jpg tmp/out.mp4 6 zoom-in:0.5,0.4 1920x1080 30 crop 1.4
scripts/ken_burns.sh wide.jpg tmp/out.mp4 8 pan-right 1920x1080 30 pad
```

Notes: source is pre-upscaled with lanczos to suppress zoompan pixel jitter. See `references/ffmpeg-zoompan.md` for AR-fit, focal-point, and pan expression details.

### Title card (animated text on black or image backdrop)
`scripts/title_card.sh TEXT OUTPUT [DURATION_SEC] [RESOLUTION] [FPS] [FONT_SIZE] [BACKGROUND]`

Animated title card: large centered text fades in and grows slightly over the clip duration. A soft white glow halo behind the sharp glyphs adds documentary polish. Useful as a documentary opener or chapter break — pair with `audio_attach.sh` to add a narration line.

- `TEXT`: literal text, or `@path/to/file.txt`.
- `DURATION_SEC`: default `4`.
- `RESOLUTION`: default `1920x1080`.
- `FPS`: default `30`.
- `FONT_SIZE`: default `96` (large; bigger for short titles, smaller for long ones).
- `BACKGROUND`: optional. Omit (or pass `black`) for a solid-black backdrop. Pass an image path (jpg/png/webp) to use it as a textural backdrop — scaled to fill, given a slow Ken Burns pull-back (`zoom 1.08× → 1.0×`), and darkened (`eq=brightness=-0.45:saturation=0.5`) so the title stays dominant.

Title animation: alpha fade-in over `t ∈ [0.2, 0.8]`s, scale grows continuously from `0.85×` to `1.10×` of the natural size.

Examples:
```sh
# plain black
scripts/title_card.sh "西方人眼中的中国形象，是什么？" tmp/0_title.mp4

# with vintage map backdrop
scripts/title_card.sh "西方人眼中的中国形象，是什么？" tmp/0_title.mp4 4 1920x1080 30 96 \
  assets_sample/images/VintageChinaMap.jpeg

# attach narration after
scripts/audio_attach.sh tmp/0_title.mp4 narration.mp3 output/0_title_narrated.mp4
```

Notes: requires Pillow. Default font is Songti (override with `TITLE_FONT=/path/to/font.ttc`). Title is rendered at 2× output resolution into a sidecar `OUTPUT_STEM.title.png` so the scale-up animation downsamples (crisp) instead of upsamples.

### Closing card ("锁版" / locked plate)
`scripts/closing_card.sh MAIN_TEXT SUB_TEXT OUTPUT [DURATION_SEC] [RESOLUTION] [FPS] [BACKGROUND] [POSITION] [STYLE]`

Documentary closing title — the counterpart to `title_card.sh`. Renders a large primary title plus an optional smaller subtitle on either a solid-black or image backdrop.

- `MAIN_TEXT`: large primary title (literal or `@file`).
- `SUB_TEXT`: small secondary subtitle (literal, `""` for none, or `@file`).
- `DURATION_SEC`: default `5` (closing cards breathe).
- `RESOLUTION`: default `1920x1080`.
- `FPS`: default `30`.
- `BACKGROUND`: optional image path. Pad-fit to canvas (every pixel preserved). Darkened to keep the title dominant. Omit or pass `black` for solid black.
- `POSITION`: `top` | `center` (default) | `lower` | `bottom`. `lower` = middle-lower (~65% from top), useful when the image carries the upper composition.
- `STYLE`: how the closing animates.
  - `fade-up` (default) — whole composited frame fades up from black over 1.5s, then held. Quiet, conclusive — the classic 锁版.
  - `image-reveal` — image plays at full brightness for the first ~20% of the clip, then dims toward background (`brightness 0→-0.5`, `saturation 1→0.6`); title alpha-fades in and scales `0.6× → 1.0×` over `[0.3D, 0.7D]`; held thereafter. Use when the image is the centerpiece and the title should emerge from it.

Default font sizes are 240pt main / 56pt sub. Override fonts with `TITLE_FONT` / `SUB_FONT` env vars (default Songti for both).

Examples:
```sh
# classic fade-up onto a black backdrop
scripts/closing_card.sh "镜像" "MIRRORED IMAGES" tmp/end.mp4

# image-reveal onto a photographic backdrop, title at middle-lower
scripts/closing_card.sh "镜像" "MIRRORED IMAGES" tmp/end.mp4 5 1920x1080 30 \
  assets_sample/images/6_MirroredImage.png lower image-reveal
```

Notes: requires Pillow. Renders the two-line title at 2× resolution into a sidecar `OUTPUT_STEM.closing.png` for inspection. Background scaling uses `force_original_aspect_ratio=decrease + pad` (rather than crop) so every pixel of the source image is preserved — important for closing plates where the image is the substance, not just texture.

### Caption overlay (static lower-third)
`scripts/caption_overlay.sh INPUT_VIDEO CAPTION OUTPUT [POSITION] [FADE_IN] [FONT_SIZE]`

Burns a static caption (archival photo attribution, scene label, signature line) onto a clip. Renders the caption plate via Pillow into a transparent PNG and composites with ffmpeg `overlay`.

- `CAPTION`: literal text, or `@path/to/file.txt` (use the file form for long or punctuation-heavy CJK to avoid shell escaping).
- `POSITION`:
  - Full-width centered plate: `lower-third` (default) | `top-third` | `center`.
  - Text-sized corner plate: `bottom-right` | `bottom-left`. The plate hugs the canvas edge with a small margin — used for attribution slugs ("摄影：...") or scene labels that shouldn't dominate the frame.
  - Reserved source-credit strip: `credit`. A very-bottom-left plate anchored *below* the lower-third / bottom-right band, so a provenance line never collides with a name caption or a footnote (each sits on its own row). Reserved for source credits — don't put other captions here. This is the position `source_credit.sh` renders into.
- `FADE_IN`: fade duration in seconds, default `0.5`. Fade begins at `t=0.3s` (or at `CAPTION_START` if time-windowed) so the eye registers the scene before text appears — documentary convention.
- `FONT_SIZE`: pixels, default `56`.

Time-window the caption with env vars `CAPTION_START` and `CAPTION_END` (seconds from clip start). Setting both gates the overlay via ffmpeg's `enable=between(t,START,END)` and adds a symmetric fade-out ending at `END`. Setting only `CAPTION_START` shifts the fade-in to that time and the caption persists to clip end. Unset = full-clip (existing behavior). Chain several invocations with non-overlapping windows for kinetic captions (e.g. names appearing in sync with narration).

Examples:
```sh
scripts/caption_overlay.sh tmp/kb_demo.mp4 "1920 · 法国 · 勤工俭学留法学生" tmp/captioned.mp4
scripts/caption_overlay.sh in.mp4 @notes/caption.txt tmp/out.mp4 top-third 0.8 64
CAPTION_START=2 CAPTION_END=4 \
  scripts/caption_overlay.sh in.mp4 "摄影：作者" out.mp4 bottom-right
```

Notes: requires Pillow (`pip3 install --user Pillow`). Default font is `/System/Library/Fonts/Supplemental/Songti.ttc` (macOS — covers CJK + Latin); override with `CAPTION_FONT=/path/to/font.ttc`. The intermediate caption plate is written as a sidecar `OUTPUT_STEM.caption.png` next to the output for inspection or reuse. See `references/ffmpeg-text-rendering.md` for the drawtext-vs-PIL rationale.

### Wrapped caption (multi-line plate)
`scripts/caption_wrap.sh INPUT_VIDEO CAPTION OUTPUT [ANCHOR] [FONT_SIZE] [Y_FRAC] [FADE_IN]`

The wrapping sibling of `caption_overlay.sh`. `caption_overlay.sh` renders **one un-wrapped line** — reach for `caption_wrap.sh` when the caption is long enough to need wrapping, carries explicit line breaks, or must sit at a free vertical position so two plates can stack (e.g. a name line over a footnote line). Same PNG-plate-then-`overlay` approach, same `@file` / `CAPTION_FONT` / `CAPTION_START`+`CAPTION_END` conventions.

- `CAPTION`: literal text or `@path/to/file.txt`. An embedded `\n` (or a real break in a `@file`) forces a line break; any line still wider than the wrap width is wrapped. Wrapping is **character-level** (not word) on purpose — CJK has no spaces, which is the common case here.
- `ANCHOR`: horizontal placement of the text-sized plate — `center` (default) | `right` | `left`. This is the *only* axis `ANCHOR` controls; vertical placement is `Y_FRAC`. (The centered form is FlyingTigers' `wrapcap`; the right form is its `wrapcap_br` — now one recipe.)
- `FONT_SIZE`: pixels, default `40` (multi-line footnotes read smaller than a single lower-third line).
- `Y_FRAC`: the plate's **vertical center** as a fraction of frame height, `0..1`, default `0.85`. Stack two plates by giving them different `Y_FRAC` (e.g. `0.70` main + `0.88` footnote).
- `FADE_IN`: seconds, default `0.5`; begins 0.3s into the window (documentary settle).

Env knobs: `WRAP_FRAC` (max text-column width as a fraction of frame width, default `0.85`), `PLATE_ALPHA` (plate opacity 0–255, default `140`). Time-window with `CAPTION_START` / `CAPTION_END` exactly like `caption_overlay.sh`. Copies source audio via `-map 0:a?`, so it preserves a silent track laid by `split_screen.sh` (its most common feeder) and no-ops cleanly on audio-less input. Sidecar plate at `OUTPUT_STEM.caption.png`.

Examples:
```sh
# two-line dates footnote, right-anchored, over a split-screen finale
scripts/caption_wrap.sh in.mp4 $'华尔 1831-1862\n戈登 1833-1885' out.mp4 right 36 0.90
# long single caption, centered, wraps automatically; gate to the first 5s
CAPTION_START=0 CAPTION_END=5 \
  scripts/caption_wrap.sh in.mp4 @notes/footnote.txt out.mp4 center 40 0.82
```

Notes: requires Pillow. Reserve the bottom-most strip for `source_credit.sh` (`credit` position) — a wrapped footnote at `Y_FRAC ≥ 0.9` and a credit strip can coexist because the credit anchors below the `H//12` band.

### Source-credit ledger sync (SOURCES.md → credits.tsv)
`scripts/credits_sync.sh SOURCES_MD OUT_TSV`

Regenerates a machine-read source-credit ledger from the human-authored SOURCES markdown so the on-screen credit text has **one** home (`sources.md` / `SOURCES.md`) and `credits.tsv` is always a fresh derived artifact — never hand-edited, never stale. Run it in build preflight, before any `source_credit.sh` call.

- The credit data lives in `SOURCES_MD` inside a fenced ` ```tsv ` block (a *code* block, so extraction is robust — no fragile Markdown-table parsing). Everything between the first ` ```tsv ` fence and its closing ` ``` ` is copied out, with `#`-comment and blank lines dropped.
- Each kept line is `basename<TAB>credit text` — the same key `source_credit.sh` looks up.
- `OUT_TSV` is overwritten each run with a "GENERATED — DO NOT EDIT" header. Git-ignore it (the project template does).
- Exits 1 (fails the build) if `SOURCES_MD` is missing or has no ` ```tsv ` block with entries.

Pure `awk`, no `grep -P` (unavailable on macOS/BSD). See `references/cue-format.md` → "Source credits".

Example:
```sh
scripts/credits_sync.sh sources.md assets/credits.tsv   # or ../assets/SOURCES.md
```

### Source credit (enforced provenance burn-in)
`scripts/source_credit.sh IN_VIDEO IMAGE OUT [CREDITS_FILE] [FONT_SIZE]`

Burns an internet-sourced still's provenance credit onto a clip, looked up by the image's filename — and **fails the build if the image has no ledger entry**. That non-negotiable failure is the point: an uncredited internet-sourced still cannot reach the screen. This is the enforcement half of the source-credit convention; the display half is `caption_overlay.sh`'s `credit` position.

- `IMAGE`: only its **basename** is used as the lookup key (the file itself need not exist — for a composite like a split-screen, pass one panel as the key and write a combined credit on that line).
- `CREDITS_FILE`: TSV of `basename<TAB>credit text`; blank and `#` lines ignored. Default `assets/credits.tsv` (the derived ledger `credits_sync.sh` writes), or `$SOURCE_CREDITS_FILE`.
- `FONT_SIZE`: credit font px, default `22`, or `$SRC_FONT_SIZE`.
- Exits 1 when the basename has no line, the line is malformed (no TAB), or `CREDITS_FILE` is missing.

Rules the convention enforces: every internet-sourced still needs a line (public-domain / self-made / generated frames included — say so); CC BY-SA / CC BY assets must name the author inline. Wraps `caption_overlay.sh … credit`. Slot it as the last overlay before `audio_attach.sh`. See `references/cue-format.md` → "Source credits" and `references/build-conventions.md` for the per-beat wiring.

Example:
```sh
scripts/credits_sync.sh sources.md assets/credits.tsv
scripts/source_credit.sh tmp/cue01_captioned.mp4 assets/images/portrait.jpg tmp/cue01_credited.mp4
```

### Crossfade between clips
`scripts/crossfade.sh CLIP1 CLIP2 [CLIP3 ...] OUTPUT`

Chains N≥2 video clips together with crossfade transitions (ffmpeg `xfade` for video, `acrossfade` for audio). The **last** positional argument is the output mp4; everything before it is input clips in play order — matching `cp file1 file2 ... dest`.

Tuning via env vars (less commonly varied, so not positional):

- `XFADE_DUR` — crossfade overlap in seconds, default `0.8`. Bump to `1.2` for slower, drop to `0.5` for tighter cuts. Must be strictly less than the shortest clip.
- `XFADE_TYPE` — transition style, default `fade` (cross-dissolve). ffmpeg also ships `fadeblack`, `fadewhite`, `dissolve`, `wipeleft` / `wiperight`, `slideleft` / `slideright`, `circleopen` / `circleclose`, `pixelize`, and ~20 more — see ffmpeg-filters docs for `xfade`.
- `PAD_BETWEEN` — seconds of held-last-frame + silence appended to each non-final clip before the crossfade, default `1.0`. Use this to space out consecutive narrations: without it, a narrated clip whose audio ends near the boundary butts right up against the next clip's lead-in inside the audio crossfade. Set to `0` for back-to-back chaining with no inserted breathing space.

Note: for narration-heavy chains, also keep `XFADE_DUR` ≤ `audio_attach`'s `LEAD_IN` (default `0.5`) — otherwise the start of each clip's narration plays at slightly reduced volume because it lands inside the audio crossfade window.

Output duration = `sum(input durations) + (N−1) × PAD_BETWEEN − (N−1) × XFADE_DUR`. The script reports the expected duration on stderr so you can sanity-check with ffprobe.

Examples:
```sh
scripts/crossfade.sh in1.mp4 in2.mp4 out.mp4
scripts/crossfade.sh a.mp4 b.mp4 c.mp4 d.mp4 reel.mp4
XFADE_DUR=1.2 XFADE_TYPE=fadeblack scripts/crossfade.sh a.mp4 b.mp4 out.mp4
```

Assumes all clips have matching dimensions / fps / pixel format and an audio stream. To bring an outlier clip onto the canvas (a film extract at a non-target AR / fps, a vertical clip into a landscape reel), run `scale_canvas.sh` first. For silent intermediates that haven't been through `audio_attach.sh` yet, mux a silent AAC track with a one-line `ffmpeg -f lavfi -i anullsrc ...` pass — `title_card.sh`, `closing_card.sh`, `bibliography_card.sh`, and `split_screen.sh` all already include this.

### Video section download (yt-dlp one-liner)

No kit script — `yt-dlp` already handles this in one line. Use directly when a documentary source is already online (YouTube, Vimeo, Bilibili, archive.org, anything `yt-dlp` supports):

```sh
yt-dlp --download-sections "*00:00:00-00:03:59" -f mp4 \
  "https://youtu.be/bjxKgpqC7Eo" -o tmp/source_clip.mp4
```

Then run `trim_window.sh` / `ken_burns.sh` / `caption_overlay.sh` / etc. against the local file.

### Audio attach (narration / sound onto silent clip)
`scripts/audio_attach.sh INPUT_VIDEO AUDIO OUTPUT [LEAD_IN] [FADE_OUT]`

Adds a single audio track (narration, recorded sound, music) onto a video. Handles a small leading silence so the image registers before narration begins, and gracefully extends the video when narration is longer than the visual.

- `LEAD_IN`: seconds of silence before audio starts. Default `auto`:
  - audio shorter than video → `min(0.5, gap*0.3)` (small lead, most of the gap becomes visual coda at the end)
  - audio at-or-longer than video → `0.5`
  
  Override with an explicit number (e.g. `1.0`) when you want a longer beat.
- `FADE_OUT`: fade applied at the end of the audio, default `0.2`. Prevents an audible click when narration ends abruptly.

**Duration logic:**

| Case | Output duration | Video |
|---|---|---|
| `LEAD_IN + audio ≤ video` | matches video | stream-copied (fast) |
| `LEAD_IN + audio > video` | `LEAD_IN + audio + 0.5s` | extended via `tpad` (last frame held), re-encoded at CRF 18 |

Example:
```sh
scripts/audio_attach.sh tmp/scene.mp4 narration.mp3 tmp/scene_narrated.mp4
scripts/audio_attach.sh tmp/scene.mp4 voiceover.wav tmp/out.mp4 1.0 0.4
```

Useful for: attaching pre-recorded voiceover to a Ken Burns clip; layering ambient sound on a still-image sequence.

### Narration dub over archival footage (replace a foreign VO, keep music/SFX)

No single script — a documented ffmpeg pipeline. When an archival clip's audio is a *mix* of a foreign narration + music + SFX and you want your own narration but not to lose the music/SFX: **envelope-duck the original keyed to the foreign VO** (full volume in the action/no-VO gaps, ducked under the voice), normalize + anchor-align your take, then `amix`. Avoids ML source separation. See [`references/narration-dub-ducking.md`](references/narration-dub-ducking.md) for the diagnose-first check, the block-align filtergraph, and level starting points (duck −22 dB, narration loudnorm −16 LUFS). The alternative — keep the original VO and translate in a subtitle — is [`references/subtitles.md`](references/subtitles.md).

### Music bed (background music under existing audio)
`scripts/music_bed.sh INPUT_VIDEO MUSIC OUTPUT [VOLUME_DB] [FADE_IN] [FADE_OUT]`

Mixes a background music track under the video's existing audio (typically narration) at a fixed lower volume, with fade-in at the head and fade-out at the tail. Music is trimmed (or looped if shorter than the video) to match the video's duration.

- `VOLUME_DB`: music level relative to original, negative number. Default `-18` (classic documentary bed — audible in narration gaps, recedes under narration). `-12` = more present; `-24` = barely audible.
- `FADE_IN`: seconds of music fade-in from `t=0`. Default `2.0`.
- `FADE_OUT`: seconds of music fade-out before video end. Default `2.0`.

Video stream-copies (fast). Audio uses `amix=normalize=0` so the narration stays at its original level — only the music is attenuated.

Example:
```sh
scripts/music_bed.sh output/reel.mp4 \
  assets_sample/background_sound/score.mp3 \
  output/reel_final.mp4
```

### Timed subtitle burn-in
`scripts/subtitle_burn.sh INPUT OUTPUT START END TEXT [POSITION] [FONT_SIZE]`

Burns a single timed subtitle line onto a clip. The line renders via Pillow into a transparent PNG (frame-sized) and composites with ffmpeg `overlay`, gated by an `enable=between(t,START,END)` expression so it's only visible inside the window. Chain calls to layer multiple lines — each invocation re-encodes once.

- `START` / `END`: seconds from clip start (decimal ok: `4.2`, `15.75`).
- `TEXT`: literal text, or `@path/to/file.txt`. Long CJK lines wrap automatically to ~85% of canvas width.
- `POSITION`: `bottom` (default, subtitle convention) | `top` | `center`.
- `FONT_SIZE`: pixels (default `48` — a touch smaller than `caption_overlay`'s static plates so dialogue subtitles don't dominate).

Fades 0.2s on each edge of the `[START, END]` window — long enough to avoid the click of a hard cut, short enough that the line reads as "synced to dialogue" rather than "drifting in." Override the font with `SUBTITLE_FONT=/path/to/font.ttc`.

Example:
```sh
scripts/subtitle_burn.sh film.mp4 out.mp4 3.5 18.5 \
  "情报部门报告日军开始新的攻势。我们必须炸毁这座桥。"
```

Useful for translating dialogue on archival film clips. For burning many cues from an SRT file in one pass, see `srt_burn.sh` below.

### Multi-cue SRT burn (one re-encode)
`scripts/srt_burn.sh INPUT_VIDEO INPUT_SRT OUTPUT [POSITION] [FONT_SIZE]`

Burns every cue from an SRT into a video in a single ffmpeg pass. Pre-renders one PNG plate per cue via Pillow (same renderer as `subtitle_burn.sh`), then chains all overlays in one `-filter_complex` graph with per-cue fade-in/fade-out for smooth edges. Roughly 10× faster than chaining `subtitle_burn.sh` for a 14-cue 1080p clip.

- `POSITION`: `bottom` (default) | `top` | `center`.
- `FONT_SIZE`: pixels (default `40` — tuned for bilingual stacked cues; single-line cues can bump to `48`).

SRT format natively supports multi-line cues — put each language on its own line in the cue body and the plate renders them stacked, no special syntax needed. Audio is stream-copied through unchanged.

Example:
```sh
scripts/srt_burn.sh clip.mp4 master.srt out.mp4
scripts/srt_burn.sh clip.mp4 cues.srt out.mp4 top 36
```

For multi-segment compiled videos, build the master SRT by offsetting each per-segment SRT into the compiled timeline — see [references/subtitles.md](references/subtitles.md) for the convention.

### YouTube caption fetch (auto-captions as translation source)
`scripts/yt_caption_fetch.sh YOUTUBE_URL OUTPUT_SRT [LANG]`

Thin wrapper around `yt-dlp --skip-download --write-auto-sub`. Fetches YouTube's auto-generated captions for a video and writes them as an SRT to `OUTPUT_SRT`. Defaults to `en-orig` (YouTube's "original audio language" auto-track); pass any caption language code listed by `yt-dlp --list-subs URL`.

Convention: save the upstream file under `assets/subtitles/_source/` with the video ID in the filename — it's the source you translated from and a year from now you'll want to verify the translation against it.

Example:
```sh
scripts/yt_caption_fetch.sh "https://www.youtube.com/watch?v=A2kSnlS4xX8" \
  assets/subtitles/_source/youtube_A2kSnlS4xX8_en-orig.srt
```

### Low-resolution video framing (cream-mount inset on black)
`scripts/lowres_frame.sh INPUT_VIDEO OUTPUT [INSET_W] [INSET_H] [BORDER_PX] [BORDER_COLOR]`

The documentary "old footage in a photo frame" treatment for archive video below ~720p (240p YouTube uploads, microfilm scans). Scales the source to a target inset size with a paper-mount border on solid black — reads as a curated archive photo rather than a stretched-up TV broadcast.

- `INSET_W` / `INSET_H`: default `1120x840` (4:3 on a 1920x1080 canvas).
- `BORDER_PX`: default `10`.
- `BORDER_COLOR`: hex, default `0xE8E1C9` (cream/parchment).
- Override canvas via `CANVAS=W xH` env var (default `1920x1080`).

Audio is preserved (re-encoded to AAC 128k for codec consistency).

Example:
```sh
scripts/lowres_frame.sh archive.mp4 framed.mp4
scripts/lowres_frame.sh archive.mp4 framed.mp4 1280 720 8 0xFFFFFF
```

See [references/low-res-sources.md](references/low-res-sources.md) for when to frame vs upscale vs `pad-blur`.

### Static two-image composite (masthead + content)
`scripts/static_composite.sh OUTPUT DURATION TOP_IMAGE MID_IMAGE [TOP_H] [MID_H]`

Composes two stills into one held frame: TOP_IMAGE pinned near the top of the canvas, MID_IMAGE centered in the space below. The "this is from X newspaper" attribution pattern — masthead on top, the actual article in the middle, one cue does the work of two.

- `TOP_H`: top image scaled to this height (default `280px`).
- `MID_H`: mid image scaled to this height (default `720px`); width is proportional.
- Customize via env: `CANVAS`, `FPS`, `TOP_Y` (default `30px` from canvas top), `MID_DELAY`, `MID_FADE`.

For a delayed reveal of the mid image (article fades in partway through the cue), set `MID_DELAY` and `MID_FADE`. Useful when one narration spans both halves of a cue and the visual transition lands at a topic change inside the narration.

Output is silent — chain with `audio_attach.sh` for narration.

Example:
```sh
scripts/static_composite.sh out.mp4 10 masthead.jpg article.jpg
MID_DELAY=10 MID_FADE=1 scripts/static_composite.sh out.mp4 20 masthead.jpg article.jpg
```

### Image overlay on footage (logo / emblem cards, timed, safe-band or large)
`scripts/image_overlay.sh INPUT OUTPUT IMAGE_SPEC [IMAGE_SPEC ...]`
where `IMAGE_SPEC = IMAGE[@START-END][:safe|:large]`

Floats one or more stills *on top of* an existing clip — the clip's length and audio are untouched (images go on the video, they don't extend it). Built for the vertical-short pattern: a phone clip from the stands with the event logo and trophy laid over it. Each image is drawn as a rounded card with a soft drop shadow, **fitted without distortion** into its box and centered there. Per card you choose three things:

- **When** — `@START-END` in seconds (`@12-` runs to the clip end). Give a window on every spec or on none; with none, the `START`..`END` env window (default: whole clip) is split evenly in argument order. Windows past the clip end are clamped; a window starting after it is an error.
- **How big** — `:safe` (default) fits the card inside the **safe band** `BAND_TOP`..`BAND_BOTTOM`, the non-essential space, so the story stays visible. `:large` fits it inside the whole frame minus `LARGE_MARGIN` on all four sides — big and bold, covering whatever is underneath. A landscape image in `:large` on a portrait frame is width-bound (e.g. 1000×800 on 1080×1920), so it can't fill vertically without stretching — that's expected.
- **Transitions** follow from the windows: a card whose START equals the previous card's END **crossfades** into it (`XFADE`, centered on the boundary); every other edge fades on its own (`FADE`). Leave a gap between windows to let the footage breathe between cards.

**Pick the safe band from a gridded frame, not by guessing.** Every clip's "nothing important here" zone is different. Render one frame with a 100px grid (`ffmpeg -ss 6 -i clip.mp4 -frames:v 1 -vf "drawgrid=w=iw:h=100:t=2:c=red@0.8" tmp/grid.png`), then name the bands: what carries the story (scoreboard, match clock, the play, a face) vs what is texture (crowd, sky, empty grass). Park the band on texture. In a stadium shot the crowd tier is usually ideal — tall, full-width, uniform. On Shorts / Reels also keep clear of the bottom ~20% and the right edge, where the app's caption and buttons sit. The defaults (`420`–`1040` on a 1080×1920 frame) are the crowd tier of the stadium clip this recipe was built from — re-measure for yours.

**`:safe` vs `:large` is a story choice.** `:safe` brands the moment while the score and the play stay readable; `:large` turns the footage into a moving backdrop for the logo — good for an opener or a closer, costly mid-action. Mixing them works well: e.g. a safe-band logo while the play unfolds, crossfading into a large emblem at the end.

**One card at a time, big, beats several small ones.** Each card gets the whole box, so a landscape wordmark lands ~750px wide even in the safe band — readable on a phone. Side-by-side halves both images and fine print (e.g. "UNITED2026") stops reading.

**Cards keep their own background — don't key it out.** A light-grey or black logo background, once keyed, leaves blue letters floating over a busy crowd where they vanish (and keying black eats a trophy's shadows). An image that already has real transparency (e.g. an official emblem with a shaped silhouette) stays shaped: its alpha is kept and clipped to the rounded corners, and the drop shadow follows that shape.

- Pixel values are in the **displayed** frame. Phone clips are stored as landscape pixels plus a ±90° rotation flag; ffmpeg auto-rotates on decode and the script swaps W/H to match, so measure on a rendered frame, not from `ffprobe` width/height.
- Tunables via env: `BAND_TOP` (default `420`), `BAND_BOTTOM` (default `1040`), `MARGIN_X` (default `60px`, min side margin for `:safe`), `LARGE_MARGIN` (default `40px`, all four sides for `:large`), `RADIUS` (default `28`; `0` = sharp corners), `SHADOW` (default `1`; `0` = none), `START` / `END` (even-split window when no spec is timed), `FADE` (default `0.4s`), `XFADE` (default `0.5s`).
- Output keeps input audio (stream-copied) and the input's resolution / fps; video is re-encoded to H.264 (HEVC phone sources come out as a plain H.264 file with no rotation flag). Card plates are written as `OUTPUT_STEM.cardN.png` next to the output for inspection or reuse. Each card's mode and window is logged to stderr.
- Third-party logos are trademarks — fine for a personal clip; if you publish, credit the source per your project's `SOURCES.md`.

Example:
```sh
# even split, both in the safe band (logo → trophy, crossfade at the midpoint)
scripts/image_overlay.sh assets_sample/video/VID20260701184724.mp4 tmp/short.mp4 assets_sample/images/World-Cup.png assets_sample/images/2026_FIFA_World_Cup.webp
# both large, small margin on all four sides
scripts/image_overlay.sh assets_sample/video/VID20260701184724.mp4 tmp/short.mp4 assets_sample/images/World-Cup.png:large assets_sample/images/2026_FIFA_World_Cup.webp:large
# timed + mixed: safe-band logo 0–9.4s, crossfading into a large emblem to the end
scripts/image_overlay.sh assets_sample/video/VID20260701184724.mp4 tmp/short.mp4 assets_sample/images/World-Cup.png@0-9.4 assets_sample/images/2026_FIFA_World_Cup.webp@9.4-:large
# separate windows with footage-only gaps between
scripts/image_overlay.sh clip.mp4 tmp/out.mp4 logo.png@2-6:large trophy.webp@10-15
```

### Spotlight on a region (feathered focus over any clip)
`scripts/spotlight.sh INPUT OUTPUT START END BOX_LEFT BOX_TOP BOX_RIGHT BOX_BOTTOM`

Burns a feathered spotlight onto a clip during a `[START, END]` window: the surrounding area dims to ~`DIM_ALPHA`/255 black, a rounded-rect region stays at full brightness, soft gaussian edges between. Documentary use cases — highlight one person in a group photo, a paragraph on a held A4 document scan, a region on a map, a specific corner of a newspaper. Works on any video (held, panning, full-motion) as long as the target region's canvas coordinates don't move during the spotlight window.

- `START` / `END`: seconds from clip start (decimal ok).
- `BOX_LEFT/TOP/RIGHT/BOTTOM`: spotlight rectangle in **canvas pixel coords** — measure from a rendered frame.
- Tunables via env: `DIM_ALPHA` (default `220`), `FEATHER` (default `22`), `RADIUS` (default `28`; set to `0` for sharp corners), `FADE` (default `0.5s` on each edge of the window).

Output keeps input audio (stream-copied). Sidecar plate written to `OUTPUT_STEM.spotlight.png` next to the output for inspection or reuse.

Example:
```sh
scripts/spotlight.sh held.mp4 out.mp4 3 8 615 375 1305 650
RADIUS=0 scripts/spotlight.sh map.mp4 out.mp4 5 10 800 200 1500 700   # sharp rect
FEATHER=30 DIM_ALPHA=240 scripts/spotlight.sh in.mp4 out.mp4 2 7 200 100 800 500
```

For the slow-pan-through-a-long-column-then-spotlight pattern, see `text_spotlight.sh` below — it builds the pan and the spotlight in one pass with the target paragraph specified in SOURCE coords.

### Slow-pan + spotlight on a target paragraph
`scripts/text_spotlight.sh INPUT OUTPUT TARGET_Y TARGET_H [PAN_DUR] [HOLD_DUR] [TARGET_WIDTH]`

The reveal pattern for long newspaper or document imagery where one paragraph is the payoff. Phase 1: slow vertical pan-down through a narrow text column at ~100–150 px/s (slow enough that a viewer can skim text as it scrolls past). Phase 2: feathered spotlight fades in over the target paragraph and holds — the rest of the column dims to ~85% black, the target stays at full brightness.

- `TARGET_Y` / `TARGET_H`: source-pixel y and height of the target paragraph. The script's docstring has a recipe for measuring these from a rendered frame rather than estimating from line heights.
- `PAN_DUR`: pan duration in seconds (default `22`).
- `HOLD_DUR`: held spotlight duration (default `4`).
- `TARGET_WIDTH`: scaled width of the image on canvas (default `650`, ~⅓ of 1920). Half-canvas width keeps text close to native resolution.
- Tunables via env: `DIM_ALPHA` (surround darkness, default `220/255`), `FEATHER` (spotlight edge blur, default `22px`), `RADIUS` (rounded-rect corner, default `28px`), `FADE` (spotlight fade-in, default `0.5s`), `PAD` (target box padding, default `10px`).

Output is silent — chain with `audio_attach.sh` and `caption_overlay.sh`.

Example:
```sh
scripts/text_spotlight.sh la_times.jpg out.mp4 3010 250
scripts/text_spotlight.sh page.jpg out.mp4 3010 250 15 3 800
FEATHER=30 DIM_ALPHA=240 scripts/text_spotlight.sh page.jpg out.mp4 3010 250
```

Use only when the cue has a specific paragraph it's "about" — generic Ken Burns is right for everything else. See [references/low-res-sources.md → Slow-pan + spotlight](references/low-res-sources.md#slow-pan--spotlight-on-long-text-imagery).

### Document-paragraph spotlight (cite a PDF / paper)
`scripts/pdf_page_render.sh INPUT.pdf PAGE_INDEX OUTPUT.png [ZOOM]`

Render one PDF page to a PNG (PyMuPDF), then dim everything but the target lines with the image-spotlight skill — the "here's the source document, on screen" beat that quotes a paragraph from a report, article, or book scan. Two beat shapes: **paragraph-in-column** (target lit, neighbours dimmed to black — reads as a real page) and **page → zoom → spotlight** (3-stage crossfade that establishes the page then homes in). Locate the target lines by PyMuPDF text search (page-coordinates × zoom = PNG pixels), not by eyeballing a downscaled preview.

- `PAGE_INDEX`: 0-based. `ZOOM`: render scale (default `4` ≈ 288 dpi).
- Requires PyMuPDF (`pip3 install --user PyMuPDF`).

Example:
```sh
scripts/pdf_page_render.sh report.pdf 3 tmp/page4.png 4
# then crop + spotlight + mount + ken_burns — see references/document-spotlight.md
```

See [references/document-spotlight.md](references/document-spotlight.md) for the full recipe (locating lines, crop/band, both beat shapes, and the subject | evidence side-by-side).

### Sub-clip trim (frame-accurate)
`scripts/trim_window.sh INPUT OUTPUT START END`

Extracts a frame-accurate sub-clip from a video. `START` / `END` accept seconds (decimal) or `hh:mm:ss[.fff]`; `END` is the absolute end time, not a duration. Re-encodes at CRF 18 / AAC 192k for true frame accuracy — the faster `-c copy` path would seek to the nearest keyframe and miss by 0–2 seconds in either direction, which isn't acceptable when the resulting clip is being subtitled or aligned to narration.

Example:
```sh
scripts/trim_window.sh in.mp4 out.mp4 00:01:26.880 00:01:44.000
```

Useful as the first step after a `yt-dlp --download-sections` grab when you only want a sub-window of the downloaded section, or when peeling a precise beat out of a source clip whose original in/out wasn't tight enough.

### Canvas normalization (resolution + fps)
`scripts/scale_canvas.sh INPUT OUTPUT [RESOLUTION] [FPS] [FIT]`

Brings a clip onto a target resolution + fps so it can join a chain of native-rendered Ken Burns / split-screen clips through `crossfade.sh`. Without this, `crossfade`'s `xfade` either fails or stretches frames silently when an outlier (extracted film clip, vertical phone capture, archival upload at the wrong rate) doesn't share dimensions with the rest of the chain.

- `RESOLUTION`: default `1920x1080`.
- `FPS`: default `30`. Uses ffmpeg's `fps=` filter to honestly resample (duplicate / drop frames), not just relabel the timebase.
- `FIT`:
  - `letterbox` (default) — preserve source AR, add black bars.
  - `cover` — fill canvas by cropping the overflow.
  - `pad-blur` — fill bars with a blurred + darkened copy of the source. The documentary treatment, same trick as `ken_burns.sh`'s `pad-blur`.

Audio passes through and is re-encoded to AAC 192k for consistency with the rest of the kit.

Example:
```sh
scripts/scale_canvas.sh film_1472x1080_23.976.mp4 tmp/film_normalized.mp4 1920x1080 30 pad-blur
```

### Split-screen
`scripts/split_screen.sh LEFT RIGHT OUTPUT [DURATION] [RESOLUTION] [FPS] [GUTTER_PX] [FIT]`

Renders two sources side-by-side, each filling its half. Either side may be an image or a video. Images are looped to `DURATION`; videos play through, trimmed to `DURATION` (or to the shorter side's length when `DURATION` is `auto`).

- `DURATION`: seconds, or `auto` (default — shortest video input; 5s if both sides are images).
- `RESOLUTION`: default `1920x1080`.
- `FPS`: default `30`.
- `GUTTER_PX`: width of the black seam between panels. Default `8`. Use `0` for touching halves.
- `FIT`:
  - `cover` (default) — each panel center-cropped to fill its half.
  - `contain` — each panel letterboxed inside its half (preserves every pixel, adds bars within the half). Use `contain` for archival portraits where cropping faces would be a sin.

A silent stereo audio track is laid down so the output keeps the kit's "audio length == video length" invariant. Add narration on top with `audio_attach.sh`. Pair with timed `caption_overlay.sh` invocations (windowed via `CAPTION_START` / `CAPTION_END`) for kinetic name overlays as the narrator introduces each subject.

Example:
```sh
scripts/split_screen.sh portrait_a.jpg portrait_b.jpg tmp/intercut.mp4 28 1920x1080 30 12 contain
```

### Subject | evidence side-by-side
`scripts/sidebyside.sh LEFT RIGHT OUTPUT.png [LEFT_W] [RIGHT_H]`

Composite two images on one frame — a subject on one half, its "evidence" on the other (an aircraft photo | a spotlit report paragraph; an artifact | its catalog entry). Unlike `split_screen.sh` (two *equal* panels, video out), each image keeps its own size and aspect centered in its half, so a wide photo and a tall document column coexist without distortion. Outputs a still PNG — apply motion + labels downstream.

- `LEFT_W`: LEFT scaled width (default `860`). `RIGHT_H`: RIGHT scaled height (default `1000`).
- Env: `CANVAS` (default `1920x1080`), `BG` (default `black`).

Example:
```sh
scripts/sidebyside.sh plane.jpg doc_spotlight.png tmp/beat.png
scripts/ken_burns.sh tmp/beat.png tmp/beat.mp4 10 zoom-in:0.5,0.5 1920x1080 30 crop 1.06
```

### Bibliography card (multi-line end card)
`scripts/bibliography_card.sh ENTRIES OUTPUT [DURATION_SEC] [RESOLUTION] [FPS] [FONT_SIZE] [BACKGROUND]`

Closing end card for citations / credits / source notes. Different from `closing_card.sh` (one main title + one subtitle): this is the dense block at the end of a documentary — source citations, photography credits, footnote references. Left-aligned, smaller type, many lines.

- `ENTRIES`: literal text with embedded newlines, OR `@path/to/file.txt`. One entry per line; blank lines render as half-line gaps. Long lines wrap automatically to a centered text column.
- `DURATION_SEC`: default `5`.
- `RESOLUTION`: default `1920x1080`.
- `FPS`: default `30`.
- `FONT_SIZE`: pixels (default `32` — small enough for 6–10 entries to breathe inside 1080p; bump for a shorter card or larger output).
- `BACKGROUND`: optional image path for a textural backdrop (scaled to cover, darkened to keep text dominant). Omit or pass `black` for solid black.

The whole composition fades up from black over 1.5s, then holds — mirrors `closing_card.sh`'s `fade-up` style so the two cards feel like a matched pair when one follows the other. Default font is Songti; override with `BIB_FONT=/path/to/font.ttc`.

A semi-transparent dark plate (alpha ≈ 78%) is drawn behind the text block so credits stay legible over textured / busy backgrounds — period photographs, newspaper clippings, painted backdrops. The plate sits flush to the text column's horizontal margins, so the bg image stays visible in the negative space around the plate. No env var to disable — the plate is subtle on solid-color backdrops and load-bearing on textured ones.

Example:
```sh
scripts/bibliography_card.sh @bib.txt tmp/end.mp4 6 1920x1080 30 32 assets/textural_paper.jpg
```

### Star Wars–style crawl (receding scrolling text)
`scripts/crawl.sh TEXT OUTPUT [DURATION] [RESOLUTION] [FPS] [FONT_SIZE] [COLOR_HEX]`

The receding opening-crawl effect — word-wrapped text scrolls upward and tilts back toward a vanishing point over a dim starfield. Documentary use cases: a lineage / "where they ended up" coda, an epigraph that wants gravitas, a stylized chapter preamble. Gold text on near-black by default.

- `TEXT`: literal text, or `@path/to/file.txt` (use the file form for long or punctuation-heavy CJK to avoid shell escaping — the common case, since a crawl is usually a paragraph).
- `DURATION`: seconds of crawl, default `55`. The text travels its own full height plus one screen over this time, so longer text wants a longer duration to keep the scroll readable.
- `RESOLUTION`: default `1920x1080`.
- `FPS`: default `30`.
- `FONT_SIZE`: pixels, default `46`.
- `COLOR_HEX`: text fill without `0x`, default `FFD24A` (gold).
- Tunables via env: `CRAWL_FONT` (default STHeiti Medium — covers CJK + Latin), `TEXT_WIDTH` (wrapped text-column width in px before the perspective warp, default `1150`), `TOP_NARROW` (top edge width as a fraction of canvas — smaller = stronger recede toward the vanishing point, default `0.34`).

Output is silent — layer audio with `music_bed.sh` (a score bed) or `audio_attach.sh` (narration). Because it has no audio track of its own, attach or mux audio **before** feeding a crawl into `crossfade.sh`, or the chain's `acrossfade` will slip AV sync. Sidecar plates are written next to the output (`OUTPUT_STEM.crawl_text.png`, `.starfield.png`, `.topfade.png`) for inspection or reuse.

Example:
```sh
scripts/crawl.sh @lineage.txt tmp/crawl.mp4 50 1920x1080 30 46 FFD24A
scripts/music_bed.sh tmp/crawl.mp4 score.mp3 output/crawl_scored.mp4
```

Notes: requires Pillow.

### Incremental build cache (sourced, for build scripts)
`source scripts/build_cache.sh` → defines `cached_beat MARKER FUNC [INPUT...]`

The one **sourced** helper (not a positional-args recipe). For a `build_clip.sh` under iteration: write each beat as a function that produces one file; `cached_beat` signs it as hash(the function's source text ⊕ its input files' hashes), skips it when nothing changed, and re-runs the full-length assembly only when a beat did. Cuts an 11-beat cue's re-runs from ~120s to ~1s (no-op) / ~30s (one beat) — what makes narration re-timing loops bearable.

```sh
source "$KIT/scripts/build_cache.sh"
local BEAT_REBUILT=0
cached_beat "$T/a.mp4" beat_a assets/x.jpg assets/credits.tsv   # list EVERY input
if [[ "$BEAT_REBUILT" -eq 1 || ! -f "$OUT/cue.mp4" ]]; then ...assemble...; fi
```

See [references/build-cache.md](references/build-cache.md) for the wiring, the input-listing rule, and the caveats (shared helpers / kit scripts aren't signed; a cue-level existence gate defeats it).

## Conventions

- Scripts are executable (`chmod +x`), use `#!/usr/bin/env bash`, and run with `set -euo pipefail`.
- All arguments are positional. First two (or three) are always `INPUT` and `OUTPUT`. Optional args have defaults.
- Errors go to stderr; the output file is the only stdout contract.
- Each script is independent — no shared library, no config files. The one exception: `build_cache.sh`, which you *source* (it defines `cached_beat`) rather than execute.
- Generated artifacts go to `./tmp/` at the project root, never `/tmp`.

## Composition patterns

How `script.md` cues compose onto these recipes — narration-driven cue length, narration with silence gaps, mixed audio sources (narration → archival dialogue), and the reel-level master build script pattern — is documented in `references/cue-format.md` under [Composition patterns](references/cue-format.md#composition-patterns). That's the single home for the multi-cue assembly playbook.

## References

- `references/workflow.md` — end-to-end pipeline (Phase 0 author → Phase 5 publish): authoring `script.md`, sourcing assets, recording narration, per-cue build + review loop, reel chain + music, publish. The canonical "how to use this kit start-to-finish."
- `references/cue-format.md` — markdown convention for authoring `script.md` cue-sheets that compose 1-to-1 onto this kit's recipes (top-level Visual / Narration blocks, with Caption / Subtitle / Footnote-caption elements nested under sub-clips; canonical position + timing vocabulary; asset path layout). Also the home of the [Composition patterns](references/cue-format.md#composition-patterns) playbook for multi-cue assembly.
- `references/ffmpeg-zoompan.md` — zoompan expression cookbook (AR-fit, focal-point, pan, jitter).
- `references/ffmpeg-text-rendering.md` — drawtext vs PIL + overlay decision matrix; when libass becomes worth it.
- `references/low-res-sources.md` — handling sub-HD archive footage: when to frame vs full-bleed, `crop` vs `pad-blur` trade-offs and OOM warning, the static-PNG `loop=1` + `shortest=1` gotcha, the slow-pan + spotlight pattern for long text imagery.
- `references/subtitles.md` — sourcing original captions from YouTube auto-tracks, per-segment SRT pairing convention, bilingual stacked-line format, multi-cue burn workflow, why the kit avoids the `subtitles=` filter on macOS.
- `references/narration-timing.md` — syncing image cuts to the spoken words: the crossfade/audio_attach timeline model, the offset solve that turns "when each subject is named" into per-sub-clip durations, the whisper word-timestamp workflow, multiple-takes-over-one-cue grouping, holding fixed-length beats with `tpad`, and the LEAD-pinning gotcha.
- `references/document-spotlight.md` — citing a paragraph from a PDF/paper on screen: render the page (`pdf_page_render.sh`), locate lines by text search, and the two beat shapes (paragraph-in-column, page → zoom → spotlight), plus the subject | evidence side-by-side.
- `references/build-cache.md` — the per-beat signature cache (`build_cache.sh`) that makes iterative re-timing cheap: how it signs beats, what to list as inputs, and where it does/doesn't invalidate.
