"""Download real portrait stock clips from Pexels for each scene's `q` (search query). Usage: python fetch_stock.py <reel_dir> [--pick N]
Needs PEXELS_API_KEY. Writes clips/sceneN.mp4, clips/credits.txt, clips/sheet.png (review it)."""
import json, pathlib, subprocess, sys, urllib.parse, urllib.request
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import config

def api(url, key):
    r = urllib.request.Request(url, headers={"Authorization": key, "User-Agent": "reel-maker/1.0"}); return json.load(urllib.request.urlopen(r, timeout=40))

def best_file(v):
    fs = [f for f in v["video_files"] if f.get("height") and f["height"] >= f.get("width", 0) and f["height"] >= 1280]
    fs.sort(key=lambda f: (abs(f["height"] - 1920), f["height"])); return fs[0] if fs else None

def pixabay(q, key, used):
    res = api("https://pixabay.com/api/videos/?" + urllib.parse.urlencode({"key": key, "q": q, "video_type": "film", "per_page": 20, "safesearch": "true"}), "")
    out = []
    for h in res.get("hits", []):
        if h["id"] in used or h.get("duration", 0) < 5: continue
        v = h["videos"].get("large") or h["videos"].get("medium")
        if v and v.get("url"): out.append((h["id"], v["url"], h.get("user", "?"), h.get("pageURL", "")))
    return out

def main(d, pick=0):
    pk = config.key("PIXABAY_API_KEY")
    if pk and not config.key("PEXELS_API_KEY"): return main_pixabay(d, pk, pick)
    key = config.key("PEXELS_API_KEY")
    if not key: sys.exit("Need PEXELS_API_KEY or PIXABAY_API_KEY in ~/.claude/skills/animation-reel-maker/.env (or use attach_clips.py with your own downloaded clips)")
    d = pathlib.Path(d); (d / "clips").mkdir(exist_ok=True); sc = json.loads((d / "scenes.json").read_text(encoding="utf-8")); used = set(); credits = []; ims = []
    for s in sc:
        q = s.get("q")
        if not q: continue
        res = api("https://api.pexels.com/videos/search?" + urllib.parse.urlencode({"query": q, "orientation": "portrait", "size": "medium", "per_page": 15}), key)
        cands = [v for v in res.get("videos", []) if v["id"] not in used and v.get("duration", 0) >= 5 and best_file(v)]
        if not cands: print("no clip for", q); continue
        v = cands[min(pick, len(cands) - 1)]; used.add(v["id"]); f = best_file(v); out = d / "clips" / f"scene{s['id']}.mp4"
        urllib.request.urlretrieve(f["link"], out); s["clip"] = str(out); credits.append(f"scene{s['id']}: '{q}' - {v['user']['name']} - {v['url']}")
        fr = d / "clips" / f"t{s['id']}.png"; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1", "-i", str(out), "-frames:v", "1", "-vf", "scale=270:-1", str(fr)]); ims.append(Image.open(fr)); print("scene", s["id"], q, "->", v["url"])
    (d / "scenes.json").write_text(json.dumps(sc, ensure_ascii=False, indent=2), encoding="utf-8"); (d / "clips" / "credits.txt").write_text("\n".join(credits), encoding="utf-8")
    if ims:
        w, h = ims[0].size; sh = Image.new("RGB", (w * len(ims), h))
        for i, im in enumerate(ims): sh.paste(im, (i * w, 0))
        sh.save(d / "clips" / "sheet.png")
def main_pixabay(d, key, pick):
    d = pathlib.Path(d); (d / "clips").mkdir(exist_ok=True); sc = json.loads((d / "scenes.json").read_text(encoding="utf-8")); used = set(); credits = []; ims = []
    for s in sc:
        if not s.get("q"): continue
        c = pixabay(s["q"], key, used)
        if not c: print("no clip for", s["q"]); continue
        i_, url, user, page = c[min(pick, len(c) - 1)]; used.add(i_); out = d / "clips" / f"scene{s['id']}.mp4"
        req = urllib.request.Request(url, headers={"User-Agent": "reel-maker/1.0"}); open(out, "wb").write(urllib.request.urlopen(req, timeout=120).read())
        s["clip"] = str(out); credits.append(f"scene{s['id']}: '{s['q']}' - {user} - {page}")
        fr = d / "clips" / f"t{s['id']}.png"; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1", "-i", str(out), "-frames:v", "1", "-vf", "scale=-1:480,crop=270:480", str(fr)]); ims.append(Image.open(fr)); print("scene", s["id"], s["q"], "->", page)
    (d / "scenes.json").write_text(json.dumps(sc, ensure_ascii=False, indent=2), encoding="utf-8"); (d / "clips" / "credits.txt").write_text(chr(10).join(credits), encoding="utf-8")
    if ims:
        w, h = ims[0].size; sh = Image.new("RGB", (w * len(ims), h))
        for i, im in enumerate(ims): sh.paste(im, (i * w, 0))
        sh.save(d / "clips" / "sheet.png")

if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[sys.argv.index("--pick") + 1]) if "--pick" in sys.argv else 0)
