---
name: blender-furniture
description: Model furniture in Blender through the BlenderMCP socket. Load when asked to build furniture assets in Blender or other similar 3D objects.
---

## Connecting

BlenderMCP's addon opens a JSON socket on `localhost:9876`. The MCP tools load
at session start, so if the server was registered mid-session they will not be
in your tool list — talk to the socket directly instead. It is the same channel:

```python
import json, socket
def send(cmd, params=None, timeout=900.0):
    s = socket.socket(); s.settimeout(timeout); s.connect(("localhost", 9876))
    s.sendall(json.dumps({"type": cmd, "params": params or {}}).encode())
    buf = b""
    while True:
        buf += s.recv(65536)
        try: return json.loads(buf.decode())
        except json.JSONDecodeError: continue

def run(code):
    return send("execute_code", {"code": code})
```

# Using Blender's modelling operations

Use loop cut, inset and extrusion operations instead of writing the vertex and face data directly.

If you need to model something that doesn't look like any of the primitives provided by Blender or here
look into this example:

[Example](references/edit_ops_nightstand.py)

# Soft modelling

Use subdivision surface modifier on level 2 by default with smooth shading.
Use Catmull-Clark method.
Add loop cuts and extrude faces to create organic shapes. 
Use edge crease to make an edge appear sharper.

Example with a slime RPG game character made out of a cube with a flat bottom part 
created by setting edge crease high on the bottom and a horizontal loop cut 
in the 1/3 of the model that controls the shape of the character.

```python
import bpy
import bmesh

# Clear scene
for obj in bpy.data.objects[:]:
    bpy.data.objects.remove(obj, do_unlink=True)

# Create mesh and object
mesh = bpy.data.meshes.new("SlimeMesh")
slime = bpy.data.objects.new("SlimeCharacter", mesh)
bpy.context.collection.objects.link(slime)
bpy.context.view_layer.objects.active = slime

# The body: a 2x2x2 cube with one horizontal loop cut through it. Twelve
# vertices and ten faces, none of them typed in by hand.
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=2.0)

# The loop cut (Ctrl+R in the editor). Subdividing the four edges that run
# parallel to Z splits the ring of side faces they span with a new horizontal
# loop; the top and bottom faces are not touched, because none of their edges
# are in the list.
#
# use_grid_fill is not optional. Without it the ops only drops midpoint
# vertices in, the side faces stay as n-gons, and the loop never closes - so
# there is nothing for the crease or a later inset to follow.
#
# bpy.ops.mesh.loopcut_slide is the interactive equivalent, but it is a MODAL
# operator: it wants a 3D viewport and a live mouse position, so it cannot be
# driven over the BlenderMCP socket. The bmesh ops take an explicit edge list
# instead, which is what makes them scriptable.
vertical = [e for e in bm.edges
            if abs(e.verts[0].co.x - e.verts[1].co.x) < 1e-6
            and abs(e.verts[0].co.y - e.verts[1].co.y) < 1e-6]
bmesh.ops.subdivide_edges(bm, edges=vertical, cuts=1, use_grid_fill=True)

# Edge slide. The cut lands halfway up; sliding it down to a third of the way
# up the body puts the widest point low and gives the character its heavy,
# settled slime silhouette. This height is the single number that controls that
# shape - raise it towards 1 for a tall, tapering creature instead - so it is
# written as its own step, where it is obvious to reach for.
WAIST = -1.0 / 3.0
for v in bm.verts:
    if abs(v.co.z) < 1e-6:
        v.co.z = WAIST

# Update mesh
bm.to_mesh(mesh)
bm.free()
mesh.update()

# Apply smooth shading
for poly in mesh.polygons:
    poly.use_smooth = True

# Add Subdivision Surface modifier (Catmull-Clark, level 2)
subsurf = slime.modifiers.new(name="Subdivision", type='SUBSURF')
subsurf.levels = 2
subsurf.render_levels = 2
subsurf.subdivision_type = 'CATMULL_CLARK'

# Create or get the crease_edge attribute (Blender 4.0+)
if 'crease_edge' not in mesh.attributes:
    crease_attr = mesh.attributes.new(name='crease_edge', type='FLOAT', domain='EDGE')
else:
    crease_attr = mesh.attributes['crease_edge']

# Set edge crease on the bottom face's edges (0.5 strength for subtle effect).
#
# Select them by requiring BOTH ends to sit on the bottom, not by testing the
# edge's average height against a threshold. A midpoint test is quietly coupled
# to where the loop cut sits: with WAIST at -1/3 the four lower vertical edges
# average -0.67, so a "< -0.5" rule creases those too and the slime grows a
# hard flared skirt with sharp corners - it reads as a helmet rather than a
# blob. Asking for the edges that lie IN the bottom face says what is meant and
# keeps working wherever the loop is slid to.
crease_data = crease_attr.data
for edge_idx, edge in enumerate(mesh.edges):
    v0, v1 = mesh.vertices[edge.vertices[0]], mesh.vertices[edge.vertices[1]]
    if v0.co.z < -0.999 and v1.co.z < -0.999:  # both ends on the base, Z = -1
        crease_data[edge_idx].value = 0.5
```

Remember to apply the modifiers in the export settings.

# Shrinkwrap modifier

When adding details using planes, circles and other flat meshes you can use the Shrinkwrap
modifier - it keeps them at a given distance from a surface and avoids visual glitches.
Remember to apply the modifiers in the export settings.

Examples of those objects:
- technical details like lines, labels or thin buttons
- eyes and other facial features of cartoon characters

Simple example of an old computer screen modeled out of a cube and a black plane representing the screen. The plane has a Shrinkwrap modifier applied on it.

The plane is placed only roughly in front of the cube's face - it does not need to
line up with it exactly, since the Shrinkwrap modifier snaps every vertex onto the
nearest point of the target surface and then pushes it back out by `offset`. 

```python
import bpy

# Clear scene
for obj in bpy.data.objects[:]:
    bpy.data.objects.remove(obj, do_unlink=True)

# Monitor body - a boxy CRT-style cube, screen face towards -Y
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 0))
body = bpy.context.active_object
body.name = "MonitorBody"
body.scale = (1.0, 0.9, 0.8)
bpy.context.view_layer.objects.active = body
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

mat_body = bpy.data.materials.new(name="MonitorPlastic")
mat_body.use_nodes = True
mat_body.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.75, 0.73, 0.68, 1)
mat_body.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
body.data.materials.append(mat_body)

# Screen - a flat plane roughly in front of the body's front face, NOT
# precisely matched to it (that is the point of the Shrinkwrap modifier)
bpy.ops.mesh.primitive_plane_add(size=1.4, location=(0, -0.9, 0))
screen = bpy.context.active_object
screen.name = "Screen"
screen.rotation_euler = (1.5708, 0, 0)  # plane default normal +Z -> rotate to face -Y

mat_screen = bpy.data.materials.new(name="ScreenBlack")
mat_screen.use_nodes = True
mat_screen.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.01, 0.01, 0.01, 1)
mat_screen.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.2
screen.data.materials.append(mat_screen)

# Shrinkwrap modifier: snaps the screen plane onto the body's surface, offset
# outward by a small constant distance so it hugs the face without z-fighting
# or poking through it
shrinkwrap = screen.modifiers.new(name="Shrinkwrap", type='SHRINKWRAP')
shrinkwrap.target = body
shrinkwrap.wrap_method = 'NEAREST_SURFACEPOINT'
shrinkwrap.wrap_mode = 'OUTSIDE'
shrinkwrap.offset = 0.02
```

# Trash, papers, clothing, plushies - Displacement modifier

This is a sample stack used to add Displacement to a cube which was scaled down along Z axis.
You can imagine it as a crumpled piece of paper of width and length equal to 1.

```
Subdivision Surface 
Simple
level 3
```

```
Displace
direction z (for non-flat objects it'd be normal)
strength 0.5
midlevel 0.5
Texture:
    Voronoi
    distance method: actual distance
    intensity 1
    size 1.1
    nabla 0.03
    feature weights:
    first 1
    second 0 
    third 0
    fourth 0
```

Code examples for the crumpled piece of paper mentioned earlier and a sphere of width 1.

IMPORTANT: the subdivision has to be `subdivision_type = 'SIMPLE'`. Catmull-Clark
rounds the object off *before* Displace ever sees it, so a flat sheet arrives as a
pillow and a cube arrives as a ball. SIMPLE only adds density and leaves the silhouette
alone, which is exactly what a displacement needs.

The texture is a `bpy.data.textures` datablock (the legacy texture system), not a
shader node - the Displace modifier takes nothing else. Voronoi is what makes this
read as paper: its cells become creased facets. A Clouds/noise texture in the same
slot gives soft dunes instead of folds.

Both examples below were run through BlenderMCP and screenshotted from three angles
(`paper_*.png`, `trashball_*.png`) to confirm the surface stays connected and
the object keeps its intended size.

## Crumpled piece of paper

```python
import bpy

# Clear scene
for obj in bpy.data.objects[:]:
    bpy.data.objects.remove(obj, do_unlink=True)

# The sheet: a default cube flattened along Z. Apply the scale - Displace works
# in local space, so a leftover Z scale of 0.056 would squash the crumple back
# down by that same factor and the sheet would come out nearly flat.
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 0))
paper = bpy.context.active_object
paper.name = "Paper"
paper.scale = (1.0, 1.0, 0.056)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.ops.object.shade_smooth()

# Subdivision Surface, SIMPLE, level 3 - vertices for the crumple to push around
subsurf = paper.modifiers.new(name="Subdivision", type='SUBSURF')
subsurf.subdivision_type = 'SIMPLE'
subsurf.levels = 3
subsurf.render_levels = 3

tex = bpy.data.textures.new(name="PaperCrumple", type='VORONOI')
tex.distance_metric = 'DISTANCE'   # "actual distance"
tex.noise_intensity = 1.0
tex.noise_scale = 1.1              # cell size, in the object's local units
tex.nabla = 0.025
tex.weight_1 = 1.0                 # feature weights: first only
tex.weight_2 = 0.0
tex.weight_3 = 0.0
tex.weight_4 = 0.0

# Displace along Z, because the sheet is flat and all its faces point up or down.
# mid_level 0.5 makes a texture value of 0.5 mean "do not move", so the sheet
# crumples both up and down around its original plane instead of only bulging
# one way - with mid_level 0 the whole sheet lifts off the floor.
displace = paper.modifiers.new(name="Displace", type='DISPLACE')
displace.texture = tex
displace.texture_coords = 'LOCAL'
displace.direction = 'Z'
displace.mid_level = 0.5
displace.strength = 0.5

mat = bpy.data.materials.new(name="PaperWhite")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.82, 0.80, 0.75, 1)
bsdf.inputs["Roughness"].default_value = 0.85
paper.data.materials.append(mat)
```

The displacement is `(texture_value - mid_level) * strength`, so this sheet moves at
most 0.25 units either way - about an eighth of its 2-unit width. Keep that ratio in
mind when you change the object's size: strength and `noise_scale` are both in local
units and have to be scaled with it, otherwise a small object gets torn apart and a
large one comes out flat.

## Sphere of width 1 - wadded paper, a plushie, a bin bag

Same stack, two changes: `direction = 'NORMAL'` so every face moves along its own
normal rather than all of them along Z, and strength and `noise_scale` halved because
the object is half the size of the sheet above.

```python
import bpy

# Clear scene
for obj in bpy.data.objects[:]:
    bpy.data.objects.remove(obj, do_unlink=True)

# Build it at radius=0.5 rather than scaling a radius-1 sphere down: the object
# scale stays at 1, so the strength below stays in real units. Sitting at
# z=0.5 puts the ball on the floor.
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=32, ring_count=16,
                                     location=(0, 0, 0.5))
ball = bpy.context.active_object
ball.name = "TrashBall"
bpy.ops.object.shade_smooth()

# Level 2 is enough here - the sphere already has 512 faces of its own, whereas
# the sheet above started from 6
subsurf = ball.modifiers.new(name="Subdivision", type='SUBSURF')
subsurf.subdivision_type = 'SIMPLE'
subsurf.levels = 2
subsurf.render_levels = 2

tex = bpy.data.textures.new(name="BallCrumple", type='VORONOI')
tex.distance_metric = 'DISTANCE'
tex.noise_intensity = 1.0
tex.noise_scale = 0.55             # half the sheet's, for a half-size object
tex.nabla = 0.025
tex.weight_1 = 1.0
tex.weight_2 = 0.0
tex.weight_3 = 0.0
tex.weight_4 = 0.0

# NORMAL, not Z - a Z displacement moves every vertex the same way regardless of
# which side of the sphere it is on, so the same bump that pushes the top outwards
# pushes the bottom inwards, and the ball comes out sheared rather than dented
displace = ball.modifiers.new(name="Displace", type='DISPLACE')
displace.texture = tex
displace.texture_coords = 'LOCAL'
displace.direction = 'NORMAL'
displace.mid_level = 0.5
displace.strength = 0.25

mat = bpy.data.materials.new(name="PaperWhite")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.82, 0.80, 0.75, 1)
bsdf.inputs["Roughness"].default_value = 0.85
ball.data.materials.append(mat)
```

Note that a displaced object no longer measures what you built it as - this one comes
out roughly 1.02 x 1.05 x 1.10 rather than 1 x 1 x 1, because the lumps stick out past
the original radius. If something has to fit a hole or sit flush against a wall, read
the *evaluated* dimensions before you place it:

```python
deps = bpy.context.evaluated_depsgraph_get()
print(list(ball.evaluated_get(deps).dimensions))
```

Push `strength` much past a third of the radius and the dents start meeting each other
on the inside, which self-intersects the mesh - it still renders, but it will not
export or boolean cleanly.

You can also use Displacement modifier with a noise texture on planes subdivided vertically for curtains.
Or use a plane with Displacement underneath floor plane to add dirt.

# Wobbly objects like cardboard boxes

If you use Displace modifier without subdivision you can make the object appear wobbly and more realistic.

See Displacement for more details.

# Pipes, cables, hairs, plants and tentacles

In data set bevel to round and depth to 0.1.
For cables set Fill Caps to true.
For hair and similar organic objects scale curve radius to zero to create a sharp end.
IMPORTANT: Verify that the curve is sharp where you want it to be sharp and smooth where
it is just hanging or laying around without anything influencing gravity. A cable influenced
only by gravity has generally a shape of a smooth curve but when it's falling off a surface
the curve gets sharper.

IMPORTANT: a `type='BEZIER'` spline stores its control points in `bezier_points`,
not `points` (`points` is for POLY/NURBS splines and takes 4-component
`(x, y, z, w)` coordinates - using it on a Bezier spline raises
"Bezier spline cannot have points added"). And the smoothing attribute is
`handle_left_type` / `handle_right_type`, not `handle_type` - the latter
doesn't exist and raises an AttributeError. Both examples below were run
through BlenderMCP and screenshotted from three angles to confirm the mesh
is one continuous surface with no self-intersection before being written down
here.

## Cable with fill caps

```python
import bpy

# Clear scene
for obj in bpy.data.objects[:]:
    bpy.data.objects.remove(obj, do_unlink=True)

# Create a Bezier curve
curve_data = bpy.data.curves.new(name="CableData", type='CURVE')
curve_data.dimensions = '3D'
curve_obj = bpy.data.objects.new("Cable", curve_data)
bpy.context.collection.objects.link(curve_obj)

# Create the curve spline and its Bezier points
polyline = curve_data.splines.new(type='BEZIER')
bezier_points = polyline.bezier_points
bezier_points.add(3)  # 1 point exists by default, add 3 more for 4 total

# Set point positions (a sagging cable from point A to point B)
bezier_points[0].co = (-2, 0, 1)      # Start high on left
bezier_points[1].co = (-1, 0, 0.2)    # Sag down
bezier_points[2].co = (1, 0, 0.2)     # Continue sagging
bezier_points[3].co = (2, 0, 1)       # End high on right

# Make it smooth (not corner points)
for point in bezier_points:
    point.handle_left_type = 'AUTO'
    point.handle_right_type = 'AUTO'

# Configure bevel (gives the cable its round thickness)
curve_data.bevel_depth = 0.1
curve_data.bevel_resolution = 16  # Smoothness of the bevel circle
curve_data.resolution_u = 24      # Smoothness along the curve

# Fill caps at the ends
curve_data.use_fill_caps = True
```

## Hair with tapered end

A single hair, tentacle or a plant's stem tip hanging under gravity alone curls 
in **one consistent direction** - a "C", not an "S". A curve that reverses direction
partway along its length will cross back through its own earlier segments,
which reads as tangled rather than natural (verified this by rendering an
S-shaped attempt first - the isometric screenshot showed the strand crossing
itself around the midpoint).

```python
import bpy

# Clear scene
for obj in bpy.data.objects[:]:
    bpy.data.objects.remove(obj, do_unlink=True)

# Create a Bezier curve for hair
curve_data = bpy.data.curves.new(name="HairData", type='CURVE')
curve_data.dimensions = '3D'
curve_obj = bpy.data.objects.new("Hair", curve_data)
bpy.context.collection.objects.link(curve_obj)

# Position the hair strand (e.g. a point on a character's scalp)
curve_obj.location = (0.5, 0, 2)

# Create the curve spline and its Bezier points
polyline = curve_data.splines.new(type='BEZIER')
bezier_points = polyline.bezier_points
bezier_points.add(4)  # 1 point exists by default, add 4 more for 5 total

# A single, consistently-curling "C" from root to tip - gravity bends it one
# direction only. Radius sets the actual thickness at each point (bevel_depth
# below is left at 1.0 so radius reads directly as the strand's width).
bezier_points[0].co = (0, 0, 0)              # Root (at the scalp)
bezier_points[0].radius = 0.05

bezier_points[1].co = (0.15, 0.05, -0.5)
bezier_points[1].radius = 0.038

bezier_points[2].co = (0.25, 0.15, -1.05)
bezier_points[2].radius = 0.024

bezier_points[3].co = (0.2, 0.35, -1.6)
bezier_points[3].radius = 0.01

bezier_points[4].co = (0.05, 0.5, -2.05)     # Sharp tip, curling further in
bezier_points[4].radius = 0.0                # Scaled to zero - a sharp end

# Make it smooth so the curl reads as one continuous curve
for point in bezier_points:
    point.handle_left_type = 'AUTO'
    point.handle_right_type = 'AUTO'

# Configure bevel for hair
curve_data.bevel_depth = 1.0      # Base thickness multiplier (see radius above)
curve_data.bevel_resolution = 8   # Lower resolution is fine for thin hair
curve_data.resolution_u = 16      # Smooth along the strand

# Do NOT use fill caps for hair (we want an open, tapered end)
curve_data.use_fill_caps = False
```

# Furniture modelling

The biggest mistake models like you are making is leaving furniture as an unprocessed collection of cubes.

First think of the details. A table could have a tablecloth, a computer desk could have a mouse pad,
a cabinet door or a drawer needs handles. If your object has thin legs think about adding rectangular or triangular supports.

Then think about the edges. For tables and desks it makes sense to bevel the vertical edges with 4 segments per edge.

```python
import bpy
import bmesh

def bevel_vertical_edges(obj, bevel_width=0.05, segments=4):
    """Bevel only vertical edges (edges parallel to Z axis) on an object"""
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)

    # Select only vertical edges
    for edge in bm.edges:
        v0, v1 = edge.verts
        edge_vec = v1.co - v0.co
        # Vertical edges have large Z component
        if abs(edge_vec.z) > abs(edge_vec.x) * 0.9 and abs(edge_vec.z) > abs(edge_vec.y) * 0.9:
            edge.select = True
        else:
            edge.select = False

    bm.to_mesh(mesh)
    bm.free()

    # Add bevel modifier
    bevel_mod = obj.modifiers.new(name="Bevel", type='BEVEL')
    bevel_mod.width = bevel_width
    bevel_mod.segments = segments
    bevel_mod.affect = 'EDGES'

# Usage example: Create a simple box and bevel its vertical edges
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 1))
box = bpy.context.active_object
box.scale = (1.5, 1.0, 1.0)
bevel_vertical_edges(box, bevel_width=0.05, segments=4)
```

For mattresses, pillows and round plastic items use Bevel modifier with segments set to 4.

Furniture with perfectly sharp edges looks very unnatural and amateurishly modelled so after modelling it use Bevel modifier with segments set to 1. Unless it is very specific furniture that doesn't need that.

```python
import bpy
import bmesh

def bevel_vertical_edges(obj, bevel_width=0.05, segments=4):
    """Bevel only vertical edges (edges parallel to Z axis)"""
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)

    for edge in bm.edges:
        v0, v1 = edge.verts
        edge_vec = v1.co - v0.co
        if abs(edge_vec.z) > abs(edge_vec.x) * 0.9 and abs(edge_vec.z) > abs(edge_vec.y) * 0.9:
            edge.select = True
        else:
            edge.select = False

    bm.to_mesh(mesh)
    bm.free()

    bevel_mod = obj.modifiers.new(name="Bevel", type='BEVEL')
    bevel_mod.width = bevel_width
    bevel_mod.segments = segments
    bevel_mod.affect = 'EDGES'

# Table dimensions: 1.2 units tall, tabletop 0.1 thick, legs 1.1 tall reaching the table
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 1.15))
table_top = bpy.context.active_object
table_top.name = "TableTop"
table_top.scale = (1.5, 1.0, 0.05)
bevel_vertical_edges(table_top, bevel_width=0.05, segments=4)

# Create table legs - thin (0.08) at corners, 1.1 units tall
leg_height = 1.1
leg_x = 1.3
leg_y = 0.8
leg_size = 0.08

for x in [-leg_x, leg_x]:
    for y in [-leg_y, leg_y]:
        bpy.ops.mesh.primitive_cube_add(size=2, location=(x, y, leg_height/2))
        leg = bpy.context.active_object
        leg.name = "TableLeg"
        leg.scale = (leg_size/2, leg_size/2, leg_height/2)
        bevel_vertical_edges(leg, bevel_width=0.02, segments=2)

```

Remember to apply the modifiers in the export settings.

# Furniture materials

Use procedural textures. Decide first what each material represents: metal, plastic, wood or fabric. Use grain with high contrast on fabric materials, make metal reflective, and create a procedural wood texture.

Combine multiple materials in one piece of furniture. A desk might have metal legs, wooden top and the sides wrapped with plastic in a different color. For adding sides made out of a different material you can create a copy of the existing part and scale it in X and Y axis.

# Furniture holes and cavities

Never use a dark flat shape to signify a hole.

Use Boolean modifier with primitives like cylinders, cubes spheres or combinations of those.

Apply the Boolean modifier first and then apply techniques described in Furniture Modelling.

Build every hole into **one** cutter mesh and run **one** Boolean. One modifier
per hole is slow and much more likely to leave the mesh non-manifold.

Example of a cube with square air vents added:

```python
import bpy
import bmesh
import math
from mathutils import Matrix

# Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# The body being vented - a small cabinet, 0.9 x 0.5 x 0.8
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.4))
cabinet = bpy.context.active_object
cabinet.name = "VentedCabinet"
cabinet.scale = (0.9, 0.5, 0.8)
# Apply the scale BEFORE any Boolean or Bevel - both work in local space, so a
# leftover non-uniform scale turns an even chamfer into a stretched one.
# Name all three flags: transform_apply defaults every one of them to True.
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# Build every vent hole into ONE cutter mesh - a single Boolean is much faster
# and much more reliable than one modifier per hole
hole = 0.06     # side of a single square vent
pitch = 0.10    # centre-to-centre spacing
cols, rows = 6, 4

bm = bmesh.new()
for i in range(cols):
    for j in range(rows):
        x = (i - (cols - 1) * 0.5) * pitch
        z = 0.4 + (j - (rows - 1) * 0.5) * pitch
        # The cutter is long in Y so it pierces the whole depth of the cabinet
        bmesh.ops.create_cube(
            bm, size=1.0,
            matrix=Matrix.Translation((x, 0.0, z)) @ Matrix.Diagonal((hole, 1.0, hole, 1.0)))

cutter_mesh = bpy.data.meshes.new("VentCutterMesh")
bm.to_mesh(cutter_mesh)
bm.free()
cutter = bpy.data.objects.new("VentCutter", cutter_mesh)
bpy.context.collection.objects.link(cutter)

# Cut the holes and apply straight away - the Bevel below has to see real edges
boolean = cabinet.modifiers.new(name="Vents", type='BOOLEAN')
boolean.operation = 'DIFFERENCE'
boolean.object = cutter
boolean.solver = 'EXACT'

bpy.ops.object.select_all(action='DESELECT')
cabinet.select_set(True)
bpy.context.view_layer.objects.active = cabinet
bpy.ops.object.modifier_apply(modifier=boolean.name)
bpy.data.objects.remove(cutter, do_unlink=True)

# Now the Furniture modelling pass: chamfer everything, including the fresh
# hole edges. Clamp overlap keeps the 0.06 vents from closing up.
bevel = cabinet.modifiers.new(name="Bevel", type='BEVEL')
bevel.width = 0.008
bevel.segments = 2
bevel.limit_method = 'ANGLE'
bevel.angle_limit = math.radians(30)
bevel.use_clamp_overlap = True
```

Example of a bathtub shape made by scaling a sphere lengthwise, 
cutting it in half using a cube (Boolean modifier) 
and then adding a hole by using a copy of the half sphere (Boolean modifier). 

The bottom is flattened using another bottom cube.

After that a Bevel modifier is applied.

The cavity cutter has to stick out **above** the rim. A cutter that stops flush
with the surface leaves a sealed void, not a hole, and you will not see the
difference until you look inside.

```python
import bpy
import math

# Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)


def boolean_cut(target, cutter, name="Boolean"):
    """Difference `cutter` out of `target`, apply it, and throw the cutter away"""
    mod = target.modifiers.new(name=name, type='BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cutter
    mod.solver = 'EXACT'
    # The modifier reads the cutter's EVALUATED transform. If the cutter was
    # just moved or scaled by assignment, force the update or the solver may
    # still see it at its old place - a difference that silently does nothing.
    bpy.context.view_layer.update()
    # modifier_apply works on the active object, and it has to be selected too
    bpy.ops.object.select_all(action='DESELECT')
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def box(name, location, size):
    """Axis-aligned cutter box; size is the FULL extent on each axis"""
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return obj


# The tub blank: a sphere stretched lengthwise, 0.75 x 1.70 x 0.55 when finished
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0,
                                     location=(0, 0, 0.5))
tub = bpy.context.active_object
tub.name = "Bathtub"
tub.scale = (0.375, 0.85, 0.6)
# Apply the scale now - Boolean and Bevel both work in local space. Name all
# three flags: transform_apply defaults every one of them to True, and applying
# the location drops the origin to (0,0,0), which silently shifts every cutter
# you afterwards place relative to that origin.
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# 1. Cut the sphere in half. The cut sits a little above the equator so it does
#    not land exactly on a ring of vertices, which makes the solver produce
#    slivers along the rim.
boolean_cut(tub, box("CutterTop", (0, 0, 1.55), (3, 3, 2)), "CutTop")

# 2. Hollow it out with a copy of that half sphere, shrunk to leave a ~0.05
#    wall and raised so its open top clears the rim - that is what makes the
#    cavity an actual hole rather than a sealed void
inner = tub.copy()
inner.data = tub.data.copy()
inner.name = "CutterInner"
bpy.context.collection.objects.link(inner)
inner.scale = (0.87, 0.94, 0.91)
inner.location = (0, 0, 0.63)
boolean_cut(tub, inner, "CutCavity")

# 3. Flatten the underside so the tub stands on the floor instead of rocking
boolean_cut(tub, box("CutterBottom", (0, 0, -1.0), (3, 3, 2)), "CutBase")

# 4. Only now the Furniture modelling pass. Clamp overlap stops the 0.05 rim
#    from chamfering itself shut.
bevel = tub.modifiers.new(name="Bevel", type='BEVEL')
bevel.width = 0.02
bevel.segments = 3
bevel.limit_method = 'ANGLE'
bevel.angle_limit = math.radians(30)
bevel.use_clamp_overlap = True

# Smooth the sphere but keep the rim and the flat base crisp. Set use_smooth on
# the faces rather than calling shade_smooth() - the operator works on the
# selection, which the Boolean steps above have already thrown away.
for poly in tub.data.polygons:
    poly.use_smooth = True
if hasattr(tub.data, "use_auto_smooth"):      # Blender 4.0 and earlier
    tub.data.use_auto_smooth = True
    tub.data.auto_smooth_angle = math.radians(40)
else:                                          # Blender 4.1+
    bpy.ops.object.select_all(action='DESELECT')
    tub.select_set(True)
    bpy.context.view_layer.objects.active = tub
    bpy.ops.object.shade_auto_smooth(angle=math.radians(40))
```

Check a Boolean by counting, not by looking at the outside. Print the vertex
count before and after: if it barely changed, the cut missed. In the tub above
the cavity pass takes the mesh from 625 to 1156 vertices - that near-doubling is
the inner wall. A cutter that ends up in the wrong place still returns success
and still leaves you a plausible-looking closed shape.

# Pre-built primitives

Do not reinvent these every time. The implementations live in
[references/primitives.py](references/primitives.py) - paste that file's contents at
the top of a build script and call the functions. Every one of them already applies
the scale, applies its modifiers and leaves the object with `scale == (1, 1, 1)`,
so the next Bevel or Boolean behaves.

```python
rounded_cube(name, location, size, bevel_width=0.02, segments=3)
```
Box of full extent `size` with every edge chamfered. The default furniture
primitive: worktops, drawers, cabinet bodies, plinths, appliance shells. A
`bevel_width` around 1-2% of the smallest extent reads as a machined edge;
anything larger starts to look like a pillow.

```python
half_sphere(name, location, radius=0.5, keep='TOP', segments=32, ring_count=16)
```
Sphere sliced through its equator. `keep='TOP'` gives a dome standing on the floor -
a lampshade, a bowl blank, a plushie head, a pushbutton. `keep='BOTTOM'` gives the
same shape hanging down, for a rounded foot or the underside of a bathtub.

```python
quarter_sphere(name, location, radius=0.5, segments=32, ring_count=16)
```
That dome cut in half again down the middle: flat underneath and flat on -Y. Rotate
it into a corner and it becomes a rounded corner fillet, a wall-mounted lamp, a bay
window seat or the rolled front of a countertop end.

```python
frustum(name, location, size, top_scale=0.6, bevel_width=0.01, segments=2)
```
Box of full extent `size` whose +Z face is shrunk to `top_scale` of the base - a
lampshade, a spotlight housing, a CRT screen bezel, a tapered table pedestal.
`top_scale > 1` flares outwards instead, which is what a wastebasket or a plant
pot wants.

```python
ellipse(name, location, scale_x, scale_y, scale_z, vertices=32, bevel_width=0.01, segments=2)
```
Squashed cylinder - the default flat organic footprint: a rug, a bath mat, a mouse
pad, a soap bar, an oval mirror or tabletop. Leave `scale_z` small and it reads as
a sheet; raise it and it becomes a pill-shaped body.

```python
triangle(name, p1, p2, p3)
```
A single flat triangular face through the three world-space points. Use it as a
face to build from, not as a part on its own - it has no thickness, so it
disappears when seen edge-on and it lights badly from behind.

```python
triangle_prism(name, p1, p2, p3, thickness=0.1, bevel_width=0.005, segments=2)
```
That triangle given real thickness with a Solidify modifier. This is the gusset
that stops thin furniture legs looking like wire: a corner brace under a tabletop,
a shelf bracket, a bookend, a chair's seat support. Reach for this one whenever the
thing is a physical part.

Two conventions run through all of them, and they are the two things weak models
usually get wrong:

- **`size` is the FULL extent on each axis**, not a half-extent and not a
  multiplier. `size=(0.7, 0.7, 0.6)` is 70 cm by 70 cm by 60 cm.
- **`location` is the centre of the shape**, except for `half_sphere` and
  `quarter_sphere`, where it is the centre of the flat cut face - so passing
  `z=0` stands the dome on the floor. `triangle` and `triangle_prism` take world
  points instead and have no location argument at all.

Usage - one of each, all standing on the floor at z = 0:

```python
# Clear scene
for obj in bpy.data.objects[:]:
    bpy.data.objects.remove(obj, do_unlink=True)

rounded_cube("Worktop", location=(-1.6, -0.6, 0.3), size=(0.7, 0.7, 0.6),
             bevel_width=0.02, segments=3)
half_sphere("Dome", location=(-0.55, -0.6, 0.0), radius=0.35, keep='TOP')
quarter_sphere("CornerFillet", location=(0.5, -0.6, 0.0), radius=0.35)
frustum("Shade", location=(1.55, -0.6, 0.3), size=(0.7, 0.7, 0.6), top_scale=0.45)
ellipse("MousePad", location=(-1.6, 0.6, 0.03), scale_x=0.5, scale_y=0.8, scale_z=0.06)
triangle("FlatTri", p1=(-0.85, 0.6, 0.0), p2=(-0.25, 0.6, 0.0), p3=(-0.85, 0.6, 0.6))
triangle_prism("LegBrace", p1=(0.2, 0.6, 0.0), p2=(0.8, 0.6, 0.0), p3=(0.2, 0.6, 0.6),
               thickness=0.12)
```
