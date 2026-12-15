"""Blender-native modular V5 hairstyles and headwear."""
from math import sin,cos,pi,tau,sqrt
from random import Random

import bpy
from mathutils import Vector

from identity_v5 import HAIR


def signed_power(v,p):
    return abs(v)**p*(-1 if v<0 else 1)


def mesh(name,parent,vertices,faces,material,smooth=True):
    data=bpy.data.meshes.new(name)
    data.from_pydata(vertices,[],faces)
    data.update()
    ob=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(ob)
    ob.parent=parent
    data.materials.append(material)
    for poly in data.polygons:
        poly.use_smooth=smooth
    return ob


def socket(parent,name):
    ob=bpy.data.objects.new(name,None)
    bpy.context.collection.objects.link(ob)
    ob.parent=parent
    ob.empty_display_size=.12
    return ob


def rings(name,parent,ring_points,material,close=True,smooth=True,cap_back=False):
    width=len(ring_points[0])
    faces=[(i*width+j,(i+1)*width+j,(i+1)*width+(j+1)%width,i*width+(j+1)%width)
           for i in range(len(ring_points)-1) for j in range(width)]
    if close:
        faces.extend([tuple(reversed(range(width))),tuple(range((len(ring_points)-1)*width,len(ring_points)*width))])
    elif cap_back:
        faces.append(tuple(range((len(ring_points)-1)*width,len(ring_points)*width)))
    return mesh(name,parent,[v for ring in ring_points for v in ring],faces,material,smooth)


def cap(parent,material,profile,fringe=.57,side=.07,back=-.13,rise=1.14,width=1.04,part=0):
    """Continuous scalp mesh with an explicit front, side and nape hairline."""
    corner=profile["cornerRadius"]
    vertical=.41+corner*1.25
    horizontal=.33+corner*.85
    slope,bulge={"soft_square":(0,0),"soft_heart":(.15,.055),"round_cheeks":(0,.11),
                 "strong_jaw":(-.13,.03),"long_oval":(.01,-.045)}[profile["headShape"]]
    cheek=profile["cheekFullness"]
    forehead=profile["foreheadHeight"]-.40
    grid=[]
    for row in range(16):
        t=(row+.015)/15.015
        ring=[]
        for j in range(64):
            a=j*tau/64
            front=max(0,-sin(a))
            rear=max(0,sin(a))
            edge=side+(fringe-side)*front**2.3+(back-side)*rear**2.1
            edge+=part*cos(a)*front**3
            th=t*(pi/2-.82*edge)
            z=signed_power(cos(th),vertical)
            cross=sin(th)**vertical
            dx=1+slope*z+(bulge+.16*(cheek-.75))*(1-abs(z))+forehead*max(0,z)
            ring.append(((width+.035)*dx*cross*signed_power(cos(a),horizontal),
                         (width+.036)*cross*signed_power(sin(a),horizontal),rise*z+.022))
        grid.append(ring)
    return rings("Continuous scalp shell",parent,grid,material)


def cat(a,b,c,d,t):
    return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)


def lock(parent,material,points,aspect=.67,facets=12,points_per_segment=5):
    """A tapered sweep with oval cross-section and smooth flow."""
    knots=[Vector(point) for point in points]
    samples=[]
    for i in range(len(knots)-1):
        a,b,c,d=knots[max(0,i-1)],knots[i],knots[i+1],knots[min(i+2,len(knots)-1)]
        for j in range(points_per_segment):
            samples.append(cat(a,b,c,d,j/points_per_segment))
    samples.append(knots[-1])
    grid=[]
    for i,s in enumerate(samples):
        p=Vector(s[:3])
        path=Vector(samples[min(i+1,len(samples)-1)][:3])-Vector(samples[max(0,i-1)][:3])
        axis=path.normalized()
        right=axis.cross(Vector((0,1,0)))
        if right.length<.07:
            right=axis.cross(Vector((0,0,1)))
        right.normalize()
        up=right.cross(axis).normalized()
        radius=max(.008,s[3])
        grid.append([tuple(p+radius*(right*cos(j*tau/facets)+up*aspect*sin(j*tau/facets))) for j in range(facets)])
    return rings("Sculpted tapered lock",parent,grid,material,smooth=facets>5)


def folds(parent,material,outline,sections):
    grid=[]
    for y,rx,rz,center in sections:
        grid.append([(rx*signed_power(cos(j*tau/56),outline),y-.035*sin(j*tau/56),
                       center+rz*sin(j*tau/56)) for j in range(56)])
    return rings("Continuous scarf fabric",parent,grid,material,close=False,cap_back=True)


def build_hair(style,head,dimensions,material,highlight=None,*,seed=0,volume=1.0,hairline="round",profile=None):
    """Attach a reusable hair asset to a head-local socket. The head faces -Y."""
    if style not in HAIR["male"]+HAIR["female"]:
        raise ValueError(f"unknown hair style {style}")
    root=socket(head,"Hair socket | "+style)
    root.scale=(dimensions[0]/2,dimensions[1]/2,dimensions[2]/2*volume)
    root["hairstyle_id"]=style
    hi=highlight or material
    rng=Random(seed)
    profile=profile or {"cornerRadius":.15,"headShape":"soft_square","cheekFullness":.78,"foreheadHeight":.39}
    part={"round":0,"soft_side":.10,"widow":-.075,"center":0,"straight":0,"receding":.10}[hairline]

    def shell(fringe=.57,side=.07,back=-.13,rise=1.14,width=1.04,offset=0):
        return cap(root,material,profile,fringe,side,back,rise,width,part+offset)
    def sweep(seq,shade=0,ratio=.67,facets=12,quality=5):
        return lock(root,hi if shade else material,seq,ratio,facets,quality)
    def side_fall(length,wave=0,bangs=False,fringe_side=0):
        for side in (-1,1):
            for i in range(4):
                x=side*(.22+i*.20)
                end_x=side*(.52+i*.13)
                sweep([(x*.54,.49,.97,.12),(x,.46,1.05,.245),
                       (end_x+.07*side,.54-.23*i,.24,.27),
                       (end_x-wave*side,.62-.24*i,-.39,.30),
                       (end_x+wave*side,.56-.24*i,length+.092*i,.115)],i==1,.54)
            if bangs:
                sweep([(side*.18,-.17,1.03,.12),(side*.41,-.68,.95,.33),
                       (side*.83,-.91,.68,.32),(side*.94,-.68,.22,.09)],side==fringe_side,.58)
        for i in range(5):
            x=(i-2)*.32
            sweep([(x*.65,.46,1.06,.12),(x,.77,.57,.29),(x+.17*wave,.96,-.16,.33),
                   (x-.26*wave,.94,length,.245)],i%3==1,.77)

    if style=="rounded_afro":
        shell(.69,.32,-.10,1.25,1.01)
        # Offset compact rows around the crown. Keep the front above the brows.
        for row,(count,r,z,size) in enumerate(((17,1.005,.38,.257),(16,.98,.79,.294),
                                               (13,.79,1.10,.32),(8,.48,1.34,.30),(3,.16,1.41,.287))):
            for i in range(count):
                a=tau*(i+.47*(row%2))/count
                x,y=cos(a),sin(a)
                lift=max(0,-y)**1.65*(.37 if row==0 else .17 if row==1 else 0)
                if row==0 and y<-.68:
                    continue
                radius=size*rng.uniform(.90,1.1)
                cz=z+lift+rng.uniform(-.055,.053)
                verts=[]
                faces=[]
                n=18
                for k in range(13):
                    b=pi*(.003+.994*k/12)
                    for col in range(n):
                        c=tau*col/n
                        wave=1+.047*sin(3*c+2*b+a)*sin(b)
                        v=radius*sin(b)*wave
                        verts.append((r*x+v*cos(c),r*y*1.06+v*sin(c),cz-radius*1.13*cos(b)))
                        if k:
                            j=(col+1)%n
                            faces.append(((k-1)*n+col,(k-1)*n+j,k*n+j,k*n+col))
                faces.extend([tuple(reversed(range(n))),tuple(range(12*n,13*n))])
                mesh("Coil",root,verts,faces,hi if (i+row)%5==2 else material)
        return root
    if style=="bald":
        return root
    if style in {"hijab_wrap","hijab_shawl","hijab_hood"}:
        # Front edge surrounds the decal. The back and nape carry the volume.
        end={"hijab_wrap":-.79,"hijab_shawl":-1.55,"hijab_hood":-1.04}[style]
        folds(root,material,.76,[(-1.035,.72,.75,-.025),(-1.07,.81,.84,-.025),
            (-.95,1.10,1.09,-.04),(-.55,1.16,1.17,-.045),(0,1.17,1.24,.02),
            (.61,1.13,1.18,.04),(.91,1.09,1.16,.012),(1.068,.99,1.07,-.025),
            (1.14,.69,.78,-.035),(1.19,.32,.44,-.065),(1.207,.035,.055,-.105)])
        for i in range(3):
            sweep([(-.85,-.53,-.38-i*.07,.092),(-.57,-.82,-.78-i*.15,.18),
                   (.16,-.59,-.95-i*.10,.21),(.88,-.19,end-.09*i,.055)],i==0,.46)
        if style=="hijab_shawl":
            sweep([(.74,.12,-.65,.18),(.88,-.15,-1.13,.33),(.67,-.55,-1.86,.42),(.22,-.65,-2.44,.13)],0,.43)
        elif style=="hijab_hood":
            sweep([(-.97,.13,-.49,.17),(-1.06,.14,-1.02,.34),(-.78,.33,-1.53,.28),(-.34,.47,-1.64,.10)],1,.59)
        return root

    if style=="elderly_side_hair":
        for side in (-1,1):
            for i in range(4):
                sweep([(side*.69,.69-i*.15,.43+i*.07,.098),
                       (side*.93,.56-i*.20,.26+i*.04,.22),
                       (side*1.04,.43-i*.20,.01,.205),
                       (side*.97,.44-i*.23,-.26,.04)],i%2,.66)
        return root
    if style=="buzz_cut":
        shell(.39,.07,-.16,1.065,1.032)
        return root
    if style=="classic_comb_over":
        shell(.62,.09,-.10,1.105,1.050)
        for j in range(5):
            depth=-.88+j*.245
            sweep([(-.82,depth,.72+.052*j,.075),(-.42,depth-.072,1.08+.05*j,.205),
                   (.16,depth+.075,1.20+.019*j,.226),(.69,depth+.205,.94+.09*j,.196),
                   (.94,depth+.31,.63+.10*j,.023)],j==1,.48)
        return root
    if style in {"classic_side_part","slicked_back","undercut","short_layered","receding_hairline","side_swept_bangs","pixie"}:
        spec={
            "classic_side_part":(.68,.03,-.12,1.15,-.62,.48,.63,.90,6),
            "slicked_back":(.69,.16,-.10,1.16,.06,1.05,.47,.50,7),
            "undercut":(.69,.57,.42,1.17,.19,.97,.36,.45,6),
            "short_layered":(.54,.01,-.22,1.18,-.30,.81,.67,.58,8),
            "receding_hairline":(.89,.25,-.12,1.11,.48,.85,.29,.43,5),
            "side_swept_bangs":(.51,-.07,-.27,1.18,-.57,.54,.21,1.20,7),
            "pixie":(.58,.32,.13,1.18,-.54,.72,.46,.81,5)
        }
        front,side,back,rise,lean,length,depth,swoop,n=spec[style]
        if style=="undercut":
            shell(.61,.03,-.10,1.06,1.020)
        shell(front,side,back,rise,1.055)
        for i in range(n):
            a=i/(n-1)
            x=(-.77+1.54*a)
            if style in {"slicked_back","undercut","receding_hairline"}:
                path=[(x,-.96,front+.12*abs(x),.095),(x*.93,-.57,1.20+.08*cos(x*pi),.225),
                      (x*.93+lean,.16,1.31-.08*abs(x),.243),(x*.90+.10*lean,length,.57+.16*abs(x),.034)]
            else:
                path=[(x*.65,.62,.85,.085),(x*.84+.16,-depth*.53,rise+.06-.13*abs(x),.245),
                      (x*.84+lean*.47,-.91,rise-.14-.08*a,.265),
                      (x*.72+lean*.47,-1.025,.66-swoop*.28*(1-a),.031)]
            if style=="classic_side_part":
                px,py,pz,pr=path[-1]
                path[-1]=(px-.07 if i==0 else px,py,pz+(.06 if i==0 else .19),pr)
                px,py,pz,pr=path[-2]
                path[-2]=(px,py,pz+.035,pr*.90)
            sweep(path,i%4==0,.62 if style!="short_layered" else .84)
        return root
    if style in {"swept_quiff","pompadour"}:
        tall=style=="swept_quiff"
        shell(.75,.07,-.14,1.28 if tall else 1.31,1.065)
        sweep([(0,.64,1.05,.26),(0,.06,1.23,.56),(.12,-.63,1.30,.53),(.12,-.83,1.48,.16)],0,.75)
        for i in range(7):
            x=(i-3)*.237
            lift=1-abs(i-2.9)*.13
            sweep([(x,.82,.68,.048),(x*.89,.18,1.14,.236),(x*.87,-.76,1.32+.37*lift,.287),
                   (x*.72+(.25 if tall else -.18),-.50 if tall else .11,1.66+.19*lift,.16),
                   (x*.71+.18,.43,1.25+.10*lift,.035)],i%3==0,.68)
        return root
    if style=="flat_top":
        shell(.76,.39,.24,1.02,1.015)
        grid=[]
        for z,rx,ry in ((.67,.91,.88),(.81,.99,.95),(1.36,.99,.96),(1.43,.93,.89)):
            grid.append([(rx*signed_power(cos(j*tau/48),.46),ry*signed_power(sin(j*tau/48),.46),z) for j in range(48)])
        rings("Rounded squared flat top",root,grid,hi)
        return root
    if style in {"messy_short","blocky_spiky","textured_crop"}:
        shell(.55,.08,-.16,1.12)
        n={"messy_short":13,"blocky_spiky":10,"textured_crop":17}[style]
        for i in range(n):
            a=i*2.39996
            r=.30+.57*sqrt(i/n)
            x,y=r*cos(a),r*sin(a)
            lift=(.43 if style=="blocky_spiky" else .21 if style=="messy_short" else .09)*(1+rng.random())
            front=min(y,-.19)
            sweep([(x*.6,y*.72,1.01,.12),(x,y,1.06,.29),
                   (x*1.12+(.10 if style=="blocky_spiky" else -.10),front-.13 if style!="messy_short" else y*1.14,1.06+lift,.20),
                   (x*1.23,front-.29 if style!="messy_short" else y*1.42,1.10+lift if style=="blocky_spiky" else .79+lift*.46,.018)],
                  i%5==0,.75,5 if style=="blocky_spiky" else 12)
        return root
    if style in {"curly_top","curly_hair","fluffy_rounded","short_dreadlocks"}:
        long=style=="curly_hair"
        dreads=style=="short_dreadlocks"
        fluffy=style=="fluffy_rounded"
        shell(.62,.10,-.19,1.15,1.055)
        count=14 if (dreads or fluffy) else 25
        for i in range(count):
            a=i*2.39996
            r=.20+.72*sqrt(i/count)
            x,y=r*cos(a),r*sin(a)
            z=1.08-.18*r
            if dreads:
                tip=.17+.15*rng.random()
                sweep([(x*.54,y*.54,z+.07,.10),(x*.81,y*.86,z+.21,.175),
                       (x*1.17,y*1.21,z+.047,.188),(x*1.27,y*1.27,tip,.145),
                       (x*1.22,y*1.27,tip-.095,.060)],i%4==0,.88)
            elif fluffy:
                sweep([(x*.46,y*.51,z+.07,.13),(x*.79,y*.75,z+.20,.335),
                       (x*1.07,y*1.00,z+.11,.359),(x*1.23,y*1.18,z-.28,.09)],i%5==0,.79)
            else:
                points=[]
                curl=.175+.058*rng.random()
                z+=.085+.19*(1-r)+.10*rng.random()
                for j in range(14):
                    t=j/13
                    phase=t*tau*1.15+a
                    points.append((x+curl*cos(phase),y+curl*sin(phase),
                                   z+.095*sin(pi*t)+.18*t,max(.035,.164*sin(pi*(.16+.82*t)))))
                sweep(points,i%5==0,.84,10,3)
            if long and i>=12:
                side=-1 if x<0 else 1
                out_x=side*(.92+.17*abs(x))
                sweep([(x*.84,.48+y*.35,.81,.11),(out_x*.96,.43+y*.33,.44,.24),
                       (out_x,.26+y*.25,-.30,.24),(out_x*.99,.31+y*.24,-1.01,.22),
                       (out_x*1.06,.24+y*.22,-1.54,.085)],i%4==0,.74)
        return root
    if style=="wavy_fringe":
        shell(.53,.02,-.17,1.18,1.06,.15)
        for i in range(6):
            x=-.76+i*.27
            sweep([(x*.70,.56,.91,.084),(x*.90,-.13,1.17+.075*sin(i),.25),
                   (x+.13,-.82,1.07-.037*i,.31),(x+.02,-1.03,.68-.059*i,.23),
                   (x-.13,-.94,.81-.065*i,.040)],i%3==1,.62)
        return root
    if style in {"curtain","straight_bangs"}:
        shell(.60,.08,-.20,1.13)
        if style=="straight_bangs":
            side_fall(-1.31)
            for i in range(8):
                x=(i-3.5)*.21
                sweep([(x*.70,.10,1.13,.10),(x*.87,-.54,1.03,.23),
                       (x,-.98,.68,.206),(x,-1.07,.39+.04*abs(i-3.5),.10)],i==2,.62)
        else:
            for side in (-1,1):
                for i in range(4):
                    x=side*(.19+.21*i)
                    sweep([(x*.58,.61,.85,.083),(x*.51,.01,1.18+.045*i,.263),
                           (x*.96,-.71,1.02-.05*i,.284),(x*1.14,-1.06,.52-.075*i,.217),
                           (x*1.32,-.88,.34-.095*i,.038)],i==1,.66)
        return root
    if style in {"long_straight","long_wavy","short_bob","shoulder_length","elderly_gray"}:
        spec={"long_straight":(-2.26,.01,0),"long_wavy":(-2.13,.31,1),"short_bob":(-.77,-.14,1),
              "shoulder_length":(-1.49,.15,1),"elderly_gray":(-1.05,.18,1)}
        length,wave,bangs=spec[style]
        shell(.61,-.07,-.20,1.13)
        side_fall(length,wave,bangs,1)
        return root
    if style in {"ponytail","twin_ponytails","braided","double_buns","high_bun","low_bun"}:
        shell(.66,.15,-.12,1.12)
        for i in range(6):
            x=(i-2.5)*.27
            sweep([(x,-.83,.77,.062),(x*.96,-.50,1.13,.211),
                   (x*.81,.26,1.14,.211),(x*.41,.84,.79,.042)],i%3==0,.60)
        if style in {"double_buns","high_bun","low_bun"}:
            centers={"double_buns":[(-.78,.31,1.22),(.78,.31,1.22)],
                     "high_bun":[(0,.42,1.43)],"low_bun":[(0,.94,.27)]}[style]
            for x,y,z in centers:
                for j in range(3):
                    sweep([(x+(.25-j*.09)*cos(i*tau/10), y+(.31+j*.05)*sin(i*tau/10), z+j*.125+.07*cos(i*tau/10), .215-j*.023)
                           for i in range(12)],j==1,.87,12,3)
        elif style=="braided":
            for side in (-1,1):
                for strand in range(3):
                    sweep([(side*(.84+.15*cos(t*tau*3+strand*tau/3)),.37+.14*sin(t*tau*3+strand*tau/3),
                            .54-2.33*t,.176-.071*t) for t in (j/24 for j in range(25))],strand==1,.82,10,2)
        else:
            anchors=[(-.77,.56,.65),(.77,.56,.65)] if style=="twin_ponytails" else [(0,.95,.66)]
            for x,y,z in anchors:
                for i in range(5):
                    split=(i-2)*.14
                    sweep([(x,y,z,.11),(x+split,y+.33,z-.17,.246),
                           (x+split*1.5,y+.63,z-.83,.27),
                           (x+split*.79,y+.47,z-1.72,.055)],i==1,.68)
        return root
    raise AssertionError(style)
