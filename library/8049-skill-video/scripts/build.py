#!/usr/bin/env python3
"""Build a local, editable HyperFrames composition from a reviewed manifest."""
import argparse
import json
import math
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
LIMITS = {'prompt': (1, 3, 110), 'inputs': (2, 6, 45),
          'process': (2, 5, 45), 'result': (1, 3, 110),
          'conversation': (2, 4, 110), 'loop': (3, 4, 45), 'end': (0, 0, 0)}


def string(value, name, limit, required=False):
    if not isinstance(value, str) or len(value) > limit or (required and not value.strip()):
        raise ValueError(f'{name}: expected {"nonempty " if required else ""}text up to {limit} characters')
    if '\u2014' in value:
        raise ValueError(f'{name}: replace em dash with plain sentence punctuation')


def validate(data):
    if not isinstance(data, dict):
        raise ValueError('manifest must be an object')
    string(data.get('title'), 'title', 48, True)
    string(data.get('subtitle', ''), 'subtitle', 90)
    scenes = data.get('scenes')
    if not isinstance(scenes, list) or not 2 <= len(scenes) <= 12:
        raise ValueError('scenes: expected 2 to 12 scenes')
    for i, scene in enumerate(scenes):
        if not isinstance(scene, dict) or scene.get('type') not in LIMITS:
            raise ValueError(f'scene {i}: unsupported scene type')
        d = scene.get('duration')
        if isinstance(d, bool) or not isinstance(d, (int, float)) or not math.isfinite(d) or not 4 <= d <= 20:
            raise ValueError(f'scene {i}: duration must be finite, between 4 and 20 seconds')
        string(scene.get('heading'), f'scene {i} heading', 70, True)
        string(scene.get('body', ''), f'scene {i} body', 220)
        string(scene.get('label', ''), f'scene {i} label', 40)
        lo, hi, limit = LIMITS[scene['type']]
        items = scene.get('items', [])
        if not isinstance(items, list) or not lo <= len(items) <= hi:
            raise ValueError(f'scene {i}: expected {lo} to {hi} items')
        for j, item in enumerate(items):
            string(item, f'scene {i} item {j}', limit, True)
        if scene['type'] == 'prompt' and not scene.get('body', '').strip():
            raise ValueError(f'scene {i}: prompt requires body text')
        if scene['type'] == 'prompt' and len(scene['body']) + sum(map(len, items)) > 180:
            raise ValueError(f'scene {i}: keep combined phone copy within 180 characters')
    return sum(scene['duration'] for scene in scenes)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    try:
        data = json.loads(args.manifest.read_text())
        duration = validate(data)
        if args.output.exists():
            raise ValueError('output already exists; use a new job/version directory')
        template = (ROOT / 'assets/template.html').read_text()
        payload = json.dumps(data, ensure_ascii=True).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
        html = template.replace('__MANIFEST_JSON__', payload).replace('__DURATION__', str(duration))
        args.output.mkdir(parents=True)
        assets = args.output / 'assets'
        assets.mkdir()
        for name in ('gsap.min.js', 'BarlowCondensed-600-normal.woff2', 'Figtree-500-normal.woff2', 'OFL.txt'):
            shutil.copy2(ROOT / 'assets' / name, assets / name)
        (args.output / 'index.html').write_text(html)
        (args.output / 'video.json').write_text(json.dumps(data, indent=2) + '\n')
        (args.output / 'hyperframes.json').write_text('{}\n')
        print(json.dumps({'project': str(args.output.resolve()), 'duration': duration, 'scenes': len(data['scenes']), 'status': 'built, not rendered'}))
    except (ValueError, OSError, KeyError) as exc:
        p.exit(1, f'Build failed: {exc}\n')


if __name__ == '__main__':
    main()
