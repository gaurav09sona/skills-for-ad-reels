"""Contact sheet of stills with their names: sheet.py <out.png> <img...> (3 across)."""
import sys
from PIL import Image, ImageDraw
out, files = sys.argv[1], sys.argv[2:]
ims = [Image.open(f).convert("RGB") for f in files]
w, h = ims[0].size
cols = 3; rows = (len(ims) + cols - 1) // cols
S = Image.new("RGB", (w * cols, h * rows), "black"); d = ImageDraw.Draw(S)
for i, (f, im) in enumerate(zip(files, ims)):
    x, y = (i % cols) * w, (i // cols) * h
    S.paste(im.resize((w, h)), (x, y)); d.rectangle([x, y, x + 120, y + 26], fill="black"); d.text((x + 6, y + 6), f.split("/")[-1], fill="white")
S.save(out)
