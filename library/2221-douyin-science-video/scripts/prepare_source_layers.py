"""Prepare v3 RGBA/real-ink/source-tone layers without RGB color filtering."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image


def binary(path, size):
    with Image.open(path) as image:
        if image.size != size:
            raise ValueError('mask size differs from original source')
        a = np.array(image.convert('L'))
    if not np.isin(a, [0, 255]).all():
        raise ValueError('mask must be binary 0/255')
    return a > 0


def prepare_layers(source, ink_mask, output_dir, canvas_size, rect, content_mask=None):
    with Image.open(source) as image:
        rgba = image.convert('RGBA')
    alpha = np.array(rgba)[:, :, 3]
    if content_mask is None and not (alpha == 0).any():
        raise ValueError('opaque source requires explicit complete-object content mask')
    support = binary(content_mask, rgba.size) if content_mask else alpha > 0
    support &= alpha > 0
    ink = binary(ink_mask, rgba.size)
    if not ink.any() or (ink & ~support).any():
        raise ValueError('real ink must be nonempty and inside complete foreground')
    yy, xx = np.where(support)
    if not len(xx):
        raise ValueError('empty source foreground')
    bbox = (int(xx.min()), int(yy.min()), int(xx.max()+1), int(yy.max()+1))
    a = np.array(rgba);a[:, :, 3] = np.where(support, a[:, :, 3], 0)
    crop = Image.fromarray(a).crop(bbox)
    x, y, width, height = rect
    cw, ch = canvas_size
    if any(type(v) is not int for v in [x, y, width, height, cw, ch]) or min(width, height, cw, ch) <= 0 or min(x, y) < 0 or x+width > cw or y+height > ch:
        raise ValueError('rect outside canvas')
    scale = min(width/crop.width, height/crop.height)
    size = (max(1, round(crop.width*scale)), max(1, round(crop.height*scale)))
    position = (x+(width-size[0])//2, y+(height-size[1])//2)
    layer = Image.new('RGBA', canvas_size)
    layer.alpha_composite(crop.resize(size, Image.Resampling.BILINEAR), position)
    visible = np.array(layer)[:, :, 3] > 0
    seed = Image.fromarray(ink.astype(np.uint8)*255).crop(bbox).resize(size, Image.Resampling.NEAREST)
    full_ink = Image.new('L', canvas_size);full_ink.paste(seed, position)
    mapped = (np.array(full_ink) > 0) & visible
    if not mapped.any():
        raise ValueError('placement loses real ink; enlarge the object')
    out = Path(output_dir);out.mkdir(parents=True, exist_ok=True)
    layer.save(out/'source.png')
    Image.fromarray(mapped.astype(np.uint8)*255).save(out/'ink.png')
    Image.fromarray((visible & ~mapped).astype(np.uint8)*255).save(out/'tone.png')
    return {'sourceFile':str(out/'source.png'),'inkMaskFile':str(out/'ink.png'),
            'sourceToneMaskFile':str(out/'tone.png'),'visibleSize':list(size)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',required=True);p.add_argument('--ink-mask',required=True)
    p.add_argument('--content-mask');p.add_argument('--output-dir',required=True)
    p.add_argument('--canvas-size',nargs=2,type=int,default=[1080,1920])
    p.add_argument('--rect',nargs=4,type=int,required=True)
    a=p.parse_args()
    import json
    print(json.dumps(prepare_layers(a.source,a.ink_mask,a.output_dir,tuple(a.canvas_size),a.rect,a.content_mask),ensure_ascii=False))

if __name__=='__main__':main()
