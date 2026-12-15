"""Studio backdrop + lighting, ported verbatim from RGL's own figure scene.

Source: Vicini et al. 2022, "Differentiable Signed Distance Function Rendering",
asset bundle Vicini2022SDF_1.zip, `scenes/figures/studio/studio.xml`. Everything
below -- backdrop mesh, the two emitter quads, their radiances, the ambient level
-- is read off that file rather than invented, so the look matches theirs:

    <emitter type="constant"><float name="radiance" value="0.75"/></emitter>

    studio-emitter1  meshes/Plane.001-Material.002.ply  radiance "10 6 0.5"
    studio-emitter2  meshes/Plane.002-Material.003.ply  radiance "20 25 40"
                     (translated y+0.3)
    studio-background meshes/bg.ply  <bsdf type="diffuse"/>   (default rho=0.5)

Emitter 1 is the warm one (R:G:B = 20:12:1, a deep amber) and sits high on the
+X/+Z side; emitter 2 is cool (blue-dominant) and sits high behind on -X/-Z. That
pairing is what gives their renders a grey upper backdrop with a warm pool low in
frame. Their scene is Y-up with the subject in the unit cube at the origin, so
each quad below is stored in that frame, recentred on the camera target and
converted to Z-up; distances then scale with our scene diagonal.

Mitsuba area emitters are specified as radiance (W/m^2/sr) while Blender wants
radiant power (W), hence power = radiance * area * pi per channel.
"""
import math
import os

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
BG_OBJ = os.path.join(THIS_DIR, '..', 'assets', 'studio_bg.obj')

AMBIENT = 0.75                      # <emitter type="constant"> radiance
BG_ALBEDO = (0.5, 0.5, 0.5, 1.0)    # Mitsuba diffuse default reflectance

# Quad corners in their Y-up frame, already recentred by (0.5, 0, 0.5).
EMITTER1_QUAD = [(0.049, 2.235, 0.273), (1.387, 2.282, 0.808),
                 (0.924, 1.651, 2.019), (-0.414, 1.604, 1.484)]
EMITTER1_RADIANCE = (10.0, 6.0, 0.5)

# studio.xml applies <translate y="0.3"/> to emitter 2; folded in here.
EMITTER2_QUAD = [(-1.646, 2.790, -3.511), (-1.774, 1.462, -4.058),
                 (-0.630, 1.700, -4.902), (-0.502, 3.027, -4.355)]
EMITTER2_RADIANCE = (20.0, 25.0, 40.0)

# Their camera: lookat origin (-1.2, 0.7, 0.0), target (0.5, 0.4, 0.5). In our
# Z-up frame the horizontal view direction is (-1.7, -0.5), so the rig is authored
# for this azimuth and gets rotated to whatever azimuth the shot uses.
SOURCE_AZ_DEG = math.degrees(math.atan2(-1.7, -0.5)) % 360.0


def _yup_to_zup(p):
    x, y, z = p
    return (x, z, y)


def _rot_z(p, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    x, y, z = p
    return (c * x - s * y, s * x + c * y, z)


def _quad_area(pts):
    def sub(a, b):
        return (a[0] - b[0], a[1] - b[1], a[2] - b[2])

    def cross(a, b):
        return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0])

    def norm(a):
        return math.sqrt(sum(c * c for c in a))
    a = norm(cross(sub(pts[1], pts[0]), sub(pts[2], pts[0]))) / 2.0
    b = norm(cross(sub(pts[2], pts[0]), sub(pts[3], pts[0]))) / 2.0
    return a + b


def _emitter_quad(name, quad_yup, radiance, center, scale, rot_deg):
    """One quad mesh with an emission shader carrying their radiance."""
    import bpy
    pts = []
    for p in quad_yup:
        q = _rot_z(_yup_to_zup(p), rot_deg)
        pts.append((center[0] + q[0] * scale,
                    center[1] + q[1] * scale,
                    center[2] + q[2] * scale))
    me = bpy.data.meshes.new(name)
    me.from_pydata(pts, [], [(0, 1, 2, 3)])
    me.validate()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)

    mat = bpy.data.materials.new(name + '_em')
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    em = nt.nodes.new('ShaderNodeEmission')
    peak = max(radiance)
    em.inputs['Color'].default_value = (radiance[0] / peak, radiance[1] / peak,
                                        radiance[2] / peak, 1.0)
    em.inputs['Strength'].default_value = peak
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    ob.data.materials.append(mat)
    # emitter planes are invisible to camera rays in their scene (black BSDF on a
    # quad that faces away); hiding them keeps stray bright rectangles out of frame
    ob.visible_camera = False
    return ob


def _neutralize(rgb, mix=1.0):
    """Pull chroma toward neutral by `mix`, holding luminance fixed.

    Matching Rec.709 luminance rather than just averaging keeps each emitter's
    contribution to overall brightness where it was, so hue is the only variable.
    mix=0 leaves their colour, mix=1 is fully white, and values in between let a
    figure keep the warm cast while getting closer to true part colours.
    """
    y = 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
    return tuple(c + (y - c) * mix for c in rgb)


def build_studio(center, diag, *, scale=1.0, warm=1.0, cool=1.0,
                 cam_az_deg=45.0, ambient=AMBIENT, exposure=1.0, white=0.0):
    """Recreate studio.xml around a subject of diagonal `diag` centred at `center`.

    scale: extra multiplier on the rig's standoff distances (their subject is one
           unit across, so 1.0 already matches).
    warm/cool: per-emitter strength multipliers for shot-by-shot adjustment; 1.0
           is their published value.
    exposure: one scalar on both emitters and the ambient. Their radiances are
           calibrated against Mitsuba's HDR film and whatever tonemap made the
           paper figure; Blender's view transform is a different curve, so the
           overall level needs a single stop adjustment while the *ratios* -- which
           are what the lighting design actually is -- stay exactly theirs.
    """
    import bpy
    from . import materials

    s = diag * scale
    rot = cam_az_deg - SOURCE_AZ_DEG

    bg_path = os.path.normpath(BG_OBJ)
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=bg_path, up_axis='Z', forward_axis='Y')
    bg = [o for o in bpy.data.objects if o not in before]
    for o in bg:
        o.scale = (s, s, s)
        o.rotation_euler = (0.0, 0.0, math.radians(rot))
        o.location = (center[0], center[1], center[2] - 0.5 * diag)
        materials.assign_material(o, materials.diffuse_realistic(
            'studio_bg', BG_ALBEDO, roughness=1.0))

    r1 = _neutralize(EMITTER1_RADIANCE, white) if white else EMITTER1_RADIANCE
    r2 = _neutralize(EMITTER2_RADIANCE, white) if white else EMITTER2_RADIANCE
    lights = [
        _emitter_quad('studio_emitter1', EMITTER1_QUAD,
                      tuple(c * warm * exposure for c in r1),
                      (center[0], center[1], center[2] - 0.5 * diag), s, rot),
        _emitter_quad('studio_emitter2', EMITTER2_QUAD,
                      tuple(c * cool * exposure for c in r2),
                      (center[0], center[1], center[2] - 0.5 * diag), s, rot),
    ]
    from . import world as world_mod
    world_mod.set_world_color(strength=ambient * exposure)
    bpy.context.scene.render.film_transparent = False
    return bg, lights
