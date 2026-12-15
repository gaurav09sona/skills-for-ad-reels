"""Copy to <film>/tools/scene.py and replace the demo world with the film's worlds.

    blender -b -P tools/scene.py -- build                          # builds work/scene.blend
    blender -b work/scene.blend -P tools/scene.py -- stills out/stills 0:1.2 3:9.5   # storyboard stills (50 %)
    python <kit>/render_all.py .                                    # every world, resumable, then frame check

One "world" per cut, timed by assets/beats.json {"C": [cut times...]} from the voice. Each world renders
its own PNG sequence in renders/wNN/ with HANDLE seconds before and after, so film.js has frames for the
seam blur on both sides. Worlds live far apart on x, so one .blend holds them all.
Every frame is a pure function of time (pose()), never keyframes: re-timing to a new voice is free.
"""
import bpy, json, math, os, sys
sys.path.insert(0, os.environ.get('VIDEO_DIRECTOR_BLENDER') or os.path.join(os.path.expanduser('~'), '.claude', 'skills', 'video-director', 'blender'))
from studio import *
from motion import drop, squash_scale, spring, tail, path, events_json, smooth

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['build']
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
FPS, HANDLE = 24, 0.5
B = json.load(open(os.path.join(ROOT, 'assets', 'beats.json')))
C = B['C']
SPACING = 120.0                                   # metres between world locations: far enough that lights never leak


# ------------------------------------------------------------------ motion, computed once (same at build and render)
# demo: a gummy drop lands on its cushion on the first beat after the cut, then a chrome ball lands beside it
DROP = drop(t_land=C[0] + 0.6, height=2.6)
BALL = drop(t_land=C[0] + 1.4, height=3.4, stiff=1.0, lam=0.033, damp=62.0)   # heavier: deeper sink, smaller hop


def build():
    setup_render('EEVEE', FPS, samples=16)
    studio_world('studio', tint='#F6E6EE')
    camera(lens=50, fstop=2.2)
    coll = bpy.data.collections.new('w0'); bpy.context.scene.collection.children.link(coll)
    x0 = 0 * SPACING
    cove('cove0', '#F7E1E6', coll, x0)
    light_rig((x0, 0, 1), coll=coll, tag='0')
    card('flag0', (x0 - 3, -9, 6), (x0, 0, 1), 10, 6, '#2A1830', 1.0, coll)          # chrome needs something dark to reflect
    card('strip0', (x0 + 5, -4, 2.5), (x0, 0, 1), 0.5, 6, '#FF6FAE', 7.0, coll)
    rounded_box('cushion0', 3.2, 3.2, 0.5, satin('m_cushion', '#F6B9A0'), coll, bevel=0.22).location = (x0, 0, 0.25)
    d = prim('uv_sphere', 'drop0', gummy('m_drop', '#F2A93B'), coll, radius=0.45, segments=48, ring_count=24)
    for v in d.data.vertices:                     # teardrop: pinch the top
        z = v.co.z / 0.45
        if z > 0: k = 1 - 0.55 * z ** 2; v.co.x *= k; v.co.y *= k; v.co.z = 0.45 * (z * 1.25 + 0.35 * z ** 3)
    prim('uv_sphere', 'ball0', chrome('m_chrome'), coll, radius=0.35, segments=48, ring_count=24)
    finish('#F7E1E6')
    os.makedirs(os.path.join(ROOT, 'work'), exist_ok=True)
    events_json(os.path.join(ROOT, 'assets', 'events.json'), drop=DROP, ball=BALL)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'work', 'scene.blend'))
    print('built', len(bpy.data.objects), 'objects')


def pose(world, T):
    """Everything on screen at time T (seconds of the film) for this world."""
    x0 = world * SPACING; t = T - C[world]
    if world == 0:
        top = 0.5                                                     # cushion top
        # squash scales about the centre, so lift by radius x z-scale to keep the bottom on the contact point
        d = bpy.data.objects['drop0']; sq = squash_scale(DROP.squash(T))
        d.scale = sq; d.location = (x0 - 0.5, 0, top + DROP.z(T) + 0.45 * sq[2])
        b = bpy.data.objects['ball0']; sq = squash_scale(0.4 * BALL.squash(T))   # chrome barely squashes: it reads as heavy
        b.scale = sq; b.location = (x0 + 0.8, 0.2, top + BALL.z(T) + 0.35 * sq[2])
        pos, look = path([(-HANDLE, ((x0 + 1.5, -9, 3.4), (x0, 0, 0.9))), (C[1] - C[0], ((x0 - 0.8, -7.5, 3.0), (x0, 0, 0.8)))], t)
        cam_set(pos, look)


def render(world):
    sc = bpy.context.scene
    n = int(round((C[world + 1] - C[world] + 2 * HANDLE) * FPS))
    drive(lambda T: pose(world, T), FPS, t0=C[world] - HANDLE)
    render_frames(os.path.join(ROOT, 'renders', f'w{world:02d}'), range(n))
    print('rendered world', world, n, 'frames')


if ARGS[0] == 'build':
    build()
elif ARGS[0] == 'stills':
    # one process for all stills, so shaders compile once
    bpy.app.handlers.frame_change_pre.clear()
    for item in ARGS[2:]:
        w, T = item.split(':'); w, T = int(w), float(T)
        pose(w, T); bpy.context.view_layer.update()
        still(os.path.join(ARGS[1], f'w{w:02d}_{T:05.2f}.png'))
elif ARGS[0] == 'render':
    render(int(ARGS[1]))
