# Phase 2 · Encode for scrubbing, from measurement

The whole usable video is downloaded as a blob before the page is interactive (see [architecture.md](architecture.md) for why). That means **every byte of the encode is latency the visitor sits through** before they can do anything. Encoding well is not a nice-to-have; it's the difference between a page that opens in two seconds and one that opens in twenty.

## Do not use "60fps all-intra" as a default

It's tempting to reach for the highest possible keyframe density (`-g 1`, a keyframe on every frame) on the theory that more keyframes means smoother scrubbing. Measured on an 8-second slice at 1600×900:

| config | size / 8s | extrapolated to ~53s |
| --- | --- | --- |
| GOP 6, crf 25 | 2.46 MB | ~16 MB |
| GOP 1 all-intra, crf 28 | 5.17 MB | ~34 MB |
| GOP 6, crf 24, 1280×720 | 2.00 MB | ~13 MB |

All-intra cost **2.1× the bytes for visibly worse quality** in this comparison (it had to run a much higher CRF, i.e. more compression, to stay anywhere near the same budget). It buys smoothness you don't need in exchange for load time you definitely pay for.

**Why a short GOP is already enough:** when you seek a video element, the browser jumps to the preceding keyframe and decodes forward to the target. At GOP 4–6 and 30fps, the worst case is a handful of inter-frames, a few milliseconds of decode. The genuinely bad case that "all-intra" advice is reacting to is a *stock* long GOP (250 is a common encoder default), where a seek can require decoding several seconds of video. Anything in the GOP 2–8 range removes that problem entirely, at a fraction of the file size.

## Measure your own footage before committing

Never guess a config for a new video, footage varies enough (motion, detail, grain) that the right CRF for one film is wrong for another. Test 2–3 configs on a busy 8-second slice of the actual footage, extrapolate to the trimmed duration from Phase 1, then commit:

```bash
for cfg in "A 1600:900 6 25" "B 1600:900 4 24" "C 1280:720 6 24"; do
  set -- $cfg
  ffmpeg -v error -y -ss 20 -t 8 -i src.mp4 -an -vf "scale=$2,fps=30" \
    -c:v libx264 -preset medium -crf $4 -g $3 -keyint_min $3 -sc_threshold 0 "t_$1.mp4"
  echo "$1: $(du -k t_$1.mp4 | cut -f1) KB"
done
```

## Ship two masters

Budget: **under 25 MB desktop, under 12 MB mobile** as a general target, tighter if the audience is likely on constrained connections, looser if this is an internal/portfolio piece where load time matters less than fidelity.

```bash
# desktop
ffmpeg -v error -y -i src.mp4 -t <USABLE_DURATION> -an \
  -vf "scale=1600:900:flags=lanczos,fps=30" \
  -c:v libx264 -preset slow -crf 24 -g 4 -keyint_min 4 -sc_threshold 0 \
  -pix_fmt yuv420p -profile:v high -level 4.1 -movflags +faststart public/video/scrub.mp4

# mobile
ffmpeg -v error -y -i src.mp4 -t <USABLE_DURATION> -an \
  -vf "scale=960:540:flags=lanczos,fps=30" \
  -c:v libx264 -preset slow -crf 26 -g 4 -keyint_min 4 -sc_threshold 0 \
  -pix_fmt yuv420p -profile:v main -movflags +faststart public/video/scrub-mobile.mp4
```

On the reference build (1600×900 desktop / 960×540 mobile, ~53 usable seconds) this produced **19 MB and 9 MB**. Use it as a sanity-check ballpark, not a hard target, a longer film or busier footage will need more.

Details that matter:
- `-an` always. Audio cannot be scrubbed with the page and is pure dead weight, strip it even if the source has a soundtrack.
- `-sc_threshold 0` stops x264 from inserting its own extra keyframes on scene changes, which keeps the GOP grid even and predictable.
- `-movflags +faststart` is still worth setting even though the file is fetched as a blob rather than streamed, it costs nothing and helps if the fallback path (see architecture.md) is ever used.
- 30fps is usually the right target even if the source is 60fps. The scrub engine interpolates continuously between frames with a lerp, so the visible motion is smooth regardless; 60fps roughly doubles the bytes for a difference nobody will notice while scrubbing.

## Harvest the still ladder

This is not optional decoration; it is rung four of the fallback ladder in [video-playback.md](video-playback.md), and it is what makes Contract 2 a guarantee rather than a hope. One frame every 0.4 s of usable footage, 640 px wide, WebP:

```bash
mkdir -p public/stills/ladder
ffmpeg -v error -y -i public/video/scrub.mp4 \
  -vf "fps=2.5,scale=640:-2:flags=lanczos" -q:v 72 \
  public/stills/ladder/f%04d.webp
```

A 53 second film gives about 133 files, comfortably under 2 MB in total. Record the file count; the fallback needs it to clamp its index. None of it is fetched unless video decoding actually fails, so it costs nothing on a healthy session.

## Harvest stills while you're here

Every still image used elsewhere on the page, gallery cards, a hotspot plate, the loading poster, should be a real frame pulled from the film, never stock photography or a generated image. It's a direct extension of "look at the footage first": the film already contains everything the page needs to illustrate itself. Use the frame-accurate extraction method from [footage-analysis.md](footage-analysis.md#16-extract-and-verify-every-frame-you-intend-to-ship). Twenty to thirty stills at ~1400px wide typically costs well under 2MB total.
