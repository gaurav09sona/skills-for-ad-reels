# Usage: python3 make_reel.py header.png out.mp4 cards.json
# Makes a silent 1080x1920 30fps mp4: blurred header background, the header image with a slow
# zoom, and text cards on top. cards.json is [[seconds, "text", big_bool], ...]; the last card
# also shows "Full essay: link in bio". Needs Pillow and ffmpeg on PATH.
import sys, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
img=Image.open(sys.argv[1]).convert('RGB'); out=sys.argv[2]
import json
cards=json.load(open(sys.argv[3]))  # [[seconds, text, big_bool], ...]; last card gets 'Full essay: link in bio'
# background
s=max(W/img.width,H/img.height); bg=img.resize((int(img.width*s)+2,int(img.height*s)+2))
bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width-W)//2+W,(bg.height-H)//2+H)).filter(ImageFilter.GaussianBlur(30))
bg=ImageEnhance.Brightness(bg).enhance(0.35)
import os
def font(size):
    # Set REEL_FONT to a .ttf/.otf path (for example Bebas Neue) to override.
    for p in [os.environ.get('REEL_FONT',''),
              '/usr/share/fonts/opentype/inter/Inter-Black.otf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
              '/System/Library/Fonts/Supplemental/Arial Black.ttf',
              '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
              'C:/Windows/Fonts/arialbd.ttf']:
        if p and os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)
fb=font(92); fr=font(74); fs=font(44)
def wrap(d,t,f,maxw):
    lines=[];cur=''
    for w in t.split():
        x=(cur+' '+w).strip()
        if d.textlength(x,font=f)<=maxw: cur=x
        else: lines.append(cur);cur=w
    lines.append(cur);return lines
total=sum(c[0] for c in cards); N=int(total*FPS)
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-movflags','+faststart',out],stdin=subprocess.PIPE)
for i in range(N):
    t=i/FPS
    fr_=bg.copy()
    z=1.0+0.12*t/total; fw=int(W*z); fh=int(fw*img.height/img.width)
    fg=img.resize((fw,fh)); off=(fw-W)//2
    fg=fg.crop((off,0,off+W,fh)); 
    fr_.paste(fg,(0,1100-fh//2+60))
    d=ImageDraw.Draw(fr_)
    acc=0
    for dur,txt,big in cards:
        if acc<=t<acc+dur: break
        acc+=dur
    lt=t-acc; a=min(1,lt/0.25)
    f=fb if big else fr
    lines=wrap(d,txt,f,W-140); lh=f.size*1.18
    y0=560-len(lines)*lh/2
    col=(int(255*a),)*3
    for k,l in enumerate(lines):
        x=(W-d.textlength(l,font=f))/2
        d.text((x,y0+k*lh),l,font=f,fill=(255,255,255) if a>=1 else tuple(int(c*a+40*(1-a)) for c in (255,255,255)),stroke_width=3,stroke_fill=(0,0,0))
    if t>total-3.6:
        tag="Full essay: link in bio"
        d.text(((W-d.textlength(tag,font=fs))/2,1560),tag,font=fs,fill=(255,200,120))
    p.stdin.write(fr_.tobytes())
p.stdin.close(); p.wait()
