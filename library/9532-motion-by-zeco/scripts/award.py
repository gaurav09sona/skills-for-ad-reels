"""Original award motion study. Run in Blender background, see SKILL.md."""
import bpy, math, sys, argparse
from pathlib import Path
from math import sin,cos,pi,tau,radians
from mathutils import Vector
a=argparse.ArgumentParser()
a.add_argument("folder",type=Path)
a.add_argument("--size",type=int,default=1080)
a.add_argument("--fps",type=int,default=30)
a.add_argument("--seconds",type=float,default=3)
a.add_argument("--samples",type=int,default=6)
a.add_argument("--preview",action="store_true")
a.add_argument("--save",action="store_true")
args=a.parse_args(sys.argv[sys.argv.index('--')+1:])
folder=args.folder.resolve()
folder.mkdir(parents=True,exist_ok=True)
n=round(args.fps*args.seconds)
if min(args.fps,args.size,args.samples)<1 or n<3: a.error("Invalid render settings")
if any(folder.glob('*.png')) or (args.save and (folder/'award.blend').exists()):
    a.error("Use a new sequence folder")
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.render.engine='CYCLES'
S.cycles.samples=args.samples
S.cycles.use_denoising=True
S.cycles.max_bounces=3
S.render.film_transparent=True
S.render.use_persistent_data=True
S.render.use_motion_blur=True
S.render.motion_blur_shutter=.28
S.render.image_settings.file_format='PNG'
S.render.image_settings.color_mode='RGBA'
S.render.image_settings.color_depth='16'
S.render.resolution_x=S.render.resolution_y=args.size
S.render.resolution_percentage=100
S.render.fps=args.fps
S.frame_start=1;S.frame_end=n
S.view_settings.view_transform='Khronos PBR Neutral'
S.world=bpy.data.worlds.new("Softbox")
S.world.color=(.5,.50,.58)
def aim(o):
    o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
for loc,size,watts,tint in [((-3,-4,5),3,570,(1,.93,.8)),((4,-3,1),2.7,335,(.7,.87,1)),((1,3,3),2.2,680,(1,.85,.62)),((0,-4,-2),4,130,(1,.91,.86)),((-3,0,-2),2,175,(.55,.78,1))]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    o=bpy.context.object;o.data.energy=watts;o.data.size=size;o.data.color=tint
    aim(o)
bpy.ops.object.camera_add(location=(0,-10,0))
cam=S.camera=bpy.context.object;aim(cam)
cam.data.type='ORTHO';cam.data.ortho_scale=5.3
def mat(name,rgb,metal=.3,rough=.26,light=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    b=m.node_tree.nodes.get("Principled BSDF").inputs
    c=tuple((i/255)**2.2 for i in bytes.fromhex(rgb))+(1,)
    b["Base Color"].default_value=c
    b["Metallic"].default_value=metal;b["Roughness"].default_value=rough
    b["Coat Weight"].default_value=.3
    b["Emission Color"].default_value=c;b["Emission Strength"].default_value=light
    m.diffuse_color=c
    return m
gold=mat("Marigold","FFAC12",.69,.21)
sun=mat("Gold enamel","FFBC14",.43,.245)
rim=mat("Lemon edge","FFDA58",.59,.2)
bronze=mat("Burnished inset","C85303",.69,.29)
blue=mat("Blue ribbon","1755ED",.34,.25)
aqua=mat("Cyan piping","22EDFC",.45,.2)
berry=mat("Cerise","FC2560",.28)
ice=mat("Glint","FFF0A5",.3,.2,1.2)
def obj(name,vs,fs,mats,inds):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vs,[],fs);mesh.update()
    o=bpy.data.objects.new(name,mesh)
    S.collection.objects.link(o)
    for m in mats:mesh.materials.append(m)
    for p,i in zip(mesh.polygons,inds):p.material_index=i;p.use_smooth=True
    return o
def star(name,count,inner,rings,mats,fillet=.18):
    corners=[Vector((sin(pi*i/count),cos(pi*i/count)))*(1 if i%2==0 else inner) for i in range(2*count)]
    pts=[]
    for i,p in enumerate(corners):
        u=p.lerp(corners[i-1],fillet);v=p.lerp(corners[(i+1)%len(corners)],fillet)
        for j in range(10):
            t=j/9;pts.append(u*(1-t)**2+p*2*t*(1-t)+v*t*t)
    k=len(pts)
    vs=[(x*r,y,z*r) for r,y,_ in rings for x,z in pts]
    fs=[];ids=[]
    for j in range(len(rings)-1):
        for i in range(k):
            p=j*k+i;q=j*k+(i+1)%k
            fs.append((p,p+k,q+k,q));ids.append(rings[j][2])
    for j,direction in [(0,1),(len(rings)-1,-1)]:
        center=len(vs)
        vs.append((0,rings[j][1],0))
        for i in range(k):
            fs.append((center,j*k+i,j*k+(i+direction)%k))
            ids.append(rings[j][2])
    return obj(name,vs,fs,mats,ids)
hero=star("Golden star",5,.565,[(.82,.25,0),(.92,.22,0),(.98,.16,0),(1,.09,0),(1,-.09,0),(.98,-.175,1),(.948,-.225,1),(.92,-.241,1),(.884,-.244,1),(.86,-.232,2),(.84,-.21,2),(.828,-.208,2),(.8,-.24,3),(.764,-.273,3),(.70,-.295,3),(.58,-.316,3),(.44,-.327,3),(.31,-.331,3),(.23,-.332,3),(.12,-.332,3)],[gold,rim,bronze,sun])
def orbit(name,offset,rad,wide,colors):
    vs=[];fs=[];ids=[]
    for i in range(101):
        f=i/100
        ang=offset+f*3.93
        w=wide*(sin(pi*f)**.72+.002)
        for j,u in enumerate([-1,-.76,-.69,0,.69,.76,1]):
            r=rad-.28*f+.06*(1-u*u)
            vs.append((r*cos(ang),r*sin(ang),.58-f*1.09+w*u))
            if i and j:
                p=i*7+j
                fs.append((p-8,p-7,p,p-1));ids.append(1 if j in (1,6) else 0)
    o=obj(name,vs,fs,colors,ids)
    mod=o.modifiers.new("Satin thickness","SOLIDIFY");mod.thickness=.027
    mod=o.modifiers.new("Rolled edges","BEVEL");mod.width=.012;mod.segments=3
    return o
sashes=[orbit("Sapphire",0,1.93,.138,[blue,aqua]),orbit("Coral",pi,1.89,.09,[berry,rim])]
bits=[]
for i in range(16):
    c=[ice,aqua,berry,rim,ice,blue,berry,sun][i%8]
    if i%4==0:
        o=star("Twinkle",4,.32,[(.86,.08,0),(1,0,0),(.86,-.09,0),(.1,-.24,0)],[c],.092)
    else:
        bpy.ops.mesh.primitive_cube_add()
        o=bpy.context.object;o.name="Foil"
        o.data.materials.append(c)
        m=o.modifiers.new('Radius','BEVEL');m.width=.24;m.segments=4
    bits.append(o)
def ease(x):
    x=max(0,min(1,x));return x*x*(3-2*x)
def key(o):
    for k in ('location','rotation_euler','scale'):o.keyframe_insert(data_path=k,frame=frame)
for frame in range(1,n+1):
    t=(frame-1)/(n-1)
    intro=ease(t/.225);end=ease((t-.806)/.194)
    pulse=1+.116*math.exp(-((t-.217)/.054)**2)-.034*math.exp(-((t-.3)/.047)**2)
    s=1.51*intro*(1-end)*pulse
    hero.scale=(s,)*3
    hero.location.z=-.12-.51*(1-intro)+.068*sin(tau*(t-.16))-.21*end
    hero.rotation_euler=(.13*sin(tau*t),-.58*(1-intro)+.135*sin(tau*(t-.28))+.68*end, -2.64*(1-intro)+.37*cos(tau*(t-.12))+2.3*end)
    key(hero)
    for j,o in enumerate(sashes):
        r=ease((t-.05-j*.035)/.2)*(1-ease((t-.73-j*.025)/.191))
        o.location.z=(-1.02 if j==0 else .77)*r
        o.scale=(r,)*3
        o.rotation_euler=(.22+.1*sin(tau*t),.28+.07*cos(tau*t),.25+tau*(.48*t+.2*intro+.32*end))
        key(o)
    for i,o in enumerate(bits):
        u=(t-.124-(i%3)*.053-(.29 if i%4==2 else 0))/.54
        ang=tau*(i/16+.035)+.37*u
        r=1.18+.79*(1-(1-min(1,max(0,u)))**3)+.092*sin(i*4)
        o.location=(r*sin(ang),-.28+.69*sin(ang*3),r*cos(ang)+.23*sin(pi*u))
        f=ease(u/.195)*(1-ease((u-.52)/.45))*(1-ease((t-.88)/.10))
        if i%4==0:
            o.scale=(f*.225,)*3;o.rotation_euler.y=.6*sin(6*u)
        else:
            o.scale=(f*.052,f*.022,f*.113);o.rotation_euler=(2*u+ang,ang+4*u,5*u)
        key(o)
S.render.filepath=str(folder/'######')
S.frame_set(1+round(.44*(n-1)))
if args.save:
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/'award.blend'))
if args.preview:
    for t in (.22,.42,.55,.69):
        S.frame_set(1+round(t*(n-1)))
        S.render.filepath=str(folder/f'pose-{t:.2f}.png')
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)

