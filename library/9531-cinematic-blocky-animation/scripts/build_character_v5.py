"""Generate an editable V5 actor from an approved identity and optional face atlas."""
import argparse
from pathlib import Path
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from identity_v5 import identity,check_identity
from character_v5_blender import build_character,load_atlas


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--identity",required=True)
    p.add_argument("--atlas",type=Path)
    p.add_argument("--pose",default="neutral")
    p.add_argument("--blend",type=Path)
    p.add_argument("--glb",type=Path)
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    if not args.blend and not args.glb:
        p.error("choose --blend and/or --glb")
    for target,suffix in ((args.blend,".blend"),(args.glb,".glb")):
        if target and (target.suffix.lower()!=suffix or target.exists()):
            p.error(f"choose a new {suffix} path")
        if target:
            target.parent.mkdir(parents=True,exist_ok=True)
    dna=identity(args.identity)
    errors=check_identity(dna)
    if errors:
        p.error("; ".join(errors))
    # Build isolated assets. For live scene assembly import build_character directly.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    texture,rect=None,None
    if args.atlas:
        texture,poses=load_atlas(args.atlas,identity_id=dna["id"])
        rect=poses[args.pose]["uv_blender"]
    if args.blend:
        build_character(dna,texture=texture,rect=rect)
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()))
    if args.glb:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        # Keep the GLB face neutral and UV-addressable for the browser adapter.
        build_character(dict(dna,_atlas_surface=True))
        bpy.ops.export_scene.gltf(filepath=str(args.glb.resolve()),export_apply=True,export_extras=True,export_format="GLB")


if __name__=="__main__":
    main()
