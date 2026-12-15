"""Pastel 3D studio for films rendered in Blender (the mg-styles-15 "04-3d-render" look).

Import it from a film's tools/scene.py, which runs inside Blender:

    import os, sys; sys.path.insert(0, os.path.expanduser('~/.claude/skills/video-director/blender'))
    from studio import *

It gives the render settings, a studio world, a cove backdrop, a light rig, reflection cards, a material
library, a depth haze + bloom compositor, camera helpers and a frame driver that renders each frame
atomically. Everything works in EEVEE and Cycles; EEVEE is the default because it is 5-10x faster here.
"""
import bpy, bmesh, math, os
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
HDRI = {'studio': os.path.join(HERE, 'hdri', 'studio_small_09_2k.hdr'),
        'photostudio': os.path.join(HERE, 'hdri', 'brown_photostudio_02.hdr')}
TAU = math.pi * 2


# ------------------------------------------------------------------ small helpers
def hexcol(h, a=1.0):
    """'#RRGGBB' to linear RGBA: Blender colours are linear, design colours are sRGB."""
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c], a)


def set_input(node, name, value):
    # by iteration: some Principled inputs (Subsurface IOR) fail a string-key lookup on Blender 5
    for inp in node.inputs:
        if inp.name == name:
            inp.default_value = value
            return True
    return False


def try_set(obj, **kw):
    # option names move between Blender versions; a missing one should not stop the build
    for k, v in kw.items():
        try: setattr(obj, k, v)
        except (AttributeError, TypeError): pass


def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def aim(ob, target, axis='-Z'):
    ob.rotation_euler = (Vector(target) - Vector(ob.location)).to_track_quat(axis, 'Y').to_euler()


# ------------------------------------------------------------------ render settings
def setup_render(engine='EEVEE', fps=24, size=(1080, 1920), samples=16, view='Khronos PBR Neutral', look='None',
                 exposure=-0.5, motion_blur=True, shutter=0.5):
    """Fresh scene with the house render settings. samples: EEVEE TAA samples, or Cycles samples (with denoise).
    Khronos PBR Neutral keeps pastel base colours true; AgX pulls them toward grey (use AgX only for
    photoreal shots with very bright highlights)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = fps
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    if engine.upper() == 'CYCLES':
        sc.render.engine = 'CYCLES'
        _cycles_device(sc)
        cy = sc.cycles
        try_set(cy, samples=samples, use_adaptive_sampling=True, adaptive_threshold=0.035, adaptive_min_samples=max(4, samples // 2),
                use_denoising=True, denoiser='OPENIMAGEDENOISE', max_bounces=8, diffuse_bounces=3, glossy_bounces=4,
                transmission_bounces=8, transparent_max_bounces=8, volume_bounces=0, caustics_reflective=False,
                caustics_refractive=False, blur_glossy=0.8, sample_clamp_indirect=6.0)
        sc.render.use_persistent_data = True       # keeps the BVH between frames of one process
    else:
        sc.render.engine = 'BLENDER_EEVEE'
        try_set(sc.eevee, taa_render_samples=samples, use_raytracing=True, ray_tracing_method='SCREEN', use_shadows=True,
                use_fast_gi=True, use_gtao=True)
    sc.render.use_motion_blur = motion_blur
    sc.render.motion_blur_shutter = shutter
    for vt in (view, 'AgX', 'Standard'):
        try: sc.view_settings.view_transform = vt; break
        except TypeError: pass
    try: sc.view_settings.look = look
    except TypeError: pass
    sc.view_settings.exposure = exposure
    im = sc.render.image_settings
    im.file_format = 'PNG'; im.color_mode = 'RGB'; im.color_depth = '8'; im.compression = 15
    sc.render.dither_intensity = 1.0               # no banding on the soft pastel gradients
    return sc


def _cycles_device(sc):
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for dev in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
        try:
            prefs.compute_device_type = dev; prefs.get_devices()
        except TypeError:
            continue
        gpus = [d for d in prefs.devices if d.type == dev]
        if gpus:
            for d in prefs.devices: d.use = d.type == dev
            sc.cycles.device = 'GPU'
            print('cycles on', dev, [d.name for d in gpus])
            return
    sc.cycles.device = 'CPU'
    print('cycles on CPU (no GPU backend found)')


# ------------------------------------------------------------------ world
def studio_world(hdri='studio', tint='#F6E6EE', tint_mix=0.45, strength=0.9, glossy_sky='#F6E8F1', rotate_deg=200):
    """Studio HDRI for light, washed toward a pastel tint. With glossy_sky, reflections see a bright pastel gradient
    sky instead, so chrome and clear coats read as one big softbox and never reflect black."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new('studio'); sc.world = w
    try_set(w, use_nodes=True)
    nt = w.node_tree; L = nt.links
    for n in list(nt.nodes): nt.nodes.remove(n)
    coord = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value[2] = math.radians(rotate_deg)
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(HDRI.get(hdri, hdri), check_existing=True)
    L.new(coord.outputs['Generated'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], env.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['Factor'].default_value = tint_mix
    mix.inputs['B'].default_value = hexcol(tint)
    L.new(env.outputs['Color'], mix.inputs['A'])
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength
    L.new(mix.outputs['Result'], bg.inputs['Color'])
    out = nt.nodes.new('ShaderNodeOutputWorld')
    if not glossy_sky:
        L.new(bg.outputs[0], out.inputs['Surface']); return w
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(coord.outputs['Generated'], sep.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
    for k, v in (('From Min', -0.05), ('From Max', 0.75), ('To Min', 0.42), ('To Max', 1.45)): mr.inputs[k].default_value = v
    L.new(sep.outputs['Z'], mr.inputs['Value'])
    sky = nt.nodes.new('ShaderNodeBackground'); sky.inputs['Color'].default_value = hexcol(glossy_sky)
    L.new(mr.outputs['Result'], sky.inputs['Strength'])
    hl = nt.nodes.new('ShaderNodeBackground'); hl.inputs['Strength'].default_value = 0.35     # the HDRI's softboxes stay as highlights
    L.new(env.outputs['Color'], hl.inputs['Color'])
    add = nt.nodes.new('ShaderNodeAddShader'); L.new(sky.outputs[0], add.inputs[0]); L.new(hl.outputs[0], add.inputs[1])
    lp = nt.nodes.new('ShaderNodeLightPath'); ms = nt.nodes.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Glossy Ray'], ms.inputs[0]); L.new(bg.outputs[0], ms.inputs[1]); L.new(add.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], out.inputs['Surface'])
    return w


# ------------------------------------------------------------------ materials (Principled only)
def _ao_into_base(nt, b, col, distance, amount):
    """Darken the base colour in creases and at contacts: the soft dark line where an object meets the floor
    is most of what makes it sit there instead of float."""
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = distance
    try_set(ao, samples=8)
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = amount
    mx.inputs['A'].default_value = hexcol(col)
    nt.links.new(ao.outputs['AO'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])


def mat(name, col, rough=0.3, coat=0.0, sss=0.0, metal=0.0, trans=0.0, ior=1.45, emit=None, emit_str=0.0, alpha=1.0,
        ao=0.0, ao_dist=0.2, sss_radius=(1.0, 0.45, 0.3), sss_scale=0.08, spec=0.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    try_set(m, use_nodes=True)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    for k, v in (('Base Color', hexcol(col)), ('Roughness', rough), ('Metallic', metal), ('Coat Weight', coat),
                 ('Coat Roughness', 0.05), ('IOR', ior), ('Subsurface Weight', sss), ('Subsurface Radius', sss_radius),
                 ('Subsurface Scale', sss_scale), ('Transmission Weight', trans), ('Specular IOR Level', spec)):
        set_input(b, k, v)
    if emit: set_input(b, 'Emission Color', hexcol(emit)); set_input(b, 'Emission Strength', emit_str)
    if alpha < 1:
        set_input(b, 'Alpha', alpha); try_set(m, surface_render_method='BLENDED')
    if trans > 0:   # EEVEE only refracts what it is told to
        try_set(m, use_raytrace_refraction=True, use_screen_refraction=True, thickness_mode='SPHERE')
    if ao > 0: _ao_into_base(nt, b, col, ao_dist, ao)
    return m


# the look's material families: everything is a toy, so one family per object kind and nothing realistic
def gummy(name, col):      return mat(name, col, rough=0.18, coat=0.5, sss=0.8, sss_radius=(1.0, 0.5, 0.8), sss_scale=0.11, spec=0.55)
def plastic(name, col):    return mat(name, col, rough=0.18, coat=1.0, ao=0.5, ao_dist=0.15)
def satin(name, col):      return mat(name, col, rough=0.45, coat=0.2, ao=0.55, ao_dist=0.2)
def pill(name, col):       return mat(name, col, rough=0.30, coat=1.0, ao=0.55, ao_dist=0.16)
def chrome(name):          return mat(name, '#F4F3F6', rough=0.045, metal=1.0)
def gold(name):            return mat(name, '#F7D27A', rough=0.12, metal=1.0)
def glass(name, tint='#FFFFFF'): return mat(name, tint, rough=0.02, trans=1.0, ior=1.5)
def frosted(name, col='#F4F0FF', alpha=0.32): return mat(name, col, rough=0.12, coat=1.0, alpha=alpha)
def liquid(name, col):     return mat(name, col, rough=0.03, coat=1.0, trans=0.55, ior=1.4, sss=0.2)
def glow(name, col, strength=6.0): return mat(name, col, rough=0.5, emit=col, emit_str=strength)


# ------------------------------------------------------------------ geometry
def mesh_obj(name, verts, faces, m=None, smooth=True, subsurf=0, coll=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.validate()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    ob = link(bpy.data.objects.new(name, me), coll)
    if m: me.materials.append(m)
    if subsurf:
        s = ob.modifiers.new('subsurf', 'SUBSURF'); s.levels = s.render_levels = subsurf
    return ob


def prim(kind, name, m=None, coll=None, smooth=True, **kw):
    getattr(bpy.ops.mesh, f'primitive_{kind}_add')(**kw)
    ob = bpy.context.active_object; ob.name = name
    for c in list(ob.users_collection): c.objects.unlink(ob)
    link(ob, coll)
    if m: ob.data.materials.append(m)
    for p in ob.data.polygons: p.use_smooth = smooth
    return ob


def rounded_box(name, sx, sy, sz, m, coll=None, bevel=0.2, seg=4):
    """Toy-like box: scale applied first so the bevel is even, Bevel before SubSurf so corners do not pinch."""
    ob = prim('cube', name, m, coll, size=1)
    ob.data.transform(Matrix.Diagonal((sx, sy, sz, 1)))
    bv = ob.modifiers.new('bevel', 'BEVEL'); bv.width = bevel; bv.segments = seg; bv.limit_method = 'NONE'
    ss = ob.modifiers.new('subsurf', 'SUBSURF'); ss.levels = ss.render_levels = 1
    return ob


def capsule(name, r, h, m, coll=None, seg=32):
    ob = prim('uv_sphere', name, m, coll, radius=r, segments=seg, ring_count=seg // 2)
    for v in ob.data.vertices:
        v.co.z += h / 2 if v.co.z > 0 else -h / 2
    return ob


def cove(name, col, coll=None, x0=0.0, depth=8.0, radius=6.0, glow_str=0.08):
    """Infinite cove backdrop: a floor that curves into a wall, so there is no horizon line or corner.
    It glows a little so the back never goes grey, and keeps AO so contact shadows still land on it."""
    # many short rows: one long floor face makes smooth shading bend into a visible band where the curve starts
    prof = [(-30 + (depth + 30) * i / 40, 0) for i in range(40)]
    prof += [(depth + radius * math.sin(a), radius - radius * math.cos(a)) for a in [i / 28 * math.pi / 2 for i in range(29)]]
    prof += [(depth + radius, radius + (30 - radius) * i / 10) for i in range(1, 11)]
    xs = [-40 + 80 * i / 20 for i in range(21)]
    n = len(prof); verts = []
    for x in xs:
        for y, z in prof: verts.append((x0 + x, y, z))
    faces = [(c * n + i, c * n + i + 1, (c + 1) * n + i + 1, (c + 1) * n + i) for c in range(len(xs) - 1) for i in range(n - 1)]
    m = mat(name + '_m', col, rough=0.75, emit=col, emit_str=glow_str, ao=0.6, ao_dist=0.35, spec=0.25)
    return mesh_obj(name, verts, faces, m, coll=coll)


# ------------------------------------------------------------------ light rig
def area(name, loc, target, energy, size, col='#FFFFFF', shape='DISK', size_y=None, spread=180, coll=None):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.shape = shape; ld.color = hexcol(col)[:3]
    if size_y: ld.size_y = size_y
    try_set(ld, spread=math.radians(spread))
    ob = link(bpy.data.objects.new(name, ld), coll); ob.location = loc; aim(ob, target)
    return ob


def light_rig(center=(0, 0, 1), key=1400, warm='#FFF1E6', coll=None, tag=''):
    """Key high camera-left (warm, a little narrowed), fill low camera-right (cool, about 1.5 stops under),
    rim behind (pink) to cut the subject off the backdrop, and a wash on the wall so the cove stays bright."""
    x, y, z = center
    return [area(f'key{tag}', (x - 5, y - 6, z + 7), center, key, 7, warm, spread=75, coll=coll),
            area(f'fill{tag}', (x + 7, y - 4, z + 3), center, key * 0.35, 9, '#E9E4FF', coll=coll),
            area(f'rim{tag}', (x + 2, y + 9, z + 6), center, key * 0.6, 5, '#FFE2EE', coll=coll),
            area(f'wall{tag}', (x, y + 6, z), (x, y + 16, z + 4), key * 0.5, 7, '#FFF0F4', coll=coll)]


def card(name, loc, target, sx, sy, col, strength=1.0, coll=None):
    """An off-camera panel only reflections see: a dark card gives chrome its darks, a bright strip gives a highlight.
    Camera, diffuse and shadow rays ignore it, so the lighting does not change."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-sx / 2, -sy / 2, 0), (sx / 2, -sy / 2, 0), (sx / 2, sy / 2, 0), (-sx / 2, sy / 2, 0)], [], [(0, 1, 2, 3)])
    ob = link(bpy.data.objects.new(name, me), coll); ob.location = loc; aim(ob, target, 'Z')
    m = bpy.data.materials.new(name + '_m'); try_set(m, use_nodes=True); nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = hexcol(col); em.inputs['Strength'].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], o.inputs['Surface'])
    me.materials.append(m)
    try_set(ob, visible_camera=False, visible_diffuse=False, visible_shadow=False, visible_transmission=False,
            visible_volume_scatter=False, visible_glossy=True)
    return ob


# ------------------------------------------------------------------ compositor
def finish(haze_col='#F6E6EE', haze_start=12.0, haze_depth=13.0, haze=1.0, bloom=0.18, bloom_threshold=2.2):
    """Depth haze into the backdrop colour (far things soften into the cove) and a light bloom on hot highlights."""
    sc = bpy.context.scene
    sc.view_layers[0].use_pass_mist = True
    sc.world.mist_settings.start = haze_start; sc.world.mist_settings.depth = haze_depth
    try:
        cg = bpy.data.node_groups.new('finish', 'CompositorNodeTree'); sc.compositing_node_group = cg
        cg.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        rl = cg.nodes.new('CompositorNodeRLayers'); go = cg.nodes.new('NodeGroupOutput')
        mul = cg.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = haze; mul.use_clamp = True
        mx = cg.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.clamp_factor = True
        mx.inputs['B'].default_value = tuple(c * 1.6 for c in hexcol(haze_col)[:3]) + (1.0,)
        cg.links.new(rl.outputs['Mist'], mul.inputs[0]); cg.links.new(mul.outputs[0], mx.inputs['Factor'])
        cg.links.new(rl.outputs['Image'], mx.inputs['A'])
        gl = cg.nodes.new('CompositorNodeGlare')
        for k, v in (('Type', 'Bloom'), ('Quality', 'High'), ('Threshold', bloom_threshold), ('Strength', bloom), ('Size', 0.55)):
            try: gl.inputs[k].default_value = v
            except (KeyError, TypeError): pass
        cg.links.new(mx.outputs['Result'], gl.inputs['Image']); cg.links.new(gl.outputs['Image'], go.inputs['Image'])
        try_set(sc.render, use_compositing=True)
    except Exception as e:      # older compositor API: render without the finish rather than fail the build
        print('finish skipped:', e)


# ------------------------------------------------------------------ camera
def camera(lens=50, fstop=2.0):
    cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.sensor_width = 36
    cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.dof.aperture_blades = 0
    cd.clip_start = 0.05; cd.clip_end = 400
    cam = link(bpy.data.objects.new('cam', cd)); bpy.context.scene.camera = cam
    return cam


def cam_set(pos, look, lens=None, fstop=None, focus=None):
    cam = bpy.context.scene.camera; cam.location = pos; aim(cam, look)
    if lens: cam.data.lens = lens
    if fstop: cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = focus or (Vector(look) - Vector(pos)).length


# ------------------------------------------------------------------ frame driver
def drive(pose, fps=24, t0=0.0):
    """Pose the scene from a function of time before every frame. Sub-frames are included, so motion blur
    sees the real motion instead of a straight line between two frames."""
    def handler(scene, *_):
        pose((scene.frame_current + scene.frame_subframe) / fps + t0)
    bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(handler)


def render_frames(out_dir, frames, skip=True, pct=100):
    """Render frames to out_dir/NNNN.png. Each frame is written to a temp name and renamed when complete,
    so a crash or a kill never leaves a half-written PNG for the film to show as a black frame."""
    sc = bpy.context.scene; sc.render.resolution_percentage = pct
    out_dir = os.path.abspath(out_dir); os.makedirs(out_dir, exist_ok=True)
    for f in frames:
        path = os.path.join(out_dir, f'{f:04d}.png')
        if skip and os.path.exists(path): continue
        sc.frame_set(f)
        sc.render.filepath = path + '.tmp.png'
        bpy.ops.render.render(write_still=True)
        os.replace(path + '.tmp.png', path)
        print(f'FRAME {f}', flush=True)


def still(path, pct=50):
    sc = bpy.context.scene; sc.render.resolution_percentage = pct
    # Blender resolves a relative render path against the drive root, not the working folder
    sc.render.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True)
