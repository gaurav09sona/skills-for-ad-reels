# Phase 1 · Interrogate the footage

Budget ten minutes. Nothing here is optional, and nothing in later phases works if this is skipped or done from a vague memory of watching the video once.

## 1.1 Probe the container

```bash
ffprobe -v error -show_entries format=duration,size,bit_rate \
  -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt,codec_type \
  -of default=noprint_wrappers=0 src.mp4
```

Record duration, resolution, fps and frame count. Every later number (segment heights, encode targets, still counts) derives from these.

## 1.2 Detect the cuts

This is the single highest-value command in the whole process. It converts an opaque video file into a structured document you can actually reason about.

```bash
ffmpeg -i src.mp4 -filter:v "select='gt(scene,0.25)',showinfo" -f null - 2> scenes.txt
grep -o "pts_time:[0-9.]*" scenes.txt
```

Threshold `0.25` is a good default. Raise to `0.4` for footage with heavy camera movement or handheld shake (otherwise it over-fires). Lower to `0.15` for slow dissolves or footage that cuts on quiet moments. You now have the exact second of every cut in the film.

## 1.3 Contact sheets

Tile the whole video into two or three images so it can be seen at a glance.

```bash
ffmpeg -v error -y -i src.mp4 -vf "fps=1/2,scale=640:360,tile=3x3" -frames:v 4 sheet_%02d.png
```

Then **actually look at the images and write down what's in every cell.** This is the step that gets skipped under time pressure, and it's the one that matters most. Every bad creative decision in past builds traced back to not having done this, and every good one traced back to having done it.

> **Gotcha:** `drawtext` for burning timestamps into the tiles needs fontconfig, which is often missing or misconfigured and can segfault ffmpeg on some systems (notably a bare Windows install). Don't rely on it. Tile order is deterministic (row-major from `fps=1/2` at 2-second intervals, adjust for your `fps` value), so compute each cell's timestamp from its position instead of burning it in.

## 1.4 Zoom the transitions

Wherever the contact sheet shows something changing (a shift from color to monochrome, a title card, a location change, a mood change), re-sample that window densely to find the exact in/out points.

```bash
ffmpeg -v error -y -ss 15 -i src.mp4 -vf "fps=2,scale=480:270,tile=4x3" -frames:v 1 trans.png
```

If a title card or on-screen text appears anywhere, note its exact hold range precisely (see 1.6 for frame-accurate extraction). Any copy you later write for that moment must not restate what the card already says. That collision only becomes obvious by looking at a screenshot later, but it starts here by knowing exactly when the card is on screen.

## 1.5 Check the tail (and the head)

Client and stock footage very often ends with a logo card, a watermark, or a videographer's credit slate, sometimes several seconds of it. Personal footage (a resume reel, a wedding video) may have similar bookends, or a slow fade-in at the start that isn't worth scrubbing through.

**Scrubbing must stop before any such tail**, and should usually start after any lead-in that isn't part of the story. Find these boundaries precisely and treat the range between them as the true usable duration. Everything downstream (segment timing, encode length) uses this trimmed duration, not the raw file duration.

> **Gotcha:** eyeballing a coarse contact sheet (one frame every second or two) is not precise enough to find where footage actually goes dead, and has produced a wrong duration more than once, including a case where the picture had already faded to black for the last third of a second still marked as "usable." Confirm the boundary with a purpose-built filter instead of a visual guess:
> ```bash
> ffmpeg -i src.mp4 -vf "blackdetect=d=0.1:pix_th=0.10" -f null - 2>&1 | grep blackdetect
> ```
> This reports exact `black_start` / `black_end` timestamps. Treat its output as the authority on where a fade-to-black or dead tail begins, then verify a couple of frames right at that boundary with the frame-accurate extraction method below.

## 1.6 Extract and verify every frame you intend to ship

> **Gotcha, and it costs real time if missed:** `ffmpeg -ss T -i in.mp4 -frames:v 1 out.jpg` (seek *before* input) snaps to the nearest keyframe on a normal long-GOP source, which can land up to a second away from the timestamp you asked for, silently. On a past build, two of twenty-five extracted stills landed on the wrong shot this way and weren't caught until later.
>
> For frame-accurate extraction, put `-ss` **after** `-i`:
> ```bash
> ffmpeg -i in.mp4 -ss T -frames:v 1 out.jpg
> ```
> This is slower (it decodes from the nearest keyframe forward to the target) but exact. Use it for anything that will actually ship: hero stills, gallery images, hotspot plates.

Always re-tile the extracted stills into one verification sheet and look at it before moving on to encoding. This catches wrong-shot extractions immediately instead of after they've been wired into the page.

## 1.7 Deliverable: the Shot Map

Do not proceed to Phase 2 without being able to produce this table. It is the design brief for the rest of the build.

| in | out | what's on screen | usable for |
| --- | --- | --- | --- |
| 0.00 | 3.20 | slow push into a workspace, warm practical light | opening title beat |
| 8.27 | 9.00 | close on a hand-lettered nameplate | provenance beat, gallery card |
| 17.37 | 17.90 | title card, black background, single word | act pivot (copy must not repeat this word) |
| 32.03 | 33.50 | detail shot, shallow focus | feature beat, gallery card |

Every row should say plainly what's in frame: specific enough that someone who hasn't seen the video could write accurate copy from the table alone.
