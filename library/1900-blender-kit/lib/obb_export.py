"""Optional OBB-scene export: per-frame camera + per-object world OBB.

Companion to the renderer for building OBB-driven video training data. When
`--export_obb` is set, `scripts/render.py` writes `obb_scene.json` next to the
render with:
  - `frames`:  per camera frame, intrinsics `K` (3x3) and extrinsics `R_cw`,
               `t_cw` (world->camera) in **OpenCV convention** (x right, y down,
               z forward), i.e. `X_cam = R_cw @ X_world + t_cw`, `proj = K @ X_cam`,
               pixel = proj[:2] / proj[2]. (Blender's camera is -Z-forward / +Y-up;
               this module applies the diag(1,-1,-1) flip so downstream pinhole
               projection "just works".)
  - `objects`: per scene object, its oriented box in the (normalized) world frame
               the camera sees — `center` (3), `rot6d` (6 = first two columns of
               the 3x3 rotation, Zhou et al.), `size` (3 full extent), `part_id`.

Pure geometry; reads `place_camera`'s result + the python `Scene` objects, does
NOT touch the render passes. Objects are written once (the renderer has no
per-frame object animation yet); the downstream loader broadcasts them across
frames. When per-object animation is added, move `objects` under each frame.
"""
import json
import os

import numpy as np


def _intrinsics(cam_data, res_x, res_y):
    """Blender camera data -> pinhole K (3x3) at the given render resolution."""
    f_mm = cam_data.lens
    sw, sh = cam_data.sensor_width, cam_data.sensor_height
    fit = cam_data.sensor_fit
    if fit == 'VERTICAL' or (fit == 'AUTO' and res_y > res_x):
        fx = fy = f_mm / sh * res_y
    else:                                        # HORIZONTAL, or AUTO with res_x >= res_y
        fx = fy = f_mm / sw * res_x
    return [[fx, 0.0, res_x / 2.0], [0.0, fy, res_y / 2.0], [0.0, 0.0, 1.0]]


def read_camera(cam_obj, res_x, res_y):
    """Placed Blender camera -> {K, R_cw, t_cw} in OpenCV convention."""
    Rt = cam_obj.matrix_world.inverted()         # world -> camera-local (Blender frame)
    R = np.array(Rt.to_3x3())
    t = np.array(Rt.translation)
    flip = np.diag([1.0, -1.0, -1.0])            # Blender(-Z fwd,+Y up) -> CV(+Z fwd,+Y down)
    return {"K": _intrinsics(cam_obj.data, res_x, res_y),
            "R_cw": (flip @ R).tolist(),
            "t_cw": (flip @ t).tolist()}


def _box_from_object(o):
    """SceneObject -> world-frame OBB dict {name, part_id, center, rot6d, size}."""
    V = np.asarray(o.V, dtype=np.float64)
    mn, mx = V.min(0), V.max(0)
    c_local, size_local = (mn + mx) / 2.0, (mx - mn)
    if o.world_matrix is None:                   # V already in world frame; axis-aligned box
        center, size = c_local, size_local
        rot6d = [1.0, 0.0, 0.0, 0.0, 1.0, 0.0]
    else:                                        # local AABB placed/oriented/scaled by world_matrix
        loc, quat, scale = o.world_matrix.decompose()
        R = np.array(quat.to_matrix())
        s = np.array(scale)
        center = np.array(loc) + R @ (s * c_local)
        size = size_local * s
        rot6d = [*R[:, 0].tolist(), *R[:, 1].tolist()]
    return {"name": o.name, "part_id": int(o.part_id),
            "center": np.asarray(center).tolist(), "rot6d": rot6d,
            "size": np.asarray(size).tolist()}


def object_boxes(scene):
    """All SceneObjects -> list of world-frame OBB dicts."""
    return [_box_from_object(o) for o in scene.objects]


def write(out_dir, frames, objects, image_hw):
    """Write obb_scene.json; returns its path."""
    data = {
        "convention": "opencv: x right, y down, z forward; X_cam = R_cw @ X_world + t_cw",
        "image_hw": [int(image_hw[0]), int(image_hw[1])],
        "frames": frames,        # [{K, R_cw, t_cw}, ...]
        "objects": objects,      # [{name, part_id, center, rot6d, size}, ...] (static, world frame)
    }
    path = os.path.join(out_dir, "obb_scene.json")
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    return path
