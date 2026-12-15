#!/usr/bin/env python3
"""
fetch_logos.py — Stage 5c (logos). Resolve each beat's chosen company logo to a clean
transparent PNG in BROLL_DIR/logos/seg##.png, ready to drop on the logo track (V8).

  /usr/bin/python3 fetch_logos.py BROLL_DIR [LOGOS_DIR]

Reads broll_plan.json. SVG -> PNG via rsvg-convert; raster -> RGBA + trim transparent
border via ImageMagick (`magick`). Local only, no network. Skips beats with no logo.
"""
import sys, os, json, glob, subprocess

LOGOS_DIR_DEFAULT = os.path.join(
    os.environ.get("BOOST_DATA", os.path.expanduser("~/boost_data")), "company_logos")
IMG_EXTS = (".png", ".svg", ".jpg", ".jpeg", ".webp")


def norm(s):
    return "".join(c for c in s.lower() if c.isalnum())


def find_logo(name, logos_dir):
    """Locate the logo file: exact name, then case-insensitive, then fuzzy stem match."""
    exact = os.path.join(logos_dir, name)
    if os.path.isfile(exact):
        return exact
    pool = [f for f in glob.glob(os.path.join(logos_dir, "*"))
            if f.lower().endswith(IMG_EXTS) and not os.path.basename(f).startswith("._")]
    lname = name.lower()
    for f in pool:                                   # case-insensitive exact
        if os.path.basename(f).lower() == lname:
            return f
    target = norm(os.path.splitext(name)[0])         # fuzzy: stem contained either way
    cands = [f for f in pool
             if target and (target in norm(os.path.basename(f))
                            or norm(os.path.splitext(os.path.basename(f))[0]) in target)]
    cands.sort(key=lambda f: ({".png": 0, ".svg": 1}.get(os.path.splitext(f)[1].lower(), 2),
                              len(os.path.basename(f))))
    return cands[0] if cands else None


def to_png(src, dst):
    ext = os.path.splitext(src)[1].lower()
    if ext == ".svg":
        subprocess.run(["rsvg-convert", "-w", "1000", "-o", dst, src], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        # to RGBA, trim transparent/solid border, pad a hair so edges aren't clipped
        subprocess.run(["magick", src, "-alpha", "on", "-bordercolor", "none", "-border", "2",
                        "-trim", "+repage", dst], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    broll_dir = sys.argv[1]
    logos_dir = sys.argv[2] if len(sys.argv) > 2 else LOGOS_DIR_DEFAULT
    plan = json.load(open(os.path.join(broll_dir, "broll_plan.json")))["beats"]
    out_dir = os.path.join(broll_dir, "logos"); os.makedirs(out_dir, exist_ok=True)

    ok = miss = 0
    for s in plan:
        name = s.get("logo")
        if not name:
            continue
        src = find_logo(name, logos_dir)
        if not src:
            print(f"  [{s['i']:02d}] no logo file for '{name}'"); miss += 1; continue
        dst = os.path.join(out_dir, f"logo{s['i']:02d}.png")   # globally-unique basename
        try:
            to_png(src, dst); ok += 1
            print(f"  [{s['i']:02d}] {os.path.basename(src)} -> {os.path.basename(dst)}")
        except Exception as e:
            print(f"  [{s['i']:02d}] convert failed for {os.path.basename(src)}: {e}"); miss += 1
    print(f"logos: {ok} placed, {miss} missing -> {out_dir}")


if __name__ == "__main__":
    main()
