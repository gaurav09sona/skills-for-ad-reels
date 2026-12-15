# ffmpeg recipes

Tested with **ffmpeg 9.0.2 (gyan.dev essentials build, Windows)**; any ffmpeg >= 6.1 with libass, libx264, vid.stab and zscale works.
Has: libx264, libx265, libaom-av1, libvpx-vp9, prores_ks, dnxhd, ffv1, libopus, libmp3lame, NVENC (h264/hevc/av1),
AMF (h264/hevc/av1), QSV (no Intel GPU → fails), libvidstab, libass, freetype/harfbuzz (drawtext), zimg (zscale),
rubberband, libvmaf, lut3d. **Not** in this build: libsvtav1, libfdk_aac, libplacebo. Check any build with
`ffmpeg -hide_banner -encoders | findstr nvenc` / `ffmpeg -hide_banner -filters | findstr vidstab`.
If ffmpeg is missing on another machine: `winget install Gyan.FFmpeg` (say so to the user before installing).

✔ = run on this PC on 22-11-2026 with synthetic media. Windows/PowerShell quoting: keep filter graphs in double
quotes; for long graphs use a file: `-/filter_complex graph.txt` (ffmpeg ≥ 7; `-filter_complex_script` is gone).
Paths inside filters (subtitles, fonts, LUTs): run ffmpeg **in that folder** and use a relative name — avoids the
`C\:` escaping trap.

## Cuts

```powershell
# ✔ fast, no re-encode: starts at the previous keyframe (may be off by up to one GOP, can show frozen/black start)
ffmpeg -ss 00:01:05 -i in.mp4 -t 20 -c copy -avoid_negative_ts make_zero cut.mp4
# ✔ frame-accurate: re-encode (input -ss is accurate when decoding)
ffmpeg -ss 65.2 -i in.mp4 -t 20 -c:v libx264 -crf 16 -preset slow -c:a aac -b:a 320k cut.mp4
# exact frames: -ss <frame/fps> and -frames:v N
```

## Concatenate

```powershell
# ✔ same codec/size/fps/timebase (e.g. pieces of one render): concat demuxer, no re-encode
"file 'a.mp4'`nfile 'b.mp4'" | Set-Content -Encoding ascii list.txt
ffmpeg -f concat -safe 0 -i list.txt -c copy joined.mp4
# different sources: concat filter (re-encode); normalise first
ffmpeg -i a.mp4 -i b.mov -filter_complex "[0:v]scale=1920:1080,fps=60,setsar=1[v0];[1:v]scale=1920:1080,fps=60,setsar=1[v1];[0:a]aresample=48000[a0];[1:a]aresample=48000[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 18 -c:a aac out.mp4
```

## Transitions (xfade / acrossfade)

```powershell
# ✔ offset = when the transition starts in clip A's timeline = durA - duration. Inputs must share size, fps, timebase.
ffmpeg -i a.mp4 -i b.mp4 -filter_complex "[0:v]settb=AVTB,fps=30[a0];[1:v]settb=AVTB,fps=30[b0];[a0][b0]xfade=transition=slideleft:duration=0.5:offset=5.5,format=yuv420p[v];[0:a][1:a]acrossfade=d=0.5:c1=qsin:c2=qsin[a]" -map "[v]" -map "[a]" out.mp4
```
Useful `transition=`: `fade` (dissolve), `fadeblack`, `fadewhite` (flash), `slideleft/right/up/down`, `smoothleft`,
`wipeleft`, `circleopen`, `zoomin`, `hblur`, `dissolve` (noisy dither, not a real dissolve). Chain N clips by feeding
each xfade output to the next, offsets accumulating (`offset_k = sum(dur_0..k-1) - k·d`).
ffbuild renders overlaps as dissolves; for wipes/slides build the sequence with xfade, then use it as one event.

## Text and subtitles

```powershell
# drawtext: put the font and text files next to where ffmpeg runs (cwd) to avoid escaping
ffmpeg -i in.mp4 -vf "drawtext=fontfile=Poppins-Bold.ttf:textfile=t.txt:fontsize=72:fontcolor=white:text_align=C:x=(w-text_w)/2:y=h*0.8:box=1:boxcolor=black@0.55:boxborderw=24|36:enable='between(t,1,4)'" out.mp4
# fade text in/out: alpha='if(lt(t,1),0,if(lt(t,1.3),(t-1)/0.3,if(lt(t,3.7),1,if(lt(t,4),(4-t)/0.3,0))))'
# ✔ burn SRT with style (libass); run in the subtitle's folder
ffmpeg -i in.mp4 -vf "subtitles=subs.srt:force_style='FontName=Arial,FontSize=22,Bold=1,Outline=2,Shadow=0,MarginV=40,Alignment=2'" -c:a copy out.mp4
# ASS (karaoke/word highlight, exact positioning): subtitles=caps.ass   (PlayResX/Y = video size in the .ass header)
# soft subtitles (not burned): -i subs.srt -c:s mov_text (MP4) – YouTube prefers a separate .srt upload
```
Styled/branded captions are better as transparent PNGs overlaid (`overlay=x:y:enable='between(t,a,b)'`) — that is
what ffbuild/VegasBuild events do.

## Vertical from horizontal

```powershell
# ✔ blurred background fill (talking heads, wide shots)
ffmpeg -i in.mp4 -filter_complex "[0:v]split=2[bg][fg];[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.08[b];[fg]scale=1080:-2[f];[b][f]overlay=(W-w)/2:(H-h)/2,format=yuv420p" -c:a copy vert.mp4
# centre crop (subject centred): 
ffmpeg -i in.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920:flags=lanczos" vert.mp4
# "smart" crop following the subject: pick x per segment yourself (look at frames / contact sheet), then
# crop with a time expression: crop=ih*9/16:ih:x='if(lt(t,4),200,if(lt(t,9),200+(t-4)*60,500))':y=0
# or in a job: event "fit":"fill" + "motion" keyframes (cx) — same result in both engines
```

## Zoom / pan (zoompan)

```powershell
# ✔ Ken Burns on a video (d=1: one output frame per input frame); on a still use -loop 1 and d=<frames>
ffmpeg -i in.mp4 -vf "zoompan=z='min(zoom+0.0015,1.3)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30" out.mp4
# smoother (zoompan positions are integers → shimmer on slow moves): upscale first, e.g. scale=3840:-2,zoompan=...:s=1920x1080
```
Punch-in (instant): `crop=iw/1.2:ih/1.2,scale=1920:1080` with `enable` on a segment, or a separate event with `fit` scaled.

## Speed

```powershell
# ✔ 1.5× video + audio (atempo keeps pitch; 0.5–100 per instance, chain for more)
ffmpeg -i in.mp4 -filter_complex "[0:v]setpts=PTS/1.5[v];[0:a]atempo=1.5[a]" -map "[v]" -map "[a]" fast.mp4
# slow motion with interpolation (60 → 0.5×, OK for smooth motion, artefacts on UI): minterpolate=fps=120:mi_mode=mci, then setpts=2*PTS
# timelapse: setpts=PTS/8 (drop audio or speed with atempo=2,atempo=2,atempo=2)
```

## Ducking (sidechain)

```powershell
# ✔ music [0] ducks under voice [1]; voice stays clean
ffmpeg -i music.wav -i voice.wav -filter_complex "[1:a]aformat=channel_layouts=stereo,asplit=2[sc][vo];[0:a][sc]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400:makeup=1[duck];[duck][vo]amix=inputs=2:normalize=0:duration=first[a]" -map "[a]" mix.wav
```
Lower threshold = ducks on quieter speech. Set the music level first (≈ -18 dB under voice), then duck 6–10 dB more.
On a finished video: `-i video.mp4 -i music.wav`, sidechain from `[0:a]`, `-map 0:v -c:v copy`.

## Loudness (two-pass)

`python scripts/loudnorm.py in.mp4 out.mp4 --target youtube` ✔. Manual:
```powershell
ffmpeg -i in.mp4 -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null -      # read input_i/tp/lra/thresh, target_offset
ffmpeg -i in.mp4 -c:v copy -af "loudnorm=I=-14:TP=-1:LRA=11:measured_I=..:measured_TP=..:measured_LRA=..:measured_thresh=..:offset=..:linear=true,aresample=48000" -c:a aac -b:a 320k out.mp4
```
loudnorm internally upsamples to 192 kHz → always `aresample=48000` after it.

## Colour

```powershell
# ✔ range/matrix explicit (full-range phone clip → limited BT.709) + light grade
ffmpeg -i in.mp4 -vf "scale=in_range=pc:out_range=tv,eq=contrast=1.05:saturation=1.1,curves=preset=medium_contrast" out.mp4
# tag correctly (frame tags win in ffmpeg 9; add setparams at the end of the chain)
-vf "...,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv
# 3D LUT (.cube), run in the LUT's folder (not run here: no .cube at hand)
-vf "lut3d=file=look.cube:interp=tetrahedral"
# convert matrix only (BT.601 SD source into HD timeline)
-vf "colorspace=all=bt709:iall=bt601-6-625:fast=1"
```

## Stabilisation (vid.stab, present in this build)

```powershell
# ✔ two passes; shakiness 1–10, smoothing = frames (15 ≈ 0.5 s at 30 fps); optzoom=1 auto-crops borders
ffmpeg -i in.mp4 -vf vidstabdetect=shakiness=5:accuracy=15:result=tr.trf -f null -
ffmpeg -i in.mp4 -vf "vidstabtransform=input=tr.trf:smoothing=15:zoom=0:optzoom=1,unsharp=5:5:0.8" -c:v libx264 -crf 18 -c:a copy stab.mp4
```
Fallback without vid.stab: `deshake` (weaker). Never stabilise screen recordings.

## GIF

```powershell
# ✔ palette per clip, 15 fps, 480 wide
ffmpeg -i in.mp4 -vf "fps=15,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" out.gif
```
Keep GIFs ≤ 10 s, ≤ 640 wide; for the web an MP4/WebM loop is 5–10× smaller.

## Alpha

```powershell
# ✔ ProRes 4444 with alpha (editing, VEGAS/Premiere/Resolve)
ffmpeg -i in_rgba.mov -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le -vendor apl0 out.mov
# ✔ WebM VP9 with alpha (browsers)
ffmpeg -i in_rgba.mov -c:v libvpx-vp9 -pix_fmt yuva420p -crf 30 -b:v 0 -row-mt 1 out.webm
# PNG sequence (safest for any NLE)
ffmpeg -i in_rgba.mov out/%05d.png
```
Decoding VP9 alpha needs `-c:v libvpx-vp9` **before** `-i` (the native decoder drops alpha). ✔

## GPU vs CPU encoding

| Encoder | This PC | Use |
|---|---|---|
| `libx264` | ✔ | finals, size targets (2-pass), best quality per bit at 1080p |
| `libx265` | ✔ | HEVC masters/archives; slow |
| `h264_nvenc`, `hevc_nvenc`, `av1_nvenc` | ✔ NVIDIA RTX (tested) | drafts, 4K, long videos, batches; `-preset p5..p7 -tune hq -rc vbr -cq 18..23 -b:v 0`; size targets: `-b:v X -multipass fullres` |
| `h264_amf`, `hevc_amf`, `av1_amf` | h264_amf ✔ (AMD iGPU) | fallback if the NVIDIA GPU is busy |
| `*_qsv` | ✘ no Intel GPU | — |
| `libaom-av1` | ✔ (very slow) | rarely worth it; use `av1_nvenc` |
| `libsvtav1` | ✘ not in this build | full build (`Gyan.FFmpeg` "full") has it |

At equal bitrate NVENC (Blackwell) is close to x264 `medium`; at YouTube-level bitrates the difference is invisible.
For CRF-like quality on NVENC use `-cq`; for exact size use x264 2-pass. Measured on the 8 s 1080p30 test job: the
filter graph dominates (x264 slow 11 s vs NVENC 8 s), so GPU pays off on long/4K renders, not on short ones.
Hardware decode for heavy 4K/HEVC sources: `-hwaccel cuda` before `-i` (frames come back to system memory by default).

## Two-pass to a target size

`python scripts/fit_size.py in.mp4 out.mp4 --mb 20` ✔. Manual:
```powershell
ffmpeg -y -i in.mp4 -c:v libx264 -preset slow -b:v 2400k -pass 1 -passlogfile p -an -f mp4 NUL
ffmpeg -i in.mp4 -c:v libx264 -preset slow -b:v 2400k -maxrate 3600k -bufsize 4800k -pass 2 -passlogfile p -c:a aac -b:a 128k -movflags +faststart out.mp4
```

## Analysis helpers

```powershell
ffmpeg -i in.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null - 2>&1 | Select-String pts_time     # scene cuts (existing edits)
ffmpeg -i in.mp4 -filter_complex "showwavespic=s=1600x200:split_channels=1" -frames:v 1 wave.png       # waveform image
ffmpeg -i out.mp4 -i ref.mp4 -lavfi libvmaf -f null -                                                  # VMAF vs reference
```
QC of a whole file: `scripts/qc.py` (see `checklist.md`).

## Windows paths inside filter arguments

A drive letter inside a filter option (`metadata=print:file=f:/work/x.txt`, `ass=f:/x.ass`) is split at the `:`
("Invalid argument"). Run ffmpeg with the work directory as cwd and pass relative paths (what ffbuild does), or
escape the colon. In Git Bash, `/e/...` paths are not converted for arguments containing `[` `]`: use `E:/...` or
`MSYS_NO_PATHCONV=1`.
