"""Run: blender --background --factory-startup --python-exit-code 1 --python svg_to_glb.py
Arguments after --: --svg PATH --output-dir PATH --name logo
Optional: --triangulate-part PATH_ID (repeatable), --skip-previews
Uses Blender's bundled SVG importer; no external dependencies.
"""
from pathlib import Path
import argparse, hashlib, json, math, struct, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import interpolate_bezier

# Reusable model and preview settings.
SVG_PATH = None
OUTPUT_DIR = Path.cwd()/"outputs"
HEIGHT = 4.0
THICKNESS = 0.75
BEVEL_WIDTH = 0.055
BEVEL_OVERRIDES = {}
BEVEL_SEGMENTS = 4
BEVEL_PROFILE = 0.5
BEVEL_ANGLE_DEGREES = 30.0
CURVE_RESOLUTION = 64
BASE_COLOR = (0.65, 0.65, 0.65, 1.0)  # Linear neutral light gray.
METALLIC = 0.0
ROUGHNESS = 0.28
PREVIEW_RESOLUTION = 1400
SILHOUETTE_RESOLUTION = 1600
TRIANGULATE_PARTS = set()  # Path IDs requiring robust triangulated caps, e.g. narrow notches.

def select_only(objects):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]

def mesh_points(obj):
    return [obj.matrix_world @ v.co for v in obj.data.vertices]

def evaluated_mesh(obj):
    return bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))

def mesh_check(mesh):
    bm = bmesh.new(); bm.from_mesh(mesh)
    # glTF splits vertices at normal seams; weld coincident positions for topology checks.
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
    components = 0; remaining = set(bm.verts)
    while remaining:
        components += 1; stack = [remaining.pop()]
        while stack:
            for edge in stack.pop().link_edges:
                for v in edge.verts:
                    if v in remaining:
                        remaining.remove(v); stack.append(v)
    nonmanifold = sum(not e.is_manifold for e in bm.edges)
    inconsistent = sum(not e.is_contiguous for e in bm.edges if e.is_manifold)
    volume = bm.calc_volume(signed=True)
    bounds = [[min(v.co[i] for v in bm.verts), max(v.co[i] for v in bm.verts)] for i in range(3)]
    bm.free(); mesh.calc_loop_triangles()
    degenerate = sum(t.area < 1e-12 for t in mesh.loop_triangles)
    return dict(vertices=len(mesh.vertices), triangles=len(mesh.loop_triangles),
                connected_components=components, nonmanifold_edges=nonmanifold,
                inconsistent_winding_edges=inconsistent, signed_volume=volume,
                outward_normals=volume > 0 and inconsistent == 0,
                thickness=bounds[1][1]-bounds[1][0], bounds=bounds,
                degenerate_triangles=degenerate)

def projected_mask(mesh, extent, n=SILHOUETTE_RESOLUTION):
    """Union of projected triangles in the front XZ plane, pixel centers sampled."""
    xmin,xmax,zmin,zmax = extent
    xy=np.array([[(v.co.x-xmin)/(xmax-xmin)*(n-1),
                   (v.co.z-zmin)/(zmax-zmin)*(n-1)] for v in mesh.vertices])
    mask=np.zeros((n,n),dtype=bool); mesh.calc_loop_triangles()
    for tri in mesh.loop_triangles:
        a,b,c=xy[list(tri.vertices)]
        ab,ac=b-a,c-a;area=ab[0]*ac[1]-ab[1]*ac[0]
        if abs(float(area)) < 1e-8: continue
        lo=np.maximum(np.floor(np.minimum(np.minimum(a,b),c)).astype(int),0)
        hi=np.minimum(np.ceil(np.maximum(np.maximum(a,b),c)).astype(int),n-1)
        xx,zz=np.meshgrid(np.arange(lo[0],hi[0]+1), np.arange(lo[1],hi[1]+1))
        def side(p,q): return (q[0]-p[0])*(zz-p[1])-(q[1]-p[1])*(xx-p[0])
        s1,s2,s3=side(a,b),side(b,c),side(c,a)
        inside=((s1>=-1e-7)&(s2>=-1e-7)&(s3>=-1e-7))|((s1<=1e-7)&(s2<=1e-7)&(s3<=1e-7))
        mask[lo[1]:hi[1]+1,lo[0]:hi[0]+1] |= inside
    return mask

def boundaries(mesh):
    bm=bmesh.new();bm.from_mesh(mesh)
    segments=[(e.verts[0].co.copy(),e.verts[1].co.copy()) for e in bm.edges if e.is_boundary]
    bm.free();return segments

def segment_gap(a,b):
    # All base outlines lie in XZ; nearest distance between disjoint segments.
    best=float('inf')
    for p,s,t in [(a[0],b[0],b[1]),(a[1],b[0],b[1]),(b[0],a[0],a[1]),(b[1],a[0],a[1])]:
        d=t-s; u=max(0,min(1,(p-s).dot(d)/d.length_squared)) if d.length_squared else 0
        best=min(best,(p-(s+u*d)).length)
    return best

def camera(collection, name, location, scale):
    data=bpy.data.cameras.new(name); obj=bpy.data.objects.new(name,data);collection.objects.link(obj)
    obj.location=location;obj.rotation_euler=(-obj.location).to_track_quat('-Z','Y').to_euler()
    data.type='ORTHO';data.ortho_scale=scale;return obj

def light(collection,name,location,power,size):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size
    obj=bpy.data.objects.new(name,data);collection.objects.link(obj);obj.location=location
    obj.rotation_euler=(-obj.location).to_track_quat('-Z','Y').to_euler()

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--svg',type=Path,required=SVG_PATH is None,default=SVG_PATH)
    parser.add_argument('--output-dir',type=Path,default=OUTPUT_DIR)
    parser.add_argument('--name',default='logo')
    parser.add_argument('--triangulate-part',action='append',default=[])
    parser.add_argument('--skip-previews',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    out=args.output_dir.resolve();out.mkdir(parents=True,exist_ok=True)
    assert args.name and all(c.isalnum() or c in '-_' for c in args.name), 'Output name must contain letters, digits, hyphens or underscores.'
    prefix=args.name
    triangulate_parts=TRIANGULATE_PARTS|set(args.triangulate_part)
    source_hash=hashlib.sha256(args.svg.read_bytes()).hexdigest()
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    bpy.ops.preferences.addon_enable(module='io_curve_svg')
    bpy.ops.import_curve.svg(filepath=str(args.svg))
    imported=[o for o in bpy.context.scene.objects if o.type=='CURVE']
    assert imported, 'No supported filled SVG curves were imported.'
    # Path names originate in the importer; the XML path order is retained.
    import xml.etree.ElementTree as ET
    ids=[p.attrib.get('id') for p in ET.parse(args.svg).getroot().iter('{http://www.w3.org/2000/svg}path')]
    by_name={o.name:o for o in imported}
    imported=[by_name[x] for x in ids] if all(x in by_name for x in ids) else imported
    reference=bpy.data.collections.new('SVG reference - unmodified imported curves')
    bpy.context.scene.collection.children.link(reference)
    model=bpy.data.collections.new('Logo - editable parts');bpy.context.scene.collection.children.link(model)
    parts=[]
    part_names=[o.name for o in imported]
    for original,name in zip(imported,part_names):
        for col in list(original.users_collection):col.objects.unlink(original)
        reference.objects.link(original)
        original['source_svg_path_id']=name
        original.name='SVG reference '+name
        assert len(original.data.splines)==1, f'{name}: compound paths/holes need a hole-aware tessellation adaptation; do not fill holes.'
        spline=original.data.splines[0];assert spline.use_cyclic_u and spline.type=='BEZIER', f'{name}: requires one closed filled Bezier contour; outline strokes or adapt other spline types first.'
        points=[];controls=list(spline.bezier_points)
        for a,b in zip(controls,controls[1:]+controls[:1]):
            # Read the imported native Bezier handles directly, including SVG arcs.
            direction=b.co-a.co
            straight=max(direction.cross(a.handle_right-a.co).length,
                         direction.cross(b.handle_left-a.co).length)<direction.length_squared*1e-6
            points.extend([a.co.copy()] if straight else interpolate_bezier(a.co,a.handle_right,b.handle_left,b.co,CURVE_RESOLUTION+1)[:-1])
        # Remove straight-run subdivisions only; preserve the imported curve shape.
        keep=[p for i,p in enumerate(points) if (p-points[i-1]).length>1e-10]
        mesh=bpy.data.meshes.new(name+' planar contour');mesh.from_pydata(keep,[],[list(range(len(keep)))]);mesh.update()
        obj=bpy.data.objects.new(name,mesh);model.objects.link(obj);obj.matrix_world=original.matrix_world.copy()
        parts.append(obj)
    reference.hide_render=True;reference.hide_viewport=True
    points=[p for o in parts for p in mesh_points(o)]
    low=Vector([min(p[i] for p in points) for i in range(3)])
    high=Vector([max(p[i] for p in points) for i in range(3)])
    center=(low+high)/2;scale=HEIGHT/(high.y-low.y)
    transform=Matrix.Rotation(math.pi/2,4,'X') @ Matrix.Scale(scale,4) @ Matrix.Translation(-center)
    mat=bpy.data.materials.new('Neutral light gray');mat.use_nodes=True
    mat.diffuse_color=BASE_COLOR
    bsdf=mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value=BASE_COLOR;bsdf.inputs['Metallic'].default_value=METALLIC
    bsdf.inputs['Roughness'].default_value=ROUGHNESS
    base_meshes=[];checks={};evaluated=[]
    for obj in parts:
        obj.data.transform(transform @ obj.matrix_world);obj.matrix_world=Matrix.Identity(4)
        # Exact planarity avoids normal instability in skinny importer triangles.
        for v in obj.data.vertices:v.co.y=0
        bm=bmesh.new();bm.from_mesh(obj.data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if obj.name in triangulate_parts:
            bmesh.ops.triangulate(bm,faces=list(bm.faces),ngon_method='EAR_CLIP')
        bm.to_mesh(obj.data);bm.free()
        # Ensure the front of the SVG faces Blender -Y (glTF +Z).
        if sum(p.normal.y*p.area for p in obj.data.polygons)>0:
            bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(obj.data);bm.free()
        base_meshes.append(obj.data.copy());obj.data.materials.clear();obj.data.materials.append(mat)
        obj.data.update()
        for p in obj.data.polygons:p.use_smooth=True
        solid=obj.modifiers.new(f'Centered thickness {THICKNESS:g}','SOLIDIFY');solid.thickness=THICKNESS;solid.offset=0
        solid.use_even_offset=False
        bevel=obj.modifiers.new('Rounded edges','BEVEL');bevel.width=BEVEL_OVERRIDES.get(obj.name,BEVEL_WIDTH)
        bevel.segments=BEVEL_SEGMENTS;bevel.profile=BEVEL_PROFILE;bevel.limit_method='ANGLE'
        bevel.angle_limit=math.radians(BEVEL_ANGLE_DEGREES);bevel.use_clamp_overlap=True;bevel.harden_normals=True
        normal=obj.modifiers.new('Weighted Normal','WEIGHTED_NORMAL');normal.keep_sharp=True;normal.weight=50
        mesh=evaluated_mesh(obj);evaluated.append(mesh);checks[obj.name]=mesh_check(mesh)
        checks[obj.name]['bevel_width']=bevel.width
        checks[obj.name]['effective_bevel_depth_units']=THICKNESS/2-min(abs(v.co.y) for v in mesh.vertices)
        assert checks[obj.name]['nonmanifold_edges']==0 and checks[obj.name]['connected_components']==1
        assert checks[obj.name]['outward_normals'] and checks[obj.name]['degenerate_triangles']==0, (obj.name,checks[obj.name])
        assert abs(checks[obj.name]['thickness']-THICKNESS)<1e-5
    # Bevels can trim an asymmetric extreme. Center the evaluated visible model,
    # translating every part and comparison outline equally without changing gaps.
    evaluated_points=[v.co for mesh in evaluated for v in mesh.vertices]
    visible_center=Vector([(min(p[i] for p in evaluated_points)+max(p[i] for p in evaluated_points))/2 for i in range(3)])
    correction=Matrix.Translation(-visible_center)
    for obj,base,mesh in zip(parts,base_meshes,evaluated):
        obj.data.transform(correction);base.transform(correction);mesh.transform(correction)
        for axis in range(3):
            checks[obj.name]['bounds'][axis]=[x-visible_center[axis] for x in checks[obj.name]['bounds'][axis]]
    bpy.context.view_layer.update()
    span=max(HEIGHT,(high.x-low.x)*scale)
    half=span*0.65
    extent=(-half,half,-half,half)
    base_masks=[projected_mask(m,extent) for m in base_meshes]
    eval_masks=[projected_mask(m,extent) for m in evaluated]
    source_mask=np.logical_or.reduce(base_masks);eval_mask=np.logical_or.reduce(eval_masks)
    iou=int((source_mask&eval_mask).sum())/int((source_mask|eval_mask).sum())
    overlap=sum(int((a&b).sum()) for i,a in enumerate(eval_masks) for b in eval_masks[i+1:])
    print('SILHOUETTE',iou,[(o.name,int((a&b).sum())/int((a|b).sum())) for o,a,b in zip(parts,base_masks,eval_masks)],flush=True)
    assert iou>0.998 and overlap==0, (iou,overlap)
    outlines=[boundaries(m) for m in base_meshes]
    gaps={}
    for i in range(len(parts)):
        for j in range(i+1,len(parts)):
            gaps[f'{parts[i].name} / {parts[j].name}']=min(segment_gap(a,b) for a in outlines[i] for b in outlines[j])
    assert not gaps or min(gaps.values())>0
    # A convex bevel stays inside the original projected contour; verify numerically.
    outside=sum(int((ev&~src).sum()) for ev,src in zip(eval_masks,base_masks))
    assert outside==0, outside
    scene=bpy.context.scene
    preview=bpy.data.collections.new('Preview setup - excluded from GLB');scene.collection.children.link(preview)
    front=camera(preview,'Front',Vector((0,-9,0)),span*1.3)
    angled=camera(preview,'Angled',Vector((5,-9,4)),span*1.48)
    light(preview,'Large soft key',(-3,-5,6),650,5)
    light(preview,'Soft fill',(4,-3,1),350,4)
    light(preview,'Edge light',(1,3,5),700,3)
    scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(0.17,0.19,0.22,1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value=0.45
    scene.render.engine='CYCLES';scene.cycles.samples=48;scene.cycles.use_denoising=True
    scene.render.resolution_x=PREVIEW_RESOLUTION;scene.render.resolution_y=PREVIEW_RESOLUTION
    scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
    scene.render.film_transparent=True;scene.view_settings.view_transform='AgX'
    select_only(parts)
    bpy.ops.export_scene.gltf(filepath=str(out/(prefix+'.glb')),export_format='GLB',use_selection=True,
        export_apply=True,export_normals=True,export_materials='EXPORT',export_yup=True,
        export_animations=False,export_cameras=False,export_lights=False,export_texcoords=False,
        export_draco_mesh_compression_enable=False,export_extras=False)
    scene.camera=front
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(prefix+'-master.blend')))
    for cam,filename in ([] if args.skip_previews else [(front,prefix+'-front.png'),(angled,prefix+'-angled.png')]):
        scene.camera=cam;scene.render.filepath=str(out/filename);bpy.ops.render.render(write_still=True)
    # Import into a genuinely empty second scene; importer converts Y-up back to Blender Z-up.
    clean=bpy.data.scenes.new('GLB roundtrip validation');bpy.context.window.scene=clean
    bpy.ops.import_scene.gltf(filepath=str(out/(prefix+'.glb')))
    reimported=[o for o in clean.objects if o.type=='MESH'];assert len(reimported)==len(parts)
    roundtrip={};rt_masks=[]
    for obj in reimported:
        mesh=obj.data.copy();mesh.transform(obj.matrix_world)
        check=mesh_check(mesh);roundtrip[obj.name]=check
        assert check['nonmanifold_edges']==0 and check['outward_normals']
        assert abs(check['thickness']-THICKNESS)<1e-5
        rt_masks.append(projected_mask(mesh,extent))
    rt=np.logical_or.reduce(rt_masks)
    rt_iou=int((rt&eval_mask).sum())/int((rt|eval_mask).sum());assert rt_iou>0.9999
    # Inspect raw GLB JSON and POSITION bounds in native glTF coordinates.
    blob=(out/(prefix+'.glb')).read_bytes();length,kind=struct.unpack_from('<II',blob,12)
    gltf=json.loads(blob[20:20+length]);positions=[gltf['accessors'][p['attributes']['POSITION']] for m in gltf['meshes'] for p in m['primitives']]
    gltf_bounds=[[min(a['min'][i] for a in positions),max(a['max'][i] for a in positions)] for i in range(3)]
    # The source outline is exactly HEIGHT tall; corner rounding can trim extremes.
    assert abs(gltf_bounds[1][1]-gltf_bounds[1][0]-HEIGHT)<2*BEVEL_WIDTH+1e-4
    assert abs(gltf_bounds[2][1]-gltf_bounds[2][0]-THICKNESS)<1e-5
    assert all(abs(lo+hi)<1e-5 for lo,hi in gltf_bounds)
    assert not any(k in gltf for k in ['cameras','animations','extensionsRequired'])
    assert all('NORMAL' in p['attributes'] and 'TEXCOORD_0' not in p['attributes'] for m in gltf['meshes'] for p in m['primitives'])
    assert source_hash==hashlib.sha256(args.svg.read_bytes()).hexdigest()
    validation=dict(blender_version=bpy.app.version_string,source_svg=str(args.svg),source_sha256=source_hash,
        source_preserved=True,centering_translation=list(-visible_center),settings=dict(height=HEIGHT,thickness=THICKNESS,solidify_offset=0,
        bevel_width=BEVEL_WIDTH,bevel_segments=BEVEL_SEGMENTS,bevel_profile=BEVEL_PROFILE,
        bevel_angle_degrees=BEVEL_ANGLE_DEGREES,overlap_clamp=True,hardened_normals=True,
        weighted_normal=True,metallic=METALLIC,roughness=ROUGHNESS),parts=checks,
        triangle_count=sum(v['triangles'] for v in roundtrip.values()),glb_size_bytes=len(blob),
        gltf_bounds_xyz=gltf_bounds,gltf_up='+Y',gltf_front='+Z',
        silhouette=dict(resolution=SILHOUETTE_RESOLUTION,iou_against_imported_svg=iou,
        roundtrip_iou=rt_iou,overlapping_pixels=overlap,outside_source_pixels=outside),
        original_contour_minimum_gaps_units=gaps,
        gaps_preserved='All parts stay inside original contours and projected masks are disjoint.',
        roundtrip=roundtrip,visual_inspection='Not rendered (--skip-previews).' if args.skip_previews else 'Pending inspection of generated front and angled PNGs.',
        part_count=len(parts),triangulated_parts=sorted(triangulate_parts),deviations=[],notes=['SVG arcs are imported as native cubic Bezier curves and tessellated at resolution 64.',
        'Configured cap triangulation and overlap clamping can reduce effective bevel depth; actual depth estimates are recorded per part.',
        'Unmodified imported curves retained at original scale and coordinates in hidden reference collection.',
        'Preview lighting is separate; the GLB contains only model meshes and the neutral material.'])
    (out/'validation.json').write_text(json.dumps(validation,indent=2))
    print('VALIDATED',json.dumps(dict(triangles=validation['triangle_count'],glb_bytes=len(blob),silhouette_iou=iou)))

if __name__=='__main__':main()
