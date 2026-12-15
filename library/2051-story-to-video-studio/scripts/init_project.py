from __future__ import annotations
import json, shutil, sys
from pathlib import Path

root=Path(sys.argv[1]).resolve(); title=sys.argv[2]
skill=Path(__file__).resolve().parents[1]
folders=[
 "00_brief","01_script","02_bible","03_storyboard","04_prompts",
 "05_references","06_generated_stills","07_generated_clips",
 "08_audio/voices","08_audio/music","08_audio/sfx","09_delivery/stems","10_qa"
]
for f in folders:(root/f).mkdir(parents=True,exist_ok=True)
project=json.loads((skill/"assets/project.template.json").read_text(encoding="utf-8"))
project["title"]=title
(root/"project.json").write_text(json.dumps(project,ensure_ascii=False,indent=2),encoding="utf-8")
shutil.copy2(skill/"assets/shots.template.csv",root/"03_storyboard/shots.csv")
print(root)
