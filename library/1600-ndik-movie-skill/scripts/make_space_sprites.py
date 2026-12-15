import os
import math
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import sys
SCRATCH = os.environ.get("NDIK_WORK_DIR", os.path.abspath("./build_ndik"))
for i, arg in enumerate(sys.argv):
    if arg in ("--work-dir", "--out-dir") and i + 1 < len(sys.argv):
        SCRATCH = os.path.abspath(sys.argv[i + 1])
SPRITES_DIR = os.path.join(SCRATCH, "sprites")
os.makedirs(SPRITES_DIR, exist_ok=True)

font_candidates = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
font_path = next((f for f in font_candidates if os.path.exists(f)), None)

def draw_thick_curve(draw, pts, color, width):
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i+1]], fill=color, width=width, joint="curve")
    for p in pts:
        r = width // 2
        draw.ellipse([p[0]-r, p[1]-r, p[0]+r, p[1]+r], fill=color)

def quad_bezier(p0, p1, p2, steps=28):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        x = (1-t)**2 * p0[0] + 2*(1-t)*t * p1[0] + t**2 * p2[0]
        y = (1-t)**2 * p0[1] + 2*(1-t)*t * p1[1] + t**2 * p2[1]
        pts.append((x, y))
    return pts

def make_stickman(pose_idx):
    W, H = 900, 1300
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cx = 400
    # 1. LEGS
    leg_l = quad_bezier((cx - 55, 860), (cx - 85, 1040), (cx - 65, 1220))
    leg_r = quad_bezier((cx + 55, 860), (cx + 80, 1040), (cx + 65, 1220))
    draw_thick_curve(draw, leg_l, (15, 15, 20, 255), 22)
    draw_thick_curve(draw, leg_r, (15, 15, 20, 255), 22)
    draw.ellipse([cx - 105, 1205, cx - 35, 1238], fill=(15, 15, 20, 255))
    draw.ellipse([cx + 35, 1205, cx + 105, 1238], fill=(15, 15, 20, 255))

    # 2. LEFT ARM (Hand on hip)
    arm_l = quad_bezier((cx - 135, 560), (cx - 255, 650), (cx - 140, 745))
    draw_thick_curve(draw, arm_l, (15, 15, 20, 255), 22)

    # 3. RIGHT ARM (Reaching to flush handle)
    if pose_idx == 0:
        arm_r = quad_bezier((cx + 135, 560), (cx + 240, 585), (cx + 340, 535))
    elif pose_idx == 1:
        arm_r = quad_bezier((cx + 135, 560), (cx + 240, 620), (cx + 345, 615))
    else:
        arm_r = quad_bezier((cx + 135, 560), (cx + 230, 540), (cx + 295, 450))
    draw_thick_curve(draw, arm_r, (15, 15, 20, 255), 22)

    # 4. TORSO (Bean/Pill yellow jumpsuit with smooth inner shadow)
    torso_box = [cx - 145, 490, cx + 145, 900]
    draw.rounded_rectangle(torso_box, radius=135, fill=(235, 180, 30, 255), outline=(15, 15, 20, 255), width=16)
    draw.rounded_rectangle([cx - 130, 505, cx + 95, 875], radius=115, fill=(248, 198, 42, 255))
    # Re-stroke outer torso outline cleanly
    draw.rounded_rectangle(torso_box, radius=135, fill=None, outline=(15, 15, 20, 255), width=16)

    # Black collar
    draw.chord([cx - 95, 465, cx + 95, 555], start=0, end=180, fill=(22, 22, 28, 255), outline=(15, 15, 20, 255), width=10)

    # VOV chevrons
    f_small = ImageFont.truetype(font_path, 26) if font_path else ImageFont.load_default()
    draw.text((cx - 34, 558), "VOV", font=f_small, fill=(25, 25, 30, 255))

    # Flag patch
    patch_box = [cx - 102, 595, cx - 54, 628]
    draw.rectangle(patch_box, fill=(240, 240, 245, 255), outline=(20, 20, 25, 255), width=4)
    draw.rectangle([cx - 100, 597, cx - 80, 612], fill=(30, 70, 180, 255))
    for ly in [603, 613, 622]:
        draw.line([(cx - 78 if ly < 620 else cx - 98, ly), (cx - 56, ly)], fill=(210, 40, 40, 255), width=4)

    # "NEW GUY" badge
    tag_box = [cx - 42, 592, cx + 92, 636]
    draw.rounded_rectangle(tag_box, radius=8, fill=(248, 246, 235, 255), outline=(25, 25, 30, 255), width=5)
    f_tag = ImageFont.truetype(font_path, 22) if font_path else ImageFont.load_default()
    draw.text((cx - 32, 601), "NEW GUY", font=f_tag, fill=(20, 20, 25, 255))

    # 5. HEAD (Large white circle with soft rim shadow & thick black outline)
    head_box = [cx - 190, 130, cx + 190, 505]
    draw.ellipse(head_box, fill=(235, 236, 242, 255), outline=(15, 15, 20, 255), width=16)
    draw.ellipse([cx - 182, 138, cx + 165, 485], fill=(252, 252, 254, 255))
    draw.ellipse(head_box, fill=None, outline=(15, 15, 20, 255), width=16)

    # 6. HAIR
    hair_poly = [
        (cx - 175, 255), (cx - 185, 200), (cx - 135, 170), (cx - 110, 125),
        (cx - 50, 140), (cx - 10, 95), (cx + 45, 130), (cx + 105, 115),
        (cx + 140, 165), (cx + 185, 195), (cx + 175, 260), (cx + 125, 225),
        (cx + 75, 240), (cx + 15, 210), (cx - 45, 238), (cx - 115, 218),
    ]
    draw.polygon(hair_poly, fill=(148, 102, 46, 255))
    draw_thick_curve(draw, hair_poly + [hair_poly[0]], (15, 15, 20, 255), 14)

    # 7. EXPRESSION
    if pose_idx == 0:
        eye_l_arc = quad_bezier((cx - 105, 315), (cx - 65, 270), (cx - 25, 315))
        eye_r_arc = quad_bezier((cx + 25, 315), (cx + 65, 270), (cx + 105, 315))
        draw_thick_curve(draw, eye_l_arc, (15, 15, 20, 255), 14)
        draw_thick_curve(draw, eye_r_arc, (15, 15, 20, 255), 14)
        brow_l = quad_bezier((cx - 105, 265), (cx - 65, 248), (cx - 30, 265))
        brow_r = quad_bezier((cx + 30, 265), (cx + 65, 248), (cx + 105, 265))
        draw_thick_curve(draw, brow_l, (15, 15, 20, 255), 10)
        draw_thick_curve(draw, brow_r, (15, 15, 20, 255), 10)
        draw.chord([cx - 50, 330, cx + 50, 410], start=0, end=180, fill=(20, 20, 25, 255), outline=(15, 15, 20, 255), width=8)
    elif pose_idx == 1:
        draw.ellipse([cx - 90, 285, cx - 35, 340], fill=(15, 15, 20, 255))
        draw.ellipse([cx + 35, 285, cx + 90, 340], fill=(15, 15, 20, 255))
        draw.ellipse([cx - 68, 298, cx - 50, 316], fill=(255, 255, 255, 255))
        draw.ellipse([cx + 57, 298, cx + 75, 316], fill=(255, 255, 255, 255))
        draw_thick_curve(draw, [(cx - 105, 268), (cx - 25, 253)], (15, 15, 20, 255), 12)
        draw_thick_curve(draw, [(cx + 25, 258), (cx + 105, 243)], (15, 15, 20, 255), 12)
        smirk = quad_bezier((cx - 45, 375), (cx + 10, 395), (cx + 65, 355))
        draw_thick_curve(draw, smirk, (15, 15, 20, 255), 13)
        sweat = [(cx - 135, 245), (cx - 152, 285), (cx - 135, 300), (cx - 118, 285)]
        draw.polygon(sweat, fill=(95, 215, 255, 255), outline=(15, 15, 20, 255), width=5)
    else:
        draw.ellipse([cx - 105, 265, cx - 15, 355], fill=(255, 255, 255, 255), outline=(15, 15, 20, 255), width=10)
        draw.ellipse([cx + 15, 265, cx + 105, 355], fill=(255, 255, 255, 255), outline=(15, 15, 20, 255), width=10)
        draw.ellipse([cx - 70, 300, cx - 45, 325], fill=(15, 15, 20, 255))
        draw.ellipse([cx + 45, 300, cx + 70, 325], fill=(15, 15, 20, 255))
        brow_l = quad_bezier((cx - 105, 248), (cx - 60, 222), (cx - 20, 245))
        brow_r = quad_bezier((cx + 20, 245), (cx + 60, 222), (cx + 105, 248))
        draw_thick_curve(draw, brow_l, (15, 15, 20, 255), 11)
        draw_thick_curve(draw, brow_r, (15, 15, 20, 255), 11)
        wavy = quad_bezier((cx - 45, 390), (cx, 370), (cx + 45, 390))
        draw_thick_curve(draw, wavy, (15, 15, 20, 255), 12)

    out_path = os.path.join(SPRITES_DIR, f"stickman_pose_{pose_idx}.png")
    img.save(out_path)

for p in range(3):
    make_stickman(p)

# Create properly masked Earth horizon backdrop for window
EW, EH = 1024, 1024
e_img = Image.new("RGBA", (EW, EH), (2, 3, 8, 255))
d_e = ImageDraw.Draw(e_img)
random.seed(77)
for _ in range(320):
    sx, sy = random.randint(0, EW - 1), random.randint(0, int(EH * 0.7))
    sr = random.choice([1, 1, 2, 2, 3])
    b = random.randint(190, 255)
    d_e.ellipse([sx-sr, sy-sr, sx+sr, sy+sr], fill=(b, b, 255, 255))

# Glowing atmosphere behind Earth disc
glow_layer = Image.new("RGBA", (EW, EH), (0, 0, 0, 0))
d_g = ImageDraw.Draw(glow_layer)
d_g.ellipse([-360, 515, EW + 360, 1750], fill=(55, 175, 255, 240))
glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=48))
e_img = Image.alpha_composite(e_img, glow_layer)

# Create Earth disc & mask continents inside it (Smooth rich ocean blue gradient + wispy white clouds, just like Ricks Clips 00:00!)
earth_bbox = [-320, 560, EW + 320, 1750]
earth_mask = Image.new("L", (EW, EH), 0)
ImageDraw.Draw(earth_mask).ellipse(earth_bbox, fill=255)

earth_fill = Image.new("RGBA", (EW, EH), (18, 82, 205, 255))
cloud_layer = Image.new("RGBA", (EW, EH), (0, 0, 0, 0))
d_cl = ImageDraw.Draw(cloud_layer)
d_cl.ellipse([-80, 565, 580, 720], fill=(165, 215, 255, 180))
d_cl.ellipse([320, 595, 980, 760], fill=(140, 198, 255, 165))
d_cl.ellipse([80, 580, 480, 650], fill=(255, 255, 255, 195))
d_cl.ellipse([480, 625, 880, 695], fill=(255, 255, 255, 175))
cloud_layer = cloud_layer.filter(ImageFilter.GaussianBlur(radius=32))
earth_fill = Image.alpha_composite(earth_fill, cloud_layer)

e_img.paste(earth_fill, (0, 0), earth_mask)
# Bright cyan/white atmospheric rim arc
ImageDraw.Draw(e_img).arc(earth_bbox, start=200, end=340, fill=(200, 245, 255, 255), width=18)

earth_bg_path = os.path.join(SPRITES_DIR, "earth_window_bg.png")
e_img.save(earth_bg_path)

# Also create a Glowing Star/Ice Crystal Sprite with 4-point lens flare & soft halo!
SW = 128
s_img = Image.new("RGBA", (SW, SW), (0, 0, 0, 0))
ds = ImageDraw.Draw(s_img)
# Outer soft cyan/white glow
ds.ellipse([18, 18, SW-18, SW-18], fill=(150, 230, 255, 140))
# 4-point sparkle flare lines
ds.polygon([(SW//2, 2), (SW//2 - 7, SW//2), (SW//2, SW-2), (SW//2 + 7, SW//2)], fill=(230, 250, 255, 235))
ds.polygon([(2, SW//2), (SW//2, SW//2 - 7), (SW-2, SW//2), (SW//2, SW//2 + 7)], fill=(230, 250, 255, 235))
s_img = s_img.filter(ImageFilter.GaussianBlur(radius=3))
# Bright solid diamond core
ds = ImageDraw.Draw(s_img)
ds.ellipse([SW//2 - 14, SW//2 - 14, SW//2 + 14, SW//2 + 14], fill=(255, 255, 255, 255))
star_sprite_path = os.path.join(SPRITES_DIR, "star_flare.png")
s_img.save(star_sprite_path)
print("Updated sprites, earth_window_bg.png & star_flare.png")
