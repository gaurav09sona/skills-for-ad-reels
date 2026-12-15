#!/usr/bin/env python3
"""
fetch_web_images.py — Stage 5c (web images). Keyless image search (DuckDuckGo via `ddgs`)
for each beat's query; downloads the first usable result to BROLL_DIR/web_images/seg##.png.

  <whisperx-venv>/bin/python fetch_web_images.py BROLL_DIR

Reads broll_plan.json. Keyless search is FRAGILE (rate limits, dead URLs) so we try several
candidates per query with retries/backoff and validate each download is a real, big-enough
image (Pillow) before accepting. A failed beat just leaves its web-image track empty.
"""
import sys, os, json, time, io
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
from PIL import Image

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
MIN_PX = 400          # reject thumbnails/icons
CANDIDATES = 6        # try this many result URLs per query


def search(query, n):
    from ddgs import DDGS
    for attempt in range(4):
        try:
            res = DDGS().images(query, region="us-en", safesearch="off", max_results=n)
            urls = [r.get("image") for r in res if r.get("image")]
            if urls:
                return urls
        except Exception as e:
            print(f"      ddgs retry {attempt+1}: {e}")
        time.sleep(2 * (attempt + 1))
    return []


def download_valid(urls, dst):
    for u in urls:
        try:
            r = requests.get(u, headers={"User-Agent": UA}, timeout=12)
            if r.status_code != 200 or "image" not in r.headers.get("content-type", ""):
                continue
            img = Image.open(io.BytesIO(r.content))
            img.load()
            if min(img.size) < MIN_PX:
                continue
            img.convert("RGB").save(dst, "PNG")
            return u, img.size
        except Exception:
            continue
    return None, None


def main():
    broll_dir = sys.argv[1]
    plan = json.load(open(os.path.join(broll_dir, "broll_plan.json")))["beats"]
    out_dir = os.path.join(broll_dir, "web_images"); os.makedirs(out_dir, exist_ok=True)

    def do(s):
        q = s["web_image_query"]
        dst = os.path.join(out_dir, f"img{s['i']:02d}.png")    # globally-unique basename
        u, size = download_valid(search(q, CANDIDATES), dst)
        return (s["i"], q, u, size)

    jobs = [s for s in plan if s.get("web_image_query")]
    ok = miss = 0
    with ThreadPoolExecutor(max_workers=4) as ex:          # parallel (search + download)
        for f in as_completed({ex.submit(do, s): s for s in jobs}):
            i, q, u, size = f.result()
            if u:
                ok += 1; print(f"  [{i:02d}] \"{q}\" -> {size[0]}x{size[1]}")
            else:
                miss += 1; print(f"  [{i:02d}] \"{q}\" -> no usable image")
    print(f"web_images: {ok} placed, {miss} missing -> {out_dir}")


if __name__ == "__main__":
    main()
