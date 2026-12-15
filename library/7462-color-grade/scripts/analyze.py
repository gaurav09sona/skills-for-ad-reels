#!/usr/bin/env python3
"""Revelado neutro + estadisticas para diagnostico previo al grade.
Imprime exposicion, clipping, sombras tapadas y balance de blancos, y guarda
un proxy neutro para revisar con los ojos ANTES de graduar.

Uso: python3 analyze.py SRC [--out DIR]   (default DIR=analysis)
"""
import sys, os
import numpy as np
import imageio.v2 as imageio
import cv2

RAW_EXT = {'.arw','.cr2','.cr3','.nef','.raf','.dng','.rw2','.orf','.pef','.srw','.raw'}

def develop_neutral(src):
    ext = os.path.splitext(src)[1].lower()
    if ext in RAW_EXT:
        import rawpy
        with rawpy.imread(src) as raw:
            return raw.postprocess(use_camera_wb=True, no_auto_bright=True, output_bps=8,
                gamma=(2.222, 4.5), output_color=rawpy.ColorSpace.sRGB)
    img = imageio.imread(src)
    if img.ndim == 2: img = np.stack([img]*3, -1)
    return img[..., :3]

def main():
    src = sys.argv[1]
    outdir = sys.argv[sys.argv.index('--out')+1] if '--out' in sys.argv else 'analysis'
    name = os.path.splitext(os.path.basename(src))[0]
    rgb = develop_neutral(src)
    arr = rgb.astype(np.float32)/255.0
    R, G, B = arr[...,0], arr[...,1], arr[...,2]
    lum = 0.2126*R + 0.7152*G + 0.0722*B
    pct = lambda p: float(np.percentile(lum, p))
    print(f"=== {name} ===  {rgb.shape[1]}x{rgb.shape[0]}")
    print(f"lum p1/p50/p99 : {pct(1):.3f} / {pct(50):.3f} / {pct(99):.3f}")
    print(f"clip altas (>0.99): {100*np.mean(lum>0.99):.2f}%   sombras tapadas (<0.02): {100*np.mean(lum<0.02):.2f}%")
    print(f"WB ratio R/G, B/G : {R.mean()/G.mean():.3f} / {B.mean()/G.mean():.3f}  ", end="")
    bg = B.mean()/G.mean()
    print("(frio/azulado)" if bg > 1.08 else "(calido)" if bg < 0.95 else "(neutro)")
    os.makedirs(outdir, exist_ok=True)
    h, w = rgb.shape[:2]; s = 1400/max(h, w)
    proxy = cv2.resize(rgb, (int(w*s), int(h*s)), interpolation=cv2.INTER_AREA)
    out = f"{outdir}/{name}_neutral.jpg"
    imageio.imwrite(out, proxy, quality=92)
    print(f"proxy neutro: {out}")

if __name__ == '__main__':
    main()
