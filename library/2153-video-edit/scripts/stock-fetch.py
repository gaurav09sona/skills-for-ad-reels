#!/usr/bin/env python3
"""Загрузка стоковых фото/видео под видеоряд.

Источники (по приоритету, если задан ключ в env):
  PEXELS_KEY   → Pexels   (фото И видео, коммерч. ок)
  PIXABAY_KEY  → Pixabay  (фото И видео, коммерч. ок)
  иначе        → Openverse (CC0 фото, БЕЗ ключа) — video не поддерживает

Использование:
  stock-fetch.py --query "coffee cup" --count 6 --out DIR [--type image|video] [--source auto|openverse|pexels|pixabay]
Печатает манифест со списком скачанных файлов и лицензией/атрибуцией.
"""
import argparse, json, os, sys, ssl, urllib.request, urllib.parse

UA = "Mozilla/5.0 (Macintosh; claude-stock-fetch/1.0)"

def _ssl_ctx():
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        pass
    for ca in (os.environ.get("SSL_CERT_FILE"), "/etc/ssl/cert.pem"):
        if ca and os.path.exists(ca):
            try: return ssl.create_default_context(cafile=ca)
            except Exception: pass
    return ssl.create_default_context()

CTX = _ssl_ctx()

def get_json(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
        return json.load(r)

def download(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60, context=CTX) as r, open(path, "wb") as f:
        f.write(r.read())

def openverse(query, count):
    q = urllib.parse.urlencode({"q": query, "license": "cc0", "page_size": count, "mature": "false"})
    d = get_json(f"https://api.openverse.org/v1/images/?{q}")
    out = []
    for r in d.get("results", [])[:count]:
        u = r.get("url")
        if u: out.append({"url": u, "ext": "jpg", "attr": f"{r.get('title','')} (CC0, Openverse)"})
    return out, "CC0 — атрибуция не требуется"

def pexels(query, count, kind, key):
    hdr = {"Authorization": key}
    if kind == "video":
        q = urllib.parse.urlencode({"query": query, "per_page": count, "orientation": "landscape"})
        d = get_json(f"https://api.pexels.com/v1/videos/search?{q}", hdr)
        out = []
        for v in d.get("videos", [])[:count]:
            files = sorted(v.get("video_files", []), key=lambda f: abs((f.get("width") or 0) - 1280))
            hd = next((f for f in files if f.get("link")), None)
            if hd: out.append({"url": hd["link"], "ext": "mp4", "attr": f"video by {v.get('user',{}).get('name','')} on Pexels"})
        return out, "Pexels License — ссылка на Pexels обязательна, коммерция ок"
    else:
        q = urllib.parse.urlencode({"query": query, "per_page": count, "orientation": "landscape"})
        d = get_json(f"https://api.pexels.com/v1/search?{q}", hdr)
        out = []
        for p in d.get("photos", [])[:count]:
            src = p.get("src", {})
            u = src.get("large2x") or src.get("large") or src.get("original")
            if u: out.append({"url": u, "ext": "jpg", "attr": f"photo by {p.get('photographer','')} on Pexels"})
        return out, "Pexels License — ссылка на Pexels обязательна, коммерция ок"

def pixabay(query, count, kind, key):
    if kind == "video":
        q = urllib.parse.urlencode({"key": key, "q": query, "per_page": max(3, count)})
        d = get_json(f"https://pixabay.com/api/videos/?{q}")
        out = []
        for h in d.get("hits", [])[:count]:
            vids = h.get("videos", {})
            v = vids.get("large") or vids.get("medium") or {}
            if v.get("url"): out.append({"url": v["url"], "ext": "mp4", "attr": f"video by {h.get('user','')} on Pixabay"})
        return out, "Pixabay Content License — коммерция ок, атрибуция не обязательна"
    else:
        q = urllib.parse.urlencode({"key": key, "q": query, "per_page": max(3, count), "image_type": "photo"})
        d = get_json(f"https://pixabay.com/api/?{q}")
        out = []
        for h in d.get("hits", [])[:count]:
            u = h.get("largeImageURL") or h.get("webformatURL")
            if u: out.append({"url": u, "ext": "jpg", "attr": f"photo by {h.get('user','')} on Pixabay"})
        return out, "Pixabay Content License — коммерция ок, атрибуция не обязательна"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", required=True)
    ap.add_argument("--count", type=int, default=6)
    ap.add_argument("--out", required=True)
    ap.add_argument("--type", choices=["image", "video"], default="image")
    ap.add_argument("--source", choices=["auto", "openverse", "pexels", "pixabay"], default="auto")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    pk, xk = os.environ.get("PEXELS_KEY"), os.environ.get("PIXABAY_KEY")

    src = a.source
    if src == "auto":
        src = "pexels" if pk else ("pixabay" if xk else "openverse")
    if a.type == "video" and src == "openverse":
        print("ОШИБКА: Openverse не отдаёт видео. Нужен ключ Pexels или Pixabay для видео.", file=sys.stderr); sys.exit(2)

    try:
        if src == "pexels":
            if not pk: print("ОШИБКА: нет PEXELS_KEY", file=sys.stderr); sys.exit(2)
            items, lic = pexels(a.query, a.count, a.type, pk)
        elif src == "pixabay":
            if not xk: print("ОШИБКА: нет PIXABAY_KEY", file=sys.stderr); sys.exit(2)
            items, lic = pixabay(a.query, a.count, a.type, xk)
        else:
            items, lic = openverse(a.query, a.count)
    except Exception as e:
        print(f"ОШИБКА запроса к {src}: {e}", file=sys.stderr); sys.exit(3)

    if not items:
        print(f"Ничего не найдено ({src}, '{a.query}')", file=sys.stderr); sys.exit(4)

    print(f"SOURCE: {src}")
    print(f"LICENSE: {lic}")
    ok = 0
    for i, it in enumerate(items, 1):
        path = os.path.join(a.out, f"stock_{i:03d}.{it['ext']}")
        try:
            download(it["url"], path)
            ok += 1
            print(f"FILE: {path}  | {it['attr'][:70]}")
        except Exception as e:
            print(f"SKIP {i}: {e}", file=sys.stderr)
    print(f"DOWNLOADED: {ok}/{len(items)} → {a.out}")

if __name__ == "__main__":
    main()
