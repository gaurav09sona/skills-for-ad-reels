from __future__ import annotations
import csv, subprocess, sys
from pathlib import Path

project=Path(sys.argv[1]); ffmpeg=sys.argv[2] if len(sys.argv)>2 else "ffmpeg"
with (project/"03_storyboard/shots.csv").open(encoding="utf-8-sig",newline="") as f:
    rows=[r for r in csv.DictReader(f) if r.get("source_file")]
if not rows: raise SystemExit("No source_file entries in shots.csv")
clips=[Path(r["source_file"]) for r in rows]
filters=[]
for i,r in enumerate(rows):
    d=float(r["duration"])
    filters.append(
      f"[{i}:v]trim=duration={d:.3f},setpts=PTS-STARTPTS,fps=24,"
      "scale=1920:1080:flags=lanczos:force_original_aspect_ratio=decrease,"
      "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p[v%d]"%i)
filters.append("".join(f"[v{i}]" for i in range(len(rows)))+
               f"concat=n={len(rows)}:v=1:a=0,format=yuv420p[out]")
script=project/"10_qa/assemble_picture_filters.txt"
script.write_text(";\n".join(filters),encoding="utf-8")
out=project/"09_delivery/picture_silent_textless_1080p.mp4"
cmd=[ffmpeg,"-hide_banner","-loglevel","warning","-y"]
for x in clips:cmd+=["-i",str(x)]
cmd+=["-filter_complex_script",str(script),"-map","[out]","-an","-c:v","libx264",
      "-preset","medium","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",str(out)]
subprocess.run(cmd,check=True);print(out)
