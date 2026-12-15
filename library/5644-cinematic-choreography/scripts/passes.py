"""Blender background entry point. Export auxiliary render data without editing the blend."""
import json
import sys
from pathlib import Path
import bpy
from bpy_extras.object_utils import world_to_camera_view

out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
layer = scene.view_layers[0]
layer.use_pass_z = layer.use_pass_normal = layer.use_pass_object_index = True
scene.render.use_freestyle = False
tree = bpy.data.node_groups.new('Shot passes', 'CompositorNodeTree')
scene.compositing_node_group = tree
layers = tree.nodes.new('CompositorNodeRLayers')
writer = tree.nodes.new('CompositorNodeOutputFile')
writer.directory = str(out)
writer.file_name = 'data-####'
writer.format.file_format = 'OPEN_EXR_MULTILAYER'
writer.format.color_depth = '32'
writer.file_output_items.clear()
for name, kind in [('Depth','FLOAT'), ('Normal','VECTOR'), ('IndexOB','FLOAT')]:
    writer.file_output_items.new(kind, name)
    tree.links.new(layers.outputs['Object Index' if name == 'IndexOB' and name not in layers.outputs else name], writer.inputs[name])
scene.render.filepath = str(out / 'frame-')
scene.cycles.samples = 1
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 0
ids = {}
for obj in scene.objects:
    if obj.type != 'MESH':
        continue
    root = obj
    while root.parent:
        root = root.parent
    obj.pass_index = ids.setdefault(root.name, len(ids)+1)
frames = []
for frame in range(scene.frame_start, scene.frame_end+1):
    scene.frame_set(frame)
    camera = scene.camera
    bones = []
    for obj in scene.objects:
        if not obj.parent or obj.name.split('.')[0] not in ('Waist','Head','Shoulder','Hip','Hand','Shoe'):
            continue
        points = [world_to_camera_view(scene,camera,node.matrix_world.translation) for node in (obj.parent,obj)]
        if all(p.z > 0 for p in points):
            bones.append([[p.x,1-p.y] for p in points])
    frames.append(dict(frame=frame-scene.frame_start,lens=camera.data.lens,
                       matrixWorld=[list(row) for row in camera.matrix_world],bones=bones))
(out/'camera.json').write_text(json.dumps(dict(fps=scene.render.fps,objects=ids,frames=frames)))
bpy.ops.render.render(animation=True)
