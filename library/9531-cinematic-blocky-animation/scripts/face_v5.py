"""Original flat RGBA facial graphics. Blender/Three.js share the baked assets."""
import argparse
import json
from math import cos,sin,tau,pi
from pathlib import Path

from PIL import Image, ImageDraw, ImageChops

from identity_v5 import FEATURES,POSES,identity,check_identity,sample,bounded

INK="#362431"
IVORY="#fff7eb"
IRIS="#86533e"
PINK="#ef9b94"
TONGUE="#ef777b"
TEAR="#73daf3"


def power(x,n):
    return (abs(x)**n) * (-1 if x<0 else 1)


def shape(cx,cy,rx,ry,exponent=2,tilt=0,skew=0,wave=0,curve=0):
    angle=tilt*pi/180
    for i in range(96):
        t=i*tau/96
        x=rx*power(cos(t),2/exponent)
        relative=x/max(.0001,rx)
        y=ry*power(sin(t),2/exponent)+skew*relative+wave*sin(relative*tau)+curve*(1-relative**2)
        yield (cx+x*cos(angle)-y*sin(angle),cy+x*sin(angle)+y*cos(angle))


def funky_face(dna):
    """Derive story artwork from an identity without changing its stored proportions."""
    styled = dna.copy()
    styled["eyeWidth"] = bounded(dna["eyeWidth"] * 1.22, .195, .235)
    styled["eyeHeight"] = bounded(dna["eyeHeight"] * 1.23, .175, .225)
    styled["eyeSpacing"] = max(dna["eyeSpacing"], styled["eyeWidth"] * 1.36)
    styled["eyebrowSpacing"] = bounded(dna["eyebrowSpacing"] + styled["eyeSpacing"] - dna["eyeSpacing"], .24, .38)
    styled["eyeShape"] = {"black_dot": "round_small_pupil", "small_oval": "large_oval"}.get(dna["eyeShape"], dna["eyeShape"])
    styled["eyeTilt"] = bounded(dna["eyeTilt"] * 1.45, -13, 13)
    styled["eyeHighlightStyle"] = "star" if dna["eyeHighlightStyle"] == "star" else "double"
    styled["eyebrowShape"] = {"minimal": "short_rounded", "thin_straight": "thick_straight"}.get(dna["eyebrowShape"], dna["eyebrowShape"])
    styled["eyebrowThickness"] = bounded(dna["eyebrowThickness"] * 1.6, .026, .029)
    styled["eyebrowLength"] = bounded(dna["eyebrowLength"] * 1.13, .166, .21)
    styled["mouthWidth"] = bounded(dna["mouthWidth"] * 1.16, .24, .33)
    return styled


def draw_face(size,dna,pose,*,look="authored"):
    if look == "funky":
        dna = funky_face(dna)
    elif look != "authored":
        raise ValueError(f"unknown face look: {look}")
    work=size*2
    image=Image.new("RGBA",(work,work))
    canvas=ImageDraw.Draw(image)
    def pixels(points):
        return [(round(x*work),round(y*work)) for x,y in points]
    def polygon(points,color,outline=None,width=.008,layer=None):
        xy=pixels(points)
        d=canvas if layer is None else ImageDraw.Draw(layer)
        d.polygon(xy,fill=color)
        if outline:
            d.line(xy+[xy[0]],fill=outline,width=max(1,round(width*work)),joint="curve")
    def oval(x,y,rx,ry,color,layer=None):
        d=canvas if layer is None else ImageDraw.Draw(layer)
        d.ellipse((round((x-rx)*work),round((y-ry)*work),round((x+rx)*work),round((y+ry)*work)),fill=color)
    def line(points,width,color=INK,round_ends=True):
        coords=list(points)
        canvas.line(pixels(coords),fill=color,width=max(1,round(width*work)),joint="curve")
        if round_ends:
            for x,y in (coords[0],coords[-1]):
                oval(x,y,width/2,width/2,color)
    def clipped_effect(name):
        power=pose["fx"].get(name,0.0)
        if dna["cheekDetails"]==name:
            power=max(power,.88)
        return power
    def marks(name,fn):
        opacity=bounded(clipped_effect(name),0,1)
        if opacity<=0:
            return
        layer=Image.new("RGBA",(work,work))
        fn(layer)
        if opacity<.999:
            layer.putalpha(layer.getchannel("A").point(lambda v:round(v*opacity)))
        image.alpha_composite(layer)

    active=pose["active"]
    eye_entries=[]
    for p,weight in active:
        name=dna["eyeShape"] if p["eye"]=="identity" else p["eye"]
        eye_entries.append((FEATURES["eyes"][name],weight))
    dominant=max(eye_entries,key=lambda item:item[1])[0]
    eye_params=[sum(e[i]*w for e,w in eye_entries) for i in range(4)]
    for i,side in enumerate((-1,1)):
        ew,eh,profile,pupil_bias=eye_params
        x=.5+side*dna["eyeSpacing"]/2
        y=dna["eyePositionY"]
        rx=.5*dna["eyeWidth"]*ew
        eye_mode=dominant[-1]
        openness=pose["eye"][i]
        if eye_mode in {"happy","wink","asym","droop"}:
            if eye_mode=="happy":
                openness=min(openness,.27)
            elif eye_mode=="wink" and side==-1:
                openness=min(openness,.10)
            elif eye_mode=="asym" and side==-1:
                openness*=.80
            elif eye_mode=="droop":
                y+=.009
        ry=.5*dna["eyeHeight"]*eh*max(.025,openness)
        if look == "funky" and eye_mode == "white" and openness > 1.15:
            ry=min(ry, max(.085, dna["mouthPositionY"]-y-.081))
        tilt=dna["eyeTilt"]*side
        if pose["blink"][i]>.88 or openness<.29:
            # Signed openness carries a happy or sad arc through the transition.
            arch=(.026 if openness>-.30 else -.048)*(1-.87*pose["blink"][i])
            points=[(x+rx*u,y+arch*(1-u*u)+u*tilt*.0005) for u in (j/16-1 for j in range(33))]
            line(points,dna["eyeOutlineThickness"]*1.55)
        else:
            mode="solid" if eye_mode=="solid" and look!="funky" else "white"
            geometry=list(shape(x,y,rx,ry,profile,tilt,curve=ry*.22 if eye_mode=="droop" else 0))
            polygon(geometry,INK if mode=="solid" else IVORY,INK,dna["eyeOutlineThickness"])
            if mode=="white":
                mask=Image.new("L",(work,work))
                ImageDraw.Draw(mask).polygon(pixels(geometry),fill=255)
                inset=Image.new("RGBA",(work,work))
                pupil=.89*pupil_bias*pose["pupil"]
                rad=max(.009,rx*dna["irisSize"]*pupil)
                py_factor={"round":1,"oval":1.18,"vertical":1.45,"diamond":1.16}[dna["pupilShape"]]
                gx,gy=pose["gaze"]
                px=x+gx*max(.023,rx-rad)*.95
                py=y+gy*max(.010,ry-rad*.6)*.87
                oval(px,py,rad*1.10,rad*py_factor*1.15,IRIS,inset)
                exponent=1.14 if dna["pupilShape"]=="diamond" else 2
                polygon(shape(px,py,rad*dna["pupilSize"],rad*dna["pupilSize"]*py_factor,exponent),INK,layer=inset)
                highlight=dna["eyeHighlightStyle"]
                if highlight!="none":
                    if look == "funky":
                        oval(px-rad*.31,py-rad*.32,rad*.28,rad*.22,"#fffefa",inset)
                    else:
                        oval(px-rad*.27,py-rad*.29,rad*.21,rad*.21,IVORY,inset)
                if eye_mode=="sparkle" or highlight=="double":
                    oval(px+rad*.29,py+rad*.19,rad*.13,rad*.13,"#eadacc" if look=="funky" else IVORY,inset)
                if highlight=="star":
                    cx,cy=px-rad*.24,py-rad*.24
                    polygon([(cx,cy-rad*.34),(cx+rad*.10,cy-rad*.11),(cx+rad*.34,cy),(cx+rad*.10,cy+rad*.10),
                             (cx,cy+rad*.34),(cx-rad*.10,cy+rad*.10),(cx-rad*.34,cy),(cx-rad*.10,cy-rad*.10)],IVORY,layer=inset)
                inset.putalpha(ImageChops.multiply(mask,inset.getchannel("A")))
                image.alpha_composite(inset)
                if eye_mode=="lid" or dna["eyelidShape"]=="hooded":
                    line([(x-rx*.94,y-ry*.44),(x,y-ry*.55),(x+rx*.94,y-ry*.43)],dna["eyeOutlineThickness"]*.94)
                elif dna["eyelidShape"]=="angular":
                    line([(x-rx*.88,y+ry*.71),(x-rx*1.05,y+ry*.30)],dna["eyeOutlineThickness"]*.83)
        # The brow shape, thickness and left/right pose are separately authored.
        thick,arch,length,taper=FEATURES["brows"][dna["eyebrowShape"]]
        ucenter=.5+side*dna["eyebrowSpacing"]/2
        vcenter=y-.122+pose["brow"][i]+(i*.013 if dna["eyebrowShape"]=="asymmetric" else 0)
        if look == "funky":
            # Reserve a sliver of skin between the brow and an open upper lid.
            vcenter=min(vcenter, y-ry-abs(sin(tilt*pi/180))*rx-.018)
        span=.5*dna["eyebrowLength"]*length*pose["brow_scale"][i]
        arc=(arch+dna["eyebrowCurvature"]+pose["arch"][i])*.72
        lean=sin(pose["angle"][i]*pi/180)*span
        top=[]
        bottom=[]
        for j in range(33):
            u=j/16-1
            weight=(taper+(1-taper)*(1-abs(u)**1.6))*dna["eyebrowThickness"]*thick*.58
            if dna["eyebrowShape"]=="bushy_elder":
                weight *= 1+.17*sin(j*2.8)
            ridge=(1-abs(u)) if dna["eyebrowShape"]=="angular" else (1-u*u)
            v=vcenter-arc*ridge+lean*u
            top.append((ucenter+u*span,v-weight))
            bottom.append((ucenter+u*span,v+weight))
        polygon(top+bottom[::-1],INK)

    if dna["noseStyle"]!="none":
        oval(.50,.548,.025 if dna["noseStyle"]=="button" else .013,.013,"#a4695d")
    if dna["facialHairStyle"] in {"beard","mustache"}:
        m=dna["mouthPositionY"]
        if dna["facialHairStyle"]=="beard":
            polygon(shape(.5,m+.049,.18,.115,3,curve=.029),"#644249")
        oval(.45,m-.072,.063,.025,"#59404a")
        oval(.55,m-.072,.063,.025,"#59404a")
    if dna["facialHairStyle"]=="stubble":
        for i in range(17):
            t=i/16
            oval(.345+.31*t,dna["mouthPositionY"]+.061+.055*sin(t*pi),.004,.004,"#925f59")

    mouth=[]
    for p,weight in active:
        name=dna["mouthShape"] if p["mouth"]=="identity" else p["mouth"]
        profile=FEATURES["mouths"][name]
        mouth.append((profile,weight,p))
    width,aperture,arc,skew,exponent,wave,teeth,lower,tongue=[
        sum(p[i]*w*(state["mouthOpening"] if i==1 else 1) for p,w,state in mouth) for i in range(9)
    ]
    mx,my=.5,dna["mouthPositionY"]
    rx=.5*dna["mouthWidth"]*width
    ry=.122*aperture*pose["mouth_opening"]
    curve=arc+dna["smileCurvature"]+pose["mouth_curvature"]+sum(p["mouthCurvature"]*w for p,w in active)
    path=list(shape(mx,my,rx,max(.012 if look=="funky" else .007,ry),exponent,skew=skew,wave=wave,curve=curve))
    polygon(path,INK)
    if ry>.028:
        mask=Image.new("L",(work,work))
        ImageDraw.Draw(mask).polygon(pixels(shape(mx,my,rx*.92,ry*.84,exponent,skew=skew,wave=wave,curve=curve)),fill=255)
        inside=Image.new("RGBA",(work,work))
        polygon(shape(mx,my+.011,rx*.9,ry*.91,exponent,skew=skew,wave=wave,curve=curve),"#681f3e",layer=inside)
        if tongue>.05:
            oval(mx+.012,my+ry*.74+curve*.51,rx*.64,ry*(.30+tongue*.23),TONGUE,inside)
            oval(mx+rx*.20,my+ry*.69+curve*.51,rx*.21,ry*.10,"#fb9795",inside)
        if teeth>.06:
            d=ImageDraw.Draw(inside)
            base_y=my-ry*.47+(curve*.42)
            pts=[(mx+rx*u,base_y+skew*u+curve*.61*(1-u*u)) for u in (j/8-1 for j in range(17))]
            roof=[(x,y-ry*(.42*teeth+.23)) for x,y in pts]
            d.polygon(pixels(pts+roof[::-1]),fill=IVORY)
        if lower>.06:
            oval(mx,my+ry*.88+curve*.63,rx*.83,ry*.32,IVORY,inside)
        inside.putalpha(ImageChops.multiply(mask,inside.getchannel("A")))
        image.alpha_composite(inside)

    for side in (-1,1):
        x=.5+side*.225
        marks("blush",lambda layer:oval(x,.556,.058,.019,PINK,layer))
        marks("freckles",lambda layer:[oval(x+j*.025,.545+.014*abs(j),.006,.005,"#a76354",layer) for j in (-1,0,1)])
        marks("dimples",lambda layer:oval(.5+side*(rx+.018),my+.014,.011,.007,"#c38170",layer))
        marks("eye_bags",lambda layer:oval(x-side*.041,.531,.049,.009,"#bf8e80",layer))
        marks("wrinkles",lambda layer:[oval(x+side*.014,.529+j*.019,.036-j*.006,.004,"#9b6966",layer) for j in range(2)])
        marks("watery",lambda layer:oval(x-side*.051,.510,.041,.011,TEAR,layer))
        def tear(layer):
            tx=x-side*.031
            polygon([(tx,.498),(tx-.021,.584),(tx-.010,.620),(tx+.013,.626),
                     (tx+.024,.595),(tx+.009,.540)],TEAR,layer=layer)
            oval(tx+.002,.590,.010,.022,"#ccf6ff",layer)
        marks("tears",tear)
    marks("sweat",lambda layer:polygon([(.817,.407),(.791,.470),(.811,.510),(.850,.490),(.848,.455)],TEAR,layer=layer))
    marks("stress",lambda layer:[polygon([(.19+i*.029,.355),(.194+i*.029,.370),(.202+i*.029,.396),(.209+i*.029,.383)],"#a26a72",layer=layer) for i in range(3)])
    marks("anger",lambda layer:polygon([(.782,.271),(.821,.257),(.833,.222),(.850,.259),(.886,.269),(.853,.288),(.836,.320),(.817,.287)],"#b84a61",layer=layer))
    marks("shock",lambda layer:polygon([(.815,.300),(.853,.228),(.883,.244),(.834,.309)],"#e9a538",layer=layer))
    marks("sparkle",lambda layer:polygon([(.829,.340),(.843,.299),(.864,.344),(.902,.357),(.863,.373),(.845,.405),(.830,.374),(.796,.360)],"#f2c856",layer=layer))
    marks("sleep",lambda layer:polygon([(.785,.301),(.872,.301),(.872,.314),(.817,.360),(.872,.360),(.872,.373),(.783,.373),(.783,.358),(.842,.314),(.785,.314)],"#6c668c",layer=layer))
    return image.resize((size,size),Image.Resampling.LANCZOS)


def save_atlas(path,dna,states,tile,*,look="authored"):
    padding=8
    pitch=tile+2*padding
    cols=min(5,len(states))
    rows=(len(states)+cols-1)//cols
    width,height=cols*pitch,rows*pitch
    atlas=Image.new("RGBA",(width,height))
    entries={}
    for i,state in enumerate(states):
        x,y=i%cols*pitch+padding,i//cols*pitch+padding
        pose=sample([(0,state,1)],0)
        atlas.paste(draw_face(tile,dna,pose,look=look),(x,y))
        entries[state]={"pixel_box":[x,y,x+tile,y+tile],
                        "uv_blender":[x/width,1-(y+tile)/height,(x+tile)/width,1-y/height],
                        "head_degrees":pose["head"]}
    path.parent.mkdir(parents=True,exist_ok=True)
    atlas.save(path)
    path.with_suffix(".json").write_text(json.dumps({"version":5,"identity":dna["id"],**({"look":look} if look!="authored" else {}),"atlas_px":[width,height],"tiles":entries},indent=2)+"\n",encoding="utf-8")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--identity",required=True)
    parser.add_argument("--states",nargs="+",choices=POSES)
    parser.add_argument("--tile",default=512,type=int,choices=(256,384,512,768,1024))
    parser.add_argument("--look", choices=("authored","funky"), default="authored")
    args=parser.parse_args()
    dna=identity(args.identity)
    errors=check_identity(dna)
    if errors:
        parser.error("; ".join(errors))
    states=args.states or list(POSES)
    if args.output.suffix.lower()!=".png" or args.output.exists() or args.output.with_suffix(".json").exists() or len(states)!=len(set(states)):
        parser.error("choose a new PNG path and unique expressions")
    save_atlas(args.output,dna,states,args.tile,look=args.look)


if __name__=="__main__":
    main()
