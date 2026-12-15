# ffmpeg recipes

Starting points; adapt to the footage. Keep originals untouched and write derived media to `work/`.

## Inspect
```bash
ffprobe -v error -show_streams -show_format -of json in.mov             # streams, rotation, SAR/DAR
ffmpeg -i in.mov -vf "fps=1/10,scale=320:-1,tile=6x4" -frames:v 1 work/contact.png   # contact sheet
ffmpeg -i in.mov -map 0:a -af astats=metadata=1 -f null - 2>&1 | grep -E "RMS level|Peak level"  # per-channel levels
```

## Cut & reframe
```bash
ffmpeg -ss 00:01:05.2 -to 00:01:42.8 -i in.mov -c:v libx264 -crf 18 -c:a aac work/cut.mp4  # accurate cut (re-encode)
ffmpeg -i in.mov -vf "crop=ih*9/16:ih:(iw-ih*9/16)/2:0,scale=1080:1920,setsar=1" work/vertical.mp4  # centre 9:16 crop
ffmpeg -i in.mov -vf "crop=ih*9/16:ih:820:0,scale=1080:1920,setsar=1" work/vertical.mp4        # crop at x=820
```

## Audio
```bash
ffmpeg -i in.mov -af "pan=mono|c0=c0" work/mic.wav                        # keep only channel 1
ffmpeg -i work/mic.wav -af "highpass=f=80,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3" work/clean.wav
ffmpeg -i work/clean.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary -f null -   # measure loudness
```

## Captions & export
```bash
ffmpeg -i work/edit.mp4 -vf "subtitles=exports/clip-01.srt:force_style='FontName=Inter,FontSize=14,Outline=2,MarginV=230',setsar=1" \
  -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart exports/clip-01-v01.mp4
ffmpeg -ss 1 -i exports/clip-01-v01.mp4 -frames:v 1 exports/clip-01-cover.jpg     # cover frame
```

Always end the final filter chain with `setsar=1` and verify with `scripts/check-video-export.py`.
