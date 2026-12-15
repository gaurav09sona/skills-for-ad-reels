"""LegoRigMCP — high-level LEGO minifigure rigging & animation tools for Blender.

A bounded facade over the official Blender Lab MCP (port 9876). Wraps the
MecaFig addon (primary backend), EpicFigRig (secondary backend), and a
face-print expression system (MecaFace addon used automatically if installed)
into stable, validated tools with structured JSON returns.

Run:  uv run python server.py   (or: python server.py)
"""

import json
import math

from fastmcp import FastMCP

import bridge
import presets

MCP = FastMCP("lego-rig-mcp")


def _code(params: dict, template: str) -> str:
    """Build Blender-side code: params arrive as a parsed dict named P."""
    blob = json.dumps(json.dumps(params))
    return f"import json\nP = json.loads({blob})\n{template}"


# =========================================================================
# INTROSPECTION
# =========================================================================

@MCP.tool
def inspect_scene() -> dict:
    """List all scene objects with type, collection, parent, and visibility.
    Call this before acting on a scene you haven't inspected yet."""
    return bridge.run(
        "import bpy\n"
        "objs = []\n"
        "for o in bpy.context.scene.objects:\n"
        "    objs.append({'name': o.name, 'type': o.type,\n"
        "                 'parent': o.parent.name if o.parent else None,\n"
        "                 'collections': [c.name for c in o.users_collection],\n"
        "                 'hidden': o.hide_get(),\n"
        "                 'location': [round(v, 3) for v in o.location]})\n"
        "result = {'object_count': len(objs), 'objects': objs,\n"
        "          'frame_range': [bpy.context.scene.frame_start, bpy.context.scene.frame_end],\n"
        "          'fps': bpy.context.scene.render.fps,\n"
        "          'active_camera': bpy.context.scene.camera.name if bpy.context.scene.camera else None}"
    )


@MCP.tool
def inspect_addons() -> dict:
    """Report enabled/installed state of every addon LegoRigMCP depends on:
    mecafig, mecabricks, epicfigrig, mecaface, and the MCP addon itself."""
    return bridge.run(
        "import addon_utils\n"
        "watch = ['mecafig', 'mecabricks', 'epicfigrig', 'mecaface']\n"
        "found = {}\n"
        "for mod in addon_utils.modules():\n"
        "    name = mod.__name__.lower()\n"
        "    for w in watch:\n"
        "        if w in name:\n"
        "            enabled = addon_utils.check(mod.__name__)[1]\n"
        "            found.setdefault(w, []).append({'module': mod.__name__, 'enabled': enabled})\n"
        "result = {'addons': found,\n"
        "          'missing': [w for w in watch if w not in found],\n"
        "          'face_backend': 'mecaface' if 'mecaface' in found else 'print_swap'}"
    )


@MCP.tool
def enable_addon(addon: str) -> dict:
    """Enable a known addon module. addon must be one of:
    'epicfigrig', 'mecafig', 'mecaface'."""
    allowed = {"epicfigrig", "mecafig", "mecaface"}
    if addon not in allowed:
        return {"ok": False, "error": f"addon must be one of {sorted(allowed)}"}
    return bridge.run(_code({"addon": addon},
        "import bpy, addon_utils\n"
        "target = None\n"
        "for mod in addon_utils.modules():\n"
        "    if P['addon'] in mod.__name__.lower():\n"
        "        target = mod.__name__\n"
        "        break\n"
        "if target is None:\n"
        "    result = {'enabled': False, 'error': P['addon'] + ' not installed'}\n"
        "else:\n"
        "    bpy.ops.preferences.addon_enable(module=target)\n"
        "    result = {'enabled': True, 'module': target}"
    ))


@MCP.tool
def list_minifigs() -> dict:
    """List rigged minifigures in the scene: MecaFig armatures (with their
    mesh parts) and EpicFigRig 'FinishedRig' armatures."""
    return bridge.run(
        "import bpy\n"
        "figs = []\n"
        "for o in bpy.context.scene.objects:\n"
        "    if o.type != 'ARMATURE':\n"
        "        continue\n"
        "    backend = None\n"
        "    if getattr(o, 'mecafig', None) and o.mecafig.name != '':\n"
        "        backend = 'mecafig'\n"
        "    elif 'FinishedRig' in (o.data.name or '') or 'FinishedRig' in o.name:\n"
        "        backend = 'epicfigrig'\n"
        "    figs.append({'armature': o.name, 'backend': backend,\n"
        "                 'location': [round(v, 3) for v in o.location],\n"
        "                 'scale': [round(v, 3) for v in o.scale],\n"
        "                 'z_rotation_deg': round(__import__('math').degrees(o.rotation_euler.z), 1),\n"
        "                 'parts': [c.name for c in o.children],\n"
        "                 'has_animation': bool(o.animation_data and o.animation_data.action)})\n"
        "result = {'count': len(figs), 'minifigs': figs}"
    )


@MCP.tool
def list_rig_bones(rig_name: str) -> dict:
    """List pose bones of an armature grouped by prefix (FK_/IK_/CTRL_/DEF_),
    with rotation mode and lock state per bone. Use before posing an
    unfamiliar rig — locked axes are silently ignored when keyframed."""
    return bridge.run(_code({"rig": rig_name},
        "import bpy\n"
        "arm = bpy.data.objects.get(P['rig'])\n"
        "if not arm or arm.type != 'ARMATURE':\n"
        "    result = {'error': 'Armature not found: ' + P['rig']}\n"
        "else:\n"
        "    bones = []\n"
        "    for b in arm.pose.bones:\n"
        "        bones.append({'name': b.name,\n"
        "                      'rotation_mode': b.rotation_mode,\n"
        "                      'lock_rotation': list(b.lock_rotation),\n"
        "                      'group': (b.name.split('_')[0] + '_') if '_' in b.name else 'other'})\n"
        "    result = {'armature': arm.name, 'bone_count': len(bones), 'bones': bones}"
    ))


@MCP.tool
def verify_bone_axis(rig_name: str, bone: str, axis: str = "Y", degrees: float = 30.0) -> dict:
    """Empirically test what a bone rotation does: applies the rotation,
    measures the world-space tail delta of the matching DEF_ bone (or the
    bone itself), then reverts. Use this instead of guessing rotation signs.
    axis: 'X', 'Y', or 'Z'."""
    if axis.upper() not in {"X", "Y", "Z"}:
        return {"ok": False, "error": "axis must be X, Y, or Z"}
    return bridge.run(_code({"rig": rig_name, "bone": bone, "axis": axis.upper(), "deg": degrees},
        "import bpy, math\n"
        "arm = bpy.data.objects.get(P['rig'])\n"
        "if not arm or arm.type != 'ARMATURE':\n"
        "    result = {'error': 'Armature not found: ' + P['rig']}\n"
        "else:\n"
        "    pb = arm.pose.bones.get(P['bone'])\n"
        "    if not pb:\n"
        "        result = {'error': 'Bone not found: ' + P['bone']}\n"
        "    else:\n"
        "        # probe the mesh PART (e.g. MecaFig_1_Leg.L) — FK bones twist on Y,\n"
        "        # so their own tail never moves even though the limb swings\n"
        "        part = P['bone'].replace('FK_', '').replace('IK_', '').replace('DEF_', '').replace('CTRL_', '')\n"
        "        mesh = next((c for c in arm.children if c.type == 'MESH'\n"
        "                     and c.name.endswith(part) and not c.name.startswith('DEF_')), None)\n"
        "        from mathutils import Vector\n"
        "        def probe_tail():\n"
        "            deps = bpy.context.evaluated_depsgraph_get()\n"
        "            if mesh is not None:\n"
        "                me = mesh.evaluated_get(deps)\n"
        "                corners = [me.matrix_world @ Vector(c) for c in me.bound_box]\n"
        "                return sum(corners, Vector()) / 8.0\n"
        "            arm_eval = arm.evaluated_get(deps)\n"
        "            p = arm_eval.pose.bones.get(P['bone'])\n"
        "            return (arm_eval.matrix_world @ p.tail).copy()\n"
        "        # animation fcurves override manual pose edits — mute during probe\n"
        "        old_action = None\n"
        "        if arm.animation_data and arm.animation_data.action:\n"
        "            old_action = arm.animation_data.action\n"
        "            arm.animation_data.action = None\n"
        "            bpy.context.view_layer.update()\n"
        "        before = probe_tail()\n"
        "        old_mode = pb.rotation_mode\n"
        "        old_euler = tuple(pb.rotation_euler)\n"
        "        pb.rotation_mode = 'XYZ'\n"
        "        idx = 'XYZ'.index(P['axis'])\n"
        "        e = list(pb.rotation_euler)\n"
        "        e[idx] = math.radians(P['deg'])\n"
        "        pb.rotation_euler = e\n"
        "        bpy.context.view_layer.update()\n"
        "        after = probe_tail()\n"
        "        pb.rotation_euler = old_euler\n"
        "        pb.rotation_mode = old_mode\n"
        "        if old_action is not None:\n"
        "            arm.animation_data.action = old_action\n"
        "        bpy.context.view_layer.update()\n"
        "        delta = [round(v, 4) for v in (after - before)]\n"
        "        result = {'bone': P['bone'], 'probe': mesh.name if mesh else P['bone'], 'axis': P['axis'],\n"
        "                  'degrees': P['deg'], 'world_tail_delta': delta,\n"
        "                  'moved': any(abs(v) > 1e-4 for v in delta),\n"
        "                  'note': 'moved=False usually means the axis is LOCKED on this bone'}"
    ))


@MCP.tool
def validate_scene() -> dict:
    """Pre-flight check before animation/render work. Returns ok, warnings,
    errors covering addons, minifigs, camera, and frame range."""
    return bridge.run(
        "import bpy, addon_utils\n"
        "warnings, errors = [], []\n"
        "enabled = {m.__name__.lower() for m in addon_utils.modules() if addon_utils.check(m.__name__)[1]}\n"
        "def has(frag):\n"
        "    return any(frag in n for n in enabled)\n"
        "if not has('mecafig'):\n"
        "    errors.append('MecaFig addon not enabled')\n"
        "if not has('epicfigrig'):\n"
        "    warnings.append('EpicFigRig addon not enabled (secondary backend unavailable)')\n"
        "if not has('mecaface'):\n"
        "    warnings.append('MecaFace not installed — facial animation uses print-swap fallback')\n"
        "figs = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE']\n"
        "if not figs:\n"
        "    warnings.append('No armatures in scene — spawn or import a minifig first')\n"
        "if not bpy.context.scene.camera:\n"
        "    warnings.append('No active camera — call frame_character before rendering')\n"
        "s = bpy.context.scene\n"
        "if s.frame_end <= s.frame_start:\n"
        "    warnings.append('Frame range is empty')\n"
        "result = {'ok': not errors, 'errors': errors, 'warnings': warnings,\n"
        "          'armatures': [o.name for o in figs],\n"
        "          'fps': s.render.fps, 'frame_range': [s.frame_start, s.frame_end]}"
    )


# =========================================================================
# CHARACTER: SPAWN / IMPORT / COLORS / PRINTS
# =========================================================================

@MCP.tool
def spawn_minifig(scale: float = 0.35, location: list[float] | None = None) -> dict:
    """Spawn a rigged MecaFig minifigure. Handles the known Blender 5.1
    view_selected error (figure still spawns). Default scale 0.35 suits
    room-scale scenes (~1.75 units tall); MecaFig native scale is 10.
    Figure faces -Y at zero rotation."""
    loc = location or [0.0, 0.0, 0.0]
    return bridge.run(_code({"scale": scale, "loc": loc},
        "import bpy\n"
        "before = {o.name for o in bpy.data.objects if o.type == 'ARMATURE'}\n"
        "try:\n"
        "    bpy.ops.mecafig.add_mecafig()\n"
        "except Exception:\n"
        "    pass  # known 5.1 view_selected failure — figure is already in scene\n"
        "new = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name not in before]\n"
        "arm = new[0] if new else next((o for o in bpy.data.objects\n"
        "    if o.type == 'ARMATURE' and getattr(o, 'mecafig', None) and o.mecafig.name != ''), None)\n"
        "if arm is None:\n"
        "    result = {'error': 'MecaFig did not spawn — is the addon enabled?'}\n"
        "else:\n"
        "    arm.scale = (P['scale'],) * 3\n"
        "    arm.location = P['loc']\n"
        "    result = {'armature': arm.name, 'scale': P['scale'], 'location': P['loc'],\n"
        "              'parts': [c.name for c in arm.children],\n"
        "              'facing': '-Y at zero rotation'}"
    ))


CHARACTER_LIBRARY = r"C:\Users\lyoko\.claude\skills\lego-rig-mcp\assets\characters"


@MCP.tool
def list_character_library() -> dict:
    """List saved characters in the project library
    (assets/characters/*.zmbx|*.zip). Pass a listed name to
    import_minifig_from_file to spawn it — no path needed."""
    import os as _os
    entries = []
    if _os.path.isdir(CHARACTER_LIBRARY):
        for f in sorted(_os.listdir(CHARACTER_LIBRARY)):
            if f.lower().endswith((".zmbx", ".zip")):
                entries.append({"name": _os.path.splitext(f)[0],
                                "file": _os.path.join(CHARACTER_LIBRARY, f)})
    return {"ok": True, "library": CHARACTER_LIBRARY, "count": len(entries),
            "characters": entries,
            "note": "Empty library? spawn_minifig needs no file — MecaFig ships a "
                    "complete generic rigged minifig. The library is for custom "
                    "mecabricks.com character exports."}


@MCP.tool
def import_minifig_from_file(filepath: str) -> dict:
    """Import a custom minifig designed on mecabricks.com (.zmbx or .zip
    export) with correct colors, prints, and geometry variants. Accepts a
    full path OR a bare character name from list_character_library."""
    import os as _os
    if not filepath.lower().endswith((".zmbx", ".zip")):
        # try resolving as a library character name
        for ext in (".zmbx", ".zip"):
            candidate = _os.path.join(CHARACTER_LIBRARY, filepath + ext)
            if _os.path.exists(candidate):
                filepath = candidate
                break
        else:
            return {"ok": False,
                    "error": f"'{filepath}' is not a .zmbx/.zip path or a library "
                             "character name — see list_character_library"}
    return bridge.run(_code({"fp": filepath},
        "import bpy, os\n"
        "if not os.path.exists(P['fp']):\n"
        "    result = {'error': 'File not found: ' + P['fp']}\n"
        "else:\n"
        "    before = {o.name for o in bpy.data.objects if o.type == 'ARMATURE'}\n"
        "    try:\n"
        "        bpy.ops.mecafig.add_mecafig_from_file(filepath=P['fp'])\n"
        "    except Exception:\n"
        "        pass\n"
        "    new = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name not in before]\n"
        "    if not new:\n"
        "        result = {'error': 'Import produced no armature'}\n"
        "    else:\n"
        "        result = {'armature': new[0].name, 'parts': [c.name for c in new[0].children]}"
    ))


@MCP.tool
def list_color_ids() -> dict:
    """Mecabricks color IDs usable with set_part_colors, plus the skin-tone
    mapping used by the image-to-character pipeline."""
    return {"ok": True, "colors": presets.COLOR_IDS, "skin_tones": presets.SKIN_TONE_MAP,
            "material_types": ["solid", "transparent", "pearlescent", "milky", "rubber",
                               "chrome", "metal", "speckle", "glitter"]}


@MCP.tool
def set_part_colors(rig_name: str, color_map: dict[str, int]) -> dict:
    """Set Mecabricks color IDs on minifig parts. color_map keys are part
    suffixes ('Head', 'Body', 'Arm.L', 'Hip', 'Leg.R', ...) or full object
    names; values are color IDs from list_color_ids. Uses the confirmed
    color_id-triggers-PBR-update pattern."""
    return bridge.run(_code({"rig": rig_name, "cmap": {k: str(v) for k, v in color_map.items()}},
        "import bpy\n"
        "arm = bpy.data.objects.get(P['rig'])\n"
        "if not arm:\n"
        "    result = {'error': 'Armature not found: ' + P['rig']}\n"
        "else:\n"
        "    bpy.context.scene.mecafig.shading.apply_settings_for = 'ACTIVE'\n"
        "    applied, missing = [], []\n"
        "    for key, cid in P['cmap'].items():\n"
        "        obj = bpy.data.objects.get(key) or bpy.data.objects.get(P['rig'] + '_' + key)\n"
        "        if obj is None or not getattr(obj, 'active_material', None):\n"
        "            obj = next((c for c in arm.children if c.type == 'MESH'\n"
        "                        and c.name.endswith(key) and not c.name.startswith('DEF_')\n"
        "                        and c.active_material), None)\n"
        "        if obj is None or not obj.active_material:\n"
        "            missing.append(key)\n"
        "            continue\n"
        "        bpy.ops.object.select_all(action='DESELECT')\n"
        "        obj.select_set(True)\n"
        "        bpy.context.view_layer.objects.active = obj\n"
        "        obj.active_material.mecafig.base.base_id['1'].color_id = cid\n"
        "        applied.append({'part': obj.name, 'color_id': cid})\n"
        "    result = {'applied': applied, 'missing': missing}"
    ))


_PRINT_BYPASS = (
    "import bpy\n"
    "arm = bpy.data.objects.get(P['rig'])\n"
    "if not arm:\n"
    "    result = {'error': 'Armature not found: ' + P['rig']}\n"
    "else:\n"
    "    mesh = bpy.data.objects.get(P['rig'] + '_' + P['part'])\n"
    "    if mesh is None or mesh.type != 'MESH' or not mesh.active_material:\n"
    "        mesh = next((c for c in arm.children if c.type == 'MESH'\n"
    "                     and P['part'] in c.name and not c.name.startswith('DEF_')\n"
    "                     and c.active_material), None)\n"
    "    if mesh is None:\n"
    "        result = {'error': P['part'] + ' mesh not found under ' + P['rig']}\n"
    "    else:\n"
    "        mat = mesh.active_material\n"
    "        tree = mat.node_tree\n"
    "        nodes, links = tree.nodes, tree.links\n"
    "        img = bpy.data.images.load(P['image'], check_existing=True)\n"
    "        img.colorspace_settings.name = 'sRGB'\n"
    "        existing = nodes.get('LEGORIG_PrintTex')\n"
    "        if existing is not None:\n"
    "            existing.image = img\n"
    "            result = {'part': mesh.name, 'image': P['image'], 'mode': 'swapped'}\n"
    "        else:\n"
    "            uv = nodes.new('ShaderNodeUVMap'); uv.uv_map = P['uv_map']; uv.location = (-500, 450)\n"
    "            tex = nodes.new('ShaderNodeTexImage'); tex.image = img; tex.location = (-200, 450)\n"
    "            tex.name = 'LEGORIG_PrintTex'\n"
    "            emit = nodes.new('ShaderNodeEmission'); emit.location = (100, 450)\n"
    "            mix = nodes.new('ShaderNodeMixShader'); mix.location = (500, 200)\n"
    "            mf_out = nodes['MecaFig']\n"
    "            mat_out = nodes['Material Output']\n"
    "            links.new(uv.outputs['UV'], tex.inputs['Vector'])\n"
    "            links.new(tex.outputs['Color'], emit.inputs['Color'])\n"
    "            links.new(tex.outputs['Alpha'], mix.inputs['Fac'])\n"
    "            links.new(mf_out.outputs['Surface'], mix.inputs[1])\n"
    "            links.new(emit.outputs['Emission'], mix.inputs[2])\n"
    "            for l in list(links):\n"
    "                if l.to_node == mat_out:\n"
    "                    links.remove(l)\n"
    "            links.new(mix.outputs['Shader'], mat_out.inputs['Surface'])\n"
    "            result = {'part': mesh.name, 'image': P['image'], 'mode': 'created',\n"
    "                      'uv_map': P['uv_map']}"
)


@MCP.tool
def apply_face_print(rig_name: str, image_path: str) -> dict:
    """Apply a face-print texture (PNG with alpha) to the minifig head using
    the Mix Shader bypass — required because MecaFig's Decoration node
    silently fails for heads on Blender 5.1. Re-running swaps the image."""
    return bridge.run(_code(
        {"rig": rig_name, "image": image_path, "part": "Head", "uv_map": "3626v3uv"},
        _PRINT_BYPASS))


@MCP.tool
def apply_torso_print(rig_name: str, image_path: str) -> dict:
    """Apply a torso-print texture to the minifig body. The front of the
    torso maps to the top-center trapezoid of 973UV (y 600-980)."""
    return bridge.run(_code(
        {"rig": rig_name, "image": image_path, "part": "Body", "uv_map": "973UV"},
        _PRINT_BYPASS))


# =========================================================================
# FACE EXPRESSIONS (print-swap backend; MecaFace used when installed)
# =========================================================================

_FACE_GEN = (
    "import bpy, numpy as np, os, math\n"
    "W, H = 1024, 1024\n"
    "BLACK = [0.0, 0.0, 0.0, 1.0]\n"
    "WHITE = [1.0, 1.0, 1.0, 1.0]\n"
    "px = np.zeros((H, W, 4), dtype=np.float32)\n"
    "def oval(cx, cy, rx, ry, c):\n"
    "    y0, x0 = max(0, cy-ry-2), max(0, cx-rx-2)\n"
    "    y1, x1 = min(H, cy+ry+2), min(W, cx+rx+2)\n"
    "    ys, xs = np.ogrid[y0:y1, x0:x1]\n"
    "    px[y0:y1, x0:x1][((xs-cx)/rx)**2 + ((ys-cy)/ry)**2 <= 1.0] = c\n"
    "def circle(cx, cy, r, c):\n"
    "    oval(cx, cy, r, r, c)\n"
    "def hline(cx, cy, w, thick, c):\n"
    "    for x in range(cx-w//2, cx+w//2):\n"
    "        for dy in range(-thick//2, thick//2+1):\n"
    "            if 0 <= cy+dy < H and 0 <= x < W:\n"
    "                px[cy+dy, x] = c\n"
    "def arc(cx, cy, w, bend, thick, c):\n"
    "    # bend > 0 curves the CENTER up (frown shape); bend < 0 center down (smile)\n"
    "    for x in range(cx-w//2, cx+w//2):\n"
    "        t = (x-(cx-w//2)) / w\n"
    "        yy = cy + int(bend*4*t*(1-t))\n"
    "        for dy in range(-thick//2, thick//2+1):\n"
    "            if 0 <= yy+dy < H and 0 <= x < W:\n"
    "                px[yy+dy, x] = c\n"
    "def slant(cx, cy, w, rise, thick, c):\n"
    "    for x in range(cx-w//2, cx+w//2):\n"
    "        t = (x-(cx-w//2)) / w\n"
    "        yy = cy + int(rise*(t-0.5))\n"
    "        for dy in range(-thick//2, thick//2+1):\n"
    "            if 0 <= yy+dy < H and 0 <= x < W:\n"
    "                px[yy+dy, x] = c\n"
    "exL, exR, ey = 455, 570, 830\n"
    "mcx, mcy = 512, 745\n"
    "expr = P['expression']\n"
    "open_eyes = expr not in ('asleep',)\n"
    "if expr == 'wink':\n"
    "    oval(exL, ey, 34, 38, BLACK); circle(exL+10, ey+12, 9, WHITE)\n"
    "    arc(exR, ey, 70, -10, 8, BLACK)\n"
    "elif open_eyes:\n"
    "    big = 1.25 if expr == 'surprised' else 1.0\n"
    "    oval(exL, ey, int(34*big), int(38*big), BLACK)\n"
    "    oval(exR, ey, int(34*big), int(38*big), BLACK)\n"
    "    circle(exL+10, ey+12, 9, WHITE); circle(exR+10, ey+12, 9, WHITE)\n"
    "else:\n"
    "    arc(exL, ey, 70, -12, 9, BLACK); arc(exR, ey, 70, -12, 9, BLACK)\n"
    "if expr == 'angry':\n"
    "    slant(exL, 885, 80, 28, 10, BLACK)   # inner ends down\n"
    "    slant(exR, 885, 80, -28, 10, BLACK)\n"
    "elif expr == 'surprised':\n"
    "    arc(exL, 905, 78, -14, 9, BLACK); arc(exR, 905, 78, -14, 9, BLACK)\n"
    "elif expr != 'asleep':\n"
    "    arc(exL, 885, 78, -14, 9, BLACK); arc(exR, 885, 78, -14, 9, BLACK)\n"
    "if expr == 'smile':\n"
    "    arc(mcx, mcy, 110, -28, 8, BLACK)\n"
    "elif expr in ('frown', 'angry'):\n"
    "    arc(mcx, mcy, 100, 24, 8, BLACK)\n"
    "elif expr == 'surprised':\n"
    "    oval(mcx, mcy, 26, 34, BLACK)\n"
    "elif expr == 'asleep':\n"
    "    hline(mcx, mcy, 70, 6, BLACK)\n"
    "else:\n"
    "    hline(mcx, mcy, 86, 7, BLACK)\n"
    "img_name = 'face_' + expr\n"
    "img = bpy.data.images.get(img_name)\n"
    "if img is None:\n"
    "    img = bpy.data.images.new(img_name, W, H, alpha=True)\n"
    "img.pixels[:] = px.flatten()\n"
    "out = os.path.join(P['outdir'], img_name + '.png')\n"
    "img.filepath_raw = out\n"
    "img.file_format = 'PNG'\n"
    "img.save()\n"
    "result = {'expression': expr, 'image_path': out}"
)


@MCP.tool
def set_facial_expression(rig_name: str, expression: str, output_dir: str = "C:/Users/lyoko/AppData/Local/Temp") -> dict:
    """Set the minifig's facial expression. Generates a LEGO-style face print
    (neutral, smile, frown, angry, surprised, wink, asleep) and applies it to
    the head via the Mix Shader bypass. If the MecaFace addon is installed,
    prefer its pose library instead (see inspect_addons face_backend)."""
    if expression not in presets.FACE_EXPRESSIONS:
        return {"ok": False, "error": f"expression must be one of {presets.FACE_EXPRESSIONS}"}
    gen = bridge.run(_code({"expression": expression, "outdir": output_dir}, _FACE_GEN))
    if not gen.get("ok"):
        return gen
    image_path = gen["result"]["image_path"]
    applied = bridge.run(_code(
        {"rig": rig_name, "image": image_path, "part": "Head", "uv_map": "3626v3uv"},
        _PRINT_BYPASS))
    if applied.get("ok"):
        applied["result"]["expression"] = expression
    return applied


# =========================================================================
# RIGGING — EpicFigRig secondary backend
# =========================================================================

@MCP.tool
def auto_rig_epicfigrig() -> dict:
    """Add an EpicFigRig minifigure rig to the scene (appends the prebuilt
    'FinishedRig' from the addon's Append.blend via bpy.ops.auto.rig).
    NOTE: EpicFigRig brings its own minifig geometry; it does not rig
    arbitrary imported meshes automatically — use its snap operators
    (snap_head.add, snap_left.add, snap_right.add) to fit imported parts."""
    return bridge.run(
        "import bpy\n"
        "before = {o.name for o in bpy.data.objects}\n"
        "try:\n"
        "    bpy.ops.auto.rig()\n"
        "    err = None\n"
        "except Exception as ex:\n"
        "    err = str(ex)\n"
        "new = [o.name for o in bpy.data.objects if o.name not in before]\n"
        "rig = next((n for n in new if 'FinishedRig' in n or 'Rig' in n), None)\n"
        "if err and not new:\n"
        "    result = {'error': 'auto.rig failed: ' + err + ' — is the epicfigrig addon enabled?'}\n"
        "else:\n"
        "    result = {'new_objects': new, 'rig': rig, 'operator_error': err}"
    )


# =========================================================================
# POSING & ANIMATION
# =========================================================================

@MCP.tool
def pose_minifig(rig_name: str, rotations: dict[str, list[float]], reset_first: bool = True) -> dict:
    """Statically pose a MecaFig. rotations maps bone names to [x, y, z]
    degrees, e.g. {"Leg.L": [-90, 0, 0], "Arm.R": [-30, 0, -20]}.
    Remember: FK_Leg/FK_Arm bones only honor the Y axis."""
    return bridge.run(_code({"rig": rig_name, "rots": rotations, "reset": reset_first},
        "import bpy, math\n"
        "arm = bpy.data.objects.get(P['rig'])\n"
        "if not arm or arm.type != 'ARMATURE':\n"
        "    result = {'error': 'Armature not found: ' + P['rig']}\n"
        "else:\n"
        "    bpy.ops.object.select_all(action='DESELECT')\n"
        "    arm.select_set(True)\n"
        "    bpy.context.view_layer.objects.active = arm\n"
        "    if P['reset']:\n"
        "        try:\n"
        "            bpy.ops.mecafig.clear_all_bones()\n"
        "        except Exception:\n"
        "            pass\n"
        "    bpy.ops.object.posemode_toggle()\n"
        "    applied, missing = [], []\n"
        "    for name, (rx, ry, rz) in P['rots'].items():\n"
        "        pb = arm.pose.bones.get(name)\n"
        "        if pb is None:\n"
        "            missing.append(name)\n"
        "            continue\n"
        "        pb.rotation_mode = 'XYZ'\n"
        "        pb.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))\n"
        "        applied.append(name)\n"
        "    bpy.ops.object.posemode_toggle()\n"
        "    result = {'applied': applied, 'missing': missing}"
    ))


_ANIM_SETUP = (
    "import bpy, math as m\n"
    "arm = bpy.data.objects.get(P['rig'])\n"
    "if not arm or arm.type != 'ARMATURE':\n"
    "    result = {'error': 'Armature not found: ' + P['rig']}\n"
    "    _abort = True\n"
    "else:\n"
    "    _abort = False\n"
    "    scene = bpy.context.scene\n"
    "    if P.get('clear', True):\n"
    "        arm.animation_data_clear()\n"
    "    bpy.ops.object.select_all(action='DESELECT')\n"
    "    arm.select_set(True)\n"
    "    bpy.context.view_layer.objects.active = arm\n"
    "    try:\n"
    "        bpy.ops.mecafig.clear_all_bones()\n"
    "    except Exception:\n"
    "        pass\n"
    "    bpy.ops.object.posemode_toggle()\n"
    "    pose = arm.pose\n"
    "    def kf_y(fr, bone, ydeg):\n"
    "        b = pose.bones.get(bone)\n"
    "        if not b: return\n"
    "        b.rotation_mode = 'XYZ'\n"
    "        b.rotation_euler = (0, m.radians(ydeg), 0)\n"
    "        b.keyframe_insert('rotation_euler', frame=fr)\n"
    "    def kf_xyz(fr, bone, x, y, z):\n"
    "        b = pose.bones.get(bone)\n"
    "        if not b: return\n"
    "        b.rotation_mode = 'XYZ'\n"
    "        b.rotation_euler = (m.radians(x), m.radians(y), m.radians(z))\n"
    "        b.keyframe_insert('rotation_euler', frame=fr)\n"
    "    def kf_hip(fr, z):\n"
    "        b = pose.bones.get('CTRL_Hip')\n"
    "        if not b: return\n"
    "        b.location = (0, 0, z)\n"
    "        b.keyframe_insert('location', frame=fr)\n"
    "    def kf_lean(fr, xdeg):\n"
    "        kf_xyz(fr, 'FK_BodyUp', xdeg, 0, 0)\n"
)

_ANIM_FINISH = (
    "    bpy.ops.object.posemode_toggle()\n"
    "    # Blender 5.1 layered actions: smooth bones, linearize object motion\n"
    "    if arm.animation_data and arm.animation_data.action:\n"
    "        action = arm.animation_data.action\n"
    "        try:\n"
    "            strip = list(action.layers)[0].strips[0]\n"
    "            bags = strip.channelbags\n"
    "        except (AttributeError, IndexError):\n"
    "            bags = []\n"
    "        for bag in bags:\n"
    "            for fc in bag.fcurves:\n"
    "                is_obj_loc = ('location' in fc.data_path and 'pose' not in fc.data_path)\n"
    "                for kp in fc.keyframe_points:\n"
    "                    kp.interpolation = 'LINEAR' if is_obj_loc else 'BEZIER'\n"
    "                    if not is_obj_loc:\n"
    "                        kp.handle_left_type = 'AUTO_CLAMPED'\n"
    "                        kp.handle_right_type = 'AUTO_CLAMPED'\n"
)


def _preset_body(preset: str) -> str:
    """Blender-side code for each preset; runs inside _ANIM_SETUP's else-block."""
    if preset == "walk_in_place":
        return (
            "    STRIDE, SWING, CYCLE = P['stride'], P['swing'], P['cycle']\n"
            "    f0 = P['start_frame']\n"
            "    for c in range(P['cycles']):\n"
            "        base = f0 + c*CYCLE\n"
            "        kf_y(base, 'FK_Leg.L', -STRIDE); kf_y(base, 'FK_Leg.R', -STRIDE)\n"
            "        kf_y(base, 'FK_Arm.L',  SWING); kf_y(base, 'FK_Arm.R',  SWING)\n"
            "        kf_hip(base, -P['bob']); kf_lean(base, P['lean'])\n"
            "        kf_y(base+CYCLE//4, 'FK_Leg.L', 0); kf_y(base+CYCLE//4, 'FK_Leg.R', 0)\n"
            "        kf_y(base+CYCLE//4, 'FK_Arm.L', 0); kf_y(base+CYCLE//4, 'FK_Arm.R', 0)\n"
            "        kf_hip(base+CYCLE//4, 0); kf_lean(base+CYCLE//4, P['lean'])\n"
            "        kf_y(base+CYCLE//2, 'FK_Leg.L', STRIDE); kf_y(base+CYCLE//2, 'FK_Leg.R', STRIDE)\n"
            "        kf_y(base+CYCLE//2, 'FK_Arm.L', -SWING); kf_y(base+CYCLE//2, 'FK_Arm.R', -SWING)\n"
            "        kf_hip(base+CYCLE//2, -P['bob']); kf_lean(base+CYCLE//2, P['lean'])\n"
            "        kf_y(base+3*CYCLE//4, 'FK_Leg.L', 0); kf_y(base+3*CYCLE//4, 'FK_Leg.R', 0)\n"
            "        kf_y(base+3*CYCLE//4, 'FK_Arm.L', 0); kf_y(base+3*CYCLE//4, 'FK_Arm.R', 0)\n"
            "        kf_hip(base+3*CYCLE//4, 0); kf_lean(base+3*CYCLE//4, P['lean'])\n"
            "    end = f0 + P['cycles']*CYCLE\n"
            "    scene.frame_start, scene.frame_end = f0, end - 1\n"
            "    result = {'preset': 'walk_in_place', 'frame_range': [f0, end-1]}\n"
        )
    if preset == "walk_path":
        return (
            "    sx, sy = P['start_xy']; ex, ey = P['end_xy']\n"
            "    dx, dy = ex-sx, ey-sy\n"
            "    heading = m.degrees(m.atan2(dx, -dy))  # facing -Y at zero rotation\n"
            "    arm.rotation_euler = (0, 0, m.radians(heading))\n"
            "    f0, f1 = P['start_frame'], P['start_frame'] + P['frames']\n"
            "    z = arm.location.z\n"
            "    arm.location = (sx, sy, z); arm.keyframe_insert('location', frame=f0)\n"
            "    arm.location = (ex, ey, z); arm.keyframe_insert('location', frame=f1)\n"
            "    STRIDE, SWING, CYCLE = P['stride'], P['swing'], P['cycle']\n"
            "    f = f0\n"
            "    while f < f1:\n"
            "        kf_y(f, 'FK_Leg.L', -STRIDE); kf_y(f, 'FK_Leg.R', -STRIDE)\n"
            "        kf_y(f, 'FK_Arm.L',  SWING); kf_y(f, 'FK_Arm.R',  SWING)\n"
            "        kf_hip(f, -P['bob']); kf_lean(f, P['lean'])\n"
            "        if f + CYCLE//4 < f1:\n"
            "            kf_y(f+CYCLE//4, 'FK_Leg.L', 0); kf_y(f+CYCLE//4, 'FK_Leg.R', 0)\n"
            "            kf_y(f+CYCLE//4, 'FK_Arm.L', 0); kf_y(f+CYCLE//4, 'FK_Arm.R', 0)\n"
            "            kf_hip(f+CYCLE//4, 0)\n"
            "        if f + CYCLE//2 < f1:\n"
            "            kf_y(f+CYCLE//2, 'FK_Leg.L', STRIDE); kf_y(f+CYCLE//2, 'FK_Leg.R', STRIDE)\n"
            "            kf_y(f+CYCLE//2, 'FK_Arm.L', -SWING); kf_y(f+CYCLE//2, 'FK_Arm.R', -SWING)\n"
            "            kf_hip(f+CYCLE//2, -P['bob'])\n"
            "        if f + 3*CYCLE//4 < f1:\n"
            "            kf_y(f+3*CYCLE//4, 'FK_Leg.L', 0); kf_y(f+3*CYCLE//4, 'FK_Leg.R', 0)\n"
            "            kf_y(f+3*CYCLE//4, 'FK_Arm.L', 0); kf_y(f+3*CYCLE//4, 'FK_Arm.R', 0)\n"
            "            kf_hip(f+3*CYCLE//4, 0)\n"
            "        f += CYCLE\n"
            "    # settle to rest at the end\n"
            "    kf_y(f1, 'FK_Leg.L', 0); kf_y(f1, 'FK_Leg.R', 0)\n"
            "    kf_y(f1, 'FK_Arm.L', 0); kf_y(f1, 'FK_Arm.R', 0)\n"
            "    kf_hip(f1, 0); kf_lean(f1, 0)\n"
            "    scene.frame_start, scene.frame_end = P['start_frame'], f1\n"
            "    result = {'preset': 'walk_path', 'frame_range': [P['start_frame'], f1],\n"
            "              'heading_deg': round(heading, 1)}\n"
        )
    if preset == "sit_down":
        return (
            "    f0 = P['start_frame']\n"
            "    kf_y(f0, 'FK_Leg.L', 0); kf_y(f0, 'FK_Leg.R', 0)\n"
            "    kf_y(f0+10, 'FK_Leg.L', -45); kf_y(f0+10, 'FK_Leg.R', 45)\n"
            "    kf_y(f0+25, 'FK_Leg.L', -90); kf_y(f0+25, 'FK_Leg.R', 90)\n"
            "    kf_y(f0+25, 'FK_Arm.L', 8);   kf_y(f0+25, 'FK_Arm.R', 8)\n"
            "    kf_lean(f0, 0); kf_lean(f0+25, 10)\n"
            "    scene.frame_end = max(scene.frame_end, f0+25)\n"
            "    result = {'preset': 'sit_down', 'frame_range': [f0, f0+25],\n"
            "              'note': 'sitting uses opposite signs: L=-90, R=+90'}\n"
        )
    if preset == "head_nod":
        return (
            "    f0 = P['start_frame']\n"
            "    for i, x in enumerate([0, 15, 0, 15, 0]):\n"
            "        kf_xyz(f0 + i*5, 'Head', x, 0, 0)\n"
            "    scene.frame_end = max(scene.frame_end, f0+20)\n"
            "    result = {'preset': 'head_nod', 'frame_range': [f0, f0+20]}\n"
        )
    if preset == "head_shake":
        return (
            "    f0 = P['start_frame']\n"
            "    for i, z in enumerate([0, 18, 0, -18, 0]):\n"
            "        kf_xyz(f0 + i*5, 'Head', 0, 0, z)\n"
            "    scene.frame_end = max(scene.frame_end, f0+20)\n"
            "    result = {'preset': 'head_shake', 'frame_range': [f0, f0+20]}\n"
        )
    if preset == "wave_hand":
        return (
            "    f0 = P['start_frame']\n"
            "    kf_xyz(f0, 'Arm.R', 0, 0, 0)\n"
            "    kf_xyz(f0+8, 'Arm.R', -50, 0, -30)\n"
            "    kf_xyz(f0+8, 'Cubitus.R', 0, 0, 0)\n"
            "    for i, z in enumerate([25, -25, 25, 0]):\n"
            "        kf_xyz(f0+13 + i*5, 'Cubitus.R', 0, 0, z)\n"
            "    kf_xyz(f0+38, 'Arm.R', 0, 0, 0)\n"
            "    scene.frame_end = max(scene.frame_end, f0+38)\n"
            "    result = {'preset': 'wave_hand', 'frame_range': [f0, f0+38]}\n"
        )
    if preset == "idle_breathing":
        return (
            "    f0 = P['start_frame']\n"
            "    for i, x in enumerate([0, 3, 0, -1, 0]):\n"
            "        kf_xyz(f0 + i*8, 'BodyDown', x, 0, 0)\n"
            "        kf_xyz(f0 + i*8, 'Head', x*0.5, 0, 0)\n"
            "    scene.frame_end = max(scene.frame_end, f0+32)\n"
            "    result = {'preset': 'idle_breathing', 'frame_range': [f0, f0+32]}\n"
        )
    if preset == "celebrate":
        return (
            "    f0 = P['start_frame']\n"
            "    for bone in ('Arm.L', 'Arm.R'):\n"
            "        kf_xyz(f0, bone, 0, 0, 0)\n"
            "        kf_xyz(f0+8, bone, -150, 0, 0)\n"
            "        kf_xyz(f0+22, bone, 0, 0, 0)\n"
            "    kf_lean(f0, 0); kf_lean(f0+8, -5); kf_lean(f0+22, 0)\n"
            "    scene.frame_end = max(scene.frame_end, f0+22)\n"
            "    result = {'preset': 'celebrate', 'frame_range': [f0, f0+22]}\n"
        )
    raise ValueError(preset)


@MCP.tool
def list_animation_presets() -> dict:
    """Available animation presets for apply_animation_preset."""
    return {"ok": True, "presets": presets.ANIMATION_PRESETS,
            "face_expressions": presets.FACE_EXPRESSIONS}


@MCP.tool
def apply_animation_preset(
    rig_name: str,
    preset: str,
    start_frame: int = 1,
    cycles: int = 4,
    frames: int = 96,
    start_xy: list[float] | None = None,
    end_xy: list[float] | None = None,
    stride: float = 33.0,
    swing: float = 20.0,
    cycle_frames: int = 24,
    bob: float = 0.05,
    lean: float = 5.0,
    fps: int = 24,
    clear_existing: bool = True,
) -> dict:
    """Apply a body animation preset to a MecaFig armature using the
    empirically confirmed bone behavior (Y-only FK limbs, mirrored axes).

    Presets: walk_in_place, walk_path, sit_down, head_nod, head_shake,
    wave_hand, idle_breathing, celebrate.

    walk_path requires start_xy and end_xy ([x, y] world coords); the figure
    is auto-rotated to face its direction of travel. Use clear_existing=False
    to layer a preset onto existing keys (e.g. sit_down after walk_path)."""
    if preset not in presets.ANIMATION_PRESETS:
        return {"ok": False, "error": f"Unknown preset '{preset}'. Options: {list(presets.ANIMATION_PRESETS)}"}
    if preset == "walk_path" and (start_xy is None or end_xy is None):
        return {"ok": False, "error": "walk_path requires start_xy and end_xy"}
    params = {
        "rig": rig_name, "start_frame": start_frame, "cycles": cycles,
        "frames": frames, "start_xy": start_xy, "end_xy": end_xy,
        "stride": stride, "swing": swing, "cycle": cycle_frames,
        "bob": bob, "lean": lean, "clear": clear_existing,
    }
    body = _preset_body(preset)
    fps_line = f"    scene.render.fps = {int(fps)}\n"
    code = _code(params, _ANIM_SETUP + fps_line + body + _ANIM_FINISH)
    return bridge.run(code)


@MCP.tool
def clear_animation(rig_name: str) -> dict:
    """Remove all animation from an armature and reset its bones to rest."""
    return bridge.run(_code({"rig": rig_name},
        "import bpy\n"
        "arm = bpy.data.objects.get(P['rig'])\n"
        "if not arm:\n"
        "    result = {'error': 'Armature not found: ' + P['rig']}\n"
        "else:\n"
        "    arm.animation_data_clear()\n"
        "    bpy.ops.object.select_all(action='DESELECT')\n"
        "    arm.select_set(True)\n"
        "    bpy.context.view_layer.objects.active = arm\n"
        "    try:\n"
        "        bpy.ops.mecafig.clear_all_bones()\n"
        "    except Exception:\n"
        "        pass\n"
        "    result = {'cleared': arm.name}"
    ))


# =========================================================================
# CAMERA & RENDER
# =========================================================================

@MCP.tool
def frame_character(rig_name: str, angle: str = "three_quarter", distance: float = 4.0, lens: float = 35.0) -> dict:
    """Place/aim a camera to frame the character. The MecaFig face is visible
    from -Y at zero rotation, so 'front' means a camera at negative Y.
    angle: front, side_left, side_right, three_quarter, top."""
    offsets = {
        "front": (0.0, -1.0, 0.45),
        "side_left": (-1.0, 0.0, 0.45),
        "side_right": (1.0, 0.0, 0.45),
        "three_quarter": (0.75, -0.75, 0.55),
        "top": (0.0, -0.2, 1.6),
    }
    if angle not in offsets:
        return {"ok": False, "error": f"angle must be one of {list(offsets)}"}
    ox, oy, oz = offsets[angle]
    return bridge.run(_code({"rig": rig_name, "o": [ox, oy, oz], "d": distance, "lens": lens, "angle": angle},
        "import bpy\n"
        "from mathutils import Vector\n"
        "arm = bpy.data.objects.get(P['rig'])\n"
        "if not arm:\n"
        "    result = {'error': 'Armature not found: ' + P['rig']}\n"
        "else:\n"
        "    # character center: armature loc + half its height (children bbox)\n"
        "    zs = []\n"
        "    for c in arm.children:\n"
        "        if c.type == 'MESH':\n"
        "            for corner in c.bound_box:\n"
        "                zs.append((c.matrix_world @ Vector(corner)).z)\n"
        "    height = (max(zs) - min(zs)) if zs else 1.75\n"
        "    center = arm.location + Vector((0, 0, height*0.5))\n"
        "    cam_obj = bpy.data.objects.get('LegoRigCamera')\n"
        "    if cam_obj is None:\n"
        "        cam_data = bpy.data.cameras.new('LegoRigCamera')\n"
        "        cam_obj = bpy.data.objects.new('LegoRigCamera', cam_data)\n"
        "        bpy.context.scene.collection.objects.link(cam_obj)\n"
        "    ox, oy, oz = P['o']\n"
        "    cam_obj.location = center + Vector((ox*P['d'], oy*P['d'], oz*P['d']))\n"
        "    direction = center - cam_obj.location\n"
        "    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()\n"
        "    cam_obj.data.lens = P['lens']\n"
        "    bpy.context.scene.camera = cam_obj\n"
        "    result = {'camera': cam_obj.name, 'angle': P['angle'],\n"
        "              'location': [round(v, 2) for v in cam_obj.location],\n"
        "              'character_height': round(height, 2)}"
    ))


@MCP.tool
def render_preview(
    output_path: str = "C:/Users/lyoko/AppData/Local/Temp/lego_preview.mp4",
    frame_start: int | None = None,
    frame_end: int | None = None,
    resolution_x: int = 1280,
    resolution_y: int = 720,
    engine: str = "WORKBENCH",
) -> dict:
    """Render an animation preview. Blender 5.1 has NO built-in video output,
    so this renders a PNG sequence and stitches it to mp4 with system ffmpeg
    (output_path ending in .mp4) or leaves the PNG sequence (.png / directory).
    engine: WORKBENCH (fast, ignores shader nodes — face prints invisible) or
    EEVEE (slower, shows face/torso prints). Omit frames to use scene range."""
    import subprocess
    import tempfile
    import os as _os

    if engine not in {"WORKBENCH", "EEVEE"}:
        return {"ok": False, "error": "engine must be WORKBENCH or EEVEE"}
    want_mp4 = output_path.lower().endswith(".mp4")
    frames_dir = (tempfile.mkdtemp(prefix="legorig_frames_") if want_mp4
                  else _os.path.dirname(output_path) or ".")
    frames_pattern = frames_dir.replace("\\", "/") + "/frame_"

    rendered = bridge.run(_code({"out": frames_pattern, "fs": frame_start, "fe": frame_end,
                                 "rx": resolution_x, "ry": resolution_y, "engine": engine},
        "import bpy\n"
        "scene = bpy.context.scene\n"
        "if not scene.camera:\n"
        "    result = {'error': 'No active camera — call frame_character first'}\n"
        "else:\n"
        "    if P['fs'] is not None: scene.frame_start = P['fs']\n"
        "    if P['fe'] is not None: scene.frame_end = P['fe']\n"
        "    scene.render.resolution_x = P['rx']\n"
        "    scene.render.resolution_y = P['ry']\n"
        "    scene.render.resolution_percentage = 100\n"
        "    scene.render.filepath = P['out']\n"
        "    scene.render.image_settings.file_format = 'PNG'\n"
        "    prev_engine = scene.render.engine\n"
        "    engines = [e.identifier for e in type(scene.render).bl_rna.properties['engine'].enum_items]\n"
        "    if P['engine'] == 'EEVEE':\n"
        "        scene.render.engine = next((e for e in engines if 'EEVEE' in e), prev_engine)\n"
        "    else:\n"
        "        scene.render.engine = 'BLENDER_WORKBENCH'\n"
        "        scene.display.shading.light = 'STUDIO'\n"
        "        scene.display.shading.color_type = 'MATERIAL'\n"
        "    try:\n"
        "        bpy.ops.render.render(animation=True)\n"
        "        result = {'frames_pattern': P['out'],\n"
        "                  'frames': [scene.frame_start, scene.frame_end],\n"
        "                  'fps': scene.render.fps,\n"
        "                  'resolution': [P['rx'], P['ry']]}\n"
        "    finally:\n"
        "        scene.render.engine = prev_engine"
    ))
    if not rendered.get("ok") or not want_mp4:
        return rendered

    info = rendered["result"]
    fps = info.get("fps", 24)
    try:
        proc = subprocess.run(
            ["ffmpeg", "-y", "-framerate", str(fps),
             "-pattern_type", "glob", "-i", frames_dir.replace("\\", "/") + "/frame_*.png",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", output_path],
            capture_output=True, text=True, timeout=300)
        if proc.returncode != 0:
            # glob unsupported on some Windows ffmpeg builds — fall back to %04d
            first = sorted(_os.listdir(frames_dir))[0]
            digits = len(first.replace("frame_", "").replace(".png", ""))
            start = info["frames"][0]
            proc = subprocess.run(
                ["ffmpeg", "-y", "-framerate", str(fps), "-start_number", str(start),
                 "-i", frames_dir.replace("\\", "/") + f"/frame_%0{digits}d.png",
                 "-c:v", "libx264", "-pix_fmt", "yuv420p", output_path],
                capture_output=True, text=True, timeout=300)
        if proc.returncode != 0:
            return {"ok": False, "error": "ffmpeg failed: " + proc.stderr[-500:],
                    "frames_dir": frames_dir}
    except FileNotFoundError:
        return {"ok": False, "error": "ffmpeg not on PATH — PNG frames kept",
                "frames_dir": frames_dir}
    return {"ok": True, "result": {"rendered": output_path, "fps": fps,
                                   "frames": info["frames"],
                                   "resolution": info["resolution"]}}


if __name__ == "__main__":
    MCP.run()
