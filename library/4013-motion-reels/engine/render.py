"""Frame-exact render of one block: shell.html + block script + word times -> silent MP4, stills, storyboard or check.

usage: render.py <block.js> <words.json> check <out.json>        overlap + safe-zone probe every 0.25 s; exit 2 on a fault held >= 0.5 s
       render.py <block.js> <words.json> storyboard <outdir>     one still per shot (end of its hold) + index json
       render.py <block.js> <words.json> stills <t1,t2,...> <outdir>
       render.py <block.js> <words.json> video <out.mp4>
options: --workers N   parallel browsers for fresh capture (default 2, max 8)
         --landscape   1920x1080 instead of the default 1080x1920
         --draft       one page for all frames (quick looks only; can show ghost frames, never ship a draft)
env:     MG_CHROME     path to a Chromium/Chrome binary if Playwright's own browser is not installed

Every frame is captured on a fresh page: a page that renders frame after frame can composite stale copies of earlier
drawings during fades, or a black band after a camera slide (software WebGL). The picture is a pure function of t, so a
fresh page per frame gives the same picture without the fault. Every video/check run writes <out>.render.json
(engine, Playwright, browser, capture) - compare it with the other blocks before re-rendering only some of them.
Capture = JPEG q98 -> x264 crf 16, 30 fps, yuv420p."""
import json, sys, subprocess, os, threading, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ENGINE = 'reel-motion-kit 1.0'
LIB = Path(__file__).resolve().parent
SHELL = LIB / 'templates' / 'shell.html'

def flag(name):
    if name in sys.argv: sys.argv.remove(name); return True
    return False
def opt(name, dflt):
    if name in sys.argv:
        i = sys.argv.index(name); v = sys.argv[i + 1]; del sys.argv[i:i + 2]; return v
    return dflt

LANDSCAPE = flag('--landscape')
DRAFT = flag('--draft')
WORKERS = max(1, min(8, int(opt('--workers', '2'))))
FW, FH = (1920, 1080) if LANDSCAPE else (1080, 1920)
if len(sys.argv) < 5: sys.exit(__doc__)
blk, wj, mode = sys.argv[1], sys.argv[2], sys.argv[3]
if mode in ('check', 'video'): os.makedirs(os.path.dirname(os.path.abspath(sys.argv[4])), exist_ok=True)
FPS = 30
SETTLE = ('Promise.all([...document.images].map(i=>i.complete&&i.naturalWidth?1:(i.decode?i.decode().catch(()=>1):1)))'
          '.then(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))))')
W = json.load(open(wj, encoding='utf-8')); END = W[-1]['e']
ARGS = ['--allow-file-access-from-files', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
LAUNCH = dict(args=ARGS)
if os.environ.get('MG_CHROME'): LAUNCH['executable_path'] = os.environ['MG_CHROME']
INIT = (f"window.FRAME={{w:{FW},h:{FH}}};window.WORDS={json.dumps(W)};window.END={END};"
        f"window.BLOCKSRC={json.dumps(Path(blk).resolve().as_uri())};")

# paper grain: generated on first use (no third-party texture is shipped)
GRAIN = LIB / 'assets' / 'grain.png'
if not GRAIN.exists():
    sys.path.insert(0, str(LIB)); import make_grain; make_grain.make(GRAIN)

def boot(b, errs):
    """New page, shell + fonts + setup(). Returns (page, duration)."""
    pg = b.new_page(viewport={'width': FW, 'height': FH})
    pg.on('requestfailed', lambda r: errs.append('reqfail:' + r.url)); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
    pg.add_init_script(INIT)
    pg.goto(SHELL.as_uri()); pg.wait_for_load_state('networkidle')
    pg.evaluate("Promise.all(window.FONTS.map(f=>document.fonts.load(f))).then(()=>document.fonts.ready)")
    if errs: print('ERR', errs); sys.exit(1)
    d = pg.evaluate("setup()")
    if errs: print('ERR', errs); sys.exit(1)
    return pg, d

def fresh_frames(times, grab):
    """Capture each t on its own fresh page, WORKERS browsers in parallel. grab(page, k, t) stores the frame."""
    todo = list(enumerate(times)); lock = threading.Lock(); fail = []
    def work():
        with sync_playwright() as p2:
            b2 = p2.chromium.launch(**LAUNCH)
            while not fail:
                with lock:
                    if not todo: break
                    k, t = todo.pop(0)
                for attempt in range(3):  # a page timeout retries the same frame on a new page
                    try:
                        e2 = []; pg2, _ = boot(b2, e2); pg2.evaluate(f"render({t})"); pg2.evaluate(SETTLE); grab(pg2, k, t); pg2.close(); break
                    except SystemExit: fail.append('page error at t=%s' % t); break
                    except Exception as ex:
                        if attempt == 2: fail.append('t=%s: %s' % (t, ex))
                if k % 150 == 0: print('frame', k, '/', len(times), flush=True)
            b2.close()
    th = [threading.Thread(target=work) for _ in range(WORKERS)]
    for x in th: x.start()
    for x in th: x.join()
    if fail: print('ERR fresh capture', fail[:5]); sys.exit(1)

def runs(ts, step=0.25):
    """Group sample times into runs of consecutive samples; keep runs of 2+ samples (held >= 0.25-0.5 s)."""
    ts = sorted(set(ts)); out = []; run = [ts[0]]
    for a, b_ in zip(ts, ts[1:]):
        if round(b_ - a, 2) <= step: run.append(b_)
        else:
            if len(run) >= 2: out.append((run[0], run[-1]))
            run = [b_]
    if len(run) >= 2: out.append((run[0], run[-1]))
    return out

with sync_playwright() as p:
    b = p.chromium.launch(**LAUNCH)
    import importlib.metadata as _md
    INFO = {'engine': ENGINE, 'frame': f'{FW}x{FH}', 'playwright': _md.version('playwright'),
            'browser': 'chromium ' + b.version, 'capture': 'draft' if DRAFT else 'fresh'}
    print('render-info', INFO, flush=True)
    errs = []; pg, dur = boot(b, errs); print('dur', dur, flush=True)
    # every clip frame must be on disk before rendering (a missing frame renders as a broken image)
    CL = pg.evaluate("CLIPS.map(o=>({dir:o.dir,n:o.n}))")
    for c in CL:
        from urllib.parse import unquote, urlparse
        dp = unquote(urlparse(c['dir']).path) if c['dir'].startswith('file:') else c['dir']
        if os.name == 'nt' and dp.startswith('/') and dp[2:3] == ':': dp = dp[1:]
        if not os.path.isabs(dp): dp = str(Path(blk).resolve().parent / dp)
        miss = [k for k in range(1, c['n'] + 1) if not os.path.exists(os.path.join(dp, f'f{k:05d}.jpg'))]
        if miss: print('ERR clip missing frames', miss[:5], 'in', dp); sys.exit(1)
    if mode == 'check':
        hits = []; n = int(dur / 0.25)
        for i in range(n + 1):
            t = round(i * 0.25, 2); pg.evaluate(f"render({t})")
            for h in pg.evaluate("overlaps()"): hits.append({'t': t, 'a': h[0], 'b': h[1]})
        seen = {}
        for h in hits: seen.setdefault((h['a'], h['b']), []).append(h['t'])
        bad = [{'a': k[0], 'b': k[1], 'from': r[0], 'to': r[1]} for k, ts in seen.items() for r in runs(ts)]
        json.dump({'block': os.path.basename(blk), 'faults': bad, 'render_info': INFO}, open(sys.argv[4], 'w'), indent=1)
        for x in bad: print('%s %6.2f-%6.2f s  %s  x  %s' % ('SAFE   ' if x['b'] == 'SAFE-ZONE' else 'OVERLAP', x['from'], x['to'], x['a'], x['b']))
        print('check', 'FAIL' if bad else 'PASS', len(bad)); b.close(); sys.exit(2 if bad else 0)
    if mode == 'storyboard':  # held frame of each shot = just before the next slide starts (or block end)
        od = sys.argv[4]; os.makedirs(od, exist_ok=True); nm = Path(blk).stem
        sh = pg.evaluate("SHOTS.map(s=>s[0])"); lead = pg.evaluate("LEAD"); cl = pg.evaluate("MOTION.CAM_LEAD")
        idx = []; vts = []
        for i, t0 in enumerate(sh):
            t = (sh[i + 1] - cl - 0.05) if i + 1 < len(sh) else (END - 0.05)
            vt = round(t + lead, 3); vts.append(vt)
            cw = next((w['w'] for w in W if w['s'] >= t0 - 0.05), '')
            idx.append({'block': nm, 'shot': i + 1, 'vt': vt, 'cue': cw, 'file': f"{nm}_s{i + 1:02d}_{vt:06.2f}.png"})
        if DRAFT:
            for e in idx: pg.evaluate(f"render({e['vt']})"); pg.evaluate(SETTLE); pg.screenshot(path=os.path.join(od, e['file']))
        else:
            pg.close(); fresh_frames(vts, lambda pg2, k, t: pg2.screenshot(path=os.path.join(od, idx[k]['file'])))
        json.dump(idx, open(os.path.join(od, nm + '_storyboard.json'), 'w'), indent=1); print('storyboard', len(idx))
    elif mode == 'stills':
        od = sys.argv[5]; os.makedirs(od, exist_ok=True); ts = [float(x) for x in sys.argv[4].split(',')]
        name = lambda t: os.path.join(od, f"{Path(blk).stem}_{t:06.2f}.png")
        if DRAFT:
            for t in ts: pg.evaluate(f"render({t})"); pg.evaluate(SETTLE); pg.screenshot(path=name(t))
        else:
            pg.close(); fresh_frames(ts, lambda pg2, k, t: pg2.screenshot(path=name(t)))
    elif mode == 'video':
        n = int(round(dur * FPS)); out = sys.argv[4]
        enc = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS)]
        x264 = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out]
        if DRAFT:
            ff = subprocess.Popen(enc + ['-f', 'image2pipe', '-c:v', 'mjpeg', '-i', '-'] + x264, stdin=subprocess.PIPE)
            for i in range(n):
                pg.evaluate(f"render({i / FPS})"); pg.evaluate(SETTLE); ff.stdin.write(pg.screenshot(type='jpeg', quality=98))
            ff.stdin.close(); ff.wait()
        else:
            pg.close(); tmp = out + '.frames'; os.makedirs(tmp, exist_ok=True)
            def grab(pg2, k, t):
                with open(os.path.join(tmp, f'{k:06d}.jpg'), 'wb') as f: f.write(pg2.screenshot(type='jpeg', quality=98))
            fresh_frames([i / FPS for i in range(n)], grab)
            miss = [i for i in range(n) if not os.path.exists(os.path.join(tmp, f'{i:06d}.jpg'))]
            if miss: print('ERR missing frames', miss[:10]); sys.exit(1)
            subprocess.run(enc + ['-c:v', 'mjpeg', '-i', os.path.join(tmp, '%06d.jpg')] + x264, check=True)
            shutil.rmtree(tmp)
        print('done', n, 'frames', flush=True)
        json.dump(dict(INFO, block=os.path.basename(blk), frames=n, workers=0 if DRAFT else WORKERS), open(out + '.render.json', 'w'), indent=1)
    else:
        sys.exit('unknown mode ' + mode)
    if errs: print('ERR', errs)
    b.close()
