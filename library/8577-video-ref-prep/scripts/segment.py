#!/usr/bin/env python3
"""Cut a subject out of a photo with a local AI mask (rembg isnet-general-use), or decode HEIC.

Run with the skill's venv (has rembg, onnxruntime, pillow-heif; model cached offline):
  ~/.local/share/video-ref-prep/venv/bin/python -I segment.py cut SRC OUT.png --crop X Y W H [--preview P.jpg]
  ~/.local/share/video-ref-prep/venv/bin/python -I segment.py heic SRC.heic OUT.png

`cut` crops SRC (any format incl. HEIC), predicts a mask and writes an RGBA PNG (transparent
background) to OUT. Open that PNG in PhotoCraft for the colour/size/background steps.
--preview writes the cutout on magenta so leftover background is easy to spot.
--mask picks the strategy (look at the preview, switch if it fails):
  isnet     (default) crisp hair edges; dark clothes on dark backgrounds can go semi-transparent.
  solid     isnet edges + u2net_human_seg body, kept to the one person at --seed: fixes see-through
            suits/sweaters. Can drag in background people/objects that touch the subject.
  clean     isnet with faint ghosts dropped (alpha levels) and only the blob at --seed kept: for
            semi-transparent background people, signs, chairs behind the head.
--seed FX FY  subject point as fractions of the crop (default 0.5 0.35, roughly the face).
"""
import argparse, os, sys
os.environ.setdefault("U2NET_HOME", os.path.expanduser("~/.local/share/video-ref-prep/u2net"))
from PIL import Image, ImageOps
import pillow_heif
pillow_heif.register_heif_opener()


def load(path):
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")


def refine(im, m, how, seed):
    import numpy as np
    from scipy import ndimage as nd
    from rembg import remove, new_session
    w, h = im.size; sx, sy = int(seed[0] * w), int(seed[1] * h)
    iz = np.array(m.convert("L")).astype(np.float32) / 255

    def pick(binary):
        lab, _ = nd.label(binary); l = lab[sy, sx]
        if l == 0:
            _, ind = nd.distance_transform_edt(lab == 0, return_indices=True)
            l = lab[ind[0][sy, sx], ind[1][sy, sx]]
        return lab == l
    if how == "solid":
        hs = np.array(remove(im, session=new_session("u2net_human_seg"), only_mask=True).convert("L")) > 127
        person = pick(hs); r = max(3, int(min(w, h) * 0.006))
        core = nd.binary_erosion(person, iterations=r)
        support = nd.gaussian_filter(nd.binary_dilation(person, iterations=r * 3).astype(np.float32), r)
        a = np.maximum(iz, core.astype(np.float32)) * support
    else:  # clean
        a = np.clip((iz - 0.35) / 0.4, 0, 1)
        keep = pick(a > 0.5); r = max(2, int(min(w, h) * 0.004))
        a = nd.gaussian_filter(a * nd.binary_dilation(keep, iterations=r), 0.7)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["cut", "heic"])
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--crop", type=int, nargs=4, metavar=("X", "Y", "W", "H"))
    ap.add_argument("--model", default="isnet-general-use")
    ap.add_argument("--preview")
    ap.add_argument("--mask", choices=["isnet", "solid", "clean"], default="isnet")
    ap.add_argument("--seed", type=float, nargs=2, default=[0.5, 0.35])
    a = ap.parse_args()
    im = load(a.src)
    if a.mode == "heic":
        im.save(a.out); print(a.out, im.size); return
    if a.crop:
        x, y, w, h = a.crop; im = im.crop((x, y, x + w, y + h))
    from rembg import remove, new_session
    m = remove(im, session=new_session(a.model), only_mask=True)
    if a.mask != "isnet":
        m = refine(im, m, a.mask, a.seed)
    rgba = im.copy(); rgba.putalpha(m); rgba.save(a.out)
    if a.preview:
        bg = Image.new("RGB", im.size, (255, 0, 255)); bg.paste(im, (0, 0), m)
        bg.thumbnail((1100, 1100)); bg.save(a.preview)
    print(a.out, rgba.size)


if __name__ == "__main__":
    sys.exit(main())
