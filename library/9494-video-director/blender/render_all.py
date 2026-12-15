"""Render every world of a Blender-rendered film, resumably, then check the frames.

    python render_all.py <film dir> [--worlds 0-13] [--jobs 1] [--no-check]

Expects <film dir>/tools/scene.py to accept `render <world>` and <film dir>/work/scene.blend to exist
(run `scene.py build` first). Frames already on disk are skipped, so after a crash or a --fix from
check_frames.py just run it again. Each world is its own Blender process: one bad world cannot take the
others down, and memory never piles up over a long film.
"""
import argparse, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

BLENDER = os.environ.get('BLENDER', r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
HERE = os.path.dirname(os.path.abspath(__file__))

ap = argparse.ArgumentParser()
ap.add_argument('film')
ap.add_argument('--worlds', default=None, help='e.g. 0-13 or 2,5,7')
ap.add_argument('--jobs', type=int, default=1, help='parallel Blender processes; 2 helps EEVEE only with VRAM to spare')
ap.add_argument('--no-check', action='store_true')
a = ap.parse_args()

film = os.path.abspath(a.film)
blend = os.path.join(film, 'work', 'scene.blend')
scene = os.path.join(film, 'tools', 'scene.py')
if not os.path.exists(blend):
    sys.exit(f'no {blend}: run  blender -b -P tools/scene.py -- build  first')


def parse(spec):
    out = []
    for part in spec.split(','):
        if '-' in part:
            lo, hi = part.split('-'); out += range(int(lo), int(hi) + 1)
        else:
            out.append(int(part))
    return out


if a.worlds:
    worlds = parse(a.worlds)
else:
    import json
    worlds = list(range(len(json.load(open(os.path.join(film, 'assets', 'beats.json')))['C']) - 1))


def run(w):
    t0 = time.time()
    p = subprocess.run([BLENDER, '-b', blend, '-P', scene, '--', 'render', str(w)], cwd=film,
                       capture_output=True, text=True, errors='replace')
    tail = [l for l in p.stdout.splitlines() if 'rendered world' in l or 'Error' in l or 'Traceback' in l]
    print(f'world {w}: exit {p.returncode}, {time.time() - t0:.0f}s', *tail[-3:], sep='\n  ', flush=True)
    return p.returncode


with ThreadPoolExecutor(a.jobs) as ex:
    codes = list(ex.map(run, worlds))

if not a.no_check:
    p = subprocess.run([BLENDER, '-b', '--factory-startup', '--python', os.path.join(HERE, 'check_frames.py'), '--',
                        os.path.join(film, 'renders')], capture_output=True, text=True, errors='replace')
    print('\n'.join(l for l in p.stdout.splitlines() if l.startswith(('BAD', 'checked'))))
    if p.returncode:
        print('bad frames found: rerun check_frames.py with --fix, then this script again')
        sys.exit(1)
sys.exit(1 if any(codes) else 0)
