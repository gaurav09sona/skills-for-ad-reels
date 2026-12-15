"""Remove the background from product photos (subject segmentation via rembg/u2net).

Usage:
    python scripts/cutout.py <input.jpg> [<input2.jpg> ...] [--outdir public/products]

For each input, writes "<name>-cut.png" (transparent background) to outdir
(default: public/products). Works on white/light products too, since it segments
the subject rather than keying out a colour.
"""

import sys
from pathlib import Path

from rembg import remove, new_session
from PIL import Image


def main(argv):
    outdir = Path("public/products")
    argv = list(argv)
    if "--outdir" in argv:
        idx = argv.index("--outdir")
        outdir = Path(argv[idx + 1])
        del argv[idx : idx + 2]
    args = [a for a in argv if not a.startswith("--")]
    outdir.mkdir(parents=True, exist_ok=True)

    if not args:
        print("no input files given")
        return 1

    session = new_session("u2net")
    for src in args:
        src_path = Path(src)
        img = Image.open(src_path).convert("RGBA")
        out = remove(img, session=session)
        dst = outdir / f"{src_path.stem}-cut.png"
        out.save(dst)
        print(f"OK {dst} ({dst.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
