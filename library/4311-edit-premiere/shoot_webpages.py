#!/usr/bin/env python3
"""
shoot_webpages.py — Stage 5c (screenshots). Headless Chrome screenshot of each beat's chosen
URL to BROLL_DIR/screenshots/seg##.png (a 1080x1920 vertical viewport crop).

  /usr/bin/python3 shoot_webpages.py BROLL_DIR

Reads broll_plan.json. Uses the installed Google Chrome in headless mode (NOT Playwright).
--force-device-scale-factor=1 keeps output at exactly 1080x1920 (else macOS HiDPI doubles it).
Each shot uses a throwaway profile dir so concurrent/locked profiles don't collide.
"""
import sys, os, json, subprocess, tempfile, shutil
from concurrent.futures import ThreadPoolExecutor, as_completed

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
W, H = 1080, 1920


def shoot(url, dst):
    prof = tempfile.mkdtemp(prefix="hf_chrome_")
    try:
        subprocess.run(
            [CHROME, "--headless", "--disable-gpu", "--hide-scrollbars",
             "--no-first-run", "--no-default-browser-check", f"--user-data-dir={prof}",
             f"--window-size={W},{H}", "--force-device-scale-factor=1",
             "--virtual-time-budget=4000",          # let the page settle/animate in
             f"--screenshot={dst}", url],
            timeout=45, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        shutil.rmtree(prof, ignore_errors=True)
    return os.path.isfile(dst) and os.path.getsize(dst) > 1000


def main():
    broll_dir = sys.argv[1]
    plan = json.load(open(os.path.join(broll_dir, "broll_plan.json")))["beats"]
    out_dir = os.path.join(broll_dir, "screenshots"); os.makedirs(out_dir, exist_ok=True)

    def do(s):
        url = s["webpage_url"]
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        try:
            good = shoot(url, os.path.join(out_dir, f"shot{s['i']:02d}.png"))   # unique basename
        except Exception:
            good = False
        return (s["i"], url, good)

    jobs = [s for s in plan if s.get("webpage_url")]
    ok = miss = 0
    with ThreadPoolExecutor(max_workers=5) as ex:          # parallel headless Chrome
        for f in as_completed({ex.submit(do, s): s for s in jobs}):
            i, url, good = f.result()
            ok, miss = (ok + 1, miss) if good else (ok, miss + 1)
            print(f"  [{i:02d}] {url} {'' if good else '-> failed'}")
    print(f"screenshots: {ok} placed, {miss} missing -> {out_dir}")


if __name__ == "__main__":
    main()
