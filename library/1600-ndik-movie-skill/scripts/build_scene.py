import bpy
import math
import random
import os
import sys

SCRATCH = os.environ.get("NDIK_WORK_DIR", os.path.abspath("./build_ndik"))
for i, arg in enumerate(sys.argv):
    if arg == "--work-dir" and i + 1 < len(sys.argv):
        SCRATCH = os.path.abspath(sys.argv[i + 1])
SPRITES = os.path.join(SCRATCH, "sprites_horror")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 288
try:
    scene.eevee.taa_render_samples = 6
    scene.eevee.use_raytracing = True
except Exception:
    pass

# Pitch dark eerie world
world = bpy.data.worlds.new("HorrorWorld")
scene.world = world
world.use_nodes = True
bg_node = world.node_tree.nodes.get("Background")
if bg_node:
    bg_node.inputs[0].default_value = (0.008, 0.010, 0.016, 1.0)
    bg_node.inputs[1].default_value = 1.0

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

def make_sprite_mat(name, img_path, emission=0.85):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "blend_method"):
        mat.blend_method = 'CLIP'
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'DITHERED'
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(img_path)
    tex.extension = 'CLIP'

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
        mod.segments = 2
    if smooth_shade:
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj

# Materials for Eerie Night Corridor & Security Post
mat_floor_dark  = make_pbr_mat("FloorDark", (0.04, 0.05, 0.07), roughness=0.07, metallic=0.1)
mat_floor_teal  = make_pbr_mat("FloorTeal", (0.14, 0.22, 0.24), roughness=0.07, metallic=0.05)
mat_wall_upper  = make_pbr_mat("WallUpper", (0.12, 0.16, 0.20), roughness=0.38, metallic=0.2)
mat_wall_lower  = make_pbr_mat("WallLower", (0.06, 0.10, 0.12), roughness=0.32, metallic=0.25)
mat_trim_dark   = make_pbr_mat("TrimDark",  (0.03, 0.03, 0.04), roughness=0.4, metallic=0.5)
mat_door_red    = make_pbr_mat("DoorRed",   (0.28, 0.06, 0.06), roughness=0.25, metallic=0.4)
mat_steel       = make_pbr_mat("Steel",     (0.55, 0.58, 0.62), roughness=0.2, metallic=0.85)
mat_neon_white  = make_pbr_mat("NeonWhite", (0.85, 0.95, 1.0),  roughness=0.1, emission_strength=5.0)
mat_exit_red    = make_pbr_mat("ExitRed",   (1.0, 0.12, 0.10),  roughness=0.1, emission_strength=6.5)

root = bpy.data.objects.new("CorridorRoot", None)
bpy.context.collection.objects.link(root)

# 1. GLOSSY CHECKERBOARD CORRIDOR FLOOR (Y from -3.5 to +6.5 so both inside guard post & dark outer hallway have floor!)
ts = 0.60
for ix in range(-4, 4):
    for iy in range(-6, 11):
        m = mat_floor_teal if (ix + iy) % 2 == 0 else mat_floor_dark
        add_mesh(bpy.ops.mesh.primitive_cube_add, f"Tile_{ix}_{iy}", m,
                 loc=(ix*ts + ts/2, iy*ts + ts/2, -0.04),
                 scale=(ts/2 - 0.004, ts/2 - 0.004, 0.04), bevel=0.006, parent=root)

# 2. SIDE WALLS & CEILING (Two-tone hospital/facility corridor walls)
for side, sx in [("L", -2.10), ("R", 2.10)]:
    add_mesh(bpy.ops.mesh.primitive_cube_add, f"WallLow_{side}", mat_wall_lower,
             loc=(sx, 1.5, 0.65), scale=(0.08, 5.2, 0.65), bevel=0.015, parent=root)
    add_mesh(bpy.ops.mesh.primitive_cube_add, f"WallMidRail_{side}", mat_trim_dark,
             loc=(sx + (0.04 if side=="L" else -0.04), 1.5, 1.32), scale=(0.03, 5.2, 0.05), parent=root)
    add_mesh(bpy.ops.mesh.primitive_cube_add, f"WallHigh_{side}", mat_wall_upper,
             loc=(sx, 1.5, 2.55), scale=(0.08, 5.2, 1.20), bevel=0.015, parent=root)

# Ceiling & Far Back Wall of Outer Hallway (at Y = 6.2)
add_mesh(bpy.ops.mesh.primitive_cube_add, "Ceiling", mat_trim_dark, loc=(0, 1.5, 3.65), scale=(2.2, 5.2, 0.08), parent=root)
add_mesh(bpy.ops.mesh.primitive_cube_add, "FarHallBack", mat_wall_lower, loc=(0, 6.2, 1.8), scale=(2.2, 0.1, 1.9), parent=root)

# 3. PARTITION WALL AT Y = 1.85 WITH HEAVY SECURITY DOOR ON THE RIGHT (X = 0.55)
# Left solid partition wall (X = -2.10 to -0.05, where the Security Guard stands!)
add_mesh(bpy.ops.mesh.primitive_cube_add, "PartWallLowL", mat_wall_lower,
         loc=(-1.10, 1.85, 0.65), scale=(1.02, 0.09, 0.65), bevel=0.015, parent=root)
add_mesh(bpy.ops.mesh.primitive_cube_add, "PartWallRailL", mat_trim_dark,
         loc=(-1.10, 1.75, 1.32), scale=(1.02, 0.03, 0.05), parent=root)
add_mesh(bpy.ops.mesh.primitive_cube_add, "PartWallHighL", mat_wall_upper,
         loc=(-1.10, 1.85, 2.55), scale=(1.02, 0.09, 1.20), bevel=0.015, parent=root)

# Far right wall pillar beside door (X = 1.15 to 2.10)
add_mesh(bpy.ops.mesh.primitive_cube_add, "PartWallLowR", mat_wall_lower,
         loc=(1.62, 1.85, 0.65), scale=(0.48, 0.09, 0.65), bevel=0.015, parent=root)
add_mesh(bpy.ops.mesh.primitive_cube_add, "PartWallHighR", mat_wall_upper,
         loc=(1.62, 1.85, 2.55), scale=(0.48, 0.09, 1.20), bevel=0.015, parent=root)
# Wall header above the Door (X = -0.08 to 1.15, Z = 2.45 to 3.65)
add_mesh(bpy.ops.mesh.primitive_cube_add, "DoorHeaderWall", mat_wall_upper,
         loc=(0.55, 1.85, 3.05), scale=(0.62, 0.09, 0.60), bevel=0.015, parent=root)
# Glowing Red Emergency Lamp above door
add_mesh(bpy.ops.mesh.primitive_cube_add, "EmergencyRedLamp", mat_exit_red,
         loc=(0.55, 1.73, 2.65), scale=(0.24, 0.04, 0.09), bevel=0.01, parent=root)

# Warning Sign on the wall above/left of the guard
mat_sign = make_sprite_mat("WarnSignMat", os.path.join(SPRITES, "warning_sign.png"), emission=0.75)
add_mesh(bpy.ops.mesh.primitive_plane_add, "WarnSign", mat_sign,
         loc=(-1.15, 1.74, 2.18), rot=(math.radians(90), 0, 0), scale=(0.52, 0.26, 1.0), parent=root)

# 4. HEAVY SECURITY DOOR WITH PEEKING GLASS WINDOW (at X = 0.55, Y = 1.85)
# The door has a rectangular glass window cutout at eye level (X = 0.25..0.85, Z = 1.35..2.02)
door_piv = bpy.data.objects.new("DoorPivot", None)
bpy.context.collection.objects.link(door_piv)
door_piv.parent = root
door_piv.location = (0.55, 1.85, 0.0)

# Door outer steel frame
add_mesh(bpy.ops.mesh.primitive_cube_add, "DoorFrameL", mat_trim_dark, loc=(-0.60, 0, 1.22), scale=(0.05, 0.12, 1.22), parent=door_piv)
add_mesh(bpy.ops.mesh.primitive_cube_add, "DoorFrameR", mat_trim_dark, loc=(0.60, 0, 1.22), scale=(0.05, 0.12, 1.22), parent=door_piv)
add_mesh(bpy.ops.mesh.primitive_cube_add, "DoorFrameT", mat_trim_dark, loc=(0.0, 0, 2.42), scale=(0.65, 0.12, 0.05), parent=door_piv)

# Door panel built around the glass viewing window opening (window is local X = -0.32..+0.32, Z = 1.32..2.08)
add_mesh(bpy.ops.mesh.primitive_cube_add, "DoorBotPanel", mat_door_red, loc=(0, 0, 0.66), scale=(0.56, 0.05, 0.66), bevel=0.015, parent=door_piv)
add_mesh(bpy.ops.mesh.primitive_cube_add, "DoorTopPanel", mat_door_red, loc=(0, 0, 2.24), scale=(0.56, 0.05, 0.16), bevel=0.015, parent=door_piv)
add_mesh(bpy.ops.mesh.primitive_cube_add, "DoorLeftStile", mat_door_red, loc=(-0.44, 0, 1.70), scale=(0.12, 0.05, 0.38), bevel=0.01, parent=door_piv)
add_mesh(bpy.ops.mesh.primitive_cube_add, "DoorRightStile", mat_door_red, loc=(0.44, 0, 1.70), scale=(0.12, 0.05, 0.38), bevel=0.01, parent=door_piv)
# Steel window bezel & vertical security bars across the door window
add_mesh(bpy.ops.mesh.primitive_cube_add, "WinBezelB", mat_steel, loc=(0, -0.04, 1.32), scale=(0.35, 0.03, 0.025), parent=door_piv)
add_mesh(bpy.ops.mesh.primitive_cube_add, "WinBezelT", mat_steel, loc=(0, -0.04, 2.08), scale=(0.35, 0.03, 0.025), parent=door_piv)
add_mesh(bpy.ops.mesh.primitive_cube_add, "WinBezelL", mat_steel, loc=(-0.33, -0.04, 1.70), scale=(0.025, 0.03, 0.38), parent=door_piv)
add_mesh(bpy.ops.mesh.primitive_cube_add, "WinBezelR", mat_steel, loc=(0.33, -0.04, 1.70), scale=(0.025, 0.03, 0.38), parent=door_piv)
# Heavy door handle / crash bar
add_mesh(bpy.ops.mesh.primitive_cylinder_add, "CrashBar", mat_steel, loc=(0, -0.09, 1.05), rot=(0, math.radians(90), 0), radius=0.025, depth=0.85, parent=door_piv)

# "TOK!" red impact sprite plane in front of door window when knocked at frames 65, 85, 105!
mat_tok = make_sprite_mat("TokMat", os.path.join(SPRITES, "tok_impact.png"), emission=1.4)
tok_plane = add_mesh(bpy.ops.mesh.primitive_plane_add, "TokSprite", mat_tok,
                     loc=(0.55, 1.65, 1.72), rot=(math.radians(90), 0, 0), scale=(0.001, 0.001, 1.0), parent=root)

# Animate the 3 violent door knocks (frames 65, 85, 105)
knock_frames = [65, 85, 105]
for f in range(1, 145):
    is_knock = any(kf <= f <= kf + 5 for kf in knock_frames)
    if is_knock:
        # Door jolts forward (-Y) & shakes
        door_piv.location = (0.55 + random.uniform(-0.02, 0.02), 1.81, random.uniform(-0.015, 0.015))
        tok_plane.scale = (0.38, 0.19, 1.0)
        tok_plane.location = (0.50 + random.uniform(-0.08, 0.08), 1.62, 1.72 + random.uniform(-0.08, 0.08))
    else:
        door_piv.location = (0.55, 1.85, 0.0)
        tok_plane.scale = (0.0001, 0.0001, 1.0)
    door_piv.keyframe_insert(data_path="location", frame=f)
    tok_plane.keyframe_insert(data_path="scale", frame=f)
    tok_plane.keyframe_insert(data_path="location", frame=f)

# 5. GUARD STICKMAN CUTOUT CARDS (Modes 0, 1, 2)
guard_planes = []
for m_idx in range(3):
    m_guard = make_sprite_mat(f"GuardMat_{m_idx}", os.path.join(SPRITES, f"horror_char_{m_idx}.png"), emission=0.82)
    pl = add_mesh(bpy.ops.mesh.primitive_plane_add, f"GuardCard_{m_idx}", m_guard,
                  loc=(-0.62, 1.10, 0.98), rot=(math.radians(90), 0, 0), scale=(0.68, 0.98, 1.0), parent=root)
    guard_planes.append(pl)

# Guard pose & movement animation:
# Frames 1..63: Mode 0 (Tired guard sipping coffee)
# Frames 64..204: Mode 1 (Startled guard with flashlight; walks closer to door during frames 142..204)
# Frames 205..288: Mode 2 (Terrified screaming guard!)
for f in range(1, 289):
    active_mode = 0 if f < 64 else (1 if f < 205 else 2)
    # Guard X position slides from -0.62 toward the door (X = -0.15) during Shot 2 (frames 142..204)
    if f < 142:
        gx, gy = -0.62, 1.10
    elif f < 205:
        prog = (f - 142) / 62.0
        gx = -0.62 + 0.52 * prog
        gy = 1.10 + 0.25 * prog
    else:
        # In Shot 3 (frames 205..288), we look THROUGH the door glass at the Doppelganger outside, so hide inside guard so he doesn't block the camera!
        gx, gy = -2.5, -2.0

    for idx, pl in enumerate(guard_planes):
        pl.location = (gx, gy, 0.98)
        pl.keyframe_insert(data_path="location", frame=f)
        if idx == active_mode and f < 205:
            bounce = 1.05 if f in (64, 65, 85, 105) else 1.0
            pl.scale = (0.68 * bounce, 0.98 * bounce, 1.0)
        else:
            pl.scale = (0.0001, 0.0001, 0.0001)
        pl.keyframe_insert(data_path="scale", frame=f)

# 6. THE DOPPELGANGER OUTSIDE BEHIND THE DOOR GLASS (at X = 0.55, Y = 2.45 -> lunges to Y = 2.02!)
mat_doppel = make_sprite_mat("DoppelMat", os.path.join(SPRITES, "horror_char_3.png"), emission=0.88)
doppel_plane = add_mesh(bpy.ops.mesh.primitive_plane_add, "DoppelgangerCard", mat_doppel,
                        loc=(0.55, 2.55, 1.15), rot=(math.radians(90), 0, 0), scale=(0.72, 1.04, 1.0), parent=root)

# Animate Doppelganger:
# Before frame 172: completely hidden outside frame so the door window is pitch black during Shot 1!
# Frames 172..204 (Shot 2): shadowy figure slowly slides into the door window frame as the guard peeks!
# Frames 205..288 (Shot 3): sudden terrifying head-tilt & lunge right up against the glass at frame 232!
for f in range(1, 289):
    if f < 172:
        doppel_plane.location = (2.8, 3.8, 1.15)
        doppel_plane.scale = (0.0001, 0.0001, 1.0)
        doppel_plane.rotation_euler = (math.radians(90), 0, 0)
    elif f < 205:
        prog = (f - 172) / 33.0
        doppel_plane.location = (1.10 - 0.52 * prog, 2.55 - 0.15 * prog, 1.15)
        doppel_plane.scale = (0.72, 1.04, 1.0)
        doppel_plane.rotation_euler = (math.radians(90), 0, 0)
    elif f < 232:
        # Staring through window, uncanny head/body tilt
        prog = (f - 205) / 27.0
        doppel_plane.location = (0.58, 2.40 - 0.18 * prog, 1.16)
        doppel_plane.scale = (0.72, 1.04, 1.0)
        doppel_plane.rotation_euler = (math.radians(90), math.radians(8 * prog), 0)
    else:
        # JUMPSCARE LUNGE right against the glass with violent twitch!
        twitch_x = random.uniform(-0.025, 0.025) if f < 265 else 0.0
        twitch_z = random.uniform(-0.025, 0.025) if f < 265 else 0.0
        twitch_rot = random.uniform(-14, 14) if f < 255 else -10
        doppel_plane.location = (0.58 + twitch_x, 2.02, 1.22 + twitch_z)
        doppel_plane.scale = (0.76, 1.08, 1.0)
        doppel_plane.rotation_euler = (math.radians(90), math.radians(twitch_rot), 0)
    doppel_plane.keyframe_insert(data_path="location", frame=f)
    doppel_plane.keyframe_insert(data_path="scale", frame=f)
    doppel_plane.keyframe_insert(data_path="rotation_euler", frame=f)

# 7. FLICKERING HORROR LIGHTING (Cool cyan fluorescent + pulsing red emergency light + uncanny backlight)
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

neon_inside = add_light("NeonInside", 'AREA', (-0.3, 0.5, 3.45), (0.75, 0.92, 1.0), 110.0, size=1.6)
red_alarm   = add_light("RedDoorAlarm", 'POINT', (0.55, 1.65, 2.55), (1.0, 0.12, 0.08), 55.0)
hall_outer  = add_light("OuterHallLight", 'POINT', (0.55, 2.35, 2.25), (0.65, 0.85, 1.0), 15.0)

# Flicker the fluorescent tube during the knocks (frames 65..115) & during the Doppelganger reveal (frames 205..288)
random.seed(404)
for f in range(1, 289):
    if any(kf <= f <= kf + 6 for kf in knock_frames):
        neon_inside.data.energy = random.choice([12.0, 130.0, 25.0, 95.0])
        red_alarm.data.energy = 140.0
    elif f >= 205:
        # Inside goes dark red, outer window illuminates the Doppelganger's face!
        neon_inside.data.energy = random.choice([15.0, 35.0, 20.0]) if f > 230 else 35.0
        red_alarm.data.energy = 180.0 if f >= 232 else 95.0
        hall_outer.data.energy = 165.0 if f >= 232 else 85.0
    else:
        neon_inside.data.energy = 110.0
        red_alarm.data.energy = 45.0
        hall_outer.data.energy = 10.0
    neon_inside.data.keyframe_insert(data_path="energy", frame=f)
    red_alarm.data.keyframe_insert(data_path="energy", frame=f)
    hall_outer.data.keyframe_insert(data_path="energy", frame=f)

# 8. CAMERAS & TIMELINE MARKER CUTS
def make_cam(name, lens=28):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    co = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(co)
    return co

# SHOT 1 (Frames 1..141): Wide Shot of Guard Post & Red Door (Camera shakes on the 3 knocks!)
cam1 = make_cam("CamGuardPost", lens=25)
for f in range(1, 142):
    prog = (f - 1) / 140.0
    cx = -0.05 + 0.12 * prog
    cy = -2.15 + 0.45 * prog
    cz = 1.32
    rx, ry, rz = 87.0, 0.0, 0.0
    if any(kf <= f <= kf + 5 for kf in knock_frames):
        cx += random.uniform(-0.045, 0.045)
        cz += random.uniform(-0.045, 0.045)
        ry += random.uniform(-1.8, 1.8)
    cam1.location = (cx, cy, cz)
    cam1.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
    cam1.keyframe_insert(data_path="location", frame=f)
    cam1.keyframe_insert(data_path="rotation_euler", frame=f)

# SHOT 2 (Frames 142..204): Medium Push-In as Guard approaches the Door Window with Flashlight
cam2 = make_cam("CamApproach", lens=28)
cam2.location = (0.18, -0.65, 1.48)
cam2.rotation_euler = (math.radians(88), 0, math.radians(-8))
cam2.keyframe_insert(data_path="location", frame=142)
cam2.keyframe_insert(data_path="rotation_euler", frame=142)
cam2.location = (0.38, 0.35, 1.62)
cam2.rotation_euler = (math.radians(89), 0, math.radians(-4))
cam2.keyframe_insert(data_path="location", frame=204)

# SHOT 3 (Frames 205..288): Close-up POV Peeking through the Door Window at the Doppelganger + Sudden Zoom Jumpscare!
cam3 = make_cam("CamDoppelReveal", lens=32)
for f in range(205, 289):
    if f < 232:
        prog = (f - 205) / 27.0
        cy = 0.72 + 0.32 * prog
        cam3.location = (0.55, cy, 1.68)
        cam3.rotation_euler = (math.radians(89.5), 0, 0)
    else:
        # Violent camera shake & snap zoom right up to the glass when the Doppelganger lunges!
        sh_x = random.uniform(-0.03, 0.03) if f < 260 else 0.0
        sh_z = random.uniform(-0.03, 0.03) if f < 260 else 0.0
        sh_r = random.uniform(-2.2, 2.2) if f < 260 else 0.0
        cam3.location = (0.55 + sh_x, 1.18, 1.68 + sh_z)
        cam3.rotation_euler = (math.radians(89.5), math.radians(sh_r), 0)
    cam3.keyframe_insert(data_path="location", frame=f)
    cam3.keyframe_insert(data_path="rotation_euler", frame=f)

for f_num, c_obj in [(1, cam1), (142, cam2), (205, cam3)]:
    m = scene.timeline_markers.new(name=f"Cut_{f_num}", frame=f_num)
    m.camera = c_obj

scene.camera = cam1
scene.render.image_settings.file_format = 'PNG'
out_dir = os.path.join(SCRATCH, "frames_horror")
os.makedirs(out_dir, exist_ok=True)
scene.render.filepath = os.path.join(out_dir, "frame_")

if "--test-frames" in sys.argv:
    for tf in [30, 86, 180, 240]:
        scene.frame_set(tf)
        scene.render.filepath = os.path.join(out_dir, f"test_{tf:04d}.png")
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
print("HORROR_EEVEE_DONE")
