# Assembly, audio mixing and QA

## Video assembly (ffmpeg, direct cuts)

Per scene: trim the clip to the exact scene duration, normalize geometry, decimate for stop-motion:

```bash
# STEP = 10  (stop-motion frame rate; 8-12 works)
ffmpeg -y -i vid07.mp4 -t 3.42 \
  -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=10,setsar=1,format=yuv420p" \
  -an -r 30 -c:v libx264 -preset medium -crf 19 seg07.mp4
```

`fps=10` inside `-vf` decimates to ~10 distinct frames/sec (the choppy stepped look), then `-r 30` re-encodes at a standard container rate with held frames. This guarantees stop-motion feel regardless of what the model produced.

Fallback for a missing/failed clip — Ken Burns on the still (also stepped):

```bash
ffmpeg -y -loop 1 -i img07.jpg -t 3.42 \
  -vf "scale=2600:-1,zoompan=z='min(zoom+0.0006,1.10)':d=34:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=10,setsar=1,format=yuv420p" \
  -an -r 30 -c:v libx264 -preset medium -crf 19 seg07.mp4
```

Concat (re-encode; identical params make it seamless) and mux the narration:

```bash
printf "file 'seg00.mp4'\nfile 'seg01.mp4'\n..." > concat.txt
ffmpeg -y -f concat -safe 0 -i concat.txt -c:v libx264 -preset medium -crf 19 -r 30 -pix_fmt yuv420p video_only.mp4
ffmpeg -y -i video_only.mp4 -i narration_full.mp3 -c:v copy -c:a aac -b:a 192k -shortest out.mp4
```

Because scene windows partition the narration exactly, the concat re-aligns with the audio; `-shortest` locks total length to the narration.

## Music + SFX mix

Levels that worked: narration 1.0, music 0.11 (≈ −23 dB under narration, with 2s fade-in / 3s fade-out), each SFX 0.4 delayed to its scene start. One filtergraph:

```bash
ffmpeg -y -i video_only.mp4 -i narration.mp3 -i music.mp3 -i sfx05.mp3 -i sfx12.mp3 \
 -filter_complex "\
[1:a]volume=1.0[n];\
[2:a]volume=0.11,afade=t=in:st=0:d=2,afade=t=out:st=END-3:d=3[m];\
[3:a]adelay=28080|28080,volume=0.4[s5];\
[4:a]adelay=44540|44540,volume=0.4[s12];\
[n][m][s5][s12]amix=inputs=4:normalize=0:duration=first[mixed];\
[mixed]alimiter=limit=0.95[aout]" \
 -map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 192k -shortest final.mp4
```

⚠ **Input index offset**: with the video as input 0, narration is `[1:a]`, music `[2:a]`, SFX start at `[3:a]`. Getting this wrong exits with error 234. `adelay` takes milliseconds (`scene_start*1000`), once per channel. `normalize=0` keeps absolute levels; the limiter prevents clipping.

SFX selection: 6–8 accents max per 2-min video, each matched to a genuinely fitting moment (impact, transformation, reveal), duration 1.2–3s, placed at the scene's start timestamp.

## QA checklist (all of these caught real bugs)

1. **Contact sheet** of all scene images → style consistency, no realism drift, constants (eyes) intact.
2. **Brightness scan** → no near-black scenes (grayscale mean < 38).
3. **Filmstrip** of the final video at ~8 spread timestamps → scenes match narration order.
4. **Within-scene frames** (3–4 frames inside one scene) → real subject motion present; eyes/faces unchanged (no blinking).
5. **End-frame pen scan** on every clip → no pen/hand/notebook crept in.
6. **`volumedetect`** on the final: mix mean ≈ narration-alone mean (narration dominant); `max_volume` ≈ −0.1 dB (no clipping). Note: use `-hide_banner`, not `-v error` (which suppresses volumedetect output).
7. Duration check: final ≈ narration length; every scene ≥ 1s.
