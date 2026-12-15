"""Compile authored local ink/tone strokes; never infer semantic order or recolor."""
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image


def compile_source_plan(path, region, ink, tone, ownership):
    data = json.loads(Path(path).read_text())
    if data.get('schemaVersion') not in (1, 2) or data.get('kind') != 'ordered-source' or data.get('objectId') != region['id']:
        raise ValueError('orderedSourceFile requires schemaVersion=1 or 2, kind=ordered-source and matching objectId')
    strokes = data.get('strokes', [])
    unit_masks, leaf_order, closing = load_drawing_units(data, Path(path).parent, ink | tone)
    order = leaf_order if unit_masks else data.get('structureOrder')
    if not strokes or not isinstance(order, list) or not order or len(set(order)) != len(order):
        raise ValueError('ordered source requires unique structureOrder and strokes')
    height, width = ink.shape
    samples, distances, pixels, seen, parts = [], [], [], set(), []
    previous = None
    total = 0.0
    tone_started = False
    painted = np.zeros_like(ink, dtype=bool)
    closures = []
    def close_unit(part, distance):
        if not unit_masks:
            return
        if np.any(unit_masks[part] & ~painted):
            raise ValueError(f'drawing unit {part} is incomplete before leaving; no residual repair allowed')
        for unit_id in closing[part]:
            mask = unit_masks[unit_id]
            if np.any(mask & ~painted):
                raise ValueError(f'parent drawing unit {unit_id} is incomplete before leaving')
            closures.append(dict(unitId=unit_id, atDistance=distance, mask=mask, pixelCount=int(mask.sum())))
    for index, stroke in enumerate(strokes):
        part = stroke.get('unitId') if unit_masks else stroke.get('part')
        if unit_masks and part not in leaf_order:
            raise ValueError('stroke unitId must reference an authored leaf drawing unit')
        if not isinstance(part, str) or not part.strip() or stroke.get('strokeIndex') != index:
            raise ValueError('source stroke needs named part and sequential strokeIndex')
        if not parts or parts[-1] != part:
            if parts:
                close_unit(parts[-1], total)
            if part in parts:
                raise ValueError('cannot return to completed source structure')
            parts.append(part)
            if unit_masks and parts != leaf_order[:len(parts)]:
                raise ValueError('drawing unit order differs from authored tree; parent cannot reopen under a new child ID')
            tone_started = False
            if stroke.get('paintRole') != 'ink' and (not unit_masks or np.any(ink & unit_masks[part])):
                raise ValueError('each source structure starts with real ink')
        role = stroke.get('paintRole')
        if role not in ('ink', 'tone') or (role == 'ink' and tone_started):
            raise ValueError('source structure must finish ink before tone')
        tone_started |= role == 'tone'
        points = stroke.get('points')
        if not isinstance(points, list) or len(points) < 2:
            raise ValueError('source stroke requires at least two points')
        if points[0] != stroke.get('lockedStart') or points[-1] != stroke.get('lockedEnd') or not stroke.get('directionRule'):
            raise ValueError('source stroke direction and endpoints must be locked')
        permit = ink if role == 'ink' else tone
        if unit_masks:
            permit = permit & unit_masks[part]
        for point in points:
            if not isinstance(point, list) or len(point) != 2 or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in point):
                raise ValueError('source path requires finite coordinates')
            x, y = point
            if not (0 <= x < width and 0 <= y < height) or not (0 <= round(x) < width and 0 <= round(y) < height) or not permit[round(y), round(x)]:
                raise ValueError('source path must follow its real ink/tone mask')
        if previous is not None:
            length = math.dist(previous, points[0])
            steps = max(1, math.ceil(length))
            for k in range(1, steps + 1):
                q = [previous[d] + (points[0][d] - previous[d]) * k / steps for d in range(2)]
                samples.append((*q, False))
                distances.append(total + length * k / steps)
            total += length
        local = [0.0]
        for a, b in zip(points, points[1:]):
            local.append(local[-1] + math.dist(a, b))
        samples.extend((x, y, True) for x, y in points)
        distances.extend(total + value for value in local)
        coverage = stroke.get('coverage')
        if not isinstance(coverage, list) or not coverage:
            raise ValueError('source stroke requires explicit coverage')
        radius = stroke.get('coverageRadiusPx')
        maximum = max(1, math.ceil((4 if role == 'ink' else 24) * width / 1080))
        if isinstance(radius, bool) or not isinstance(radius, (int, float)) or not math.isfinite(radius) or not 0 < radius <= maximum:
            raise ValueError('source coverage radius exceeds local brush bound')
        for item in coverage:
            if not isinstance(item, list) or len(item) != 3 or any(type(v) is not int for v in item):
                raise ValueError('source coverage requires integer [x,y,pointIndex]')
            x, y, point_index = item
            if not (0 <= x < width and 0 <= y < height and 0 <= point_index < len(points)) or not permit[y, x] or not ownership[y, x]:
                raise ValueError('source coverage outside its mask/ownership')
            if (x, y) in seen:
                raise ValueError('duplicate source pixel ownership')
            if math.dist((x, y), points[point_index]) > radius + 1e-6:
                raise ValueError('source coverage is too far from actual brush; refusing whole-area reveal')
            seen.add((x, y))
            painted[y, x] = True
            pixels.append((total + local[point_index], x, y))
        total += local[-1]
        previous = points[-1]
    if parts:
        close_unit(parts[-1], total)
    if parts != order:
        raise ValueError('source structure order differs from declared structureOrder')
    expected = set(zip(*np.nonzero(ink | tone)[::-1]))
    if seen != expected:
        raise ValueError('source coverage incomplete; refusing finish-frame patch')
    if total <= 0:
        raise ValueError('source path must have positive arc length')
    return samples, np.array(distances), np.array(sorted(pixels), dtype=float), closures


def compile_source(path, region, ink, tone, ownership):
    """Keep the existing three-value API for v1 callers."""
    return compile_source_plan(path, region, ink, tone, ownership)[:3]


def load_drawing_units(data, base, foreground):
    """Validate immutable authored pixel ownership before compiling any strokes."""
    if data.get('schemaVersion') == 1:
        return {}, [], {}
    roots = data.get('drawingUnits')
    if not isinstance(roots, list) or not roots:
        raise ValueError('schemaVersion=2 requires ordered drawingUnits')
    masks, leaves, closing = {}, [], {}
    def visit(node):
        if not isinstance(node, dict):
            raise ValueError('drawing unit must be an object')
        uid = node.get('id')
        if not isinstance(uid, str) or not uid.strip() or uid in masks or not isinstance(node.get('name'), str) or not node['name'].strip():
            raise ValueError('drawing units require unique stable IDs and names')
        file = node.get('maskFile')
        if not isinstance(file, str) or not file:
            raise ValueError('drawing unit requires explicit maskFile; no residual fallback')
        with Image.open(base / file) as image:
            raw = np.array(image)
        if raw.shape != foreground.shape or raw.ndim != 2 or not np.isin(raw, [0, 255]).all():
            raise ValueError(f'{uid}: drawing unit mask must be full-canvas binary 0/255')
        mask = raw > 0
        if not mask.any() or np.any(mask & ~foreground):
            raise ValueError(f'{uid}: empty unit or unit outside original foreground')
        masks[uid] = mask
        children = node.get('children', [])
        if not isinstance(children, list):
            raise ValueError('drawing unit children must be ordered list')
        if children:
            union = np.zeros_like(foreground)
            for child in children:
                child_mask, last_leaf = visit(child)
                if np.any(union & child_mask):
                    raise ValueError(f'{uid}: duplicate sibling pixel ownership')
                union |= child_mask
            if not np.array_equal(union, mask):
                raise ValueError(f'{uid}: parent/child masks differ; missing pixels cannot be appended later')
        else:
            leaves.append(uid)
            closing[uid] = []
            last_leaf = uid
        closing[last_leaf].append(uid)
        return mask, last_leaf
    union = np.zeros_like(foreground)
    for root in roots:
        mask, _ = visit(root)
        if np.any(union & mask):
            raise ValueError('duplicate root drawing unit ownership')
        union |= mask
    if not np.array_equal(union, foreground):
        raise ValueError('drawing units do not cover original foreground; unassigned pixels are forbidden')
    return masks, leaves, closing


def check_unit_closures(closures, cursor, shown, distance):
    """Check actual rendered pixels at declared unit boundaries, including parents."""
    while cursor < len(closures) and distance + 1e-9 >= closures[cursor]['atDistance']:
        unit = closures[cursor]
        if np.any(unit['mask'] & ~shown):
            raise ValueError(f"{unit['unitId']}: actual drawing unit incomplete before transition")
        cursor += 1
    return cursor
