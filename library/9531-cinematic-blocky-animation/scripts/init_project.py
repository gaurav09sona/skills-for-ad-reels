import argparse, shutil
from pathlib import Path
p=argparse.ArgumentParser(); p.add_argument('directory',type=Path); a=p.parse_args(); root=a.directory.resolve(); root.mkdir(parents=True,exist_ok=False)
skill=Path(__file__).resolve().parents[1]
for d in ('bible','assets/characters','assets/environments','assets/props','assets/textures','assets/audio','src','shots','renders/frames','renders/previews','deliverables','qa'):(root/d).mkdir(parents=True,exist_ok=True)
shutil.copyfile(skill/'assets/examples/red-button.json',root/'project.json')
for name,target in [('brief.md','brief.md'),('character-bible.md','bible/character-bible.md'),('qa-report.md','qa/qa-report.md'),('asset-register.csv','assets/asset-register.csv')]: shutil.copyfile(skill/'assets/templates'/name,root/target)
print(f'Created {root}. Example manifest is planning data, not an implemented renderer.')
