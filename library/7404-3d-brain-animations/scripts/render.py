"""Render BlenderBrain stills / glow animations from a JSON spec.
Runs INSIDE Blender:  blender --background --python render.py -- <spec.json>
The spec schema and examples live in SKILL.md. Everything has sensible defaults
so specs stay tiny. Emits one line: RESULT <json>.
"""
import bpy, os, sys, json, math, glob, shutil, subprocess
from mathutils import Vector
from math import radians

argv = sys.argv
spec_path = argv[argv.index("--") + 1] if "--" in argv else argv[-1]
with open(spec_path) as f:
    S = json.load(f)

mode      = S.get("mode", "still")
atlas     = S["atlas"]
regions   = S.get("regions", [])
envelope  = S.get("envelope")                    # acronym of translucent grey shell, or null
env_alpha = S.get("envelope_alpha", 0.10)
res       = S.get("resolution", [1600, 1100] if mode != "anim" else [1280, 720])
samples   = S.get("samples", 32)
view_dir  = S.get("view_dir", [0.5, -1.0, 0.32])
bg        = S.get("background", [0.02, 0.022, 0.03])
out_path  = S["output"]
glowp = {"emission": 1.3, "strength": 0.8, "size": 0.32, "threshold": 0.7, "saturation": 1.2}
glowp.update(S.get("glow", {}))
PALETTE = [[0.05,0.25,1.0],[0.50,0.05,1.0],[0.18,0.82,0.40],[0.99,0.52,0.13],
           [1.0,0.85,0.10],[0.10,0.74,0.84],[0.99,0.38,0.72],[0.62,0.34,0.90]]

mod = "bl_ext.user_default.BlenderBrain"
if mod not in bpy.context.preferences.addons:
    bpy.ops.preferences.addon_enable(module=mod)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

props = bpy.context.scene.blenderbrain_load_region_props
props.atlas_name = atlas; props.scale_factor = 1e-4; props.set_origin = False

def smooth(ob):
    try: ob.data.polygons.foreach_set("use_smooth", [True]*len(ob.data.polygons)); ob.data.update()
    except Exception: pass

def load(acro):
    props.region_name = acro
    before = {o.name for o in bpy.data.objects}
    try: bpy.ops.blenderbrain.load_region()
    except Exception as e: print("skip", acro, repr(e)); return None
    new = [o for o in bpy.data.objects if o.name not in before]
    return new[0] if new else None

def glass(name, rgb, alpha, rough=0.30):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    try: m.surface_render_method = "BLENDED"
    except Exception: pass
    try: m.blend_method = 'BLEND'
    except Exception: pass
    try: m.show_transparent_back = True
    except Exception: pass
    return m

def solid(name, rgb, alpha=1.0, rough=0.40):
    if alpha < 1.0: return glass(name, rgb, alpha, rough)
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m

def glow(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Roughness"].default_value = 0.40
    try: b.inputs["Emission Color"].default_value = (*rgb, 1)
    except Exception: pass
    try: b.inputs["Emission Strength"].default_value = 0.0
    except Exception: pass
    return m, b

def resolve_envelope(val):
    """None/false -> no shell. 'auto'/true -> the atlas's whole-brain mesh (works for any
    atlas: 'Brain' if present, else the structure-tree root). Anything else -> literal acronym."""
    if val in (None, False, ""): return None
    smart = (val is True) or (isinstance(val, str) and val.strip().lower() in ("auto", "whole_brain", "whole brain"))
    if not smart:
        return str(val)
    import brainglobe_atlasapi
    a = brainglobe_atlasapi.BrainGlobeAtlas(atlas, check_latest=False)
    def hm(ac):
        try: return os.path.exists(a.meshfile_from_structure(ac))
        except Exception: return False
    for s in a.structures.values():
        if s["name"].strip().lower() == "brain" and hm(s["acronym"]): return s["acronym"]
    for s in sorted(a.structures.values(), key=lambda x: len(x["structure_id_path"])):
        if hm(s["acronym"]): return s["acronym"]
    return None

loaded = []
env_acro = resolve_envelope(envelope)
if env_acro:
    e = load(env_acro)
    if e:
        e.data.materials.clear(); e.data.materials.append(glass("env", [0.62,0.62,0.65], env_alpha)); smooth(e); loaded.append(env_acro)

glow_objs = []                 # (obj, bsdf, spec) in listed order
any_glow = False
for i, r in enumerate(regions):
    acro = r["acronym"]; col = r.get("color", PALETTE[i % len(PALETTE)])
    ob = load(acro)
    if not ob: continue
    ob.data.materials.clear()
    if r.get("glow", False):
        m, b = glow(acro, col); ob.data.materials.append(m); glow_objs.append((ob, b, r)); any_glow = True
    else:
        ob.data.materials.append(solid(acro, col, r.get("alpha", 1.0)))
    smooth(ob); loaded.append(acro)

# ---- camera framed to the loaded geometry ----
objs = [o for o in bpy.data.objects if o.type == 'MESH']
mn = Vector((1e18,)*3); mx = Vector((-1e18,)*3)
for o in objs:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
center = (mn + mx) * 0.5; radius = max(1e-6, (mx - mn).length * 0.5)
scene = bpy.context.scene
cam_d = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_d)
scene.collection.objects.link(cam); scene.camera = cam; cam_d.lens = 58
d = Vector(view_dir).normalized()
cam.location = center + d * (radius / math.tan(cam_d.angle * 0.5) * 1.13)
cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()

def sun(n, e, rot):
    L = bpy.data.lights.new(n, 'SUN'); L.energy = e
    try: L.angle = radians(6)
    except Exception: pass
    o = bpy.data.objects.new(n, L); scene.collection.objects.link(o); o.rotation_euler = [radians(a) for a in rot]; return o
lights = [sun("Key", 3.0, (55, 8, 35)), sun("Fill", 1.2, (62, 0, -120)), sun("Rim", 2.2, (-55, 0, 150))]

w = bpy.data.worlds.new("W"); w.use_nodes = True
bn = w.node_tree.nodes.get("Background"); bn.inputs["Color"].default_value = (*bg, 1); bn.inputs["Strength"].default_value = 0.5
scene.world = w

engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
try: scene.eevee.taa_render_samples = samples
except Exception: pass
try: scene.view_settings.view_transform = 'Standard'
except Exception: pass
scene.render.resolution_x, scene.render.resolution_y = res
scene.render.image_settings.file_format = 'PNG'

# ---- bloom (compositor Glare) when anything glows; Blender 5.x compositing_node_group ----
if any_glow:
    scene.render.use_compositing = True
    nt = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
    try: nt.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    except Exception: pass
    scene.compositing_node_group = nt
    rl = nt.nodes.new("CompositorNodeRLayers"); gl = nt.nodes.new("CompositorNodeGlare"); out = nt.nodes.new("NodeGroupOutput")
    def gs(s, v):
        try: gl.inputs[s].default_value = v
        except Exception as e: print("glare", s, e)
    gs("Type", 'Bloom'); gs("Quality", 'High'); gs("Threshold", glowp["threshold"])
    gs("Size", glowp["size"]); gs("Strength", glowp["strength"]); gs("Saturation", glowp["saturation"]); gs("Clamp", False)
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    try: nt.links.new(gl.outputs["Image"], out.inputs["Image"])
    except Exception: nt.links.new(gl.outputs["Image"], out.inputs[0])

PEAK = glowp["emission"]

if mode != "anim":
    for ob, b, r in glow_objs:
        try: b.inputs["Emission Strength"].default_value = PEAK
        except Exception: pass
    if not out_path.lower().endswith(".png"): out_path += ".png"
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print("RESULT", json.dumps({"mode": "still", "output": out_path,
          "exists": os.path.exists(out_path), "loaded": loaded}))
else:
    A = S.get("anim", {})
    fps = A.get("fps", 30); dpf = A.get("deg_per_frame", 1.5)
    reveal = A.get("reveal", "sequential_solo"); rpp = A.get("rotations_per_phase", 1)
    fin = A.get("final_together_rotations", 1); fade = A.get("fade_frames", 20)
    scene.render.fps = fps
    n = len(glow_objs)
    # phases: list of (set_of_on_indices, rotations)
    phases = []
    if reveal == "all" or n <= 1:
        phases.append((set(range(n)), max(1, rpp)))
    elif reveal == "sequential_cumulative":
        for k in range(n): phases.append((set(range(k + 1)), rpp))
        if fin > 0: phases.append((set(range(n)), fin))
    else:  # sequential_solo
        for k in range(n): phases.append(({k}, rpp))
        if fin > 0: phases.append((set(range(n)), fin))
    fpr = max(1, int(round(360.0 / dpf)))
    bounds = []; fr = 1
    for on, rots in phases:
        length = fpr * rots; bounds.append((fr, fr + length, on)); fr += length
    F3 = max(2, fr - 1)
    # keep a fade shorter than the shortest phase, else regions never fully turn off
    min_phase = fpr * min(r for _, r in phases)
    eff_fade = max(1, min(fade, min_phase // 2))
    total_deg = sum(rots for _, rots in phases) * 360
    scene.frame_start = 1; scene.frame_end = F3
    # orbit rig (camera + lights spin together for consistent lighting)
    emp = bpy.data.objects.new("Orbit", None); scene.collection.objects.link(emp); emp.location = center
    bpy.context.view_layer.update()
    for ch in [cam] + lights:
        ch.parent = emp; ch.matrix_parent_inverse = emp.matrix_world.inverted()
    try: bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    except Exception: pass
    emp.rotation_euler = (0, 0, 0); emp.keyframe_insert("rotation_euler", frame=1, index=2)
    emp.rotation_euler = (0, 0, radians(total_deg)); emp.keyframe_insert("rotation_euler", frame=F3, index=2)
    def kemis(b, frame, val):
        inp = b.inputs["Emission Strength"]; inp.default_value = val
        inp.keyframe_insert("default_value", frame=max(1, int(frame)))
    for idx, (ob, b, r) in enumerate(glow_objs):
        kemis(b, 1, 0.0); prev = False
        for (s, e, on) in bounds:
            is_on = idx in on
            if is_on and not prev: kemis(b, s, 0.0); kemis(b, min(e, s + eff_fade), PEAK)
            elif prev and not is_on: kemis(b, s, PEAK); kemis(b, min(e, s + eff_fade), 0.0)
            else: kemis(b, s, PEAK if is_on else 0.0)
            kemis(b, e - 1, PEAK if is_on else 0.0); prev = is_on
        kemis(b, F3, PEAK if prev else 0.0)
    # render frames -> encode mp4 via bundled imageio-ffmpeg
    fdir = "/tmp/bb_frames"; shutil.rmtree(fdir, ignore_errors=True); os.makedirs(fdir)
    scene.render.filepath = os.path.join(fdir, "f_")
    bpy.ops.render.render(animation=True)
    frames = sorted(glob.glob(os.path.join(fdir, "f_*.png")))
    if not out_path.lower().endswith(".mp4"): out_path += ".mp4"
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff, "-y", "-framerate", str(fps), "-start_number", "1",
                    "-i", os.path.join(fdir, "f_%04d.png"), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", out_path],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("RESULT", json.dumps({"mode": "anim", "output": out_path, "exists": os.path.exists(out_path),
          "frames": len(frames), "frames_dir": fdir, "fps": fps, "duration_s": round(len(frames)/fps, 1),
          "phases": [[sorted(list(o)), rr] for o, rr in phases], "loaded": loaded}))
