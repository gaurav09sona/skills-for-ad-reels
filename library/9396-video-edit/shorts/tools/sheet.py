#!/usr/bin/env python3
"""Contact sheets with timecodes: how Claude "watches" a video.

usage:
  python3 sheet.py VIDEO OUT.jpg [--from 0] [--to END] [--fps 0.2] [--cols 6] [--w 256]
      one frame every 1/fps seconds between --from and --to, tiled, each labelled with its source time
  python3 sheet.py --dir STILLS_DIR OUT.jpg [--cols 8] [--step 0.5]
      tile numbered stills (render.mjs --sheet) and label them step × index

Read the first seconds of a reel at 4–6 fps, a whole long video at 0.2 fps, a candidate range at 1–2 fps.
Needs Pillow for the labels (python3 -m pip install pillow); without it the sheet has no timecodes.
"""
import argparse
import os
import shutil
import subprocess
import tempfile


def label_tile(frames, out, cols, times):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        Image = None
    if Image is None:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-pattern_type', 'glob', '-i', os.path.join(os.path.dirname(frames[0]), '*.jpg'),
                        '-vf', f'tile={cols}x{(len(frames) + cols - 1) // cols}:padding=4:color=white', '-frames:v', '1', out], check=True)
        return
    ims = [Image.open(f).convert('RGB') for f in frames]
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    S = Image.new('RGB', (cols * (w + 4), rows * (h + 4)), 'white')
    d = ImageDraw.Draw(S)
    for i, (im, t) in enumerate(zip(ims, times)):
        x, y = (i % cols) * (w + 4), (i // cols) * (h + 4)
        S.paste(im, (x, y))
        lab = f'{int(t // 60)}:{t % 60:04.1f}'
        d.rectangle([x, y, x + 52, y + 16], fill='black'); d.text((x + 3, y + 2), lab, fill='yellow')
    S.save(out, quality=86)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video', nargs='?')
    ap.add_argument('out')
    ap.add_argument('--dir')
    ap.add_argument('--from', dest='t0', type=float, default=0)
    ap.add_argument('--to', dest='t1', type=float, default=None)
    ap.add_argument('--fps', type=float, default=0.2)
    ap.add_argument('--cols', type=int, default=6)
    ap.add_argument('--w', type=int, default=256)
    ap.add_argument('--step', type=float, default=0.5)
    a = ap.parse_args()
    if a.dir:
        fs = sorted(os.path.join(a.dir, f) for f in os.listdir(a.dir) if f.endswith('.jpg'))
        tmp = tempfile.mkdtemp()
        small = []
        for f in fs:
            o = os.path.join(tmp, os.path.basename(f))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', f'scale={a.w}:-2', o], check=True)
            small.append(o)
        label_tile(small, a.out, a.cols, [i * a.step for i in range(len(small))])
        shutil.rmtree(tmp)
        return
    tmp = tempfile.mkdtemp()
    dur = ['-t', str(a.t1 - a.t0)] if a.t1 else []
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a.t0), *dur, '-i', a.video, '-vf', f'fps={a.fps},scale={a.w}:-2', '-q:v', '4',
                    os.path.join(tmp, '%05d.jpg')], check=True)
    fs = sorted(os.path.join(tmp, f) for f in os.listdir(tmp))
    label_tile(fs, a.out, a.cols, [a.t0 + i / a.fps for i in range(len(fs))])
    shutil.rmtree(tmp)
    print(a.out)


if __name__ == '__main__':
    main()
