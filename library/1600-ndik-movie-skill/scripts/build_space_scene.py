import bpy
import math
import random
import os

import sys
SCRATCH = os.environ.get("NDIK_WORK_DIR", os.path.abspath("./build_ndik"))
for i, arg in enumerate(sys.argv):
    if arg == "--work-dir" and i + 1 < len(sys.argv):
        SCRATCH = os.path.abspath(sys.argv[i + 1])
SPRITES = os.path.join(SCRATCH, "sprites")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 240
try:
    scene.eevee.taa_render_samples = 12
    scene.eevee.use_raytracing = True
except Exception:
    pass

# Pitch black deep space world
world = bpy.data.worlds.new("SpaceWorld")
scene.world = world
world.use_nodes = True
bg_node = world.node_tree.nodes.get("Background")
if bg_node:
    bg_node.inputs[0].default_value = (0.005, 0.006, 0.015, 1.0)
    bg_node.inputs[1].default_value = 1.0

# Helper: Principled BSDF material
def make_pbr_mat(name, color, roughness=0.25, metallic=0.0, emission_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if emission_strength > 0:
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat

# Helper: Unlit / Emissive Alpha-Clipped 2D Cutout Sprite Material (keeps cartoon 2D art crisp & bright!)
def make_sprite_mat(name, img_path, emission=1.15, alpha_blend=True):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "blend_method"):
        mat.blend_method = 'CLIP' if alpha_blend else 'OPAQUE'
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'DITHERED'
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(img_path)
    tex.extension = 'CLIP'

    if alpha_blend:
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.9
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.0
        links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if "Emission Color" in bsdf.inputs:
            links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emission
        links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
        links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    else:
        em = nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = emission
        links.new(tex.outputs["Color"], em.inputs["Color"])
        links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat

def add_mesh(primitive_fn, name, mat, loc=(0,0,0), rot=(0,0,0), scale=(1,1,1), parent=None, smooth_shade=False, bevel=0.0, **kwargs):
    primitive_fn(location=loc, rotation=rot, **kwargs)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", 'BEVEL')
        mod.width = bevel
        mod.segments = 3
    if smooth_shade:
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj

# Materials
mat_tile_white = make_pbr_mat("TileWhite", (0.92, 0.94, 0.97), roughness=0.08, metallic=0.05)
mat_tile_black = make_pbr_mat("TileBlack", (0.04, 0.05, 0.07), roughness=0.08, metallic=0.1)
mat_wall_panel = make_pbr_mat("WallPanel", (0.14, 0.17, 0.23), roughness=0.35, metallic=0.35)
mat_wall_seam  = make_pbr_mat("WallSeam", (0.03, 0.04, 0.06), roughness=0.5, metallic=0.2)
mat_wood_shelf = make_pbr_mat("WoodShelf", (0.48, 0.24, 0.09), roughness=0.3, metallic=0.0)
mat_porcelain  = make_pbr_mat("Porcelain", (0.95, 0.97, 1.0), roughness=0.06, metallic=0.02)
mat_chrome     = make_pbr_mat("Chrome", (0.85, 0.88, 0.92), roughness=0.12, metallic=0.9)
mat_water_glow = make_pbr_mat("WaterGlow", (0.2, 0.82, 1.0), roughness=0.1, emission_strength=3.5)
mat_star_glow  = make_pbr_mat("StarGlow", (1.0, 0.98, 0.92), roughness=0.1, emission_strength=6.0)
mat_ice_glow   = make_pbr_mat("IceGlow", (0.78, 0.95, 1.0), roughness=0.05, emission_strength=5.5)

# ==========================================
# 1. BATHROOM SCENE (Ricks Clips 00:00 replica)
# ==========================================
room_root = bpy.data.objects.new("RoomRoot", None)
bpy.context.collection.objects.link(room_root)

# Glossy Checkerboard Floor (8x8 tiles with slight bevel so tile seams catch light!)
ts = 0.60
for ix in range(-4, 4):
    for iy in range(-4, 4):
        m = mat_tile_white if (ix + iy) % 2 == 0 else mat_tile_black
        add_mesh(bpy.ops.mesh.primitive_cube_add, f"Tile_{ix}_{iy}", m,
                 loc=(ix*ts + ts/2, iy*ts + ts/2, -0.04),
                 scale=(ts/2 - 0.004, ts/2 - 0.004, 0.04), bevel=0.008, parent=room_root)

# Dark metallic grid walls (Left & Right walls made of beveled panels so grid seams show!)
for side, sx in [("L", -2.15), ("R", 2.15)]:
    for iy in range(-3, 4):
        for iz in range(0, 5):
            add_mesh(bpy.ops.mesh.primitive_cube_add, f"Panel_{side}_{iy}_{iz}", mat_wall_panel,
                     loc=(sx, iy*0.75, iz*0.85 + 0.42),
                     scale=(0.08, 0.365, 0.415), bevel=0.015, parent=room_root)

# Back Wall lower section (below wooden shelf, Z = 0..1.52)
for ix in range(-3, 4):
    for iz in range(0, 2):
        add_mesh(bpy.ops.mesh.primitive_cube_add, f"BackLow_{ix}_{iz}", mat_wall_panel,
                 loc=(ix*0.72, 2.05, iz*0.76 + 0.38),
                 scale=(0.352, 0.08, 0.372), bevel=0.015, parent=room_root)

# Back Wall upper sides & top framing the Space Window (window opening X=-1.28..1.28, Z=1.60..3.45)
for side, bx in [("WL", -1.72), ("WR", 1.72)]:
    for iz in range(2, 5):
        add_mesh(bpy.ops.mesh.primitive_cube_add, f"BackSide_{side}_{iz}", mat_wall_panel,
                 loc=(bx, 2.05, iz*0.76 + 0.38),
                 scale=(0.42, 0.08, 0.372), bevel=0.015, parent=room_root)
add_mesh(bpy.ops.mesh.primitive_cube_add, "BackTopArch", mat_wall_panel,
         loc=(0, 2.05, 3.75), scale=(2.2, 0.08, 0.32), bevel=0.02, parent=room_root)
# Dark rounded window frame border
add_mesh(bpy.ops.mesh.primitive_cube_add, "WinFrameL", mat_wall_seam, loc=(-1.30, 1.98, 2.52), scale=(0.05, 0.06, 0.95), bevel=0.01, parent=room_root)
add_mesh(bpy.ops.mesh.primitive_cube_add, "WinFrameR", mat_wall_seam, loc=(1.30, 1.98, 2.52), scale=(0.05, 0.06, 0.95), bevel=0.01, parent=room_root)
add_mesh(bpy.ops.mesh.primitive_cube_add, "WinFrameT", mat_wall_seam, loc=(0, 1.98, 3.45), scale=(1.35, 0.06, 0.06), bevel=0.01, parent=room_root)

# Warm Wooden Counter Ledge across back wall (Z=1.55)
add_mesh(bpy.ops.mesh.primitive_cube_add, "WoodLedge", mat_wood_shelf,
         loc=(0, 1.90, 1.54), scale=(2.15, 0.16, 0.045), bevel=0.012, parent=room_root)

# Emissive Glowing Earth & Starfield Backdrop outside the window (at Y = 2.65)
mat_earth_bg = make_sprite_mat("EarthBGMat", os.path.join(SPRITES, "earth_window_bg.png"), emission=1.45, alpha_blend=False)
add_mesh(bpy.ops.mesh.primitive_plane_add, "EarthWindowBackdrop", mat_earth_bg,
         loc=(0, 2.65, 2.58), rot=(math.radians(90), 0, 0), scale=(1.65, 1.35, 1.0), parent=room_root)

# Glossy 3D Porcelain Toilet (placed at X = 0.50, Y = 1.25)
tx, ty = 0.50, 1.25
add_mesh(bpy.ops.mesh.primitive_cylinder_add, "ToiletBase", mat_porcelain,
         loc=(tx, ty, 0.26), radius=0.22, depth=0.52, smooth_shade=True, bevel=0.02, parent=room_root)
add_mesh(bpy.ops.mesh.primitive_uv_sphere_add, "ToiletBowl", mat_porcelain,
         loc=(tx, ty - 0.08, 0.58), scale=(0.33, 0.42, 0.28), smooth_shade=True, parent=room_root)
add_mesh(bpy.ops.mesh.primitive_torus_add, "ToiletRim", mat_porcelain,
         loc=(tx, ty - 0.08, 0.78), major_radius=0.27, minor_radius=0.055, scale=(0.92, 1.18, 0.55), smooth_shade=True, parent=room_root)
# Open vertical toilet lid behind seat + Water tank
add_mesh(bpy.ops.mesh.primitive_cube_add, "ToiletTank", mat_porcelain,
         loc=(tx, ty + 0.28, 1.10), scale=(0.32, 0.15, 0.30), bevel=0.035, smooth_shade=True, parent=room_root)
add_mesh(bpy.ops.mesh.primitive_cube_add, "ToiletTankTop", mat_porcelain,
         loc=(tx, ty + 0.28, 1.41), scale=(0.35, 0.17, 0.035), bevel=0.015, smooth_shade=True, parent=room_root)
add_mesh(bpy.ops.mesh.primitive_cylinder_add, "OpenLid", mat_porcelain,
         loc=(tx, ty + 0.13, 1.12), rot=(math.radians(82), 0, 0), radius=0.28, depth=0.04, scale=(0.95, 1.15, 1.0), smooth_shade=True, parent=room_root)

# Chrome Flush Handle on left of tank
lever_piv = bpy.data.objects.new("FlushLeverPiv", None)
bpy.context.collection.objects.link(lever_piv)
lever_piv.parent = room_root
lever_piv.location = (tx - 0.32, ty + 0.22, 1.28)
add_mesh(bpy.ops.mesh.primitive_cylinder_add, "FlushHandle", mat_chrome,
         loc=(-0.07, 0, 0), rot=(0, math.radians(90), 0), radius=0.024, depth=0.14, smooth_shade=True, parent=lever_piv)

# Glowing Water Swirl inside bowl when flushed
swirl = add_mesh(bpy.ops.mesh.primitive_cylinder_add, "BowlSwirl", mat_water_glow,
                 loc=(tx, ty - 0.08, 0.75), radius=0.21, depth=0.04, smooth_shade=True, parent=room_root)

# 2D Floating Toilet Paper Cutout Card (right of toilet, bobbing in zero-G!)
mat_tp = make_sprite_mat("TPMat", os.path.join(SPRITES, "toilet_paper.png"), emission=0.85, alpha_blend=True)
tp_plane = add_mesh(bpy.ops.mesh.primitive_plane_add, "FloatingTP", mat_tp,
                    loc=(1.22, 1.05, 1.25), rot=(math.radians(90), 0, 0), scale=(0.24, 0.24, 1.0), parent=room_root)

# 2D RICKS CLIPS STICKMAN CUTOUT CARDS (3 poses swapped via scale keyframes!)
pose_planes = []
for p_idx in range(3):
    m_pose = make_sprite_mat(f"PoseMat_{p_idx}", os.path.join(SPRITES, f"stickman_pose_{p_idx}.png"), emission=0.88, alpha_blend=True)
    pl = add_mesh(bpy.ops.mesh.primitive_plane_add, f"StickmanCard_{p_idx}", m_pose,
                  loc=(-0.48, 0.98, 0.98), rot=(math.radians(90), 0, 0), scale=(0.68, 0.98, 1.0), parent=room_root)
    pose_planes.append(pl)

# Animate pose swap:
# Frames 1..30: Pose 0 (Happy squinting ^ ^)
# Frames 31..52: Pose 1 (Smug flushing with sweat drop)
# Frames 53..78: Pose 2 (Wide-eyed O_O looking at flushed bowl)
pose_ranges = [(1, 30), (31, 52), (53, 78)]
for idx, pl in enumerate(pose_planes):
    f_start, f_end = pose_ranges[idx]
    for f in range(1, 79):
        if f_start <= f <= f_end:
            # Slight lively bounce on pose transitions
            bounce = 1.04 if f in (f_start, f_start + 1) else 1.0
            pl.scale = (0.68 * bounce, 0.98 * bounce, 1.0)
        else:
            pl.scale = (0.0001, 0.0001, 0.0001)
        pl.keyframe_insert(data_path="scale", frame=f)

# Animate Lever & Toilet Paper & Water Swirl
lever_piv.rotation_euler = (0, 0, 0)
lever_piv.keyframe_insert(data_path="rotation_euler", frame=1)
lever_piv.keyframe_insert(data_path="rotation_euler", frame=29)
lever_piv.rotation_euler = (0, math.radians(-42), 0)
lever_piv.keyframe_insert(data_path="rotation_euler", frame=36)
lever_piv.rotation_euler = (0, 0, 0)
lever_piv.keyframe_insert(data_path="rotation_euler", frame=55)

tp_plane.location = (1.22, 1.05, 1.22)
tp_plane.rotation_euler = (math.radians(90), math.radians(-8), 0)
tp_plane.keyframe_insert(data_path="location", frame=1)
tp_plane.keyframe_insert(data_path="rotation_euler", frame=1)
tp_plane.location = (1.22, 1.05, 1.42)
tp_plane.rotation_euler = (math.radians(90), math.radians(14), 0)
tp_plane.keyframe_insert(data_path="location", frame=78)
tp_plane.keyframe_insert(data_path="rotation_euler", frame=78)

swirl.scale = (0.01, 0.01, 0.01)
swirl.keyframe_insert(data_path="scale", frame=1)
swirl.keyframe_insert(data_path="scale", frame=32)
swirl.scale = (1.15, 1.15, 1.4)
swirl.keyframe_insert(data_path="scale", frame=42)
swirl.scale = (0.05, 0.05, 0.05)
swirl.keyframe_insert(data_path="scale", frame=76)

# Room Interior Lights (Warm ceiling spotlight + Blue Earth window glow + Soft fill)
def add_light(name, ltype, loc, color, energy, size=1.0):
    ld = bpy.data.lights.new(name=name, type=ltype)
    ld.color = color
    ld.energy = energy
    if hasattr(ld, "size"):
        ld.size = size
    lo = bpy.data.objects.new(name=name, object_data=ld)
    bpy.context.collection.objects.link(lo)
    lo.location = loc
    return lo

add_light("CeilingWarmLight", 'AREA', (0.0, 0.4, 3.35), (1.0, 0.95, 0.86), 140.0, size=1.8)
add_light("EarthBlueWindowRim", 'POINT', (0.0, 1.85, 2.35), (0.35, 0.72, 1.0), 65.0)
add_light("FrontSoftFill", 'AREA', (0.0, -1.8, 1.5), (0.95, 0.97, 1.0), 45.0, size=2.0)

# ==========================================
# 2. EXTERIOR SPACE SCENE (X = 50): LODESTAR SPACESHIP & GLOWING ICE CRYSTAL CLOUD
# ==========================================
ship_root = bpy.data.objects.new("LodestarShip", None)
bpy.context.collection.objects.link(ship_root)
ship_root.location = (50.0, 0.0, 0.0)

mat_hull_dark   = make_pbr_mat("HullDark", (0.10, 0.12, 0.16), roughness=0.28, metallic=0.65)
mat_hull_orange = make_pbr_mat("HullOrange", (0.95, 0.42, 0.06), roughness=0.25, metallic=0.2, emission_strength=0.4)
mat_win_warm    = make_pbr_mat("CabinWinGlow", (1.0, 0.82, 0.38), roughness=0.1, emission_strength=4.5)
mat_gold_foil   = make_pbr_mat("GoldFoil", (0.92, 0.70, 0.14), roughness=0.22, metallic=0.85)
mat_solar_blue  = make_pbr_mat("SolarBlue", (0.10, 0.28, 0.68), roughness=0.15, metallic=0.5)
mat_hazard_yel  = make_pbr_mat("HazardYel", (0.95, 0.78, 0.10), roughness=0.3)

# Long beveled passenger hull (like Ricks Clips 00:41-00:50)
add_mesh(bpy.ops.mesh.primitive_cube_add, "ShipHull", mat_hull_dark,
         loc=(0, 0, 0), scale=(1.15, 3.8, 1.05), bevel=0.18, smooth_shade=True, parent=ship_root)
# Bright orange longitudinal stripe
add_mesh(bpy.ops.mesh.primitive_cube_add, "OrangeStripe", mat_hull_orange,
         loc=(-1.16, 0, -0.28), scale=(0.03, 3.75, 0.11), parent=ship_root)
# Row of warm glowing passenger cabin windows
for wy in [-2.6, -1.8, -1.0, -0.2, 0.6, 1.4, 2.2]:
    add_mesh(bpy.ops.mesh.primitive_cube_add, f"Win_{wy}", mat_win_warm,
             loc=(-1.16, wy, 0.25), scale=(0.04, 0.22, 0.28), bevel=0.04, parent=ship_root)

# Nose Cockpit & Gold Foil Propulsion Section + Solar Arrays
add_mesh(bpy.ops.mesh.primitive_cone_add, "NoseCockpit", mat_hull_dark,
         loc=(0, -4.9, 0), rot=(math.radians(90), 0, 0), radius1=1.12, radius2=0.42, depth=2.2, vertices=8, parent=ship_root)
add_mesh(bpy.ops.mesh.primitive_cylinder_add, "GoldServiceMod", mat_gold_foil,
         loc=(0, 4.9, 0), rot=(math.radians(90), 0, 0), radius=0.88, depth=2.4, smooth_shade=True, parent=ship_root)
add_mesh(bpy.ops.mesh.primitive_cube_add, "SolarTop", mat_solar_blue,
         loc=(0, 4.8, 2.9), scale=(0.8, 0.05, 2.0), bevel=0.02, parent=ship_root)
add_mesh(bpy.ops.mesh.primitive_cube_add, "SolarBot", mat_solar_blue,
         loc=(0, 4.8, -2.9), scale=(0.8, 0.05, 2.0), bevel=0.02, parent=ship_root)

# Waste Vent Nozzle on side of hull (-X face at Y=1.4, Z=-0.45)
add_mesh(bpy.ops.mesh.primitive_cube_add, "HazardPlate", mat_hazard_yel,
         loc=(-1.17, 1.4, -0.45), scale=(0.04, 0.30, 0.30), bevel=0.02, parent=ship_root)
add_mesh(bpy.ops.mesh.primitive_cylinder_add, "WasteNozzle", mat_chrome,
         loc=(-1.35, 1.4, -0.45), rot=(0, math.radians(90), 0), radius=0.13, depth=0.38, smooth_shade=True, parent=ship_root)

# Dramatic Exterior Sun Light + Blue Rim Light in Space
add_light("SpaceSun", 'SUN', (40, -15, 20), (1.0, 0.98, 0.92), 4.5)
add_light("SpaceBlueFill", 'POINT', (43, -6, -4), (0.3, 0.65, 1.0), 600.0)
# Bright Distant Glowing Sun Sphere (like Ricks Clips 00:50 top-left!)
add_mesh(bpy.ops.mesh.primitive_uv_sphere_add, "DistantSun", mat_star_glow,
         loc=(36.0, 18.0, 8.5), radius=1.55, smooth_shade=True)

# 3D Background Stars around Space Scene (X = 20..75)
random.seed(101)
star_proto = None
for i in range(160):
    sx = random.uniform(18, 72)
    sy = random.uniform(-12, 32)
    sz = random.uniform(-18, 22)
    sr = random.uniform(0.04, 0.11)
    if star_proto is None:
        st = add_mesh(bpy.ops.mesh.primitive_ico_sphere_add, f"BgStar_{i}", mat_star_glow, loc=(sx, sy, sz), subdivisions=1, radius=sr)
        star_proto = st.data
    else:
        st = bpy.data.objects.new(f"BgStar_{i}", star_proto)
        st.location = (sx, sy, sz)
        st.scale = (sr/0.07, sr/0.07, sr/0.07)
        bpy.context.collection.objects.link(st)

# Ship sideways kick animation (Frames 79..240)
ship_root.location = (50.0, 0.0, 0.0)
ship_root.rotation_euler = (0, 0, 0)
ship_root.keyframe_insert(data_path="location", frame=78)
ship_root.keyframe_insert(data_path="rotation_euler", frame=78)
ship_root.keyframe_insert(data_path="location", frame=88)
ship_root.keyframe_insert(data_path="rotation_euler", frame=88)

ship_root.location = (52.6, -0.5, 0.3)
ship_root.rotation_euler = (math.radians(3), math.radians(11), math.radians(-9))
ship_root.keyframe_insert(data_path="location", frame=240)
ship_root.keyframe_insert(data_path="rotation_euler", frame=240)

# 140 Glowing Water-Jet -> Ice-Crystal Particles spraying out of nozzle (-X direction)
ice_proto = None
for i in range(140):
    spawn_f = random.randint(81, 175)
    # Cone spray velocity
    vx = random.uniform(-7.5, -1.8)
    vy = random.uniform(-3.0, 3.0)
    vz = random.uniform(-3.0, 3.0)
    mat_p = mat_ice_glow if i % 3 != 0 else mat_water_glow
    if ice_proto is None:
        p = add_mesh(bpy.ops.mesh.primitive_ico_sphere_add, f"Crystal_{i}", mat_p,
                     loc=(48.6, 1.4, -0.45), subdivisions=1, radius=0.075)
        ice_proto = p.data
    else:
        p = bpy.data.objects.new(f"Crystal_{i}", ice_proto)
        bpy.context.collection.objects.link(p)

    p.location = (48.65, 1.4, -0.45)
    p.scale = (0.001, 0.001, 0.001)
    p.keyframe_insert(data_path="location", frame=1)
    p.keyframe_insert(data_path="scale", frame=1)
    p.keyframe_insert(data_path="location", frame=spawn_f - 1)
    p.keyframe_insert(data_path="scale", frame=spawn_f - 1)

    s_base = random.uniform(0.55, 1.45)
    p.scale = (s_base, s_base, s_base)
    p.keyframe_insert(data_path="scale", frame=spawn_f + 2)

    dt = (240 - spawn_f) / 24.0
    p.location = (48.65 + vx * dt, 1.4 + vy * dt, -0.45 + vz * dt)
    p.rotation_euler = (random.uniform(4, 12), random.uniform(4, 12), random.uniform(4, 12))
    p.keyframe_insert(data_path="location", frame=240)
    p.keyframe_insert(data_path="rotation_euler", frame=240)

    # Glittering star twinkle pulse during Scene 3 (frames 175..240)
    if spawn_f < 175:
        p.keyframe_insert(data_path="scale", frame=175)
        tf = random.randint(182, 228)
        p.scale = (s_base * 2.1, s_base * 2.1, s_base * 2.1)
        p.keyframe_insert(data_path="scale", frame=tf)
        p.scale = (s_base * 0.9, s_base * 0.9, s_base * 0.9)
        p.keyframe_insert(data_path="scale", frame=min(240, tf + 10))

# ==========================================
# 3. CAMERAS (Uses Timeline Markers + Bind Camera to Markers for 100% Instant Cuts in Blender 5.2!)
# ==========================================
def make_cam(name, lens=28):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    co = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(co)
    return co

# Camera 1: Bathroom Interior (Frames 1..78) - Matches Ricks Clips 00:00 framing!
cam1 = make_cam("CamBathroom", lens=26)
cam1.location = (0.02, -2.15, 1.32)
cam1.rotation_euler = (math.radians(87), 0, 0)
cam1.keyframe_insert(data_path="location", frame=1)
cam1.keyframe_insert(data_path="rotation_euler", frame=1)
cam1.location = (0.08, -1.72, 1.28)
cam1.rotation_euler = (math.radians(86), 0, math.radians(2))
cam1.keyframe_insert(data_path="location", frame=78)
cam1.keyframe_insert(data_path="rotation_euler", frame=78)

# Camera 2: Exterior Nozzle Spray & Ship Side-Kick (Frames 79..174) - Matches Ricks Clips 00:41!
cam2 = make_cam("CamSpray", lens=28)
cam2.location = (44.5, -3.8, -0.3)
cam2.rotation_euler = (math.radians(88), 0, math.radians(-46))
cam2.keyframe_insert(data_path="location", frame=79)
cam2.keyframe_insert(data_path="rotation_euler", frame=79)
cam2.location = (41.5, -6.2, 0.5)
cam2.keyframe_insert(data_path="location", frame=174)

# Camera 3: Wide Dramatic Shot of Glittering Ice Cloud & Sun beside Ship (Frames 175..240) - Matches Ricks Clips 00:50!
cam3 = make_cam("CamGlitter", lens=26)
cam3.location = (39.5, -8.5, 1.4)
cam3.rotation_euler = (math.radians(82), 0, math.radians(-38))
cam3.keyframe_insert(data_path="location", frame=175)
cam3.keyframe_insert(data_path="rotation_euler", frame=175)
cam3.location = (33.5, -13.0, 2.8)
cam3.rotation_euler = (math.radians(78), 0, math.radians(-35))
cam3.keyframe_insert(data_path="location", frame=240)
cam3.keyframe_insert(data_path="rotation_euler", frame=240)

# Bind cameras to timeline markers at frame 1, 79, 175 for guaranteed hard cuts
for f_num, c_obj in [(1, cam1), (79, cam2), (175, cam3)]:
    m = scene.timeline_markers.new(name=f"Cut_{f_num}", frame=f_num)
    m.camera = c_obj

scene.camera = cam1
scene.render.image_settings.file_format = 'PNG'
out_dir = os.path.join(SCRATCH, "frames_v2")
os.makedirs(out_dir, exist_ok=True)
scene.render.filepath = os.path.join(out_dir, "frame_")
bpy.ops.render.render(animation=True)
print("EEVEE_V2_DONE")
