"""Make two placeholder room images (before / after) for the demo, so the repo ships no photos. Replace them with
your own project photos (same names, or change the paths in demo.js)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
D = Path(__file__).resolve().parent / 'photos'; D.mkdir(exist_ok=True)
W, H = 1200, 1200
def room(wall, floor, side, warm):
    im = Image.new('RGB', (W, H), wall); d = ImageDraw.Draw(im)
    d.polygon([(0, H), (W, H), (W * .78, H * .66), (W * .22, H * .66)], fill=floor)            # floor
    d.polygon([(0, 0), (W * .22, H * .12), (W * .22, H * .66), (0, H)], fill=side)              # left wall
    d.polygon([(W, 0), (W * .78, H * .12), (W * .78, H * .66), (W, H)], fill=side)              # right wall
    d.rectangle([W * .40, H * .22, W * .62, H * .52], fill=(236, 232, 224))                     # window
    if warm:
        for k in range(8): d.line([(W * (.1 + k * .1), H), (W * (.39 + k * .03), H * .66)], fill=(150, 112, 80), width=3)  # oak boards
        d.rounded_rectangle([W * .28, H * .58, W * .72, H * .74], 30, fill=(214, 204, 188))       # sofa
        d.rounded_rectangle([W * .30, H * .52, W * .70, H * .62], 30, fill=(224, 215, 200))
        d.ellipse([W * .80, H * .30, W * .90, H * .40], fill=(240, 214, 170))                      # lamp
        d.line([(W * .85, H * .40), (W * .85, H * .72)], fill=(80, 70, 60), width=6)
        d.rectangle([W * .40, H * .78, W * .60, H * .82], fill=(176, 160, 140))                    # rug edge
    return im.filter(ImageFilter.GaussianBlur(1.2))
room((205, 205, 203), (160, 158, 154), (185, 185, 183), False).save(D / 'before.jpg', quality=90)
room((238, 228, 214), (186, 146, 108), (226, 214, 198), True).save(D / 'after.jpg', quality=90)
print('placeholders in', D)
