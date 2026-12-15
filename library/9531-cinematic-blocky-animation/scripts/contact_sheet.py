import argparse, math
from pathlib import Path
p=argparse.ArgumentParser(); p.add_argument('frames',type=Path); p.add_argument('output',type=Path); p.add_argument('--count',type=int,default=12); a=p.parse_args()
from PIL import Image,ImageOps,ImageDraw
files=sorted(a.frames.glob('*.png')); n=min(a.count,len(files));
if n<1: p.error('No PNG frames or invalid count')
if a.output.exists(): p.error('Output exists')
selected=[files[round(i*(len(files)-1)/max(1,n-1))] for i in range(n)]; cols=min(4,n); rows=math.ceil(n/cols); sheet=Image.new('RGB',(cols*260,rows*344),'#20242a'); draw=ImageDraw.Draw(sheet)
for i,f in enumerate(selected):
    with Image.open(f) as img: tile=ImageOps.contain(img.convert('RGB'),(250,310)); x=i%cols*260; y=i//cols*344; sheet.paste(tile,(x+(260-tile.width)//2,y)); draw.text((x+5,y+314),f.name,fill='white')
a.output.parent.mkdir(parents=True,exist_ok=True); sheet.save(a.output); print(a.output)
