# Reel "Asiento del conductor": imágenes 3D/aulas con movimiento de cámara, cortes en las pausas de la voz,
# subtítulos en español por frase y cierre T-ECO.  Uso: python3 montar.py plan.json salida_frames [segundos...]
import sys, json, os, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PLAN = json.load(open(sys.argv[1])); OUT = sys.argv[2]; ONLY = [float(x) for x in sys.argv[3:]]
W, H, FPS = 1080, 1920, 30
IMG = PLAN['dir']; SHOTS = PLAN['planos']; SUBS = PLAN['subs']; END = PLAN['cierre']
DUR = END['fin']

def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def eout(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def eback(x):
    x = min(1, max(0, x)); c1 = 1.9; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

CACHE = {}
def img(name):
    if name not in CACHE:
        im = cv2.imread(os.path.join(IMG, name + '.jpg'))
        sc = H * 1.0 / im.shape[0]                      # alto = 1920
        CACHE[name] = cv2.resize(im, (round(im.shape[1] * sc), H), interpolation=cv2.INTER_CUBIC)
    return CACHE[name]

def shot_frame(s, t):
    if s.get('tipo')=='3d':
        i=round(t*FPS); p=f"/tmp/d3/d{i:05d}.jpg"
        if not os.path.exists(p): p=f"/tmp/d3/d{i-1:05d}.jpg"
        return cv2.imread(p)
    lt = t - s['a']; d = s['b'] - s['a']; p = ease(lt / d) if s.get('mov') != 'lineal' else min(1, lt / d)
    im = img(s['img']); h, w = im.shape[:2]
    z0, z1 = s.get('zoom', [1.0, 1.12]); c0, c1 = s.get('centro', [[0.5, 0.5], [0.5, 0.5]])
    z = z0 + (z1 - z0) * p
    z *= 1 + 0.05 * np.exp(-lt * 10)                   # pequeño golpe al entrar
    cx = (c0[0] + (c1[0] - c0[0]) * p) * w; cy = (c0[1] + (c1[1] - c0[1]) * p) * h
    sc = z                                              # la imagen ya mide 1920 de alto
    hw, hh = W / 2 / sc, H / 2 / sc
    cx = min(max(cx, hw), w - hw); cy = min(max(cy, hh), h - hh)
    M = np.float32([[sc, 0, W / 2 - cx * sc], [0, sc, H / 2 - cy * sc]])
    fr = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    # barrido de entrada (whip) en los primeros 0.12 s
    if lt < 0.12 and s.get('whip', True):
        k = int(60 * (1 - lt / 0.12)) | 1
        fr = cv2.blur(fr, (k, 1))
    return fr

FS = ImageFont.truetype('/tmp/montserrat-800.ttf', 50)
FT = ImageFont.truetype('/tmp/poppins-800.ttf', 84)
def strip(txt, font, maxw=860):
    d0 = ImageDraw.Draw(Image.new('L', (1, 1))); words = txt.split(); lines = []; cur = ''
    for w_ in words:
        t2 = (cur + ' ' + w_).strip()
        if d0.textlength(t2, font=font) > maxw and cur: lines.append(cur); cur = w_
        else: cur = t2
    lines.append(cur); lh = int(font.size * 1.25)
    wmax = max(d0.textlength(l, font=font) for l in lines)
    im = Image.new('RGBA', (W, lh * len(lines) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        tw = d0.textlength(l, font=font); x0 = (W - tw) / 2; y0 = 14 + i * lh
        d.rectangle((x0 - 22, y0 - 8, x0 + tw + 22, y0 + lh - 2), fill=(255, 255, 255, 255))
        d.text((x0, y0), l, font=font, fill=(8, 37, 103))
    return im
def hard(txt, font, maxw):
    d0 = ImageDraw.Draw(Image.new('L', (1, 1))); words = txt.split(); lines = []; cur = ''
    for w_ in words:
        t2 = (cur + ' ' + w_).strip()
        if d0.textlength(t2, font=font) > maxw and cur: lines.append(cur); cur = w_
        else: cur = t2
    lines.append(cur); lh = int(font.size * 1.12)
    im = Image.new('RGBA', (W, lh * len(lines) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        tw = d0.textlength(l, font=font); x0 = (W - tw) / 2; y0 = 6 + i * lh
        d.text((x0 + 9, y0 + 9), l, font=font, fill=(143, 204, 68)); d.text((x0, y0), l, font=font, fill=(255, 255, 255))
    return im
def text_box(txt, font, maxw=900, fill=(255, 255, 255), stroke=(8, 37, 103)):
    # parte en líneas
    words = txt.split(); lines = []; cur = ''
    d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    for w_ in words:
        t2 = (cur + ' ' + w_).strip()
        if d0.textlength(t2, font=font) > maxw and cur: lines.append(cur); cur = w_
        else: cur = t2
    lines.append(cur)
    lh = int(font.size * 1.18); hgt = lh * len(lines) + 30
    im = Image.new('RGBA', (W, hgt), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        tw = d.textlength(l, font=font)
        d.text(((W - tw) / 2, 10 + i * lh), l, font=font, fill=fill, stroke_width=7, stroke_fill=stroke)
    sh = im.split()[3].filter(ImageFilter.GaussianBlur(10))
    out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.paste((0, 0, 0, 120), (0, 6), sh); out.alpha_composite(im)
    return out
TCACHE = {}

logo = Image.open(END['logo']).convert('RGBA')
def end_frame(t):
    lt = t - END['ini']
    im = Image.new('RGB', (W, H), (8, 37, 103)); d = ImageDraw.Draw(im)
    import math
    sh = math.tan(math.radians(12)) * H
    for x, col, wdt, t0 in [(650, (67, 176, 225), 120, 0.0), (820, (143, 204, 68), 120, 0.08)]:
        k = eout((lt - t0) / 0.35)
        if k > 0:
            yb = H * k
            d.polygon([(x, H), (x + wdt, H), (x + wdt + sh * k, H - yb), (x + sh * k, H - yb)], fill=col)
    lp = (lt - 0.35) / 0.45
    if lp > 0:
        s_ = 0.35 + 0.65 * eback(lp); sz = int(470 * s_)
        plate = Image.new('RGBA', (sz + int(80 * s_), sz + int(80 * s_)), (0, 0, 0, 0))
        ImageDraw.Draw(plate).rounded_rectangle((0, 0, plate.width - 1, plate.height - 1), int(60 * s_), fill=(255, 255, 255, 255))
        L = logo.resize((sz, sz), Image.LANCZOS); plate.alpha_composite(L, ((plate.width - sz) // 2, (plate.height - sz) // 2))
        im.paste(plate, ((W - plate.width) // 2, 640 - plate.height // 2), plate)
    for txt, y, f, col, ts in [(END['linea1'], 1010, ImageFont.truetype('/tmp/poppins-800.ttf', 70), (255, 255, 255), 0.85),
                               (END['linea1b'], 1100, ImageFont.truetype('/tmp/poppins-800.ttf', 70), (255, 255, 255), 1.0),
                               (END['linea2'], 1215, ImageFont.truetype('/tmp/montserrat-700.ttf', 50), (67, 176, 225), 1.2)]:
        if lt >= ts:
            a_ = eout((lt - ts) / 0.25); tw = d.textlength(txt, font=f)
            d.text(((W - tw) / 2, y + 30 * (1 - a_)), txt, font=f, fill=col)
    return np.array(im)[..., ::-1]

def frame(i):
    t = i / FPS
    if t >= END['ini']:
        out = end_frame(t)
        st = np.floor(eout((t - END['ini']) / 0.3) * 6) / 6
        if st < 1:
            last = [s for s in SHOTS if s['a'] <= END['ini'] - 0.01][-1]
            prev = shot_frame(last, min(t, last['b']))
            hh = int(H * st); out = np.vstack([prev[:H - hh], out[H - hh:]])
        return out
    cur = [s for s in SHOTS if s['a'] <= t]; s = cur[-1] if cur else SHOTS[0]
    fr = shot_frame(s, t)
    # viñeta suave para que el texto se lea
    if not hasattr(frame, 'vig'):
        yy = np.linspace(0, 1, H)[:, None, None]
        frame.vig = (1 - 0.45 * np.clip((yy - 0.55) / 0.45, 0, 1) ** 1.5 - 0.35 * np.clip((0.22 - yy) / 0.22, 0, 1)).astype(np.float32)
    out = Image.fromarray(fr[..., ::-1]).convert('RGBA')
    # título gancho arriba
    if t < PLAN['gancho']['fin']:
        k = 'G'
        if k not in TCACHE: TCACHE[k] = hard(PLAN['gancho']['texto'], FT, 900)
        a = eout(t / 0.25); g = TCACHE[k]
        al = g.copy(); al.putalpha(g.split()[3].point(lambda v: int(v * min(a, 1 - max(0, (t - PLAN['gancho']['fin'] + 0.3) / 0.3)))))
        out.alpha_composite(al, (0, 250 + int(30 * (1 - a))))
    # subtítulo de la frase actual (entra con un pequeño rebote)
    for txt, a0, b0 in SUBS:
        if a0 <= t < b0:
            if txt not in TCACHE: TCACHE[txt] = strip(txt, FS)
            c = TCACHE[txt]; k = min(1, (t - a0) / 0.12); sc = 1.12 - 0.12 * eout(k)
            cc = c.resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS)
            out.alpha_composite(cc, ((W - cc.width) // 2, 1240 - cc.height // 2))
    return np.array(out.convert('RGB'))[..., ::-1]

os.makedirs(OUT, exist_ok=True)
idx = [round(x * FPS) for x in ONLY] if ONLY else range(int(round(DUR * FPS)))
for i in idx: cv2.imwrite(f'{OUT}/f{i:05d}.jpg', frame(i), [cv2.IMWRITE_JPEG_QUALITY, 92])
print('ok', DUR)
