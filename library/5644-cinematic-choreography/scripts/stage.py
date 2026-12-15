"""Build a keyframed Blender shot from a compiled cinematic-choreography film."""
import hashlib
import json
import math
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from camera_path import camera_keys
import bpy
from mathutils import Vector

source, destination, treatment, width, selection = sys.argv[sys.argv.index('--') + 1:]
film = json.loads(Path(source).read_text())
output = Path(destination)
ink = treatment == 'ink'
natural = treatment == 'natural'


def material(color):
    if color in materials:
        return materials[color]
    mat = bpy.data.materials.new(color)
    rgb = tuple((int(color[i:i+2], 16) / 255) ** 2.2 for i in (1, 3, 5))
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    shader = nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*rgb, 1)
    shader.inputs['Roughness'].default_value = .52
    if ink:
        # Two-tone illustration with a stable, world-space key and paper highlights.
        geometry = nodes.new('ShaderNodeNewGeometry')
        dot = nodes.new('ShaderNodeVectorMath')
        dot.operation = 'DOT_PRODUCT'
        dot.inputs[1].default_value = (-.5, -.45, .74)
        links.new(geometry.outputs['Normal'], dot.inputs[0])
        tone = nodes.new('ShaderNodeValToRGB')
        tone.color_ramp.interpolation = 'CONSTANT'
        shadow, light = tone.color_ramp.elements
        shadow.color = (*(v*.44+b for v,b in zip(rgb,(.012,.012,.045))), 1)
        light.position = .28
        light.color = (*rgb, 1)
        highlight = tone.color_ramp.elements.new(.88)
        highlight.color = (*(min(1, v*1.14+.04) for v in rgb), 1)
        links.new(dot.outputs['Value'], tone.inputs[0])
        links.new(tone.outputs[0], shader.inputs['Base Color'])
        shader.inputs['Roughness'].default_value = 1
    if natural:
        noise = nodes.new('ShaderNodeTexNoise')
        coords = nodes.new('ShaderNodeTexCoord')
        stretch = nodes.new('ShaderNodeVectorMath')
        stretch.operation = 'MULTIPLY'
        stretch.inputs[1].default_value = (1.3, 1.3, 16)
        links.new(coords.outputs['Generated'], stretch.inputs[0])
        links.new(stretch.outputs[0], noise.inputs[0])
        noise.inputs['Scale'].default_value = 3.5
        noise.inputs['Detail'].default_value = 3
        grain = nodes.new('ShaderNodeValToRGB')
        wood = (.58, .29, .104)
        low, high = grain.color_ramp.elements
        low.position, high.position = .32, .68
        low.color = (*(v*.26 for v in rgb), 1)
        high.color = (*(v*.62+b*.6 for v,b in zip(rgb,wood)), 1)
        links.new(noise.outputs['Fac'], grain.inputs[0])
        links.new(grain.outputs[0], shader.inputs['Base Color'])
        shader.inputs['Roughness'].default_value = .32
        bump = nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = .24
        bump.inputs['Distance'].default_value = .014
        links.new(noise.outputs['Fac'], bump.inputs['Height'])
        links.new(bump.outputs['Normal'], shader.inputs['Normal'])
    materials[color] = mat
    return mat


def group(name, parent=None, location=(0, 0, 0)):
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    obj.parent = parent
    obj.location = location
    return obj


def shape(parent, name, pos, scale, color, box=False):
    if box:
        bpy.ops.mesh.primitive_cube_add(size=2)
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14)
    obj = bpy.context.object
    obj.name = name
    obj.parent = parent
    obj.location = pos
    obj.scale = scale
    obj.data.materials.append(material(color))
    if not box:
        for face in obj.data.polygons:
            face.use_smooth = True
    return obj


def key(obj, path, value, frame):
    setattr(obj, path, value)
    obj.keyframe_insert(data_path=path, frame=frame)


def performer(root, actor):
    skin, dark = '#c7875e', '#292239'
    torso = group('Waist', root, (0, 0, .68))
    shape(torso, 'Coat', (0, 0, .33), (.32, .22, .44), actor['color'])
    shape(torso, 'Scarf', (0, 0, .6), (.3, .24, .1), '#ffc54b')
    head = group('Head', torso, (0, 0, .87))
    shape(head, 'Face', (0, 0, 0), (.34, .3, .34), skin)
    shape(head, 'Nose', (0, -.303, -.02), (.052, .045, .048), '#b56346')
    shape(head, 'Brim', (0, .02, .215), (.46, .4, .045), '#be702d')
    shape(head, 'Hat', (0, .02, .29), (.32, .29, .16), '#edac42')
    for side in [-1, 1]:
        shape(head, 'Ear', (.322*side, 0, 0), (.064, .048, .08), skin)
        hair = shape(head, 'Hair', (.303*side, -.046, .127), (.053, .11, .113), dark)
        grey = shape(head, 'Silver', hair.location, (.06, .12, .12), '#e4dccb')
        moustache = shape(head, 'Whiskers', (.085*side, -.297, -.077), (.105, .034, .04), '#f2e9db')
        moustache.rotation_euler.y = side*.25
        eye = group('Lid', head, (.132*side, -.268, .035))
        shape(eye, 'Eye', (0, 0, 0), (.072, .042, .087), '#fffbec')
        pupil = shape(eye, 'Pupil', (0, -.036, 0), (.037, .019, .05), dark)
        brow = shape(head, 'Brow', (.135*side, -.26, .14), (.074, .019, .016), dark)
        lip = shape(head, 'Mouth', (.043*side, -.278, -.115), (.052, .016, .012), dark)
        arm = group('Shoulder', torso, (.294*side, 0, .48))
        shape(arm, 'Sleeve', (0, 0, -.19), (.096, .105, .265), actor['color'])
        shape(arm, 'Hand', (0, 0, -.465), (.092, .091, .111), skin)
        leg = group('Hip', root, (.133*side, 0, .7))
        shape(leg, 'Trouser', (0, 0, -.28), (.114, .117, .34), '#334859')
        shape(leg, 'Shoe', (0, -.052, -.61), (.123, .185, .09), dark)
        for pose in actor['poses']:
            f = pose['frame'] + 1
            age = max(.001, pose['age'])
            key(grey, 'scale', Vector((.096, .185, .155)) * age, f)
            key(moustache, 'scale', Vector((.11, .036, .047)) * age, f)
            key(eye, 'scale', (1, 1, max(.04, 1-pose['blink'])), f)
            key(pupil, 'location', (.052*(pose['gaze']-.5), -.036, 0), f)
            key(brow, 'rotation_euler', (0, side*pose['smile']*.22, 0), f)
            key(lip, 'rotation_euler', (0, -side*pose['smile']*.46, 0), f)
            key(arm, 'rotation_euler', (math.radians(side*pose['stride']), -side*math.radians(9+pose['reach']*(1 if side==1 else .12)), 0), f)
            key(leg, 'rotation_euler', (-side*math.radians(pose['stride']), 0, 0), f)
    for pose in actor['poses']:
        key(torso, 'rotation_euler', (math.radians(pose['lean']+pose['age']*7), 0, 0), pose['frame']+1)


def build(actor):
    root = group(actor['id'])
    color = actor['color']
    kind = actor['kind']
    if kind == 'performer':
        performer(root, actor)
    elif kind == 'tree':
        shape(root, 'Trunk', (0, 0, 1), (.155, .15, 1.06), '#74452c')
        for side in [-1, 1]:
            branch = shape(root, 'Branch', (side*.28, 0, 1.46), (.074, .08, .53), '#74452c')
            branch.rotation_euler.y = side*.7
        for x, y, z, radius in [(0, 0, 2.5, .8), (-.62, 0, 2, .68), (.65, .02, 2, .64), (.06, -.37, 2, .59)]:
            shape(root, 'Leaves', (x, y, z), (radius, radius, radius*.93), color)
        for i in range(7):
            shape(root, 'Fruit', (math.sin(i*2.4)*.85, -.67, 1.89+.29*math.cos(i*2.4)), (.095,)*3, '#fb4925')
    elif kind == 'arch':
        for x in [-1, 1]:
            shape(root, 'Post', (x, 0, 1.5), (.23, .16, 1.5), color, True)
        shape(root, 'Lintel', (0, 0, 2.9), (1.35, .18, .18), color, True)
    elif kind == 'model':
        asset = actor['model']
        path = Path(source).parent / asset['file']
        if path.suffix.lower() != '.glb' or hashlib.sha256(path.read_bytes()).hexdigest() != asset['sha256']:
            raise ValueError('Missing or changed GLB')
        existing = set(scene.objects)
        bpy.ops.import_scene.gltf(filepath=str(path))
        for obj in set(scene.objects)-existing:
            if not obj.parent:
                obj.parent = root
    else:
        shape(root, kind, (0, 0, .5), (.5,)*3, color, kind == 'box')
    for pose in actor['poses']:
        f = pose['frame']+1
        key(root, 'location', pose['position'], f)
        key(root, 'scale', (pose['size'],)*3, f)
        key(root, 'rotation_euler', (0, 0, math.radians(pose['yaw'])), f)


for index, shot in enumerate(film['shots']):
    if shot['route'] != 'staged' or selection not in ('all', shot['id']):
        continue
    folder = output / f'{index:03}'
    folder.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    materials = {}
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 4 if natural else 2
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 2
    scene.render.use_persistent_data = True
    scene.render.resolution_x = int(width)
    x, y = map(int, film['aspect'].split(':'))
    scene.render.resolution_y = 2*round(int(width)*y/x/2)
    scene.render.resolution_percentage = 100
    scene.render.fps = film['fps']
    scene.frame_end = shot['frames']
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = str(folder / 'frame-')
    scene.world = bpy.data.worlds.new('Sky')
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes.get('Background')
    environment = film.get('environment', {})
    if 'sky' in environment:
        sky.inputs[0].default_value = material(environment['sky']).diffuse_color
    scene.view_settings.view_transform = 'Standard' if ink else 'AgX'
    if ink:
        scene.render.use_freestyle = True
        lines = scene.view_layers[0].freestyle_settings.linesets
        line = lines[0] if len(lines) else lines.new("Contours")
        if not line.linestyle:
            line.linestyle = bpy.data.linestyles.new("Ink")
        line.linestyle.color = (.025, .016, .042)
        line.linestyle.thickness = 1.65
        scene.render.line_thickness = max(.65, int(width)/400)
    bpy.ops.object.light_add(type='SUN', location=(-4, -4, 7))
    sun = bpy.context.object
    sun.rotation_euler = (1.08, -.79, -.65) if natural else (.52, -.58, -.35)
    sun.data.angle = .19
    sun.data.color = (1, .63, .32) if natural else (1, .79, .58)
    bpy.ops.object.camera_add()
    scene.camera = camera = bpy.context.object
    camera.data.sensor_fit = 'HORIZONTAL'
    target = group('Focus')
    aim = camera.constraints.new(type='TRACK_TO')
    aim.target, aim.track_axis, aim.up_axis = target, 'TRACK_NEGATIVE_Z', 'UP_Y'
    if natural:
        camera.data.dof.use_dof = True
        camera.data.dof.focus_object = target
        camera.data.dof.aperture_fstop = .65
    for k in camera_keys(shot):
        f = k['frame']+1
        key(camera, 'location', k['position'], f)
        key(target, 'location', k['target'], f)
        key(camera.data, 'lens', k['lens'], f)
        key(sun.data, 'energy', k['daylight']*(8 if natural else 4), f)
        key(sky.inputs[1], 'default_value', .11+k['daylight']*(.21 if natural else .62), f)
    if 'ground' in environment:
        shape(None, 'Ground', (0, 0, -.05), (60, 60, .05), environment['ground'], True)
    if 'hills' in environment:
        for i in range(-5, 6):
            shape(None, 'Hill', (i*4, 10+abs(i), -.4), (5, 5, 2.3+math.sin(i*4)), environment['hills'])
    for actor in shot['actors']:
        build(actor)
    for cue in shot['cues']:
        scene.timeline_markers.new(cue['action'], frame=cue['frame']+1)
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/'source.blend'))
    bpy.ops.render.render(animation=True)
