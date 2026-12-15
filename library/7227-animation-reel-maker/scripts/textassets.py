"""Shaped text (Devanagari etc.) via headless Chrome/Edge, since Pillow here lacks raqm.
assets = build({key: (text, rgba_hex, size)}, bold_font_family) -> {key: PIL RGBA image}"""
import json, os, pathlib, re, subprocess, tempfile, shutil
from PIL import Image

def browser():
    for p in ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
              "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "C:/Program Files/Microsoft/Edge/Application/msedge.exe"]:
        if os.path.exists(p): return p
    raise SystemExit("No Chrome/Edge found for text rendering")

def build(items, family="Nirmala UI, Segoe UI, Arial"):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="reeltext_")); keys = list(items)
    divs = "".join(f'<div class="i" id="k{n}" style="color:{c};font-size:{s}px">{t.replace("&","&amp;").replace("<","&lt;")}</div>'
                   for n, (t, c, s) in enumerate(items.values()))
    html = f"""<!doctype html><meta charset=utf-8><style>
html,body{{margin:0;background:transparent}} body{{width:3400px;display:flex;flex-wrap:wrap;align-items:flex-start;gap:30px;padding:20px}}
.i{{font-family:{family};font-weight:800;white-space:pre;line-height:1.35;padding:14px 22px 30px;text-shadow:0 6px 0 rgba(0,0,0,.45),0 0 18px rgba(0,0,0,.35);text-align:center}}
</style>{divs}<pre id=o></pre><script>
const r=[...document.querySelectorAll('.i')].map(e=>{{const b=e.getBoundingClientRect();return [b.x+scrollX,b.y+scrollY,b.width,b.height]}});
document.getElementById('o').textContent='@@'+JSON.stringify(r)+'@@';</script>"""
    f = tmp / "t.html"; f.write_text(html, encoding="utf-8"); url = f.as_uri(); b = browser()
    common = [b, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--no-first-run",
              f"--user-data-dir={tmp/'prof'}", "--default-background-color=00000000"]
    dom = subprocess.run(common + ["--virtual-time-budget=3000", "--dump-dom", url], capture_output=True, timeout=90).stdout.decode("utf-8","replace")
    rects = json.loads(re.search(r"@@(.*?)@@", dom, re.S).group(1))
    H = int(max(y + h for x, y, w, h in rects)) + 40
    shot = tmp / "s.png"
    subprocess.run(common + [f"--window-size=3400,{H}", "--virtual-time-budget=3000", f"--screenshot={shot}", url], capture_output=True, timeout=90)
    im = Image.open(shot).convert("RGBA"); out = {}
    for k, (x, y, w, h) in zip(keys, rects):
        out[k] = im.crop((int(x), int(y), int(x + w), int(y + h))).copy()
    shutil.rmtree(tmp, ignore_errors=True)
    return out
