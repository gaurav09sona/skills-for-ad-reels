"""Generate the paper-grain overlay (assets/grain.png): soft, warm, deterministic noise. No third-party texture.
usage: make_grain.py [out.png]   (render.py calls it on first use)"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

def make(out, w=1080, h=1920, seed=7):
    rng = np.random.default_rng(seed)
    fine = rng.normal(0, 1, (h, w))
    coarse = np.array(Image.fromarray(rng.normal(0, 1, (h // 8, w // 8)).astype(np.float32)).resize((w, h), Image.BICUBIC))
    g = 0.75 * fine + 0.25 * coarse
    v = np.clip(240 + g * 9, 200, 255).astype(np.uint8)          # light grey grain around 240, multiplied onto the paper
    img = Image.fromarray(v, 'L').filter(ImageFilter.GaussianBlur(0.4)).convert('RGB')
    Path(out).parent.mkdir(parents=True, exist_ok=True); img.save(out, optimize=True); print('grain', out)

if __name__ == '__main__':
    make(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent / 'assets' / 'grain.png')
