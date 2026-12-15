"""Contact check: render the landing and resting moments from a side camera at floor height, no motion blur.
Adjust the times, the camera and the world, then run from the film folder:
    blender -b work/scene.blend -P <kit>/side_check.py
Look at out/side_*.png: every bottom must sit on its surface (no gap, no sinking)."""
import bpy, sys, os
sys.path.insert(0, os.environ.get('VIDEO_DIRECTOR_BLENDER') or os.path.join(os.path.expanduser('~'), '.claude', 'skills', 'video-director', 'blender'))
sys.argv = [sys.argv[0], '--', 'x']
src = os.path.join(os.getcwd(), 'tools', 'scene.py'); g = {'__file__': src}; exec(open(src).read().split("if ARGS[0] == 'build'")[0], g); globals().update(g)
sc = bpy.context.scene; sc.render.use_motion_blur = False
for T in (0.55, 0.62, 0.68, 1.2, 1.42, 2.4):
    pose(0, T); cam_set((0.2, -6, 0.55), (0.2, 0, 0.55), lens=80, fstop=16); bpy.context.view_layer.update()
    still(f'out/side_{T:.2f}.png', 30)
