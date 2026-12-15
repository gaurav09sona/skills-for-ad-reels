import re, subprocess, json, os
from PIL import Image, ImageDraw
T=["wall-street","stock-market","trading","skyscraper","server","data-center","programming","hacker","money","burning-money","clock","calendar","stress","switch","unplug","zombie","graveyard","shopping","cargo-ship","new-york","alarm","trophy","typing","robot"]
rows=[]
for term in T:
    h=subprocess.run(["curl","-sL","-A","Mozilla/5.0",f"https://mixkit.co/free-stock-video/{term}/"],capture_output=True).stdout.decode("utf8","ignore")
    seen=[]
    for m in re.finditer(r'assets\.mixkit\.co/videos/(\d+)/\d+-thumb-360-(\d)\.jpg',h):
        if m.group(1) not in [s[0] for s in seen]: seen.append((m.group(1),m.group(0)))
        if len(seen)>=4: break
    for id,u in seen:
        f=f"thumbs/{id}.jpg"
        if not os.path.exists(f): subprocess.run(["curl","-sL","-A","Mozilla/5.0","-o",f,"https://"+u])
        rows.append((term,id,f))
    print(term,[s[0] for s in seen])
s=200; W=12; sheet=Image.new("RGB",(W*s,((len(rows)+W-1)//W)*128),"black"); d=ImageDraw.Draw(sheet)
for k,(term,id,f) in enumerate(rows):
    try: im=Image.open(f).convert("RGB").resize((s,113))
    except Exception: continue
    x,y=(k%W)*s,(k//W)*128; sheet.paste(im,(x,y)); d.text((x+2,y+114),f"{term[:12]} {id}",fill="yellow")
sheet.save("clips.jpg",quality=80); json.dump(rows,open("clips.json","w"))
