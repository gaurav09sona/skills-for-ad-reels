"""Pre-built furniture primitives for BlenderMCP build scripts.

Paste this file's contents at the top of a build script, or exec it, and call the
public functions below. Every one of them applies the object scale, applies its
own modifiers and leaves the object with `scale == (1, 1, 1)`, so the next Bevel
or Boolean behaves.

Two conventions run through all of them:

- `size` is the FULL extent on each axis, not a half-extent and not a multiplier.
  `size=(0.7, 0.7, 0.6)` is 70 cm by 70 cm by 60 cm.
- `location` is the centre of the shape, except for `half_sphere` and
  `quarter_sphere`, where it is the centre of the flat cut face - so passing
  `z=0` stands the dome on the floor. `triangle` and `triangle_prism` take world
  points instead and have no location argument at all.
"""

import bpy
import bmesh
import math


def _activate(obj):
    """modifier_apply and transform_apply both work on the ACTIVE object, and it
    has to be selected as well - selecting without activating silently no-ops."""
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def _apply_scale(obj):
    """Bake the object scale into the mesh. Do this before any Bevel, Boolean or
    Solidify - all three work in local space, so a leftover scale of 0.2 turns an
    even 0.02 chamfer into a 0.004 one on that axis."""
    _activate(obj)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)


def _apply_modifier(obj, mod):
    _activate(obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)


def _boolean_cut(target, cutter):
    """Difference `cutter` out of `target`, apply it, and delete the cutter."""
    mod = target.modifiers.new(name="Cut", type='BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cutter
    mod.solver = 'EXACT'
    # The solver reads the cutter's EVALUATED transform; force the update or a
    # cutter that was just moved by assignment may still be seen at its old place
    bpy.context.view_layer.update()
    _apply_modifier(target, mod)
    bpy.data.objects.remove(cutter, do_unlink=True)


def _bevel(obj, width, segments, angle=30):
    bevel = obj.modifiers.new(name="Bevel", type='BEVEL')
    bevel.width = width
    bevel.segments = segments
    bevel.limit_method = 'ANGLE'
    bevel.angle_limit = math.radians(angle)
    bevel.use_clamp_overlap = True
    _apply_modifier(obj, bevel)
    return obj


def _shade_auto_smooth(obj, angle=40):
    """Smooth the curved faces but keep the flat cut faces crisp. Set use_smooth
    on the polygons rather than calling shade_smooth() - that operator works on
    the selection, which a Boolean step has already thrown away."""
    for poly in obj.data.polygons:
        poly.use_smooth = True
    if hasattr(obj.data, "use_auto_smooth"):       # Blender 4.0 and earlier
        obj.data.use_auto_smooth = True
        obj.data.auto_smooth_angle = math.radians(angle)
    else:                                           # Blender 4.1+
        _activate(obj)
        bpy.ops.object.shade_auto_smooth(angle=math.radians(angle))


def _cutter_box(name, location, size):
    """Axis-aligned box used only to Boolean something away. `size` is the FULL
    extent on each axis, and it must overshoot the target on every side."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    _apply_scale(obj)
    return obj


def rounded_cube(name="RoundedCube", location=(0, 0, 0), size=(1, 1, 1),
                 bevel_width=0.02, segments=3):
    """Box of full extent `size` centred on `location`, with every edge chamfered.

    The default furniture primitive: worktops, drawers, cabinet bodies, plinths,
    appliance shells. `bevel_width` around 1-2% of the smallest extent reads as a
    machined edge; anything larger starts to look like a pillow."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    _apply_scale(obj)
    return _bevel(obj, bevel_width, segments)


def half_sphere(name="HalfSphere", location=(0, 0, 0), radius=0.5, keep='TOP',
                segments=32, ring_count=16):
    """Sphere sliced through its equator; the flat cut face sits at `location`.

    keep='TOP' gives a dome standing on the floor - a lampshade, a bowl blank, a
    plushie head, a pushbutton. keep='BOTTOM' gives the same shape hanging down,
    for a rounded foot or the underside of a bathtub."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=ring_count,
                                         radius=radius, location=location)
    obj = bpy.context.active_object
    obj.name = name
    x, y, z = location
    # The cut plane sits a hair off the equator so it does not land exactly on a
    # ring of vertices, which makes the solver produce slivers along the rim
    sign = -1.0 if keep == 'TOP' else 1.0
    _boolean_cut(obj, _cutter_box(name + "Cutter",
                                  (x, y, z + sign * (radius + 0.001)),
                                  (radius * 4, radius * 4, radius * 2)))
    _shade_auto_smooth(obj)
    return obj


def quarter_sphere(name="QuarterSphere", location=(0, 0, 0), radius=0.5,
                   segments=32, ring_count=16):
    """A dome cut in half again down the middle: flat underneath and flat on -Y.

    Rotate it into a corner and it becomes a rounded corner fillet, a wall-mounted
    lamp, a bay window seat or the rolled front of a countertop end."""
    obj = half_sphere(name, location, radius, keep='TOP', segments=segments,
                      ring_count=ring_count)
    x, y, z = location
    _boolean_cut(obj, _cutter_box(name + "CutterY",
                                  (x, y - (radius + 0.001), z),
                                  (radius * 4, radius * 2, radius * 4)))
    _shade_auto_smooth(obj)
    return obj


def frustum(name="Frustum", location=(0, 0, 0), size=(1, 1, 1), top_scale=0.6,
            bevel_width=0.01, segments=2):
    """Box of full extent `size` whose +Z face is shrunk to `top_scale` of the base.

    This is the shape of a lampshade, a spotlight housing, a CRT screen bezel and
    a tapered table pedestal. top_scale > 1 flares outwards instead, which is what
    a wastebasket or a plant pot wants."""
    sx, sy, sz = size
    bm = bmesh.new()
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    bottom = [bm.verts.new(v) for v in ((-hx, -hy, -hz), (hx, -hy, -hz),
                                        (hx, hy, -hz), (-hx, hy, -hz))]
    top = [bm.verts.new((x * top_scale, y * top_scale, hz))
           for (x, y, _) in ((-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0))]
    bm.faces.new(list(reversed(bottom)))
    bm.faces.new(top)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((bottom[i], bottom[j], top[j], top[i]))

    mesh = bpy.data.meshes.new(name + "Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    # Built at the right size in bmesh, so the object scale is already 1 - nothing
    # to apply before the Bevel
    return _bevel(obj, bevel_width, segments)


def ellipse(name="Ellipse", location=(0, 0, 0), scale_x=1.0, scale_y=2.0,
            scale_z=0.2, vertices=32, bevel_width=0.01, segments=2):
    """Squashed cylinder: an ellipse of full width `scale_x` by `scale_y`, extruded
    `scale_z` tall.

    The default flat organic footprint - a rug, a bath mat, a mouse pad, a soap
    bar, an oval mirror or tabletop. Leave scale_z small and it reads as a sheet;
    raise it and it becomes a pill-shaped body."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=0.5, depth=1.0,
                                        location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (scale_x, scale_y, scale_z)
    _apply_scale(obj)
    return _bevel(obj, bevel_width, segments)


def triangle(name="Triangle", p1=(0, 0, 0), p2=(1, 0, 0), p3=(0, 0, 1)):
    """A single flat triangular face through the three points, in world space.

    The points are used as given, so the object origin stays at (0, 0, 0) - move
    the shape by choosing the points, not by setting a location afterwards."""
    mesh = bpy.data.meshes.new(name + "Mesh")
    mesh.from_pydata([tuple(p1), tuple(p2), tuple(p3)], [], [(0, 1, 2)])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def triangle_prism(name="TrianglePrism", p1=(0, 0, 0), p2=(1, 0, 0), p3=(0, 0, 1),
                   thickness=0.1, bevel_width=0.005, segments=2):
    """The triangle above given real thickness with a Solidify modifier.

    This is the gusset that stops thin furniture legs looking like wire: a corner
    brace under a tabletop, a shelf bracket, a bookend, a chair's seat support."""
    obj = triangle(name, p1, p2, p3)
    solidify = obj.modifiers.new(name="Solidify", type='SOLIDIFY')
    solidify.thickness = thickness
    # offset 0 grows the slab symmetrically about the triangle you specified;
    # the default -1 puts all of it on one side, so the brace ends up off the leg
    solidify.offset = 0.0
    _apply_modifier(obj, solidify)
    return _bevel(obj, bevel_width, segments)
