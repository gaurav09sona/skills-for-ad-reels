#!/usr/bin/env python3
"""Build a storyboard contact sheet from rendered frame JPEGs."""
import argparse, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def main():
    p=argparse.ArgumentParser();p.add_argument('--frames',required=True);p.add_argument('--out',required=True);p.add_argument('--count',type=int,default=12);a=p.parse_args()
    files=sorted(Path(a.frames).glob('f*.jpg'))
    if not files:raise SystemExit('No rendered frames found.')
    n=min(a.count,len(files)); picks=[files[round(i*(len(files)-1)/max(1,n-1))] for i in range(n)]
    thumbs=[]
    for f in picks:
        im=Image.open(f).convert('RGB');im.thumbnail((240,420));thumbs.append((f,im.copy()))
    cols=4;rows=math.ceil(len(thumbs)/cols);cellw,cellh=260,460
    out=Image.new('RGB',(cols*cellw,rows*cellh),(8,14,27));d=ImageDraw.Draw(out)
    try:font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
    except OSError:font=ImageFont.load_default()
    for i,(f,im) in enumerate(thumbs):
        x=(i%cols)*cellw+(cellw-im.width)//2;y=(i//cols)*cellh+8
        out.paste(im,(x,y));d.text(((i%cols)*cellw+12,(i//cols)*cellh+430),f.name,fill=(225,235,250),font=font)
    Path(a.out).parent.mkdir(parents=True,exist_ok=True);out.save(a.out,quality=92)
    print(f'Contact sheet: {a.out} ({len(thumbs)} frames)')
if __name__=='__main__':main()
