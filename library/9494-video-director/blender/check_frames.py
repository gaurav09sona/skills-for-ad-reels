"""Find frames a film must not use: missing, unreadable, black, or flat (one colour).

Runs inside Blender because Blender can always read its own PNGs (no Pillow needed):
    blender -b --factory-startup --python check_frames.py -- <renders dir> [--fix]

<renders dir> holds w00/, w01/ ... (or PNGs directly). With --fix the bad files are deleted, so the next
resumable render fills exactly those frames. Prints one line per bad frame and a summary; exit code 1 if any.
"""
import bpy, os, re, sys

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
root = os.path.abspath(args[0])       # Blender reads relative paths against the .blend, not the shell
fix = '--fix' in args


def dirs(r):
    subs = sorted(d for d in os.listdir(r) if os.path.isdir(os.path.join(r, d)) and re.fullmatch(r'w\d+', d))
    return [os.path.join(r, d) for d in subs] or [r]


def stats(path):
    im = bpy.data.images.load(path, check_existing=False)
    try:
        w, h = im.size
        if w == 0 or h == 0: return None
        px = im.pixels[:]                 # RGBA floats; sample a grid instead of every pixel to stay fast
        step = max(1, (w * h) // 4000) * 4
        lum = [0.2126 * px[i] + 0.7152 * px[i + 1] + 0.0722 * px[i + 2] for i in range(0, len(px) - 3, step)]
        mean = sum(lum) / len(lum)
        spread = max(lum) - min(lum)
        return mean, spread
    finally:
        bpy.data.images.remove(im)


bad = []
total = 0
for d in dirs(root):
    files = sorted(f for f in os.listdir(d) if re.fullmatch(r'\d{4}\.png', f))
    nums = [int(f[:4]) for f in files]
    if nums:
        for gap in sorted(set(range(nums[0], nums[-1] + 1)) - set(nums)):
            bad.append((os.path.join(d, f'{gap:04d}.png'), 'missing'))
    for f in files:
        p = os.path.join(d, f); total += 1
        try:
            s = stats(p)
        except Exception as e:
            s = None
        if s is None:
            bad.append((p, 'unreadable'))
        elif s[0] < 0.02:
            bad.append((p, f'black (mean {s[0]:.3f})'))
        elif s[1] < 0.01:
            bad.append((p, f'flat (spread {s[1]:.3f})'))
    for f in os.listdir(d):
        if f.endswith('.tmp.png'):
            bad.append((os.path.join(d, f), 'leftover temp from a killed render'))

for p, why in bad:
    print(f'BAD {p}: {why}')
    if fix and why != 'missing' and os.path.exists(p):
        os.remove(p)
print(f'checked {total} frames, {len(bad)} bad' + (' (deleted, re-render to fill them)' if fix and bad else ''))
sys.exit(1 if bad else 0)
