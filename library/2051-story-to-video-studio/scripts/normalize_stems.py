from __future__ import annotations
import json, subprocess, sys
from pathlib import Path

project=Path(sys.argv[1]); ffmpeg=sys.argv[2] if len(sys.argv)>2 else "ffmpeg"
cfg=json.loads((project/"project.json").read_text(encoding="utf-8"))
duration=float(cfg["duration"]); source=project/"08_audio"; out=project/"09_delivery/stems"
out.mkdir(parents=True,exist_ok=True)
for f in source.rglob("*.wav"):
    target=out/(f.stem+"_48k_24bit.wav")
    subprocess.run([ffmpeg,"-hide_banner","-loglevel","warning","-y","-i",str(f),
      "-af",f"aresample=48000,apad=pad_dur={duration+1},atrim=start=0:end={duration},asetpts=N/SR/TB",
      "-c:a","pcm_s24le","-ar","48000",str(target)],check=True)
    print(target)
