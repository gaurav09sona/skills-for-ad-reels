from __future__ import annotations
import json, re, subprocess, sys
from pathlib import Path

folder=Path(sys.argv[1]); ffmpeg=sys.argv[2] if len(sys.argv)>2 else "ffmpeg"
media=list(folder.rglob("*.wav"))+list(folder.rglob("*.mp4"))
rows=[];durations=[]
for f in media:
    p=subprocess.run([ffmpeg,"-hide_banner","-i",str(f)],capture_output=True,text=True,errors="replace")
    m=re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)",p.stderr)
    d=int(m[1])*3600+int(m[2])*60+float(m[3]) if m else None
    if d is not None:durations.append(d)
    rows.append({"file":str(f),"duration":d,"has_48k":"48000 Hz" in p.stderr,
                 "has_24bit":"24 bit" in p.stderr or f.suffix.lower()==".mp4"})
srt=[]
for f in folder.rglob("*.srt"):
    text=f.read_text(encoding="utf-8-sig")
    cues=len(re.findall(r"(?m)^\d{2}:\d{2}:\d{2},\d{3} --> ",text))
    srt.append({"file":str(f),"cues":cues})
spread=max(durations)-min(durations) if durations else None
report={"media":rows,"srt":srt,"duration_spread":spread,
        "aligned":spread is None or spread<=0.05,
        "warnings":[]}
if spread is not None and spread>0.05:report["warnings"].append("Media durations differ by more than 50 ms.")
if not srt:report["warnings"].append("No SRT files found.")
if not any(f.name.lower().endswith(".mp4") for f in media):report["warnings"].append("No MP4 picture master found.")
(folder/"qa_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
