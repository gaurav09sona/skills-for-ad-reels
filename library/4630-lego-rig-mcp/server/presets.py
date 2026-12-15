"""Static data for LegoRigMCP: color IDs, bone maps, animation preset metadata.

All MecaFig bone behavior here is EMPIRICALLY CONFIRMED (from the living
Blender skill file), not guessed:

- FK_Leg.* / FK_Arm.* have ONLY the Y axis free; X/Z are locked and silently
  ignored if keyframed.
- Mirrored axes: setting BOTH legs to the same Y value produces an opposite
  visual swing (the walk trick). Sitting therefore needs OPPOSITE signs:
  FK_Leg.L = -90, FK_Leg.R = +90.
- At Z=0 object rotation a MecaFig faces -Y (toward a camera at negative Y).
- Reset bones with bpy.ops.mecafig.clear_all_bones(), never by hand.
- Blender 5.1 layered actions: fcurves live in
  action.layers[0].strips[0].channelbags (iterate, don't call).
"""

# ---------------------------------------------------------------- color IDs
# Mecabricks color IDs (subset, confirmed in sessions)
COLOR_IDS = {
    "white": 1, "black": 26,
    "bright_yellow_classic_skin": 24, "light_nougat_skin": 283,
    "nougat_skin": 18, "light_brown_skin": 19, "reddish_brown_skin": 192,
    "dark_brown_skin": 308,
    "bright_red": 21, "bright_blue": 23, "bright_green": 37,
    "dark_stone_grey": 199, "medium_stone_grey": 194,
    "reddish_brown": 192, "dark_blue": 140, "sand_blue": 135,
    "sand_yellow": 138, "flame_orange": 191,
    "gold": 297, "silver": 131,
}

SKIN_TONE_MAP = {
    "classic_yellow": 24,
    "very_light": 283,
    "light": 283,
    "medium": 18,
    "medium_dark": 19,
    "dark": 192,
    "very_dark": 308,
}

# ------------------------------------------------------------- rig backends
MECAFIG_BONES = {
    "torso": ["BodyDown", "BodyUp", "Clavicle.L", "Clavicle.R"],
    "arm_l": ["Arm.L", "Humerus.L", "Cubitus.L"],
    "arm_r": ["Arm.R", "Humerus.R", "Cubitus.R"],
    "hand_l": ["Hand.L", "Palm.L", "Finger_1st.L", "Finger_2nd.L", "Thumb_1st.L", "Thumb_2nd.L"],
    "hand_r": ["Hand.R", "Palm.R", "Finger_1st.R", "Finger_2nd.R", "Thumb_1st.R", "Thumb_2nd.R"],
    "hip": ["Hip"],
    "leg_l": ["Leg.L", "Femur.L", "Tibia.L", "Foot.L", "Toe.L"],
    "leg_r": ["Leg.R", "Femur.R", "Tibia.R", "Foot.R", "Toe.R"],
    "head": ["Head", "Cranium"],
}

# Head UV (3626v3uv, 1024px image, y=0 at bottom) — confirmed
FACE_UV = {
    "eye_left_cx": 455, "eye_right_cx": 570, "eye_cy": 830,
    "eyebrow_cy": 885, "mouth_cy": 745,
    "mouth_x0": 470, "mouth_x1": 556,
}

# Torso front UV island (973UV, 1024px) — confirmed
TORSO_UV = {
    "y0": 600, "y1": 980,
    "x0_top": 310, "x1_top": 710,
    "x0_bottom": 330, "x1_bottom": 692,
}

ANIMATION_PRESETS = {
    "walk_in_place": "Loop walk (legs/arms swing via mirrored Y-axis trick), no world movement",
    "walk_path": "Walk between two world positions with stride cycle and linear object motion",
    "sit_down": "Settle then fold legs (L=-90/R=+90) with forward lean",
    "head_nod": "Head bobs up/down (X axis) — yes",
    "head_shake": "Head turns left/right (Z axis) — no",
    "wave_hand": "Right arm raises out and waves (multi-axis Arm.R, like guitar pose)",
    "idle_breathing": "Subtle BodyDown/Head rise and fall",
    "celebrate": "Both arms raised overhead, slight lean back",
}

FACE_EXPRESSIONS = ["neutral", "smile", "frown", "angry", "surprised", "wink", "asleep"]
