"""Loop cuts, insets and extrusions through BlenderMCP - a small nightstand.

The whole carcase is ONE cube. Everything that makes it read as furniture -
the drawer divisions, the proud drawer fronts, the panelled sides, the recessed
plinth, the tray dished into the top - is cut into that cube with the same three
edit-mode operations you would use by hand:

    loop cut   ->  bmesh.ops.subdivide_edges(..., use_grid_fill=True)
    inset      ->  bmesh.ops.inset_region / inset_individual
    extrude    ->  bmesh.ops.extrude_face_region + translate

They are the bmesh equivalents of Ctrl+R, I and E. bpy.ops.mesh.* versions of
these exist too, but bpy.ops.mesh.loopcut_slide is a modal operator that wants a
3D viewport and a mouse position, so it is unusable over a socket. The bmesh ops
take explicit edge/face lists instead, which is what makes them scriptable.

Run:  python bmcp.py run edit_ops_nightstand.py
"""

exec(open(r"c:\Programming\blender_llm_school\blender\common.py").read())

# ---------------------------------------------------------------------------
# Dimensions, in metres. Front faces -Y.
# ---------------------------------------------------------------------------
W, D, H = 0.46, 0.40, 0.62      # width (X), depth (Y), height (Z)
PLINTH_TOP = 0.12               # top of the recessed base
DIV = (0.29, 0.455)             # the two dividers between the three drawers
GAP = 0.010                     # shadow gap around each drawer front
PROUD = 0.016                   # how far a drawer front stands out
PLINTH_SET = 0.030              # how far the plinth is set back on every side


# ---------------------------------------------------------------------------
# The three operations, wrapped so the build below reads like the manual steps.
# ---------------------------------------------------------------------------
def loop_cut(bm, cuts, axis='Z', pred=None):
    """Ctrl+R. Subdividing every edge parallel to `axis` with use_grid_fill on
    is exactly a loop cut: the ring of faces those edges span gets split by
    `cuts` new loops running perpendicular to the axis.

    Without use_grid_fill the ops just adds midpoint vertices and leaves n-gons
    behind - the loop never closes and the later insets have nothing to follow.
    """
    a = Vector({'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}[axis])
    edges = []
    for e in bm.edges:
        v = (e.verts[1].co - e.verts[0].co)
        if v.length > 1e-9 and abs((v.normalized()).dot(a)) > 0.999:
            if pred is None or pred(e):
                edges.append(e)
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=cuts, use_grid_fill=True)
    return len(edges)


def slide_loop(bm, from_z, to_z, tol=1e-4):
    """Edge slide. A loop cut lands on even fractions; furniture almost never
    wants even fractions, so every cut here is slid to where it belongs."""
    n = 0
    for v in bm.verts:
        if abs(v.co.z - from_z) < tol:
            v.co.z = to_z
            n += 1
    if n == 0:
        raise RuntimeError("slide_loop found no loop at z=%.4f" % from_z)
    return n


def inset(bm, faces, thickness, depth=0.0):
    """I. The input faces stay in the mesh as the INNER faces and are returned;
    the ring the ops creates around them is the border. `depth` pushes that
    inner region along its normal in the same step - an inset with depth is a
    recess, which is how panel lines get cut into a surface rather than glued
    onto it."""
    faces = list(faces)
    bmesh.ops.inset_region(bm, faces=faces, thickness=thickness, depth=depth,
                           use_even_offset=True, use_boundary=True)
    return faces


def extrude(bm, faces, distance):
    """E. extrude_face_region duplicates the region and walls it in, but leaves
    the ORIGINAL faces sitting inside the new shell - they have to be deleted or
    the mesh ends up with an interior membrane that is invisible from outside
    and non-manifold to every exporter and Boolean afterwards."""
    faces = list(faces)
    n = faces[0].normal.copy().normalized()
    ret = bmesh.ops.extrude_face_region(bm, geom=faces)
    new_verts = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
    new_faces = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMFace)]
    bmesh.ops.translate(bm, verts=new_verts, vec=n * distance)
    bmesh.ops.delete(bm, geom=faces, context='FACES')
    seen = set(new_verts)
    # The cap is the only new face built entirely from new vertices; the rest
    # are side walls, which each still hold two of the original ones.
    return [f for f in new_faces if all(v in seen for v in f.verts)]


def faces_where(bm, normal=None, pred=None, tol=0.99):
    out = []
    for f in bm.faces:
        if normal is not None and f.normal.normalized().dot(Vector(normal)) < tol:
            continue
        if pred is not None and not pred(f):
            continue
        out.append(f)
    return out


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
clear_scene()

bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0,
                      matrix=Matrix.Translation((0, 0, H * 0.5))
                      @ Matrix.Diagonal((W, D, H, 1.0)))
bm.faces.ensure_lookup_table()
print("cube                     %3d verts %3d faces" % (len(bm.verts), len(bm.faces)))

# 1. LOOP CUT the carcase into four bands: plinth + three drawers. Three cuts
#    on the four vertical edges land at 1/4, 1/2, 3/4 of the height; each is
#    then slid to the height the furniture actually wants.
loop_cut(bm, cuts=3, axis='Z')
bm.faces.ensure_lookup_table()
print("after 3 loop cuts        %3d verts %3d faces" % (len(bm.verts), len(bm.faces)))
slide_loop(bm, H * 0.25, PLINTH_TOP)
slide_loop(bm, H * 0.50, DIV[0])
slide_loop(bm, H * 0.75, DIV[1])

bands = [(PLINTH_TOP, DIV[0]), (DIV[0], DIV[1]), (DIV[1], H)]

# 2. Drawer fronts: INSET the shadow gap, then EXTRUDE the panel proud, then a
#    second inset - this one with depth - to sink a framed panel into it.
fronts = []
for lo, hi in bands:
    face = faces_where(bm, normal=(0, -1, 0),
                       pred=lambda f, lo=lo, hi=hi: lo < f.calc_center_median().z < hi)
    assert len(face) == 1, "expected one front face per band, got %d" % len(face)
    inner = inset(bm, face, thickness=GAP)
    panel = extrude(bm, inner, PROUD)
    inset(bm, panel, thickness=0.022, depth=-0.006)
    fronts.extend(panel)
bm.faces.ensure_lookup_table()
print("after drawer fronts      %3d verts %3d faces" % (len(bm.verts), len(bm.faces)))

# 3. Side panels: one INSET across all three side faces at once. Because it is
#    a region inset and not three separate ones, the border follows the outside
#    of the whole group and the drawer divisions stay visible inside it.
for sx in (1, -1):
    # The |y| test is not decoration: extruding the drawer fronts proud gave
    # each panel a left and a right wall, and those also face +/-X. Selecting
    # by normal alone picks up six faces, not three.
    side = faces_where(bm, normal=(sx, 0, 0),
                       pred=lambda f: f.calc_center_median().z > PLINTH_TOP + 1e-4
                       and abs(f.calc_center_median().y) < 0.05)
    assert len(side) == 3, "expected three side faces, got %d" % len(side)
    inset(bm, side, thickness=0.030, depth=-0.005)

# 4. Plinth: a second LOOP CUT, this one confined to the base band, slid up to
#    just under the carcase - then everything below it is pulled in towards the
#    axis. Setting the base back is what makes a cabinet look like it is
#    standing rather than sitting in a puddle.
#
#    An inset_region on the four base faces looks like the obvious tool here and
#    is the wrong one: it insets the whole boundary, so it leaves a loop at the
#    FLOOR as well, and that loop keeps the full footprint while everything
#    above it moves in. The first render came out with a 6 mm full-width plate
#    spread under the plinth like a spilled base. A loop cut only adds the one
#    loop asked for, so the recess can run all the way down to z = 0.
CHAMFER = 0.006
n = loop_cut(bm, cuts=1, axis='Z',
             pred=lambda e: max(v.co.z for v in e.verts) <= PLINTH_TOP + 1e-4)
assert n == 4, "expected the four base edges, got %d" % n
slide_loop(bm, PLINTH_TOP * 0.5, PLINTH_TOP - CHAMFER)
sx = (W * 0.5 - PLINTH_SET) / (W * 0.5)
sy = (D * 0.5 - PLINTH_SET) / (D * 0.5)
for v in bm.verts:
    if v.co.z < PLINTH_TOP - CHAMFER + 1e-4:
        v.co.x *= sx
        v.co.y *= sy

# 5. Top: INSET then EXTRUDE downwards - a shallow tray dished into the top,
#    rather than a separate dish object parked on it.
top = faces_where(bm, normal=(0, 0, 1), pred=lambda f: f.calc_center_median().z > H - 1e-3)
assert len(top) == 1
extrude(bm, inset(bm, top, thickness=0.035), -0.012)

bm.normal_update()
print("final bmesh              %3d verts %3d faces" % (len(bm.verts), len(bm.faces)))

mesh = bpy.data.meshes.new("NightstandMesh")
bm.to_mesh(mesh)
bm.free()
mesh.update()

body = bpy.data.objects.new("Nightstand", mesh)
bpy.context.collection.objects.link(body)

# Materials by slot: the drawer fronts are lighter than the carcase, the plinth
# darker. Assigned by position because the bmesh face references are long gone.
for name in ("WoodMid", "WoodLight", "WoodDark"):
    body.data.materials.append(mat(name))
for p in body.data.polygons:
    c = p.center
    if c.z < PLINTH_TOP - 1e-4:
        p.material_index = 2
    elif c.y < -(D * 0.5) - 0.004 and c.z > PLINTH_TOP:
        p.material_index = 1

# The furniture pass: nothing in a real room has a perfectly sharp arris.
bevel(body, width=0.004, segments=2, angle=30)
shade_flat(body)

# Handles. Drawers without them are the clearest tell that an asset was left as
# raw geometry - and they are the one part that genuinely is a separate object.
parts = [body]
for lo, hi in bands:
    parts.extend(bar_handle("Pull", (0, -(D * 0.5) - PROUD, (lo + hi) * 0.5),
                            normal='-Y', along='X', length=0.17,
                            bar_r=0.008, stand=0.030, mat_name="Metal"))

report(parts)
render_views("edit_ops_nightstand", objects=parts)
print("done")
