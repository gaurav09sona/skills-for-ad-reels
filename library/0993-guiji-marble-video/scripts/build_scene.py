
import bisect
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path.cwd()
DATA = json.loads((ROOT / "timing.json").read_text(encoding="utf-8"))
FPS = DATA["fps"]
DURATION = DATA["frames"] / FPS
BALL_RADIUS = 0.205
HITS = DATA["hits"]
BOUNCE_TIMES = [0.0, *HITS, DURATION + 0.25]


def surface(name, color, metallic=0.0, roughness=0.35):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    return material


def mesh_material(obj, name, material, smooth=False):
    obj.name = name
    obj.data.materials.append(material)
    if smooth:
        for polygon in obj.data.polygons:
            polygon.use_smooth = True
    return obj


def box(name, location, dims, material, bevel=0.05):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = mesh_material(bpy.context.object, name, material)
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    edge = obj.modifiers.new("Rounded edges", "BEVEL")
    edge.width = bevel
    edge.segments = 3
    normal = obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    normal.keep_sharp = True
    return obj


def cylinder(name, location, radius, depth, material, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=depth,
                                      location=location, rotation=rotation)
    obj = mesh_material(bpy.context.object, name, material)
    edge = obj.modifiers.new("Rounded edges", "BEVEL")
    edge.width = min(0.023, radius * 0.22)
    edge.segments = 3
    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj


def tube(name, points, radius, material):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, (x, y, z) in zip(spline.points, points):
        point.co = (x, y, z, 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def lathe(name, location, profile, material):
    sides = 40
    vertices = [(r * math.cos(2 * math.pi * i / sides),
                 r * math.sin(2 * math.pi * i / sides), z)
                for r, z in profile for i in range(sides)]
    faces = [(j * sides + i, j * sides + (i + 1) % sides,
              (j + 1) * sides + (i + 1) % sides, (j + 1) * sides + i)
             for j in range(len(profile) - 1) for i in range(sides)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    return mesh_material(obj, name, material, smooth=True)


def area(name, location, target, size, power, color, length=None):
    light = bpy.data.lights.new(name, "AREA")
    light.energy = power
    light.shape = "RECTANGLE"
    light.size = size
    light.size_y = length or size
    light.color = color
    obj = bpy.data.objects.new(name, light)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def track_x(t):
    return 1.56 * math.sin(t * 2 * math.pi / 3.45 + 0.25) + 0.25 * math.sin(t * 2.1)


def track_z(t):
    return 1.25 - 3.35 * t


def ball_position(t):
    x = track_x(t)
    z = track_z(t)
    i = bisect.bisect_right(BOUNCE_TIMES, t)
    a, b = BOUNCE_TIMES[i - 1:i + 1]
    u = (t - a) / (b - a)
    lift = min(0.55, 1.7 * (b - a)) * 4 * u * (1 - u)
    return x, -0.86 - 0.1 * math.sin(math.pi * u), z + lift


def mount(name, x, z, metal, end_y=-0.56):
    wall_y = 0.86
    cylinder(name, (x, 0.82, z), 0.08, 0.12, metal, (math.pi / 2, 0, 0))
    cylinder(name, (x, (wall_y + end_y) / 2, z), 0.027, wall_y - end_y, metal, (math.pi / 2, 0, 0))


def emissive(name, color):
    mat = surface(name, color, 0.20, 0.3)
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Emission Color"].default_value = (*color, 1)
    return mat, shader.inputs["Emission Strength"]


def pulse(socket, time):
    hit = time * FPS
    for frame, value in ((hit - 2, 0.12), (hit, 2.3), (hit + 1.4, 0.8), (hit + 5, 0.12)):
        socket.default_value = value
        socket.keyframe_insert(data_path="default_value", frame=frame)


def impact_bounce(obj, time):
    initial = obj.location.z
    hit = time * FPS
    for frame, delta in ((hit - 1, 0), (hit + 0.65, -0.055), (hit + 2.2, 0.018), (hit + 5, 0)):
        obj.location.z = initial + delta
        obj.keyframe_insert(data_path="location", index=2, frame=frame)


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.frame_start = 0
scene.frame_end = DATA["frames"] - 1
scene.eevee.taa_render_samples = 16
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.world = bpy.data.worlds.new("Low ambient")
scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs["Color"].default_value = (0.13, 0.15, 0.23, 1)
scene.world.node_tree.nodes.get("Background").inputs["Strength"].default_value = 0.25

steel = surface("Satin aluminium", (0.31, 0.39, 0.49), 0.78, 0.26)
screws = surface("Bright milled steel", (0.52, 0.59, 0.69), 0.76, 0.2)
rubber = surface("Black rubber", (0.017, 0.022, 0.034), 0.02, 0.52)
brass = surface("Brushed champagne brass", (0.65, 0.35, 0.09), 0.72, 0.26)
ivory = surface("Warm ivory", (0.68, 0.59, 0.45), 0.06, 0.29)
walnut = surface("Dark rosewood", (0.25, 0.070, 0.040), 0.11, 0.3)
lavender = surface("Lilac porcelain", (0.26, 0.13, 0.62), 0.20, 0.25)
wall = surface("Charcoal wall", (0.035, 0.043, 0.062), 0.05, 0.54)
wall_nodes = wall.node_tree.nodes
noise = wall_nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 82
coords = wall_nodes.new("ShaderNodeTexCoord")
rough = wall_nodes.new("ShaderNodeBump")
rough.inputs["Strength"].default_value = 0.08
rough.inputs["Distance"].default_value = 0.009
wall.node_tree.links.new(coords.outputs["Object"], noise.inputs["Vector"])
wall.node_tree.links.new(noise.outputs["Fac"], rough.inputs["Height"])
wall.node_tree.links.new(rough.outputs["Normal"], wall_nodes.get("Principled BSDF").inputs["Normal"])
bottom = math.floor(track_z(DURATION)) - 7
top = 8
box("Charcoal backdrop", (0, 1.09, (bottom + top) / 2), (18, 0.45, top - bottom), wall)
for z in range(3, bottom - 1, -7):
    area("Softbox", (-3.2, -4.5, z + 2.5), (0, 0, z), 4.2, 310, (0.78, 0.86, 1.0), 5.8)
    area("Warm reflection", (3.9, -2.4, z - 0.9), (0, 0, z), 2.5, 145, (1.0, 0.75, 0.54), 5.5)

for index, t in enumerate(HITS):
    x, y, z = ball_position(t)
    top = z - BALL_RADIUS
    family = min(3, int(t * 4 / DURATION))
    name = f"Impact {index:02d}"
    if family == 0:
        side = 1 if x < 0 else -1
        box(name + " key mount", (x + 0.23 * side, -0.02, top - 0.115),
            (0.90, 1.52, 0.15), rubber)
        key = box(name + " ivory key", (x, y + 0.15, top - 0.04),
                  (0.54, 0.57, 0.08), ivory, 0.034)
        box(name + " guide key", (x + 0.40 * side, y + 0.21, top - 0.075),
            (0.20, 0.43, 0.09), rubber, 0.028)
        mount(name + " steel backplate", x, top - 0.14, steel)
        color = (0.75, 0.45, 0.22)
    elif family == 1:
        key = lathe(name + " brass chime", (x, y + 0.035, top),
                    [(0.015, 0), (0.085, 0), (0.11, -0.068), (0.18, -0.158),
                     (0.225, -0.19), (0.226, -0.218), (0.203, -0.225),
                     (0.15, -0.205), (0.10, -0.13), (0.045, -0.058), (0.015, -0.058)], brass)
        tube(name + " chime support", [(x, 0.85, top - 0.14), (x, y + 0.30, top - 0.14),
                                      (x, y + 0.09, top - 0.045)], 0.027, steel)
        mount(name + " steel backplate", x, top - 0.14, steel)
        color = (0.90, 0.49, 0.14)
    elif family == 2:
        width = 0.60 + 0.10 * math.sin(1.4 * index)
        box(name + " bar support", (x, -0.05, top - 0.175), (width * 0.90, 1.40, 0.12), steel, 0.03)
        key = box(name + " rosewood tone bar", (x, y + 0.17, top - 0.042),
                  (width, 0.69, 0.084), walnut, 0.033)
        for dx in (-width * 0.37, width * 0.37):
            cylinder(name + " bar fastener", (x + dx, y + 0.12, top + 0.004), 0.037, 0.014, screws)
        color = (1.0, 0.26, 0.15)
    else:
        mount(name + " drum mount", x, top - 0.16, steel)
        cylinder(name + " tom shell", (x, y + 0.04, top - 0.15), 0.29, 0.25, lavender)
        cylinder(name + " chrome rim", (x, y + 0.04, top - 0.032), 0.298, 0.045, screws)
        key = cylinder(name + " drum head", (x, y + 0.04, top - 0.018), 0.269, 0.036, ivory)
        color = (0.45, 0.25, 1.0)
    impact_bounce(key, t)
    indicator, socket = emissive(name + " light", color)
    cylinder(name + " small impact indicator", (x, y - 0.28, top - 0.057),
             0.037, 0.018, indicator, (math.pi / 2, 0, 0))
    pulse(socket, t)

for index, (a, b) in enumerate(zip([0.0, *HITS], [*HITS, DURATION + 0.10])):
    if b - a < 0.39:
        continue
    t0, t1 = a + 0.11, b - 0.09
    for side in (-1, 1):
        rail = []
        for step in range(25):
            t = t0 + (t1 - t0) * step / 24
            x, y, z = ball_position(t)
            rail.append((x, y + side * 0.133, z - 0.182))
        tube(f"Rail {index} {side}", rail, 0.027, screws)
    for step in range(4):
        t = t0 + (t1 - t0) * step / 3
        x, y, z = ball_position(t)
        tube("Rail crossbar", [(x, y - 0.139, z - 0.190), (x, y + 0.139, z - 0.190)], 0.021, steel)
        if step in (1, 3):
            mount("Rail bracket", x, z - 0.195, steel, y + 0.13)

purple = surface("Violet glass marble", (0.18, 0.055, 0.56), 0.22, 0.12)
violet_shader = purple.node_tree.nodes.get("Principled BSDF")
violet_shader.inputs["Coat Weight"].default_value = 0.7
violet_shader.inputs["Coat Roughness"].default_value = 0.08
violet_shader.inputs["Emission Color"].default_value = (0.14, 0.015, 0.40, 1)
violet_shader.inputs["Emission Strength"].default_value = 0.26
stripe = surface("Marble pearl stripe", (0.75, 0.64, 0.94), 0.35, 0.13)
bpy.ops.mesh.primitive_uv_sphere_add(segments=56, ring_count=32, radius=BALL_RADIUS)
ball = mesh_material(bpy.context.object, "Marble", purple, smooth=True)
for offset in (-0.075, 0.075):
    ring_radius = math.sqrt(BALL_RADIUS ** 2 - offset ** 2) + 0.0005
    ring = tube("Pearlescent stripe",
                [(ring_radius * math.cos(i * math.tau / 64), ring_radius * math.sin(i * math.tau / 64), offset)
                 for i in range(65)], 0.006, stripe)
    ring.parent = ball

camera_data = bpy.data.cameras.new("Vertical camera")
camera_data.type = "ORTHO"
camera_data.ortho_scale = 7.95
camera = bpy.data.objects.new("Vertical camera", camera_data)
scene.collection.objects.link(camera)
scene.camera = camera
for frame in range(scene.frame_end + 1):
    t = frame / FPS
    ball.location = ball_position(t)
    ball.rotation_euler = (t * 5.2, 0.55 + math.sin(t * 0.95) * 0.5, t * 2.0)
    ball.keyframe_insert(data_path="location", frame=frame)
    ball.keyframe_insert(data_path="rotation_euler", frame=frame)
    x, z = track_x(t + 0.30) * 0.20, track_z(t) - 0.82
    camera.location = (x + 2.05, -12, z + 4.65)
    camera.rotation_euler = (Vector((x, -0.15, z)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.keyframe_insert(data_path="location", frame=frame)
    camera.keyframe_insert(data_path="rotation_euler", frame=frame)

tree = bpy.data.node_groups.new("Soft highlight", "CompositorNodeTree")
scene.compositing_node_group = tree
tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
layer = tree.nodes.new("CompositorNodeRLayers")
glare = tree.nodes.new("CompositorNodeGlare")
glare.inputs["Type"].default_value = "Bloom"
glare.inputs["Threshold"].default_value = 1.25
glare.inputs["Strength"].default_value = 0.25
output = tree.nodes.new("NodeGroupOutput")
tree.links.new(layer.outputs["Image"], glare.inputs["Image"])
tree.links.new(glare.outputs["Image"], output.inputs["Image"])

if "--" in sys.argv and "preview" in sys.argv[sys.argv.index("--") + 1:]:
    scene.frame_set(round(HITS[0] * FPS))
    scene.render.filepath = str(ROOT / "preview.png")
    bpy.ops.render.render(write_still=True)
else:
    scene.render.filepath = str(ROOT / "frame_")
    bpy.ops.render.render(animation=True)
