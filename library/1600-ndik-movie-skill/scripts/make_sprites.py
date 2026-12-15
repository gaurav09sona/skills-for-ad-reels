import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import sys
SCRATCH = os.environ.get("NDIK_WORK_DIR", os.path.abspath("./build_ndik"))
for i, arg in enumerate(sys.argv):
    if arg in ("--work-dir", "--out-dir") and i + 1 < len(sys.argv):
        SCRATCH = os.path.abspath(sys.argv[i + 1])
SPRITES_DIR = os.path.join(SCRATCH, "sprites_horror")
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

def make_horror_stickman(mode):
    """
    mode 0: Guard calm/sleepy holding coffee mug
    mode 1: Guard startled/alert looking toward knocking door, sweat drop, holding flashlight
    mode 2: Guard terrified (shaking pupils, pale face, screaming mouth)
    mode 3: DOPPELGANGER (Same guard uniform & hair, eerie darkened skin, hollow black eyes with glowing white pinpricks, impossibly wide ear-to-ear grin!)
    """
    W, H = 900, 1300
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cx = 420
    is_doppel = (mode == 3)

    # 1. LEGS
    leg_l = quad_bezier((cx - 55, 860), (cx - 80, 1040), (cx - 65, 1220))
    leg_r = quad_bezier((cx + 55, 860), (cx + 80, 1040), (cx + 65, 1220))
    draw_thick_curve(draw, leg_l, (12, 12, 18, 255), 22)
    draw_thick_curve(draw, leg_r, (12, 12, 18, 255), 22)
    draw.ellipse([cx - 105, 1205, cx - 35, 1238], fill=(12, 12, 18, 255))
    draw.ellipse([cx + 35, 1205, cx + 105, 1238], fill=(12, 12, 18, 255))

    # 2. ARMS
    if mode == 0:
        # Left arm on hip, right arm holding warm coffee mug
        arm_l = quad_bezier((cx - 135, 560), (cx - 245, 650), (cx - 140, 745))
        arm_r = quad_bezier((cx + 135, 560), (cx + 250, 620), (cx + 280, 545))
        draw_thick_curve(draw, arm_l, (12, 12, 18, 255), 22)
        draw_thick_curve(draw, arm_r, (12, 12, 18, 255), 22)
        # Coffee mug
        draw.rounded_rectangle([cx + 255, 495, cx + 325, 580], radius=10, fill=(225, 75, 55, 255), outline=(15, 15, 20, 255), width=8)
        draw.arc([cx + 310, 510, cx + 350, 565], start=-90, end=90, fill=(15, 15, 20, 255), width=8)
    elif mode == 1:
        # Pointing flashlight toward the right (toward the door)
        arm_l = quad_bezier((cx - 135, 560), (cx - 230, 660), (cx - 165, 760))
        arm_r = quad_bezier((cx + 135, 560), (cx + 240, 585), (cx + 335, 555))
        draw_thick_curve(draw, arm_l, (12, 12, 18, 255), 22)
        draw_thick_curve(draw, arm_r, (12, 12, 18, 255), 22)
        # Flashlight body + glowing cone
        draw.polygon([(cx + 310, 540), (cx + 385, 525), (cx + 385, 575), (cx + 310, 565)], fill=(50, 55, 65, 255), outline=(12, 12, 18, 255), width=8)
        draw.ellipse([cx + 375, 525, cx + 398, 575], fill=(255, 245, 175, 255), outline=(12, 12, 18, 255), width=5)
    elif mode == 2:
        # Hands up near head in sheer terror!
        arm_l = quad_bezier((cx - 135, 560), (cx - 260, 480), (cx - 185, 355))
        arm_r = quad_bezier((cx + 135, 560), (cx + 260, 480), (cx + 185, 355))
        draw_thick_curve(draw, arm_l, (12, 12, 18, 255), 22)
        draw_thick_curve(draw, arm_r, (12, 12, 18, 255), 22)
    else:
        # Doppelganger: eerie long arms hanging down & one hand raised waving slowly
        arm_l = quad_bezier((cx - 135, 560), (cx - 210, 740), (cx - 185, 950))
        arm_r = quad_bezier((cx + 135, 560), (cx + 285, 470), (cx + 245, 320))
        draw_thick_curve(draw, arm_l, (8, 8, 12, 255), 24)
        draw_thick_curve(draw, arm_r, (8, 8, 12, 255), 24)

    # 3. TORSO (Night Security Blue Uniform Pill with Black Tie & Gold Shield Badge - Ricks Clips style!)
    torso_box = [cx - 145, 490, cx + 145, 900]
    u_dark = (32, 58, 98, 255) if not is_doppel else (20, 32, 55, 255)
    u_main = (48, 84, 138, 255) if not is_doppel else (28, 46, 78, 255)
    draw.rounded_rectangle(torso_box, radius=135, fill=u_dark, outline=(12, 12, 18, 255), width=16)
    draw.rounded_rectangle([cx - 130, 505, cx + 95, 875], radius=115, fill=u_main)
    draw.rounded_rectangle(torso_box, radius=135, fill=None, outline=(12, 12, 18, 255), width=16)

    # White shirt collar V-neck & Black security tie
    draw.polygon([(cx - 55, 485), (cx + 55, 485), (cx, 560)], fill=(235, 238, 245, 255), outline=(12, 12, 18, 255), width=8)
    draw.polygon([(cx - 14, 535), (cx + 14, 535), (cx + 22, 685), (cx, 715), (cx - 22, 685)], fill=(18, 18, 24, 255))

    # Gold Security Shield Badge on left chest
    badge_pts = [(cx - 82, 565), (cx - 48, 565), (cx - 42, 602), (cx - 65, 625), (cx - 88, 602)]
    draw.polygon(badge_pts, fill=(245, 195, 45, 255), outline=(15, 15, 20, 255), width=5)

    # White Name Tag "GUARD" on right chest
    tag_box = [cx + 30, 575, cx + 122, 615]
    draw.rounded_rectangle(tag_box, radius=7, fill=(245, 245, 240, 255), outline=(20, 20, 25, 255), width=5)
    f_tag = ImageFont.truetype(font_path, 20) if font_path else ImageFont.load_default()
    draw.text((cx + 38, 584), "GUARD", font=f_tag, fill=(15, 15, 20, 255))

    # Dark belt around waist
    draw.rectangle([cx - 140, 795, cx + 140, 828], fill=(20, 22, 28, 255), outline=(12, 12, 18, 255), width=6)
    draw.rectangle([cx - 24, 792, cx + 24, 831], fill=(215, 175, 45, 255), outline=(12, 12, 18, 255), width=5)

    # 4. HEAD
    head_box = [cx - 190, 130, cx + 190, 505]
    h_shadow = (222, 226, 235, 255) if not is_doppel else (165, 172, 188, 255)
    h_fill   = (248, 250, 254, 255) if not is_doppel else (195, 202, 218, 255)
    draw.ellipse(head_box, fill=h_shadow, outline=(12, 12, 18, 255), width=16)
    draw.ellipse([cx - 182, 138, cx + 165, 485], fill=h_fill)
    if is_doppel:
        # Eerie dark top shadow across forehead of Doppelganger
        draw.chord(head_box, start=190, end=350, fill=(75, 82, 105, 180))
    draw.ellipse(head_box, fill=None, outline=(12, 12, 18, 255), width=16)

    # 5. HAIR + SECURITY CAP / HAIR TUFT (Matching spiky brown hair so the Doppelganger is unmistakable!)
    hair_poly = [
        (cx - 175, 255), (cx - 185, 200), (cx - 135, 170), (cx - 110, 125),
        (cx - 50, 140), (cx - 10, 95), (cx + 45, 130), (cx + 105, 115),
        (cx + 140, 165), (cx + 185, 195), (cx + 175, 260), (cx + 125, 225),
        (cx + 75, 240), (cx + 15, 210), (cx - 45, 238), (cx - 115, 218),
    ]
    hair_col = (135, 92, 42, 255) if not is_doppel else (85, 58, 28, 255)
    draw.polygon(hair_poly, fill=hair_col)
    draw_thick_curve(draw, hair_poly + [hair_poly[0]], (12, 12, 18, 255), 14)

    # 6. FACIAL EXPRESSIONS
    if mode == 0:
        # Sleepy/Tired night-shift eyes with dark under-eye bags
        draw.ellipse([cx - 92, 285, cx - 32, 340], fill=(15, 15, 20, 255))
        draw.ellipse([cx + 32, 285, cx + 92, 340], fill=(15, 15, 20, 255))
        # Half-closed eyelids
        draw.chord([cx - 95, 280, cx - 29, 342], start=180, end=360, fill=h_fill, outline=(15, 15, 20, 255), width=8)
        draw.chord([cx + 29, 280, cx + 95, 342], start=180, end=360, fill=h_fill, outline=(15, 15, 20, 255), width=8)
        # Tired eye bags
        bag_l = quad_bezier((cx - 88, 348), (cx - 62, 362), (cx - 35, 348))
        bag_r = quad_bezier((cx + 35, 348), (cx + 62, 362), (cx + 88, 348))
        draw_thick_curve(draw, bag_l, (140, 145, 165, 255), 6)
        draw_thick_curve(draw, bag_r, (140, 145, 165, 255), 6)
        # Neutral/slight sigh mouth
        draw_thick_curve(draw, [(cx - 30, 388), (cx + 25, 385)], (15, 15, 20, 255), 12)
    elif mode == 1:
        # Startled alert eyes looking sideways toward the knocking door (+X) + sweat drop!
        draw.ellipse([cx - 100, 268, cx - 18, 350], fill=(255, 255, 255, 255), outline=(15, 15, 20, 255), width=10)
        draw.ellipse([cx + 18, 268, cx + 100, 350], fill=(255, 255, 255, 255), outline=(15, 15, 20, 255), width=10)
        # Pupils shifted right toward door
        draw.ellipse([cx - 48, 295, cx - 24, 322], fill=(15, 15, 20, 255))
        draw.ellipse([cx + 66, 295, cx + 90, 322], fill=(15, 15, 20, 255))
        # Tense eyebrows
        draw_thick_curve(draw, [(cx - 102, 245), (cx - 22, 260)], (15, 15, 20, 255), 11)
        draw_thick_curve(draw, [(cx + 22, 260), (cx + 102, 245)], (15, 15, 20, 255), 11)
        # Nervous gulp mouth
        wavy = quad_bezier((cx - 35, 392), (cx, 375), (cx + 35, 392))
        draw_thick_curve(draw, wavy, (15, 15, 20, 255), 12)
        # Cold sweat drop
        sweat = [(cx - 142, 245), (cx - 158, 288), (cx - 142, 304), (cx - 126, 288)]
        draw.polygon(sweat, fill=(110, 220, 255, 255), outline=(15, 15, 20, 255), width=5)
    elif mode == 2:
        # SHEER TERROR (Huge eyes, tiny pinpoint pupils, screaming mouth, double sweat drops!)
        draw.ellipse([cx - 115, 250, cx - 10, 360], fill=(255, 255, 255, 255), outline=(15, 15, 20, 255), width=11)
        draw.ellipse([cx + 10, 250, cx + 115, 360], fill=(255, 255, 255, 255), outline=(15, 15, 20, 255), width=11)
        # Pinpoint pupils
        draw.ellipse([cx - 68, 298, cx - 52, 314], fill=(15, 15, 20, 255))
        draw.ellipse([cx + 52, 298, cx + 68, 314], fill=(15, 15, 20, 255))
        # High arched terror brows
        brow_l = quad_bezier((cx - 110, 238), (cx - 60, 202), (cx - 15, 235))
        brow_r = quad_bezier((cx + 15, 235), (cx + 60, 202), (cx + 110, 238))
        draw_thick_curve(draw, brow_l, (15, 15, 20, 255), 11)
        draw_thick_curve(draw, brow_r, (15, 15, 20, 255), 11)
        # Screaming open mouth
        draw.ellipse([cx - 48, 368, cx + 48, 455], fill=(25, 15, 20, 255), outline=(12, 12, 18, 255), width=10)
        # Sweat drops
        for sx, sy in [(cx - 148, 245), (cx + 148, 265)]:
            sw = [(sx, sy), (sx - 15, sy + 40), (sx, sy + 55), (sx + 15, sy + 40)]
            draw.polygon(sw, fill=(110, 220, 255, 255), outline=(15, 15, 20, 255), width=5)
    else:
        # DOPPELGANGER (Uncanny huge black void eye sockets with glowing white pinpricks + huge ear-to-ear creepy smile!)
        draw.ellipse([cx - 118, 248, cx - 18, 355], fill=(8, 8, 12, 255))
        draw.ellipse([cx + 18, 248, cx + 118, 355], fill=(8, 8, 12, 255))
        # Tiny glowing white/red-tinted pinprick pupils staring straight at viewer
        draw.ellipse([cx - 74, 296, cx - 58, 312], fill=(255, 240, 240, 255))
        draw.ellipse([cx + 58, 296, cx + 74, 312], fill=(255, 240, 240, 255))
        # Uncanny wide ear-to-ear smile with properly clipped teeth!
        grin_top = quad_bezier((cx - 135, 345), (cx, 415), (cx + 135, 345), steps=24)
        grin_bot = quad_bezier((cx - 135, 345), (cx, 485), (cx + 135, 345), steps=24)
        draw.polygon(grin_bot + list(reversed(grin_top)), fill=(238, 240, 246, 255))
        for idx in range(4, 21, 3):
            p_top = grin_top[idx]
            p_bot = grin_bot[idx]
            draw.line([p_top, p_bot], fill=(8, 8, 12, 255), width=7)
        draw_thick_curve(draw, grin_top, (8, 8, 12, 255), 11)
        draw_thick_curve(draw, grin_bot, (8, 8, 12, 255), 12)

    out_path = os.path.join(SPRITES_DIR, f"horror_char_{mode}.png")
    img.save(out_path)
    print("Saved:", out_path)

for m in range(4):
    make_horror_stickman(m)

# Create red warning sign sprite: "JANGAN BUKA PINTU SETELAH 00:00"
sign_img = Image.new("RGBA", (520, 260), (0, 0, 0, 0))
ds = ImageDraw.Draw(sign_img)
ds.rounded_rectangle([10, 10, 510, 250], radius=18, fill=(235, 232, 222, 255), outline=(25, 25, 30, 255), width=10)
ds.rectangle([25, 25, 495, 88], fill=(195, 25, 25, 255))
f_h1 = ImageFont.truetype(font_path, 34) if font_path else ImageFont.load_default()
f_h2 = ImageFont.truetype(font_path, 26) if font_path else ImageFont.load_default()
ds.text((95, 38), "PERINGATAN!", font=f_h1, fill=(255, 255, 255, 255))
ds.text((48, 115), "JANGAN MENGETUK BALIK", font=f_h2, fill=(20, 20, 25, 255))
ds.text((78, 160), "SETELAH PUKUL 03:00", font=f_h2, fill=(185, 20, 20, 255))
sign_path = os.path.join(SPRITES_DIR, "warning_sign.png")
sign_img.save(sign_path)
print("Saved:", sign_path)

# Create "THUD!" red comic impact text sprite for the 3 door knocks!
thud_img = Image.new("RGBA", (320, 160), (0, 0, 0, 0))
dt = ImageDraw.Draw(thud_img)
f_thud = ImageFont.truetype(font_path, 62) if font_path else ImageFont.load_default()
dt.text((20, 40), "TOK!", font=f_thud, fill=(255, 55, 45, 255), stroke_width=8, stroke_fill=(10, 10, 15, 255))
thud_path = os.path.join(SPRITES_DIR, "tok_impact.png")
thud_img.save(thud_path)
print("Saved:", thud_path)
