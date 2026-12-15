"""2.5D parallax camera on a still: image -> code -> animation, no video model, pixels stay on-model.

The subject is cut out (offline: your own cutout with --fg, a cutout command in PARALLAX_CUTOUT, or the rembg package
with its BiRefNet model), the hole behind it is filled, and the two planes move at different speeds so the camera seems
to travel through depth. Runs on CPU; uses NVENC when ffmpeg has it, else libx264.

  python -I parallax.py still.png --move push --seconds 4 --out shot.mp4
  --move push|pull|left|right|rise|fall|orbit   --amount 1.0 (0.5 gentle, 1.5 strong)
  --aspect 9:16|16:9|1:1|4:5   --height 1920   --fps 30   --ease inout|out|in|linear
  --drift 1.0 (handheld sway, 0 = locked)   --grain 0.04   --vignette 0.25
  --fg cutout.png (your own transparent cutout, same size as the still)
  --no-cutout (single plane: a plain camera move, for landscapes and plates)
  --focus x,y (0-1; where the camera pushes toward; default = the subject's centre)
  --keep (keep the cutout and filled background next to the output, for a look)
Cutout command: PARALLAX_CUTOUT="python my_cutout.py {in} --out {out}" ({out} must be an RGBA PNG the size of the still).
"""
import argparse, math, os, shlex, shutil, subprocess, sys, tempfile
from pathlib import Path

import cv2
import numpy as np

ASPECT = {'9:16': 9 / 16, '16:9': 16 / 9, '1:1': 1.0, '4:5': 4 / 5}
OVERSCAN = 1.10  # planes are drawn 10% larger than the frame so a move never shows an edge


def ease(t, kind):
    if kind == 'linear':
        return t
    if kind == 'out':
        return 1 - (1 - t) ** 3
    if kind == 'in':
        return t ** 3
    return t * t * (3 - 2 * t)  # inout


def cover(img, w, h):
    """Scale and centre-crop so the image covers w x h."""
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih)
    r = cv2.resize(img, (max(w, round(iw * s)), max(h, round(ih * s))), interpolation=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA)
    y0, x0 = (r.shape[0] - h) // 2, (r.shape[1] - w) // 2
    return r[y0:y0 + h, x0:x0 + w]


def make_cutout(src, tmp):
    work = tmp / ('in' + src.suffix.lower())
    shutil.copy2(src, work)
    out = tmp / 'in_cutout.png'
    cmd = os.environ.get('PARALLAX_CUTOUT')
    if cmd:  # your own cutout tool, e.g. a BiRefNet script
        parts = [c.replace('{in}', str(work)).replace('{out}', str(out)) for c in shlex.split(cmd, posix=os.name != 'nt')]
        r = subprocess.run(parts, capture_output=True, text=True)
        if not out.exists():
            sys.exit('cutout failed:\n' + (r.stderr or r.stdout)[-1500:])
        return out
    try:  # optional: pip install "rembg[cpu]" (it downloads its model on first use)
        from rembg import new_session, remove
        from PIL import Image
    except Exception:
        sys.exit('No cutout tool: pass --fg cutout.png, set PARALLAX_CUTOUT, pip install "rembg[cpu]", or use --no-cutout.')
    remove(Image.open(work).convert('RGB'), session=new_session('birefnet-general')).save(out)
    return out


def fill_background(rgb, alpha):
    """Fill the area behind the subject so the background plane can slide under it."""
    h, w = alpha.shape
    k = max(3, w // 60) | 1
    hole = cv2.dilate((alpha > 0.04).astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    sw = 384
    sh = max(8, round(h * sw / w))
    small = cv2.resize(rgb, (sw, sh), interpolation=cv2.INTER_AREA)
    shole = cv2.resize(hole, (sw, sh), interpolation=cv2.INTER_NEAREST)
    filled = cv2.inpaint(small, shole, 9, cv2.INPAINT_TELEA)
    filled = cv2.GaussianBlur(filled, (0, 0), 3)
    big = cv2.resize(filled, (w, h), interpolation=cv2.INTER_CUBIC)
    m = cv2.GaussianBlur(hole, (0, 0), max(2, w / 200)).astype(np.float32)[..., None] / 255
    return (rgb.astype(np.float32) * (1 - m) + big.astype(np.float32) * m).astype(np.uint8)


def plane(img, scale, dx, dy, cx, cy, w, h, border):
    """Scale about (cx, cy) then shift by (dx, dy), sampled into the w x h frame of a plane that is OVERSCAN larger."""
    ph, pw = img.shape[:2]
    ox, oy = (pw - w) / 2, (ph - h) / 2
    m = np.float32([[scale, 0, cx + ox - scale * (cx + ox) - ox + dx], [0, scale, cy + oy - scale * (cy + oy) - oy + dy]])
    return cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=border)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('image'); ap.add_argument('--out', required=True)
    ap.add_argument('--move', default='push', choices=['push', 'pull', 'left', 'right', 'rise', 'fall', 'orbit'])
    ap.add_argument('--amount', type=float, default=1.0); ap.add_argument('--seconds', type=float, default=4)
    ap.add_argument('--fps', type=int, default=30); ap.add_argument('--aspect', default='9:16', choices=list(ASPECT))
    ap.add_argument('--height', type=int, default=1920); ap.add_argument('--ease', default='inout', choices=['inout', 'out', 'in', 'linear'])
    ap.add_argument('--drift', type=float, default=1.0); ap.add_argument('--grain', type=float, default=0.04)
    ap.add_argument('--vignette', type=float, default=0.25); ap.add_argument('--fg'); ap.add_argument('--no-cutout', action='store_true')
    ap.add_argument('--focus'); ap.add_argument('--keep', action='store_true')
    a = ap.parse_args()

    src = Path(a.image)
    h = a.height // 2 * 2
    w = round(h * ASPECT[a.aspect]) // 2 * 2
    pw, ph = round(w * OVERSCAN) // 2 * 2, round(h * OVERSCAN) // 2 * 2
    raw = cv2.imread(str(src), cv2.IMREAD_COLOR)
    if raw is None:
        sys.exit(f'cannot read {src}')

    alpha_full = None
    with tempfile.TemporaryDirectory() as td:
        if not a.no_cutout:
            cut = Path(a.fg) if a.fg else make_cutout(src, Path(td))
            c = cv2.imread(str(cut), cv2.IMREAD_UNCHANGED)
            if c is None or c.ndim < 3 or c.shape[2] < 4:
                sys.exit(f'{cut} has no alpha channel')
            if c.shape[:2] != raw.shape[:2]:
                c = cv2.resize(c, (raw.shape[1], raw.shape[0]), interpolation=cv2.INTER_LANCZOS4)
            alpha_full = c[..., 3]
            if a.keep:
                shutil.copy2(cut, Path(a.out).with_name(Path(a.out).stem + '_fg.png'))

    bg_rgb = cover(raw, pw, ph)
    cx, cy = w / 2, h / 2
    fg_p = al_p = None
    if alpha_full is not None:
        al = cover(alpha_full, pw, ph).astype(np.float32) / 255
        cover_frac = float((al > 0.5).mean())
        if cover_frac < 0.01 or cover_frac > 0.85:
            print(f'subject covers {cover_frac:.0%} of the frame: using a single plane', flush=True)
        else:
            ys, xs = np.nonzero(al > 0.5)
            cx, cy = float(xs.mean()) - (pw - w) / 2, float(ys.mean()) - (ph - h) / 2
            fg_p = bg_rgb.astype(np.float32) * al[..., None]  # premultiplied subject
            al_p = al
            bg_rgb = fill_background(bg_rgb, al)
            if a.keep:
                cv2.imwrite(str(Path(a.out).with_name(Path(a.out).stem + '_bg.jpg')), bg_rgb)
    if a.focus:
        fx, fy = (float(v) for v in a.focus.split(','))
        cx, cy = fx * w, fy * h
    cx, cy = min(max(cx, w * 0.2), w * 0.8), min(max(cy, h * 0.2), h * 0.8)

    # how far each plane travels over the shot (fractions of the frame); the near plane moves more
    k = a.amount
    Z = {'push': (0.045, 0.11), 'pull': (-0.045, -0.11), 'orbit': (0.02, 0.05)}
    X = {'left': (0.012, 0.035), 'right': (-0.012, -0.035), 'orbit': (-0.012, 0.022)}
    Y = {'rise': (0.012, 0.035), 'fall': (-0.012, -0.035)}
    zb, zf = (v * k for v in Z.get(a.move, (0.012, 0.03)))  # every move breathes in a little
    xb, xf = (v * k * w for v in X.get(a.move, (0, 0)))
    yb, yf = (v * k * h for v in Y.get(a.move, (0, 0)))
    # keep travel inside the overscan margin
    lim = (OVERSCAN - 1) / 2 * 0.9
    for name, val, size in (('x', max(abs(xb), abs(xf)), w), ('y', max(abs(yb), abs(yf)), h)):
        if val / size > lim:
            sys.exit(f'--amount too large for this move ({name} travel {val / size:.1%} of the frame, limit {lim:.1%})')

    n = max(2, round(a.seconds * a.fps))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    vig = 1 - a.vignette * np.clip((((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 2, 0, 1)[..., None] ** 1.5
    rng = np.random.default_rng(7)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    has_nvenc = 'h264_nvenc' in subprocess.run(['ffmpeg', '-hide_banner', '-encoders'], capture_output=True, text=True).stdout
    enc = ['-c:v', 'h264_nvenc', '-preset', 'p6', '-rc', 'vbr', '-cq', '18', '-b:v', '0'] if has_nvenc else ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17']
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(a.fps), '-i', '-',
           *enc, '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        t = i / (n - 1)
        e = ease(t, a.ease)
        p = e - 0.5  # pans pass through the original framing mid-shot
        sway = a.drift * w * 0.0018
        dxs, dys = sway * math.sin(2 * math.pi * (0.13 * t * a.seconds) + 0.7), sway * 0.7 * math.sin(2 * math.pi * (0.09 * t * a.seconds) + 2.1)
        # a push starts on the original framing; a pull starts zoomed in and ends on it
        sb = 1 + zb * e if zb >= 0 else 1 - zb * (1 - e)
        sf = 1 + zf * e if zf >= 0 else 1 - zf * (1 - e)
        frame = plane(bg_rgb, sb, xb * p + dxs * 0.4, yb * p + dys * 0.4, cx, cy, w, h, cv2.BORDER_REFLECT).astype(np.float32)
        if fg_p is not None:
            f = plane(fg_p, sf, xf * p + dxs, yf * p + dys, cx, cy, w, h, cv2.BORDER_CONSTANT)
            al = plane(al_p, sf, xf * p + dxs, yf * p + dys, cx, cy, w, h, cv2.BORDER_CONSTANT)[..., None]
            frame = frame * (1 - al) + f
        frame *= vig
        if a.grain > 0:
            frame += rng.normal(0, a.grain * 255 * 0.35, (h // 2, w // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
        try:
            ff.stdin.write(np.clip(frame, 0, 255).astype(np.uint8).tobytes())
        except BrokenPipeError:
            break
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit('ffmpeg failed')
    print(f'{a.move} {a.seconds:g}s {w}x{h}@{a.fps} planes={"2" if fg_p is not None else "1"} -> {out}', flush=True)


if __name__ == '__main__':
    main()
