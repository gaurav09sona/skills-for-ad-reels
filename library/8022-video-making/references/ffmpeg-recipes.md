# ffmpeg recipes

Every command below was run end to end on generated test clips (ffmpeg 6.1) — mixed sizes and frame rates in, one conformed, joined, loudness-normalised video out (measured −14.0 LUFS). Variables in `$CAPS`; set them first.

```bash
W=1920; H=1080; FPS=24          # project spec (see ../SKILL.md)
```

---

## 1. Probe a clip

```bash
ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate,codec_name:format=duration \
  -of json clip.mp4
```

Duration only (seconds):

```bash
ffprobe -v error -show_entries format=duration -of csv=p=0 clip.mp4
```

## 2. Conform + trim in one pass

Trims `$IN` seconds off the head, keeps `$DUR` seconds, fits the frame inside the project size (letterbox/pillarbox, no crop, no stretch), forces the frame rate, drops audio.

```bash
ffmpeg -y -ss $IN -i clip.mp4 -t $DUR \
  -vf "scale=$W:$H:force_original_aspect_ratio=decrease,pad=$W:$H:(ow-iw)/2:(oh-ih)/2:black,fps=$FPS,setsar=1,format=yuv420p" \
  -an -c:v libx264 -crf 18 -preset medium -r $FPS conformed/shot_03.mp4
```

- `$IN` and `$DUR` come from the trim rule in [../SKILL.md](../SKILL.md#workflow-step-25): `IN = min(0.5, clip_len − slot)` (0 if the clip isn't longer), `DUR = slot`.
- `-ss` before `-i` seeks fast; re-encoding makes the cut frame-accurate.

## 3. Join conformed clips

All inputs must share size, fps, codec and pixel format (they do after step 2), so stream copy is safe.

```bash
printf "file 'conformed/shot_01.mp4'\nfile 'conformed/shot_02.mp4'\n" > list.txt
ffmpeg -y -f concat -safe 0 -i list.txt -c copy picture.mp4
```

Write `list.txt` in cue-sheet order.

## 4. Add the audio

```bash
ffmpeg -y -i picture.mp4 -i radio-cut.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest assembly.mp4
```

Swap `radio-cut.wav` for `audio/final/mix.wav` once the final mix exists. If picture and audio lengths differ by more than a frame, fix the timeline rather than relying on `-shortest`.

## 5. Loudness — measure, then normalise (two-pass)

Pass 1, measure:

```bash
ffmpeg -hide_banner -i assembly.mp4 \
  -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null - 2>&1 \
  | sed -n '/^{/,/^}/p' > loudness.json
```

Pass 2, apply with the measured values (`input_i`, `input_tp`, `input_lra`, `input_thresh`, `target_offset` from `loudness.json`):

```bash
ffmpeg -y -i assembly.mp4 -c:v copy \
  -af loudnorm=I=-14:TP=-1:LRA=11:measured_I=$MI:measured_TP=$MTP:measured_LRA=$MLRA:measured_thresh=$MTH:offset=$OFF:linear=true \
  -ar 48000 -c:a aac -b:a 320k assembly_norm.mp4
```

Verify:

```bash
ffmpeg -hide_banner -i assembly_norm.mp4 -af ebur128 -f null - 2>&1 | grep -E '^\s+I:' | tail -1
```

Targets per delivery: [../../sound-designer/references/final-sound-pass.md](../../sound-designer/references/final-sound-pass.md#loudness-and-delivery-targets). Change `I=-14` accordingly.

## 6. Frames for director-eye (0 / 25 / 50 / 75 / 100%)

```bash
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 clip.mp4)
for p in 0 25 50 75 100; do
  t=$(python3 -c "d=$D; p=$p; print(max(0, min(d-0.05, d*p/100)))")
  ffmpeg -v error -y -ss $t -i clip.mp4 -frames:v 1 frames/shot_03_a2_$(printf %03d $p).png
done
```

The 100% grab is taken 0.05 s before the end so it always lands on a real frame. Naming matches the `evidence` paths in [../../director-eye/checks/verdict-format.md](../../director-eye/checks/verdict-format.md).

## 7. Black and frozen frames (final-cut check F3)

```bash
ffmpeg -hide_banner -i picture.mp4 \
  -vf "blackdetect=d=0.1:pix_th=0.1,freezedetect=n=-60dB:d=0.5" -an -f null - 2>&1 \
  | grep -E 'black_start|freeze_start'
```

No output = pass. Each line gives the time of a problem.

## 8. Apply a LUT

Built from the colour board, as a `.cube` file. Only on the user's say-so — the grade is theirs.

```bash
ffmpeg -y -i in.mp4 -vf lut3d=look.cube -c:v libx264 -crf 18 -c:a copy out.mp4
```

## 9. Film grain

Temporal, uniform luma grain; raise `c0s` for more.

```bash
ffmpeg -y -i in.mp4 -vf "noise=c0s=8:c0f=t+u" -c:v libx264 -crf 18 -c:a copy out.mp4
```

## 10. Export presets

Final delivery from the finished master. All use `-movflags +faststart` so playback starts before the full download.

| Platform | Command (video part) |
|---|---|
| Master / festival screener (16:9 or 21:9 as shot) | `-c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p` |
| YouTube | `-c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p` |
| Instagram / Reels / Shorts (9:16 crop) | `-vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p` |

Full example (vertical):

```bash
ffmpeg -y -i master.mp4 \
  -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" \
  -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -c:a copy -movflags +faststart vertical.mp4
```

A centre crop loses the sides of a wide frame; set the framing per shot with the reframe offset in §13, or fine-tune it in Resolve.

## 11. Burn in captions

Most social video plays muted, so captions are burned into the picture. The caption text and timing come from hook-writer's `hook.md`, written out as an `.srt` (cue times from `cue-sheet.csv`). Style comes from the brand kit (font, colour); keep captions inside the platform safe zone (see [../../hook-writer/references/captions-and-end-card.md](../../hook-writer/references/captions-and-end-card.md)).

```bash
ffmpeg -y -i master.mp4 \
  -vf "subtitles=captions.srt:force_style='FontName=Inter,FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=60'" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy captioned.mp4
```

- `FontName` must be installed on the machine (`fc-list | grep -i <font>`); install the brand font before rendering.
- ASS colours are `&HAABBGGRR` (blue-green-red, not RGB).
- Burn captions **after** reframing (§13), once per aspect ratio, so they sit in each format's safe zone. Raise `MarginV` for 9:16 (platform buttons cover the bottom).

## 12. End card

A short closing card: the brand logo (from `brand/`) and the call to action (from `hook.md`) on a brand colour, appended after the last shot.

```bash
# 3-second card, logo centred, CTA below it, silent audio track so it joins cleanly
ffmpeg -y -f lavfi -i "color=c=#1E2A38:s=1920x1080:r=24:d=3" -i logo.png \
  -f lavfi -i anullsrc=r=48000:cl=stereo \
  -filter_complex "[0][1]overlay=(W-w)/2:(H-h)/2-80,drawtext=text='Shop the collection':fontfile=/path/to/brand-font.ttf:fontcolor=white:fontsize=56:x=(w-tw)/2:y=h/2+90,format=yuv420p[v]" \
  -map "[v]" -map 2:a -t 3 -c:v libx264 -crf 18 -c:a aac -ar 48000 endcard.mp4

# Append it (both files must share size, fps and audio format; re-encode to be safe)
printf "file 'captioned.mp4'\nfile 'endcard.mp4'\n" > list.txt
ffmpeg -y -f concat -safe 0 -i list.txt -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac with_endcard.mp4
```

- Make one end card per aspect ratio (`s=1080x1920`, `s=1080x1080`, …).
- If the music should play under the card, render the card silent and lay the final mix over the whole timeline afterwards (§4).
- The end card counts toward the length limit: a 60-second film with a 3-second card has 57 seconds of story.

## 13. Reframe for another aspect ratio

Each requested aspect ratio is its own export. A crop with a horizontal offset keeps the subject in frame: `X=0` keeps the left edge, `0.5` the centre, `1` the right edge. Set `X` per shot (from the blocking: where the subject sits) when shots differ.

```bash
X=0.5
# 16:9 → 9:16 (1080×1920)
ffmpeg -y -i master.mp4 -vf "crop=ih*9/16:ih:(iw-ih*9/16)*$X:0,scale=1080:1920" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy v916.mp4
# 16:9 → 1:1 (1080×1080)
ffmpeg -y -i master.mp4 -vf "crop=ih:ih:(iw-ih)*$X:0,scale=1080:1080" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy v11.mp4
# 16:9 → 4:5 (1080×1350)
ffmpeg -y -i master.mp4 -vf "crop=ih*4/5:ih:(iw-ih*4/5)*$X:0,scale=1080:1350" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy v45.mp4
```

Per-shot offsets: reframe each conformed clip with its own `X` before joining (§2–3), rather than cropping the joined master. If a shot can't be cropped without losing its subject, flag it: it needs to be generated at that aspect ratio instead.

Tested on generated test clips: captions, end card and all three reframes produce the expected sizes and durations.

## Not covered here

- **Upscaling** with AI tools (e.g. Topaz) — outside ffmpeg; see [../../tool-stack/SKILL.md](../../tool-stack/SKILL.md).
- **Shot-to-shot colour matching** beyond a LUT — the user's grade in DaVinci Resolve.
