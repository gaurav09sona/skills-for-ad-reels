"""filmkit - shared helpers for code-built Blender films (Blender 4.2+ / 5.x, headless).

A film script does:

    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".claude", "skills", "blender-film", "scripts"))
    import filmkit as fk

    args = fk.parse_args()          # --out --draft --stills --shot --percent --samples --engine --seed --no-mblur
    fk.reset()                      # empty factory scene, every run
    ... build_world(), build_set(), build_cast(), build_cameras(SHOTS) ...
    fk.render(SHOTS, args)

SHOTS is a list of dicts: {"name", "start", "end", "cam", "key"}  (frames inclusive, cam = camera object,
key = frame used for the still).
"""
import argparse
import math
import os
import random
import sys

import bpy
import bmesh
from mathutils import Vector

TAU = math.tau


# ---------------------------------------------------------------- args / reset
def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="render/final")
    p.add_argument("--draft", action="store_true", help="25%% size, few samples")
    p.add_argument("--stills", action="store_true", help="one frame per shot (its key frame)")
    p.add_argument("--shot", default=None, help="render only this shot")
    p.add_argument("--frames", default=None, help="explicit stills, e.g. 40,96,170")
    p.add_argument("--percent", type=int, default=None)
    p.add_argument("--samples", type=int, default=None)
    p.add_argument("--engine", choices=["eevee", "cycles"], default="eevee")
    p.add_argument("--no-mblur", action="store_true")
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    random.seed(a.seed)
    return a


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


# ---------------------------------------------------------------- materials
def material(name, color, rough=0.5, metallic=0.0, emit=None, strength=0.0, coat=0.0, alpha=1.0):
    """Principled material. color/emit are linear RGB tuples."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    if coat:
        for n in ("Coat Weight", "Clearcoat"):
            if n in b.inputs:
                b.inputs[n].default_value = coat
                break
    if emit is not None:
        ename = "Emission Color" if "Emission Color" in b.inputs else "Emission"
        b.inputs[ename].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    m.diffuse_color = (*color, 1)
    return m


def emission_socket(mat):
    return mat.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]


def world(color, strength=1.0):
    w = bpy.data.worlds.new("World")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = strength
    bpy.context.scene.world = w
    return w


# ---------------------------------------------------------------- objects
def _finish(obj, name, loc, rot, scale, mat, parent, smooth):
    obj.name = name
    if parent is not None:
        obj.parent = parent          # identity parent-inverse: loc/rot are in parent space
    obj.location = loc
    obj.rotation_euler = [math.radians(r) for r in rot]
    obj.scale = scale if hasattr(scale, "__len__") else (scale, scale, scale)
    if mat is not None and obj.data is not None and hasattr(obj.data, "materials"):
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    if smooth and obj.type == "MESH":
        try:
            obj.data.shade_smooth()
        except AttributeError:
            for poly in obj.data.polygons:
                poly.use_smooth = True
    return obj


def prim(kind, name, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, mat=None, parent=None, smooth=True, **kw):
    """kind: sphere | ico | cube | cyl | cone | torus | plane. rot in degrees."""
    ops = {
        "sphere": lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=kw.get("seg", 32), ring_count=kw.get("rings", 16), radius=kw.get("r", 1)),
        "ico": lambda: bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=kw.get("sub", 2), radius=kw.get("r", 1)),
        "cube": lambda: bpy.ops.mesh.primitive_cube_add(size=kw.get("size", 1)),
        "cyl": lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=kw.get("seg", 24), radius=kw.get("r", 1), depth=kw.get("d", 1)),
        "cone": lambda: bpy.ops.mesh.primitive_cone_add(vertices=kw.get("seg", 24), radius1=kw.get("r", 1), radius2=kw.get("r2", 0), depth=kw.get("d", 1)),
        "torus": lambda: bpy.ops.mesh.primitive_torus_add(major_radius=kw.get("R", 1), minor_radius=kw.get("r", 0.25), major_segments=kw.get("seg", 32), minor_segments=12),
        "plane": lambda: bpy.ops.mesh.primitive_plane_add(size=kw.get("size", 1)),
    }
    ops[kind]()
    obj = bpy.context.active_object
    if kind in ("cube", "plane"):
        smooth = kw.get("smooth", False)
    return _finish(obj, name, loc, rot, scale, mat, parent, smooth)


def empty(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.2
    bpy.context.collection.objects.link(e)
    return _finish(e, name, loc, rot, 1.0, None, parent, False)


def instance(src, name, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, parent=None):
    """New object sharing src's mesh data (cheap: hundreds of props, one mesh)."""
    o = bpy.data.objects.new(name, src.data)
    bpy.context.collection.objects.link(o)
    return _finish(o, name, loc, rot, scale, None, parent, False)


def mesh_from(name, verts, faces, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return _finish(o, name, loc, rot, scale, mat, parent, smooth)


def star_mesh(name, points=5, r_out=1.0, r_in=0.45, depth=0.35, **kw):
    """Puffy 3D star facing -Y (stands upright in XZ)."""
    verts = [(0, -depth, 0), (0, depth, 0)]
    for i in range(points * 2):
        a = math.pi / 2 + i * math.pi / points
        r = r_out if i % 2 == 0 else r_in
        verts.append((r * math.cos(a), 0, r * math.sin(a)))
    n = points * 2
    faces = []
    for i in range(n):
        a, b = 2 + i, 2 + (i + 1) % n
        faces.append((0, a, b))
        faces.append((1, b, a))
    return mesh_from(name, verts, faces, **kw)


def curve_tube(name, pts, bevel=0.03, mat=None, parent=None, loc=(0, 0, 0)):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = bevel
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    if mat:
        cu.materials.append(mat)
    return _finish(o, name, loc, (0, 0, 0), 1.0, None, parent, False)


def text(name, body, size=0.3, extrude=0.03, bevel=0.01, mat=None, loc=(0, 0, 0), rot=(90, 0, 0), parent=None):
    """3D text, upright and readable from -Y by default."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    if mat:
        cu.materials.append(mat)
    return _finish(o, name, loc, rot, 1.0, None, parent, False)


def light(kind, name, loc, energy, color=(1, 1, 1), rot=(0, 0, 0), size=0.25, parent=None, shadow=True):
    d = bpy.data.lights.new(name, kind)
    d.energy = energy
    d.color = color
    if kind == "SUN":
        d.angle = math.radians(size)
    elif kind == "AREA":
        d.size = size
    else:
        d.shadow_soft_size = size
    try:
        d.use_shadow = shadow
    except AttributeError:
        pass
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    return _finish(o, name, loc, rot, 1.0, None, parent, False)


def aim(obj, target):
    c = obj.constraints.new("TRACK_TO")
    c.target = target
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return c


def no_shadow(obj):
    """Glowing mesh around a light: don't let it block its own lamp."""
    obj.visible_shadow = False
    return obj


# ---------------------------------------------------------------- animation
def key(target, path, frame, value=None, index=-1):
    """Set (optional) then keyframe. target may be an object, light data, socket ..."""
    if value is not None:
        setattr(target, path, value)
    target.keyframe_insert(path, frame=frame, index=index)


def keys(target, path, pairs):
    """pairs: [(frame, value), ...]"""
    for f, v in pairs:
        key(target, path, f, v)


def _fcurves(idblock):
    ad = getattr(idblock, "animation_data", None)
    if not ad or not ad.action:
        return []
    act = ad.action
    try:
        return list(act.fcurves)                      # Blender <= 4.3
    except AttributeError:
        from bpy_extras import anim_utils             # Blender 4.4+/5.x layered actions
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        return list(cb.fcurves) if cb else []


def interp(idblock, kind="LINEAR", path=None, easing=None):
    """Set interpolation (LINEAR, CONSTANT, BEZIER, BOUNCE, ELASTIC, BACK ...) on an ID's keys."""
    for fc in _fcurves(idblock):
        if path and fc.data_path != path:
            continue
        for kp in fc.keyframe_points:
            kp.interpolation = kind
            if easing:
                kp.easing = easing


def wobble(target, path, f0, f1, amp, period=8, axis=None, base=0.0, decay=True):
    """Decaying oscillation keyed every half period. axis: index for vector props."""
    f, i = f0, 0
    while f <= f1:
        t = (f - f0) / max(1, f1 - f0)
        a = amp * ((1 - t) ** 1.5 if decay else 1)
        v = base + (a if i % 2 == 0 else -a) if f not in (f0,) else base
        _set_key(target, path, f, v, axis)
        f += period / 2
        i += 1
    _set_key(target, path, f1, base, axis)


def _set_key(target, path, f, v, axis):
    f = int(round(f))
    if axis is None:
        setattr(target, path, v)
        target.keyframe_insert(path, frame=f)
    else:
        vec = getattr(target, path)
        vec[axis] = v
        target.keyframe_insert(path, frame=f, index=axis)


def camera(name, lens=35, loc=(0, -5, 1.6), target=None, fstop=None, clip_end=200):
    d = bpy.data.cameras.new(name)
    d.lens = lens
    d.clip_start = 0.05
    d.clip_end = clip_end
    cam = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(cam)
    cam.location = loc
    if target is not None:
        aim(cam, target)
        if fstop:
            d.dof.use_dof = True
            d.dof.focus_object = target
            d.dof.aperture_fstop = fstop
    return cam


def shot_camera(shot, lens=35, cam0=(0, -5, 1.6), cam1=None, aim0=(0, 0, 1), aim1=None, fstop=None, lens1=None):
    """Camera + aim empty eased from (cam0, aim0) at shot start to (cam1, aim1) at shot end."""
    tgt = empty(f"aim_{shot['name']}", aim0)
    cam = camera(f"cam_{shot['name']}", lens, cam0, tgt, fstop)
    s, e = shot["start"], shot["end"]
    keys(cam, "location", [(s, cam0), (e, cam1 or cam0)])
    keys(tgt, "location", [(s, aim0), (e, aim1 or aim0)])
    if lens1:
        keys(cam.data, "lens", [(s, lens), (e, lens1)])
    shot["cam"] = cam
    shot["aim"] = tgt
    return cam


def bind_shots(shots):
    sc = bpy.context.scene
    for sh in shots:
        m = sc.timeline_markers.new(sh["name"], frame=sh["start"])
        m.camera = sh["cam"]
    sc.camera = shots[0]["cam"]
    sc.frame_start = shots[0]["start"]
    sc.frame_end = shots[-1]["end"]


# ---------------------------------------------------------------- render
def setup_render(args, res=(1920, 1080), fps=24, final_samples=64):
    sc = bpy.context.scene
    sc.render.fps = fps
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = args.percent or (25 if args.draft else 100)
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False
    sc.render.use_motion_blur = not (args.no_mblur or args.stills)
    if args.engine == "eevee":
        ids = [i.identifier for i in sc.render.bl_rna.properties["engine"].enum_items]
        sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in ids else "BLENDER_EEVEE"
        ee = sc.eevee
        ee.taa_render_samples = args.samples or (16 if args.draft else final_samples)
        for attr, val in (("use_raytracing", True), ("use_shadows", True), ("use_gtao", True),
                          ("shadow_ray_count", 2), ("volumetric_end", 120)):
            try:
                setattr(ee, attr, val)
            except (AttributeError, TypeError):
                pass
    else:
        sc.render.engine = "CYCLES"
        sc.cycles.samples = args.samples or (32 if args.draft else 128)
        sc.cycles.use_denoising = True
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for backend in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                prefs.compute_device_type = backend
                prefs.get_devices()
                if any(d.type == backend for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type == backend
                    sc.cycles.device = "GPU"
                    break
            except TypeError:
                continue
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
    return sc


def bloom(strength=0.6, threshold=1.0, size=7):
    """Glow on emissive bits via compositor Glare (Eevee Next has no built-in bloom).
    Works on 4.2 (scene.node_tree) and 5.x (scene.compositing_node_group). Never fatal."""
    sc = bpy.context.scene
    try:
        if hasattr(sc, "compositing_node_group"):
            tree = bpy.data.node_groups.new("Compositor", "CompositorNodeTree")
            sc.compositing_node_group = tree
            rl = tree.nodes.new("CompositorNodeRLayers")
            gl = tree.nodes.new("CompositorNodeGlare")
            tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            out = tree.nodes.new("NodeGroupOutput")
        else:
            sc.use_nodes = True
            tree = sc.node_tree
            tree.nodes.clear()
            rl = tree.nodes.new("CompositorNodeRLayers")
            gl = tree.nodes.new("CompositorNodeGlare")
            out = tree.nodes.new("CompositorNodeComposite")
        # glare type / params: properties (<=4.x) or inputs (5.x)
        def setp(prop, sock, val):
            if sock in gl.inputs:
                gl.inputs[sock].default_value = val
            elif hasattr(gl, prop):
                setattr(gl, prop, val)
        for t in ("BLOOM", "Bloom", "FOG_GLOW", "Fog Glow"):
            try:
                setp("glare_type", "Type", t)
                break
            except (TypeError, ValueError):
                continue
        setp("threshold", "Threshold", threshold)
        try:
            setp("strength", "Strength", strength)
        except (TypeError, ValueError):
            pass
        try:
            setp("size", "Size", size if "Size" not in gl.inputs else 0.5)
        except (TypeError, ValueError):
            pass
        if "mix" in dir(gl):
            gl.mix = -1 + strength
        tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
        tree.links.new(gl.outputs["Image"], out.inputs[0])
        print("[filmkit] bloom on")
    except Exception as ex:  # noqa: BLE001 - bloom is optional garnish
        print(f"[filmkit] bloom skipped: {ex!r}")


def render(shots, args):
    sc = bpy.context.scene
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "film.blend"))
    todo = [s for s in shots if not args.shot or s["name"] == args.shot]
    if args.shot and not todo:
        sys.exit(f"no shot named {args.shot!r}; have {[s['name'] for s in shots]}")
    if args.stills or args.frames:
        frames = []
        if args.frames:
            for f in (int(x) for x in args.frames.split(",")):
                sh = next(s for s in shots if s["start"] <= f <= s["end"])
                frames.append((sh, f))
        else:
            frames = [(s, s.get("key", (s["start"] + s["end"]) // 2)) for s in todo]
        for sh, f in frames:
            sc.frame_set(f)
            sc.camera = sh["cam"]
            sc.render.filepath = os.path.join(out, f"{sh['name']}_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
            print(f"[filmkit] still {sc.render.filepath}")
        return
    for sh in todo:
        sc.frame_start, sc.frame_end = sh["start"], sh["end"]
        sc.camera = sh["cam"]
        sc.render.filepath = os.path.join(out, "frame_")
        bpy.ops.render.render(animation=True)
        print(f"[filmkit] shot {sh['name']} done")
