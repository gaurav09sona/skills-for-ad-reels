"""Original look-development starter. Run via Blender CLI (4.x+ recommended).
Not a universal JSON interpreter. No third-party assets. Inspect and refine contacts, camera staging, and shape fidelity.
"""
import argparse, math, random, sys
from pathlib import Path
import bpy
from mathutils import Vector

p=argparse.ArgumentParser(); p.add_argument('--output',type=Path,required=True); p.add_argument('--mode',choices=['still','animation'],default='still'); p.add_argument('--scale',type=int,default=50); p.add_argument('--engine',choices=['eevee','cycles'],default='eevee'); p.add_argument('--view',choices=['neutral','standard','agx'],default='neutral'); a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
if not 10<=a.scale<=100: p.error('scale must be 10..100')
out=a.output.resolve(); out.mkdir(parents=True,exist_ok=True)
if any(out.iterdir()): p.error('Output directory must be empty')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene; rng=random.Random(31415)

def rgba(hex):
    h=hex.lstrip('#'); vals=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in vals)+(1,)
def mat(name,color,rough=.55,metal=0):
    m=bpy.data.materials.new(name); m.diffuse_color=rgba(color); m.use_nodes=True; bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=m.diffuse_color; bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metal; return m
M={k:mat(k,c,r) for k,c,r in [('skin','#F1B27C',.55),('hair','#CF6933',.33),('hair_dark','#A84624',.4),('jacket','#137DBF',.76),('shirt','#FFD044',.8),('pants','#213856',.78),('shoe','#DA4138',.48),('sole','#FFF8ED',.65),('white','#FFF9E9',.48),('ink','#24202D',.55),('mouth','#743B39',.6),('red','#E83939',.28),('yellow','#F3C24C',.48),('metal','#546B80',.36),('grass','#78C93E',.85),('pave','#E8CDA5',.87),('curb','#E8DDC9',.84),('glass','#65BCEC',.2),('trunk','#8D603D',.8),('leaf','#319B44',.75),('leaf2','#96D84A',.75),('roof','#794637',.7)]}

def parent(o,par):
    if par: o.parent=par
    return o
def cube(name,loc,size,material,bevel=.04,par=None):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=name; o.dimensions=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); parent(o,par); o.location=loc; o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new('Rounded edges','BEVEL'); mod.width=bevel; mod.segments=10 if name=='Head' else 6; mod.limit_method='ANGLE'; mod.harden_normals=True
        for f in o.data.polygons: f.use_smooth=True
        wn=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL'); wn.keep_sharp=True
    return o
def ell(name,loc,scale,material,par=None,rotation=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24); o=bpy.context.object; o.name=name; parent(o,par); o.location=loc; o.scale=scale; o.rotation_euler=rotation; o.data.materials.append(material)
    for f in o.data.polygons:f.use_smooth=True
    return o
def empty(name,loc=(0,0,0),par=None):
    o=bpy.data.objects.new(name,None); scene.collection.objects.link(o); parent(o,par); o.location=loc; return o
def cylinder(name,loc,r,depth,material,par=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=depth); o=bpy.context.object; o.name=name; parent(o,par); o.location=loc; o.data.materials.append(material); b=o.modifiers.new('Bevel','BEVEL'); b.width=min(.06,depth*.2); b.segments=6; b.harden_normals=True
    for f in o.data.polygons: f.use_smooth=True
    o.modifiers.new('Normals','WEIGHTED_NORMAL'); return o
# Character faces local -Y; articulated rigid pivot hierarchy.
root=empty('Hero.root',(-1.85,0,0)); torso=empty('Hero.torso',(0,0,1.1),root)
cube('Jacket',(0,0,.48),(.91,.53,.91),M['jacket'],.09,torso); cube('Shirt stripe',(0,-.275,.5),(.17,.035,.75),M['shirt'],.015,torso); cube('Collar',(0,0,.94),(.39,.4,.12),M['shirt'],.035,torso)
head=empty('Hero.head',(0,0,1.02),torso); cube('Head',(0,0,.4),(.90,.75,.80),M['skin'],.18,head)
ell('Hair cap',(0,.035,.76),(.49,.39,.28),M['hair_dark'],head)
for i in range(8):
    x=(i-3.5)*.102; ell(f'Hair swept lock {i}',(x,-.135+abs(x)*.22,.79+(.05 if i%3==0 else .01)),(.122,.255,.245),M['hair'] if i%3 else M['hair_dark'],head,(math.radians(-24),math.radians(21-i*7),math.radians(-20)))
# Overlapping side sweep, not isolated bead curls. Further sculpting remains required.
ell('Hair side sweep',(-.20,-.10,.85),(.29,.30,.15),M['hair_dark'],head,(0,.25,-.28))
for sign in (-1,1):
    ell(f'Ear {sign}',(sign*.45,0,.39),(.07,.105,.12),M['skin'],head)
eyes=[]; brows=[]; pupils=[]
for side in (-1,1):
    x=side*.19; ell('Eye outline',(x,-.351,.48),(.132,.035,.155),M['ink'],head); eye=ell('Eye white',(x,-.377,.48),(.104,.02,.125),M['white'],head); eyes.append(eye); pupil=ell('Pupil',(x+.02,-.395,.475),(.045,.012,.063),M['ink'],head); pupils.append(pupil); brow=cube('Brow',(x,-.38,.656),(.22,.035,.055),M['hair_dark'],.016,head); brows.append(brow)
mouth=ell('Mouth',(0,-.365,.245),(.145,.025,.065),M['mouth'],head)
legs=[]; arms=[]
for side in (-1,1):
    hip=empty(f'Hip.{side}',(side*.245,0,1.15),root); legs.append(hip); cube('Trouser',(0,0,-.45),(.42,.44,.86),M['pants'],.055,hip); cube('Sneaker',(0,-.12,-1.01),(.46,.65,.23),M['shoe'],.06,hip); cube('Sole',(0,-.12,-1.12),(.47,.66,.07),M['sole'],.025,hip)
    shoulder=empty(f'Shoulder.{side}',(side*.59,0,.77),torso); arms.append(shoulder); cube('Sleeve',(0,0,-.19),(.29,.42,.42),M['jacket'],.055,shoulder); elbow=empty(f'Elbow.{side}',(0,0,-.39),shoulder); cube('Forearm',(0,0,-.16),(.25,.32,.35),M['skin'],.05,elbow); cube('Hand',(0,0,-.39),(.28,.34,.23),M['skin'],.065,elbow)
# Fully staged plaza: ground, layered buildings, street objects, distant terrain.
cube('Ground',(0,0,-.28),(44,44,.5),M['grass'],.02); cube('Plaza',(0,0,-.04),(14,10,.10),M['pave'],.03); cube('Back curb',(0,5,.06),(14,.22,.20),M['curb']); cube('Road',(0,7,-.02),(30,3.4,.12),M['metal'],.03)
for x in range(-13,14,3):cube('Road marking',(x,7,.052),(1.35,.09,.012),M['yellow'],.003)
for i,x in enumerate((-9,-4.5,0,4.5,9)):
    wall=mat('Wall'+str(i),['#DF6353','#65BCEC','#F8D78D','#A18AD7','#DF6353'][i],.78); height=rng.uniform(3.3,4.7); y=11+rng.uniform(-.4,.6); cube('Building',(x,y,height/2),(3.7,3.6,height),wall,.12); cube('Roof cap',(x,y,height+.14),(4,3.9,.34),M['roof'],.07)
    cube('Door frame',(x,y-1.82,.88),(1.05,.12,1.75),M['curb'],.04); cube('Door',(x,y-1.91,.86),(.79,.10,1.52),M['metal'],.045)
    for dx in (-1.1,1.1):
        cube('Window surround',(x+dx,y-1.83,height*.67),(.9,.12,.95),M['white'],.035); cube('Window glass',(x+dx,y-1.91,height*.67),(.72,.08,.76),M['glass'],.02); cube('Mullion',(x+dx,y-1.97,height*.67),(.05,.045,.76),M['white'],.008)
for i,(x,y) in enumerate([(-5,3),(5,3),(-8,9),(7,9),(-4,-3),(5,-2),(12,12),(-12,15)]):
    cylinder('Trunk',(x,y,.7),.17,1.4,M['trunk']); ell('Tree canopy',(x,y,1.9),(.85,.82,1.05),M['leaf']); ell('Tree highlights',(x-.33,y-.18,2.12),(.6,.58,.65),M['leaf2'])
for x in (-6,6):
    cylinder('Streetlamp',(x,4,1.45),.07,2.9,M['metal']); ell('Lamp globe',(x,4,2.95),(.19,.19,.22),M['white']); cube('Bench',(x,2,.49),(1.5,.55,.15),M['trunk']); cube('Bench foot',(x-.55,2,.24),(.13,.4,.45),M['metal']); cube('Bench foot',(x+.55,2,.24),(.13,.4,.45),M['metal'])
for x in (-17,-8,5,15):ell('Distant hill',(x,21,0),(7,5,3+rng.random()*2),M['leaf2'])
# Interactive prop and second-button reveal.
base=empty('Button podium',(-.27,-.85,0)); cylinder('Pedestal',(0,0,.51),.46,1.02,M['metal'],base); cylinder('Warning ring',(0,0,1.03),.42,.11,M['yellow'],base); button=cylinder('Red cap',(0,0,1.16),.31,.20,M['red'],base)
second=empty('Second button',(2,-.25,0)); cylinder('Second pedestal',(0,0,.45),.33,.9,M['metal'],second); cylinder('Second cap',(0,0,.99),.25,.19,M['red'],second)
# Lighting
world=bpy.data.worlds.new('Cool sky'); scene.world=world; world.use_nodes=True; world.node_tree.nodes['Background'].inputs[0].default_value=rgba('#65B8F5'); world.node_tree.nodes['Background'].inputs[1].default_value=.25

def light(name,typ,loc,energy,color,target,size=4):
    d=bpy.data.lights.new(name,typ); d.energy=energy; d.color=color; o=bpy.data.objects.new(name,d); scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();
    if typ=='AREA':d.shape='DISK'; d.size=size
    if typ=='SUN':d.angle=.14
    return o
light('Warm sun','SUN',(-5,-6,10),2.0,(1,.96,.90),(0,0,0)); light('Cool fill','AREA',(5,-4,6),220,(.83,.91,1),(0,0,1.5),6); light('Rim','AREA',(1,5,7),350,(1,.94,.83),(0,0,2),5)
# Cameras and deterministic pose keys; 1-based Blender frames.
def key(o,prop,frame,val):setattr(o,prop,val); o.keyframe_insert(data_path=prop,frame=frame)
def cam(name,loc,target,lens):
    d=bpy.data.cameras.new(name); d.lens=lens; d.clip_end=200; o=bpy.data.objects.new(name,d); scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler(); return o
c1=cam('01 Discovery',(5,-11,5),(-.4,0,1.5),42); c2=cam('02 Press',(3.6,-7,3.2),(-.55,-.2,1.6),49); c3=cam('03 Giant reveal',(10,-17,8),(0,0,3.5),35); c4=cam('04 Twist',(7,-13,5),(0,0,2.5),35)
for f,c in [(1,c1),(76,c2),(151,c3),(256,c4)]:
    marker=scene.timeline_markers.new(c.name,frame=f); marker.camera=c
scene.camera=c1
# V3: keep shots intentionally stable; prefer cuts and gentle motivated moves over active follow behaviour.
for f,x in [(1,-2.1),(20,-2.1),(60,-1.2),(76,-1.2),(150,-1.2),(151,-1.2),(185,-1.2),(360,-1.2)]:key(root,'location',f,(x,0,0))
for f,v in [(1,1),(144,1),(151,1),(158,.86),(180,2.1),(194,1.85),(209,2),(360,2)]:key(root,'scale',f,(v,v,v))
for f,ang in [(1,0),(15,0),(20,.35),(30,-.35),(40,.35),(50,-.35),(60,0),(360,0)]:
    for side,leg in zip((-1,1),legs):key(leg,'rotation_euler',f,(ang*side,0,0))
# Reach toward button with right arm; approximate contacts require preview polish.
for f,rx,ry in [(1,0,0),(60,0,0),(85,-.15,0),(116,-.6,-.85),(136,-.9,-1.15),(150,0,0),(158,.4,0),(178,-1.1,-.55),(210,-.2,-.2),(286,-.7,-.5),(308,-1.2,-.55),(360,-.25,-.15)]:key(arms[1],'rotation_euler',f,(rx,ry,0)); key(arms[0],'rotation_euler',f,(rx*.7,-ry*.6,0))
for f,rot in [(1,(0,0,0)),(52,(0,.05,-.25)),(85,(.15,0,-.35)),(135,(.25,0,-.25)),(151,(0,0,0)),(180,(-.12,0,0)),(220,(.32,0,0)),(286,(0,0,-.45)),(360,(.15,0,-.4))]:key(head,'rotation_euler',f,rot)
for f,z in [(1,.05),(110,.035),(135,.04),(151,.06),(171,.13),(210,.08),(285,.06),(302,.14),(360,.07)]:key(mouth,'scale',f,(.145,.025,z))
for f,angle in [(1,.06),(110,.14),(151,0),(171,-.2),(220,.1),(302,-.25),(360,.1)]:
    for sign,b in zip((-1,1),brows):key(b,'rotation_euler',f,(0,angle*sign,0))
for f,z in [(1,1.16),(132,1.16),(136,1.075),(143,1.16),(360,1.16)]:key(button,'location',f,(0,0,z))
for f,v in [(1,.001),(284,.001),(285,.03),(294,1.15),(303,1),(360,1)]:key(second,'scale',f,(v,v,v))
scene.render.engine='CYCLES' if a.engine=='cycles' else 'BLENDER_EEVEE_NEXT'
if a.engine=='cycles':
    scene.cycles.samples=64; scene.cycles.use_denoising=True
# Explicit transform; compare identical frames with --view neutral/standard/agx.
preferred={'neutral':'Khronos PBR Neutral','standard':'Standard','agx':'AgX'}[a.view]
try: scene.view_settings.view_transform=preferred
except (TypeError,ValueError):
    print('Requested view unavailable; using Standard:', preferred); scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'; scene.view_settings.exposure=0; scene.view_settings.gamma=1
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=128
scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=a.scale; scene.render.fps=30; scene.frame_start=1; scene.frame_end=360; scene.render.image_settings.file_format='PNG'; scene.render.film_transparent=False
scene.render.filepath=str(out/'frame_'); scene.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=str(out/'red_button_starter.blend'))
if a.mode=='animation':bpy.ops.render.render(animation=True)
else:
    scene.frame_set(90); scene.render.filepath=str(out/'lookdev_frame_0090.png'); bpy.ops.render.render(write_still=True)
print('Starter output:',out,'view:',scene.view_settings.view_transform)
