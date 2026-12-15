"""Render studio portraits, expression tests and a four-view turnaround."""
import sys,bpy
from pathlib import Path
from math import radians
from mathutils import Vector
D=Path(__file__).resolve().parents[1]
mode=sys.argv[-1]
if '--' not in sys.argv or len(sys.argv)-sys.argv.index('--')!=3 or mode not in ('hero','views','faces','draft','test'):
    raise SystemExit('Supply -- OUTPUT_DIRECTORY hero|views|faces|draft|test')
out=Path(sys.argv[-2]).resolve()
out.mkdir(parents=True,exist_ok=True)
if mode=='hero' and (out/'Silvi.blend').exists():
    raise FileExistsError('Choose a fresh output folder to keep your edited Silvi.blend')
sys.path.insert(0,str(D/'scripts'))
from identity_v5 import identity,check_identity
from character_v5_blender import build_character
from nova52 import mat
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.render.engine='CYCLES'
S.cycles.samples=5 if mode in ('draft','test') else 10
S.cycles.use_denoising=True;S.cycles.max_bounces=2
S.view_settings.view_transform='Khronos PBR Neutral'
S.world=bpy.data.worlds.new('Pearl studio');S.world.color=(.17,.16,.25)
S.render.resolution_percentage=100
def aim(o,t):
    o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(loc,energy,size,col):
    bpy.ops.object.light_add(type='AREA',location=loc)
    o=bpy.context.object;o.data.color=col;o.data.energy=energy;o.data.size=size
    aim(o,(0,0,2.25))
lamp((-3.2,-5,7.6),565,3.7,(1,.886,.818))
lamp((4.5,-4,4.6),224,4.0,(.87,.896,1))
lamp((0,3.5,6.5),620,6.5,(1,.64,.856))
lamp((-.46,-5,2),64,3,(1,.882,.949))
bpy.ops.mesh.primitive_plane_add(size=1000)
bpy.context.object.data.materials.append(mat('Milk','#F7F5FF',.34,0,.26))
# A seamless studio backing with a clear contact area at the feet.
bpy.ops.mesh.primitive_plane_add(size=120,location=(0,9,5),rotation=(radians(90),0,0))
back=bpy.context.object
back.data.materials.append(mat('Backdrop','#F5F4FF',.5,0,.89))
back.visible_shadow=False
back.visible_glossy=False
back.visible_diffuse=False
bpy.ops.object.camera_add(location=(0,-21,2.94))
cam=S.camera=bpy.context.object;cam.data.type='ORTHO'
def still(n,w,h,span,z=2.14):
    cam.location.z=z+.55
    aim(cam,(0,0,z));cam.data.ortho_scale=span
    S.render.resolution_x=w;S.render.resolution_y=h
    S.render.filepath=str(out/(n+'.png'))
    bpy.ops.render.render(write_still=True)
dna=identity('silvi')
assert not check_identity(dna)
if mode in ('draft','views'):
    for j,a in enumerate((0,79,180,-79)):
        root,head,node=build_character(dna)
        root.location.x=[-2.91,-.92,.92,2.91][j]
        root.rotation_euler.z=radians(a)
    if mode=='draft':still('Draft',1424,890,8.09)
    else:still('Silvi-Views',2880,1800,8.09)
elif mode in ('faces','test'):
    heads=[]
    for i,a in enumerate((0,1,2,3,4,5,6)):
        root,head,node=build_character(dna)
        root.location.x=(i-3)*1.87
        heads.append(head)
        head['Expression']=a
        head.update_tag()
        head.rotation_euler.z=radians([0,18,-13,16,-11,14,0][i])
        head.rotation_euler.x=radians([0,-5,9,-4,-8,5,-10][i])
    S.frame_set(2)
    bpy.context.view_layer.update()
    for i,h in enumerate(heads):
        g=next(p for p in h.children if p.name.startswith('Expression'))
        on=[p.name.split('.')[0] for p in g.children if p.scale.length>.001]
        assert on==[('Wink','Grin','Laugh','Smile','Focus','Shock','Sad')[i]],(i,on)
    still('Silvi-Faces' if mode=='faces' else 'Test',2520 if mode=='faces' else 1400,465 if mode=='faces' else 260,13.33,3.37)
else:
    root,head,node=build_character(dna)
    root.rotation_euler.z=radians(18)
    S.render.resolution_x=1200;S.render.resolution_y=1600
    cam.data.ortho_scale=4.96;aim(cam,(0,0,2.14))
    S.render.filepath='//Silvi.png'
    bpy.ops.object.select_all(action='DESELECT')
    head.select_set(True);bpy.context.view_layer.objects.active=head
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.region_3d.view_perspective='CAMERA'
                area.spaces.active.overlay.show_overlays=False
                area.spaces.active.shading.color_type='MATERIAL'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Silvi.blend'))
    still('Silvi',1200,1600,4.94)

