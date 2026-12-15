"""Two editable transparent vector motion studies with deterministic timing."""
import argparse, math
from pathlib import Path
from math import pi, sin, cos, tau
from PIL import Image, ImageDraw, ImageFilter, ImageColor

def ease(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)

def polar(center,r,t):
    return (center[0]+r*cos(t),center[1]+r*sin(t))

def tint(c,k):
    return tuple(round(a+(255-a)*k) for a in c)

class Shapes:
    def __init__(self,n):
        self.n=n
        self.s=n/1000
        self.image=Image.new('RGBA',(n,n))
        self.p=ImageDraw.Draw(self.image)
    def poly(self,pts,c):
        self.p.polygon([((x+500)*self.s,(y+500)*self.s) for x,y in pts],fill=c)
    def oval(self,pt,r,c):
        x,y=[(u+500)*self.s for u in pt];r*=self.s
        if r>.3:self.p.ellipse((x-r,y-r,x+r,y+r),fill=c)
    def line(self,pts,w,c):
        self.p.line([((x+500)*self.s,(y+500)*self.s) for x,y in pts],fill=c,
                    width=max(1,round(w*self.s)),joint='curve')
    def arc(self,r,a,b,w,c):
        n=max(3,round(abs(a-b)*r/4))
        self.line([polar((0,0),r,a+(b-a)*j/n) for j in range(n+1)],w,c)
    def sparkle(self,pt,r,c):
        if r<.45:return
        self.poly([polar(pt,r*(.255 if j%2 else (1 if j%4==2 else .68)),j*tau/8) for j in range(8)],c)

def scanner(canvas,u,colors):
    cyan,blue,white=colors
    a=u*tau
    canvas.arc(334,0,tau,48,blue+(51,))
    canvas.arc(314,0,tau,2,cyan+(208,))
    canvas.arc(264,0,tau,1.6,cyan+(144,))
    for i in range(120):
        t=tau*i/120
        power=(.5+.5*cos(t-a))**16
        size=(16 if i%5==0 else 6)+10*power
        canvas.line([polar((0,0),356-size,t),polar((0,0),356,t)],4 if i%5==0 else 2,
                    tint(cyan,.8*power)+(round(113+142*power),))
    for j in range(3):
        t=tau*j/3-a
        canvas.arc(382,t+.18,t+1.34,9,blue)
        canvas.arc(382,t+.18,t+.55,9,cyan)
        canvas.arc(382,t+1.44,t+1.93,2,cyan)
        canvas.oval(polar((0,0),382,t+1.93),5,white)
        for k in range(4):
            x=t+.18+k*.055
            canvas.line([polar((0,0),396,x),polar((0,0),409,x+.017)],6,white)
    for j in range(4):
        t=tau*j/4
        canvas.arc(283,t-.29,t+.29,4,cyan)
        canvas.poly([polar((0,0),r,t+offset) for r,offset in [(270,0),(296,-.043),(296,.043)]],white)
        for k in range(3):
            x=t+.16*sin(a)+.75
            canvas.arc(299-6*k,x-.19+k*.037,x+.19-k*.037,3,blue)
    for j in range(50):
        t=a-(50-j)*.022
        canvas.arc(366,t,t+.024,3+6*j/50,cyan+(int(255*(j/50)**1.3),))
    canvas.oval(polar((0,0),366,a),10,white)
    for j in range(16):
        t=tau*j/16+a
        canvas.oval(polar((0,0),429+6*sin(t*3-a),t),2.6,cyan)
    # Keep the glow's RGB saturated even where alpha is very low.
    mask=canvas.image.getchannel("A")
    light=Image.new("RGBA",canvas.image.size,cyan)
    light.putalpha(mask.filter(ImageFilter.GaussianBlur(9*canvas.s)).point(lambda x:x*.89))
    return Image.alpha_composite(light,canvas.image)

def flower(c,pt,scale,angle,color,gold):
    if scale<.018:return
    for j in range(3):
        n=9-j*2
        radius=scale*(1-j*.228)
        for k in range(n):
            a=tau*(k/n+j*.11)+angle
            tip=polar(pt,radius,a)
            points=[]
            for i in range(28):
                t=tau*i/28
                length=radius*(.51+.48*cos(t)-.055*cos(t*2))
                w=radius*(.38+.039*j)*sin(t)*(.94+.24*cos(t))
                points.append(polar(polar(pt,length,a),w,a+pi/2))
            c.poly(points,tint(color,.13+j*.215+.08*cos(a+2.14)))
            c.line([polar(pt,radius*.46,a),polar(pt,radius*.746,a+.04)],1.5,tint(color,.7))
    c.oval(pt,scale*.224,gold)
    for i in range(7):
        c.oval(polar(pt,scale*.153,tau*i/7),scale*.037,(255,246,181))

def bloom(c,u,colors):
    rose,green,gold=colors
    hold=ease(u/.43)*(1-ease((u-.77)/.23))
    if hold<.001:return c.image
    for j in (-1,1):
        a=pi/2
        c.arc(342,a,a+j*pi*hold,5,gold)
        c.arc(327,a,a+j*pi*hold**1.35,2,tint(gold,.36))
        for i in range(17):
            v=(i+.5)/17
            h=ease((hold-v+.034)*7)
            if h<.005:continue
            t=a+j*pi*v
            base=polar((0,0),342,t)
            rot=t+j*(.76 if i%2==0 else 2.39)+.08*sin(u*tau+i*.62)
            length=(78+14*cos(i*1.67))*h
            p=polar(base,length,rot)
            for side in (-1,1):
                points=[base,p]+[polar(polar(base,length*f/16,rot),side*length*.22*sin(pi*f/16)**.88,rot+pi/2) for f in range(15,0,-1)]
                c.poly(points,tint(green,.05*(i%3)+(.26 if side==1 else 0)))
            c.line([base,polar(base,length*.85,rot)],1.7,tint(gold,.4))
            berry=polar(base,30*h,t-.42*j)
            c.line([base,berry],2,gold)
            c.oval(berry,6*h,gold)
            c.oval((berry[0]-h,berry[1]-2*h),2*h,(255,253,207))
        for i in range(4):
            t=a+j*(.22+i*.802)
            v=(t-a)/pi*j
            scale=ease((hold-v+.085)*5)
            flower(c,polar((0,0),343,t),scale*(57-5*i),j*.6*scale+u*.17,
                   rose if i%2==0 else tint(rose,.46),gold)
    flower(c,(0,344),74*ease(hold*3),-.5*hold,rose,gold)
    flower(c,(0,-339),50*ease((hold-.86)*7),.37*hold,tint(rose,.23),gold)
    for i in range(15):
        t=tau*i/15+u*.06
        p=polar((0,0),428+12*sin(i),t)
        c.sparkle(p,21*ease((hold-.76)*5)*(.5+.5*cos(10.8*u+i*2.33))**2,tint(gold,.24))
    return c.image

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("style",choices=["scanner","bloom"])
    ap.add_argument("folder",type=Path)
    ap.add_argument("--size",type=int,default=1080)
    ap.add_argument("--seconds",type=float,default=3)
    ap.add_argument("--fps",type=int,default=30)
    ap.add_argument("--aa",type=int,default=2)
    ap.add_argument("--palette",nargs=3,metavar=("PRIMARY","SECONDARY","ACCENT"))
    a=ap.parse_args()
    n=round(a.seconds*a.fps)
    if min(a.size,a.aa,a.fps)<1 or n<3:ap.error("Invalid dimensions or duration")
    a.folder.mkdir(parents=True,exist_ok=True)
    if any(a.folder.glob("*.png")):ap.error("Use a new folder for each render")
    palette=a.palette or (["34E8FF","2766FF","E6FFFF"] if a.style=="scanner" else ["EF5076","127566","E8A231"])
    colors=[ImageColor.getrgb('#'+s.lstrip('#')) for s in palette]
    if any(len(c)!=3 for c in colors):ap.error("Use RGB hex colors")
    for i in range(n):
        c=Shapes(a.size*a.aa)
        frame=scanner(c,i/n,colors) if a.style=="scanner" else bloom(c,i/(n-1),colors)
        frame.resize((a.size,a.size),Image.Resampling.LANCZOS).save(a.folder/f"{i+1:06}.png",compress_level=2)
if __name__=="__main__":
    main()

