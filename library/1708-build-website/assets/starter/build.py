#!/usr/bin/env python3
"""Tiny static-site builder. Python 3 standard library only.

    python3 build.py            builds src/ + public/ into dist/

site.json           name, url, email, tagline: available everywhere as {{name}}, {{url}} ...
src/pages/**.html   one file per page (folders become URL folders). Each starts with:

    <!--
    title: Page title
    description: Meta description
    nav: services            optional: marks <a data-nav="services"> as the current page
    noindex: true            optional: keeps the page out of search and the sitemap
    -->

src/partials/*.html shared pieces. layout.html wraps every page.
public/             copied to dist/ as-is (css, js, images, fonts, favicon)

Inside pages and partials:
    <!-- @include cta -->    drops in src/partials/cta.html
    {{root}}                 relative path back to the site root ("" or "../"), so links work
                             on a domain, in a sub-folder and straight from disk
    {{year}} {{version}}     current year; a code that changes when the CSS or JS changes

Anything written in [square brackets] is treated as a placeholder for a fact still to come.
The build lists every one left, page by page, along with any broken links.
"""
import hashlib
import json
import re
import shutil
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC, PUBLIC, DIST = ROOT / "src", ROOT / "public", ROOT / "dist"
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))


def partial(name):
    return (SRC / "partials" / f"{name}.html").read_text(encoding="utf-8")


def parse(text):
    meta = {}
    m = re.match(r"\s*<!--(.*?)-->", text, re.S)
    if m:
        for line in m.group(1).strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        text = text[m.end():]
    return meta, text


def include(text, depth=0):
    if depth > 8:
        raise RuntimeError("partials nested too deep")
    return re.sub(r"<!--\s*@include\s+([\w-]+)\s*-->", lambda m: include(partial(m.group(1)), depth + 1), text)


def fill(text, values):
    return re.sub(r"\{\{(\w+)\}\}", lambda m: str(values.get(m.group(1), m.group(0))), text)


def version():
    h = hashlib.sha1()
    for f in sorted((PUBLIC / "assets").rglob("*")):
        if f.suffix in (".css", ".js"):
            h.update(f.read_bytes())
    return h.hexdigest()[:10]


def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(PUBLIC, DIST)
    v, layout, urls = version(), partial("layout"), []
    pages = sorted((SRC / "pages").rglob("*.html"))
    for page in pages:
        rel = page.relative_to(SRC / "pages")
        meta, body = parse(page.read_text(encoding="utf-8"))
        slug = rel.as_posix()
        path = slug[:-len("index.html")] if slug.endswith("index.html") else slug
        canonical = f"{SITE['url'].rstrip('/')}/{path}"
        values = dict(SITE)
        values.update({
            "root": "../" * (len(rel.parts) - 1),
            "title": fill(meta.get("title", SITE["name"]), SITE),
            "description": fill(meta.get("description", SITE.get("tagline", "")), SITE),
            "canonical": canonical,
            "year": time.strftime("%Y"),
            "version": v,
            "head_extra": '<meta name="robots" content="noindex">' if meta.get("noindex") else "",
        })
        html = include(layout).replace("{{content}}", include(body).strip())
        html = fill(html, values)
        nav = meta.get("nav")
        if nav:
            html = html.replace(f'data-nav="{nav}"', f'data-nav="{nav}" aria-current="page"')
        out = DIST / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
        if not meta.get("noindex") and rel.name != "404.html":
            urls.append(canonical)
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sitemap += [f"  <url><loc>{u}</loc></url>" for u in urls] + ["</urlset>"]
    (DIST / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE['url'].rstrip('/')}/sitemap.xml\n", encoding="utf-8")
    broken = []
    for f in DIST.rglob("*.html"):
        for href in re.findall(r'(?:href|src)="([^"#?]+)', f.read_text(encoding="utf-8")):
            if re.match(r"[a-z]+:|//|data:", href) or "{{" in href:
                continue
            if not (f.parent / href).resolve().exists():
                broken.append(f"{f.relative_to(DIST)} -> {href}")
    left = {}
    for f in sorted(DIST.rglob("*.html")):
        text = re.sub(r"<(script|style)\b.*?</\1>", "", f.read_text(encoding="utf-8"), flags=re.S)
        found = sorted(set(re.findall(r"\[(?![\s\]])[^\]\[\n<>{}=\"]{2,160}\]", text)))
        if found:
            left[f.relative_to(DIST).as_posix()] = found
    print(f"built {len(pages)} pages -> dist/  (assets v{v})")
    if broken:
        print(f"{len(broken)} broken link(s):")
        for item in sorted(set(broken))[:40]:
            print("   ", item)
    if left:
        print(f"{len({i for v in left.values() for i in v})} placeholder(s) still to fill in before launch:")
        for page, items in left.items():
            print(f"  {page}")
            for item in items:
                print("     ", item)


if __name__ == "__main__":
    build()
