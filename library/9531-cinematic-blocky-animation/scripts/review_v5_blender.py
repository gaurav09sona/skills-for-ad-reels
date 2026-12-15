"""Render V5 haircut, face, expression and cast evidence in a controlled Blender studio."""
import argparse
import json
from math import pi,radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from character_v5_blender import shader,build_character,load_atlas,block
from identity_v5 import HAIR,REGISTRY,POSES


def lamp(name,position,center,tint,energy,size):
    data=bpy.data.lights.new(name,"SUN")
    data.energy=energy
    data.color=tint
    data.angle=size
    ob=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(ob)
    ob.location=position
    ob.rotation_euler=(Vector(center)-ob.location).to_track_quat("-Z","Y").to_euler()
    return ob


def studio(width,height,horizontal_extent,camera=(0,-10,0),center=(0,0,0)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine="BLENDER_EEVEE"
    s.eevee.taa_render_samples=8
    s.eevee.shadow_ray_count=1
    s.eevee.shadow_step_count=5
    s.render.resolution_x=width
    s.render.resolution_y=height
    s.render.resolution_percentage=100
    s.render.image_settings.file_format="PNG"
    s.view_settings.view_transform="Khronos PBR Neutral"
    s.view_settings.look="None"
    world=bpy.data.worlds.new("Slate studio")
    s.world=world
    world.use_nodes=True
    env=next(n for n in world.node_tree.nodes if n.type=="BACKGROUND")
    env.inputs[0].default_value=(.126,.189,.249,1)
    env.inputs[1].default_value=.42
    cam=bpy.data.cameras.new("Review camera")
    c=bpy.data.objects.new("Review camera",cam)
    bpy.context.collection.objects.link(c)
    c.location=camera
    c.rotation_euler=(Vector(center)-c.location).to_track_quat("-Z","Y").to_euler()
    cam.type="ORTHO"
    cam.ortho_scale=horizontal_extent
    cam.clip_end=200
    s.camera=c
    lamp("Soft warm key",(-6,-10,7),center,(1,.89,.76),2.8,.18)
    lamp("Controlled fill",(6,-8,4),center,(.78,.87,1),.70,.26).data.use_shadow=False
    lamp("Sculpted rim",(4,6,7),center,(1,.79,.64),1.03,.23).data.use_shadow=False
    return s


def board(out,label,cols,rows,x_pitch,z_pitch,tile,rows_data):
    width=cols*tile
    height=round(rows*tile*z_pitch/x_pitch)
    aspect=width/height
    s=studio(width,height,cols*x_pitch*max(1,1/aspect))
    default_hair=(shader("Matched mocha","#4D3442",.45,.08),shader("Matched warm edge","#644552",.46,.07))
    shared=shader("Matched neutral skin","#DCA378",.56)
    textures={}
    labels=[]
    for i,(dna,state,angle,title,head_only,with_hair,matched) in enumerate(rows_data):
        name=dna["id"]
        if name not in textures:
            textures[name]=load_atlas(out/"atlas"/(name+".png"),pack=False)
        image,tiles=textures[name]
        rectangle=tiles[state]["uv_blender"]
        root,head,_=build_character(dna,texture=image,rect=rectangle,head_only=head_only,hair=with_hair,
                                   skin_material=shared if matched else None,hair_materials=default_hair if matched else None)
        x=i%cols
        y=i//cols
        ex=((x+.5)-cols/2)*x_pitch
        ez=(rows/2-(y+.5))*z_pitch+(.10 if label.startswith("female") else -.092 if label.startswith("male") else .12)
        root.location=(ex,0,ez if head_only else ez-2.27)
        root.rotation_euler.z=radians(angle)
        head.rotation_euler=tuple(radians(d) for d in tiles[state]["head_degrees"])
        labels.append(title)
    s.render.filepath=str(out/(label+".png"))
    bpy.ops.render.render(write_still=True)
    (out/(label+".json")).write_text(json.dumps({"cols":cols,"rows":rows,"labels":labels}),encoding="utf-8")


def sheets(out,selection):
    for sex in ("male","female"):
        if selection and sex not in selection:
            continue
        for suffix,angles in (("front-quarter",(0,39)),("side-back",(90,167))):
            parts=[]
            for style in HAIR[sex]:
                dna=REGISTRY["doni"]|{"hairstyleId":style,"hairlineShape":"round"}
                for angle in angles:
                    parts.append((dna,"neutral",angle,style.replace("_"," ")+f" / {angle}Â°",True,True,True))
            board(out,sex+"-"+suffix,10,(len(parts)+9)//10,1.53,1.81 if sex=="male" else 2.04,156,parts)
    identities=[(dna,"neutral",0,dna["id"]+" / "+dna["eyeShape"].replace("_"," "),True,False,True)
                for dna in REGISTRY.values()]
    if not selection or "identity" in selection:
        board(out,"identity",6,(len(identities)+5)//6,1.17,1.19,216,identities)
    canonical=[k for k in POSES if k not in {"happy_smile","laugh","mischievous_grin"}]
    for name in ("doni","emak","jaya"):
        if selection and "expression-"+name not in selection:
            continue
        poses=[(REGISTRY[name],state,10,state.replace("_"," "),True,True,False) for state in canonical]
        board(out,"expression-"+name,6,5,1.24,1.48,176,poses)
    names=("bimo","bowo","adit","silvi","emak","ayu","jaya","sari","nara","maya","lila","arman")
    roster=[(REGISTRY[name],"neutral",17,name+" / "+REGISTRY[name]["family"],False,True,False) for name in names]
    if not selection or "lineup" in selection:
        board(out,"lineup",4,3,2.69,5.85,264,roster)


def motion(out):
    s=studio(384,384,1.30,(.33,-4,.18),(0,0,.04))
    s.eevee.taa_render_samples=6
    sequence=json.loads((out/"head-motion.json").read_text(encoding="utf-8"))
    s.render.fps=sequence["fps"]
    s.frame_start=1
    s.frame_end=len(sequence["frames"])
    face=bpy.data.images.load(str(out/"face-motion/paint_0001.png"))
    face.source="SEQUENCE"
    root,head,node=build_character(REGISTRY["doni"],texture=face,head_only=True)
    node.image_user.frame_start=1
    node.image_user.frame_duration=s.frame_end
    node.image_user.use_auto_refresh=True
    for row in sequence["frames"]:
        head.rotation_euler=tuple(radians(d) for d in row["head_degrees"])
        head.keyframe_insert(data_path="rotation_euler",frame=row["frame"])
    folders=out/"motion-renders"
    folders.mkdir(exist_ok=True)
    s.render.image_settings.file_format="JPEG"
    s.render.image_settings.quality=96
    s.render.filepath=str(folders/"frame_")
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"Facial_Performance.blend"))
    bpy.ops.render.render(animation=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    parser.add_argument("--mode",choices=("all","sheets","motion"),default="all")
    parser.add_argument("--selection",nargs="+",choices=("male","female","identity","expression-doni","expression-emak","expression-jaya","lineup"))
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if args.mode in {"all","sheets"}:
        sheets(args.directory.resolve(),args.selection)
    if args.mode in {"all","motion"}:
        motion(args.directory.resolve())
