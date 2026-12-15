#!/usr/bin/env python3
"""
build_deck.py - turn a slide script (plain text) into a deployable plum animated deck.

Usage:
    python3 build_deck.py SCRIPT.txt --out DECKDIR [--images FOLDER] [--check]

DECKDIR gets index.html, style.css, deck.js, scenes.js, slides.js, lib/p5.min.js and
images/ - a static folder that runs from GitHub Pages, any web host, or a local
web server. --check opens every slide in headless Chromium, saves screenshots to
DECKDIR/_check/ and reports console errors and text that overflows the slide.

Template files are refreshed on every build; the deck's own custom-scenes.js
is created once and then kept, so custom scenes survive rebuilds.

Slide script format: see references/slide-script.md.
"""
import argparse, json, re, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / 'assets' / 'deck-template'
LAYOUTS = {'title', 'section', 'statement', 'quote', 'bullets', 'chart', 'timeline', 'compare', 'image'}
KEYS = {'layout', 'kicker', 'title', 'num', 'subtitle', 'byline', 'body', 'statement', 'source', 'quote', 'attrib',
        'scene', 'region', 'dark', 'notes', 'image', 'chart', 'timeline', 'left', 'right'}
DECK_KEYS = {'title', 'author', 'transition', 'design', 'lang', 'description'}


def parse(text):
    meta, slides, cur, last = {}, [], None, None
    for raw in text.splitlines():
        line = raw.rstrip()
        if re.match(r'^#\s*DECK\b', line, re.I):
            cur, last = meta, None
            continue
        if re.match(r'^##\s*SLIDE\b', line, re.I):
            cur = {'points': [], 'body': [], 'timeline': []}
            slides.append(cur)
            last = None
            continue
        if cur is None or not line.strip():
            last = None if cur is not meta else last
            continue
        if line.lstrip().startswith('//'):
            continue
        m = re.match(r'^\s*-\s+(.*)$', line)
        if m and cur is not meta:
            cur['points'].append(m.group(1)); last = 'points'
            continue
        m = re.match(r'^([A-Za-z]+):\s*(.*)$', line)
        allowed = DECK_KEYS if cur is meta else KEYS
        if m and m.group(1).lower() in allowed:
            k, v = m.group(1).lower(), m.group(2).strip()
            if cur is meta:
                meta[k] = v
            elif k == 'body':
                cur['body'].append(v)
            elif k == 'timeline':
                y, _, txt = v.partition('|')
                cur['timeline'].append([y.strip(), txt.strip()])
            else:
                cur[k] = v
            last = k
            continue
        # continuation line
        if last:
            if cur is meta:
                meta[last] += ' ' + line.strip()
            elif last in ('body', 'points'):
                cur[last][-1] += ' ' + line.strip()
            elif last == 'timeline':
                cur['timeline'][-1][1] += ' ' + line.strip()
            else:
                cur[last] += ' ' + line.strip()
    return meta, [finish(s, i) for i, s in enumerate(slides)]


def finish(s, i):
    out = {k: v for k, v in s.items() if v not in ('', [], None)}
    out['layout'] = s.get('layout', 'bullets').lower()
    if out['layout'] not in LAYOUTS:
        sys.exit(f'Slide {i + 1}: unknown layout "{out["layout"]}". Use one of: {", ".join(sorted(LAYOUTS))}')
    if 'dark' in out:
        out['dark'] = out['dark'].lower() in ('yes', 'true', '1')
    if 'image' in out:
        parts = [x.strip() for x in out['image'].split('|')]
        out['image'] = {'src': parts[0], 'alt': parts[1] if len(parts) > 1 else '',
                        'caption': parts[2] if len(parts) > 2 else '', 'side': parts[3] if len(parts) > 3 else 'right'}
        if not out['image']['alt']:
            sys.exit(f'Slide {i + 1}: image {parts[0]} needs alt text (image: path | alt text | caption | right/left)')
    if 'chart' in out:
        chart = {'data': []}
        for part in [x.strip() for x in out['chart'].split('|') if x.strip()]:
            if part.startswith('unit='):
                chart['unit'] = part[5:]
            elif part.startswith('caption='):
                chart['caption'] = part[8:]
            elif ':' in part:
                k, v = part.rsplit(':', 1)
                chart['data'].append([k.strip(), float(v.strip().replace(',', '')) if re.fullmatch(r'-?[\d,.]+', v.strip()) else v.strip()])
        out['chart'] = chart
        if out['layout'] == 'bullets':
            out['layout'] = 'chart'
    for side in ('left', 'right'):
        if side in out:
            head, _, rest = out[side].partition('|')
            pts = [x.strip() for x in rest.split(';') if x.strip()]
            out[side] = {'heading': head.strip(), 'points': pts}
    return out


def build(script, outdir, images):
    meta, slides = parse(Path(script).read_text())
    if not slides:
        sys.exit('No slides found: each slide starts with a line "## SLIDE".')
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'lib').mkdir(exist_ok=True)
    for f in ('index.html', 'style.css', 'deck.js', 'scenes.js'):
        shutil.copy(TEMPLATE / f, out / f)
    if not (out / 'custom-scenes.js').exists():
        shutil.copy(TEMPLATE / 'custom-scenes.js', out / 'custom-scenes.js')
    for f in ('p5.min.js', 'p5-LICENSE.txt'):
        shutil.copy(TEMPLATE / 'lib' / f, out / 'lib' / f)
    # images
    missing = []
    for s in slides:
        if 'image' in s:
            src = Path(s['image']['src'])
            cand = [Path(images) / src.name] if images else []
            cand += [Path(script).parent / src, src]
            found = next((c for c in cand if c.exists()), None)
            if found:
                (out / 'images').mkdir(exist_ok=True)
                shutil.copy(found, out / 'images' / found.name)
                s['image']['src'] = f'images/{found.name}'
            else:
                missing.append(str(src))
    title = meta.get('title', 'Slides')
    html = (out / 'index.html').read_text().replace('<title>Deck</title>', f'<title>{title}</title>')
    if meta.get('lang'):
        html = html.replace('<html lang="en">', f'<html lang="{meta["lang"]}">')
    (out / 'index.html').write_text(html)
    deck = {'meta': {k: meta[k] for k in ('title', 'author', 'transition') if k in meta}, 'slides': slides}
    (out / 'slides.js').write_text('window.DECK = ' + json.dumps(deck, indent=1, ensure_ascii=False) + ';\n')
    (out / '.nojekyll').write_text('')
    print(f'Built {len(slides)} slides in {out}')
    scenes_used = sorted({s.get('scene', '') for s in slides} - {''})
    print('Scenes used:', ', '.join(scenes_used) or 'none')
    known = set(re.findall(r'S\.(\w+)\s*=', (out / 'scenes.js').read_text() + (out / 'custom-scenes.js').read_text()))
    unknown = [x for x in scenes_used if x not in known]
    if unknown:
        print('Scenes not defined yet (add them to custom-scenes.js):', ', '.join(unknown))
    if missing:
        print('Images not found (add them to the images folder):', ', '.join(missing))
    return out, len(slides)


def check(out, n):
    import http.server, threading, functools, socketserver
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=str(out))
    httpd = socketserver.TCPServer(('127.0.0.1', 0), handler)
    port = httpd.server_address[1]
    th = threading.Thread(target=httpd.serve_forever, daemon=True)
    th.start()
    from playwright.sync_api import sync_playwright
    cdir = out / '_check'
    cdir.mkdir(exist_ok=True)
    errors, overflow = [], []
    with sync_playwright() as pw:
        b = None
        for exe in (None, '/usr/bin/google-chrome', '/usr/bin/chromium'):
            try:
                b = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
                break
            except Exception:
                continue
        if not b:
            sys.exit('No Chromium for --check: pip install playwright --break-system-packages && playwright install chromium')
        pg = b.new_page(viewport={'width': 1600, 'height': 900})
        pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.goto(f'http://127.0.0.1:{port}/index.html#1')
        pg.wait_for_timeout(1500)
        for i in range(1, n + 1):
            pg.evaluate(f"location.hash = '#{i}'")
            pg.wait_for_timeout(3200)
            pg.screenshot(path=str(cdir / f'slide-{i:02d}.png'))
            o = pg.evaluate("""() => { const el = document.querySelector('.slide.on'); if (!el) return null;
                const r = el.getBoundingClientRect(); const bad = [];
                el.querySelectorAll('h1,h2,p,li,blockquote,.tl-item,figure').forEach(c => { const q = c.getBoundingClientRect();
                  if (q.bottom > r.bottom - 8 || q.right > r.right + 2) bad.push(c.textContent.slice(0, 50)); });
                return bad; }""")
            if o:
                overflow.append((i, o))
        b.close()
    httpd.shutdown()
    print(f'Screenshots: {cdir}')
    print('Console errors:', 'none' if not errors else '')
    for e in errors[:20]:
        print('  !', e)
    print('Text running off the slide:', 'none' if not overflow else '')
    for i, items in overflow:
        print(f'  slide {i}:', '; '.join(items))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('script')
    ap.add_argument('--out', required=True)
    ap.add_argument('--images')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    out, n = build(a.script, a.out, a.images)
    if a.check:
        check(out, n)
