from __future__ import annotations
import json, re, sys
from collections import defaultdict
from pathlib import Path

plan=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)

def ts(x):
    ms=round(float(x)*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def safe(s): return re.sub(r'[<>:"/\\|?*]',"_",s)
roles=defaultdict(list)
for x in sorted(plan,key=lambda y:float(y["start"])):roles[x["role"]].append(x)

def write_srt(path,items,label=False):
    blocks=[]
    for i,x in enumerate(items,1):
        text=(f"【{x['role']}】" if label else "")+x["text"]
        blocks.append(f"{i}\n{ts(x['start'])} --> {ts(x['end'])}\n{text}")
    path.write_text("\n\n".join(blocks)+"\n",encoding="utf-8")

write_srt(out/"00_全部台词_角色标注.srt",plan,True)
dialogue=[x for x in plan if x["role"]!="旁白"]
write_srt(out/"01_全部人物对白.srt",dialogue)
for role,items in roles.items():
    name=safe(role)
    write_srt(out/f"SRT_{name}.srt",items)
    (out/f"纯文本_{name}.txt").write_text("\n\n".join(x["text"] for x in items)+"\n",encoding="utf-8")
print(out)
