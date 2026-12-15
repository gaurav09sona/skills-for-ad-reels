#!/usr/bin/env python3
"""Quality check for a finished video reference image (PIL only).

  qc.py ref.png [more.png ...] [--min-short 1080] [--aspect 9:16] [--json]

Checks, per image:
  size       short side >= --min-short (default 1080)                         FAIL if not
  aspect     matches --aspect within 1% (if given)                              FAIL if not
  cast       grey-world colour cast: max |channel mean - grey mean| over
             mid-tone pixels, 0-255 scale. >12 WARN, >20 FAIL (scenes that are
             mostly grass/sky/skin read high naturally, so check it by eye)
  clipping   % pixels blown (all channels >=250) / crushed (all <=5).
             >3% WARN, >8% FAIL
  sharpness  variance of an edge filter on a 1080-short-side copy. <60 WARN
             (soft, typical of a big upscale), <25 FAIL
It cannot see UI remnants, extra people or invented detail — always Read the image too.
Exit code 1 if any image FAILs.
"""
import json, sys
from PIL import Image, ImageFilter, ImageStat


def check(path, min_short, aspect):
    im = Image.open(path)
    w, h = im.size
    rgb = im.convert("RGB")
    res = {"file": path, "width": w, "height": h, "checks": {}}
    c = res["checks"]

    short = min(w, h)
    c["size"] = ("PASS" if short >= min_short else "FAIL", f"{w}x{h}, short side {short} (min {min_short})")

    if aspect:
        aw, ah = (float(x) for x in aspect.split(":"))
        want, got = aw / ah, w / h
        ok = abs(got - want) / want <= 0.01
        c["aspect"] = ("PASS" if ok else "FAIL", f"{got:.4f} vs {aspect} ({want:.4f})")

    small = rgb.copy()
    small.thumbnail((512, 512))
    px = list(small.getdata())
    mids = [p for p in px if 40 <= sum(p) / 3 <= 215] or px
    means = [sum(p[i] for p in mids) / len(mids) for i in range(3)]
    grey = sum(means) / 3
    cast = max(abs(m - grey) for m in means)
    lvl = "FAIL" if cast > 20 else "WARN" if cast > 12 else "PASS"
    c["cast"] = (lvl, f"{cast:.1f} (R,G,B means {', '.join(f'{m:.0f}' for m in means)})")

    blown = 100 * sum(1 for p in px if min(p) >= 250) / len(px)
    crushed = 100 * sum(1 for p in px if max(p) <= 5) / len(px)
    worst = max(blown, crushed)
    lvl = "FAIL" if worst > 8 else "WARN" if worst > 3 else "PASS"
    c["clipping"] = (lvl, f"blown {blown:.1f}%, crushed {crushed:.1f}%")

    norm = rgb.convert("L")
    scale = 1080 / min(norm.size)
    norm = norm.resize((max(1, round(norm.width * scale)), max(1, round(norm.height * scale))))
    var = ImageStat.Stat(norm.filter(ImageFilter.FIND_EDGES)).var[0]
    lvl = "FAIL" if var < 25 else "WARN" if var < 60 else "PASS"
    c["sharpness"] = (lvl, f"edge variance {var:.0f}")

    levels = [v[0] for v in c.values()]
    res["result"] = "FAIL" if "FAIL" in levels else "WARN" if "WARN" in levels else "PASS"
    return res


def main(argv):
    min_short, aspect, as_json, files = 1080, None, False, []
    it = iter(argv)
    for a in it:
        if a == "--min-short":
            min_short = int(next(it))
        elif a == "--aspect":
            aspect = next(it)
        elif a == "--json":
            as_json = True
        else:
            files.append(a)
    if not files:
        sys.exit(__doc__)
    results = [check(f, min_short, aspect) for f in files]
    if as_json:
        print(json.dumps(results, indent=1))
    else:
        for r in results:
            print(f"{r['result']:4}  {r['file']}")
            for k, (lvl, msg) in r["checks"].items():
                print(f"      {lvl:4} {k:9} {msg}")
    sys.exit(1 if any(r["result"] == "FAIL" for r in results) else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
