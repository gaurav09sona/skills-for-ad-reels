"""Join storyboard stills of all blocks into one sheet (label: block, shot, time, first cue word). Portrait or landscape.
usage: storyboard_sheet.py <out.png> <dir1> [<dir2> ...]   (dirs written by render.py ... storyboard)"""
import sys, json, glob, os
from PIL import Image, ImageDraw, ImageFont
out, dirs = sys.argv[1], sys.argv[2:]
items = []
for d in dirs:
    for j in sorted(glob.glob(os.path.join(d, '*_storyboard.json'))):
        for it in json.load(open(j)): it['path'] = os.path.join(d, it['file']); items.append(it)
if not items: sys.exit('no storyboard stills found')
w0, h0 = Image.open(items[0]['path']).size
TW, TH = (270, 480) if h0 > w0 else (480, 270)
LH, G = 46, 16; COLS = 5 if h0 > w0 else 4
rows = (len(items) + COLS - 1) // COLS
sheet = Image.new('RGB', (COLS * (TW + G) + G, rows * (TH + LH + G) + G), (244, 239, 232))
dr = ImageDraw.Draw(sheet)
try: font = ImageFont.truetype('DejaVuSans.ttf', 15)
except Exception:
    try: font = ImageFont.truetype('arial.ttf', 15)
    except Exception: font = ImageFont.load_default()
for k, it in enumerate(items):
    r, c = divmod(k, COLS); x, y = G + c * (TW + G), G + r * (TH + LH + G)
    sheet.paste(Image.open(it['path']).convert('RGB').resize((TW, TH), Image.LANCZOS), (x, y))
    dr.text((x, y + TH + 4), f"{it['block']}  shot {it['shot']}  {it['vt']:.2f}s", fill=(43, 38, 34), font=font)
    dr.text((x, y + TH + 23), f"\"{it['cue']}\"", fill=(120, 110, 100), font=font)
sheet.save(out); print('sheet', out, len(items))
