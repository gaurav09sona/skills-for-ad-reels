#!/usr/bin/env python3
"""hometown-arc-film renderer — video route, 2560x1440 master (configurable).

Locked circular-world clock (25 fps, 502 frames, 38 shots, hard cuts, closing rise).
Inputs: project/film.json, project/scene-bank.json, project/clips/sceneNN.mp4 (one I2V clip per scene).
Typography: per-character ink-bloom reveal, English subline, vermilion seal stamp,
cool→warm ending with a red accent character.
"""
import argparse, json, math, subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HOME = Path.home()
CANDIDATES = [HOME/'.claude/skills/circular-world-film', HOME/'.codex/skills/circular-world-film',
              HOME/'.agents/skills/circular-world-film', Path(__file__).resolve().parents[2]/'circular-world-film']
def find_cwf(explicit=None):
    for c in ([Path(explicit)] if explicit else []) + CANDIDATES:
        if (c/'assets/timeline.json').exists(): return c
    for p in HOME.glob('**/circular-world-film/assets/timeline.json'):
        return p.parents[1]
    raise SystemExit('circular-world-film skill not found: install it or pass --cwf /path/to/circular-world-film')
T = None
FPS = 25
IVORY = (247, 241, 222); INK = (26, 25, 22); COOL = (232, 240, 246); VERMILION = (196, 44, 36)

# ------------------------------------------------------------------ type
class Glyphs:
    def __init__(self, font, idx, latin_idx):
        self.font, self.idx, self.latin_idx = font, idx, latin_idx
        self.cache = {}
    def ink(self, a, seed):
        rng = np.random.default_rng(seed)
        n = rng.random(a.shape)
        a = a * np.where(n < .015, .3, np.where(n < .06, .82, 1.0))
        c = rng.integers(195, 255, (max(2, a.shape[0]//6), max(2, a.shape[1]//6))).astype(np.uint8)
        c = cv2.resize(c, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC)/255.
        return a*(.88+.12*c)
    def char(self, ch, size, seed, latin=False):
        k = (ch, round(size, 1), latin)
        if k in self.cache: return self.cache[k]
        f = ImageFont.truetype(self.font, round(size*3), index=self.latin_idx if latin else self.idx)
        asc, desc = f.getmetrics()
        w = max(1, int(f.getlength(ch))); h = asc+desc
        pad = int(size*3*0.32)
        m = Image.new('L', (w+2*pad, h+2*pad), 0); ImageDraw.Draw(m).text((pad, pad), ch, font=f, fill=255)
        m = m.resize((max(1, round(m.width/3)), max(1, round(m.height/3))), Image.LANCZOS)
        a = self.ink(np.asarray(m).astype(np.float32), seed)
        self.cache[k] = (a, f.getlength(ch)/3, pad/3)
        return self.cache[k]
    def line(self, text, size, tracking, seed, latin=False):
        """returns list of (alpha, x) and total width/height."""
        out, x = [], 0.0
        for i, ch in enumerate(text):
            a, adv, pd = self.char(ch, size, seed+i, latin)
            if ch != ' ': out.append((a, x - pd))
            x += adv + size*tracking
        x -= size*tracking
        h = max(a.shape[0] for a, _ in out)
        return out, x, h

def smooth(x):
    x = min(1.0, max(0.0, x)); return x*x*(3-2*x)

def blend(frame, alpha, color, x, y, op):
    if op <= 0: return
    h, w = alpha.shape; H, W = frame.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x+w), min(H, y+h)
    if x1 <= x0 or y1 <= y0: return
    a = alpha[y0-y:y1-y, x0-x:x1-x][..., None]/255.*op
    roi = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = (roi*(1-a) + np.array(color[::-1], np.float32)*a).astype(np.uint8)

def draw_line(frame, G, text, size, tracking, cx, cy, color, f, n, seed, stagger=2.0, dur=7.0, latin=False,
              accent=None, rise=10.0, delay=0.0, settle=False):
    """Per-character ink bloom: blur→sharp, alpha up, slight rise. f = frame within the shot."""
    glyphs, W, H = G.line(text, size, tracking, seed, latin)
    x0 = cx - W/2; y0 = cy - H/2
    k = 0
    for i, ch in enumerate([c for c in text if c != ' ']):
        a, x = glyphs[i]
        t = (f - delay - k*stagger)/dur if dur > 0 else 1.0
        p = smooth(t); k += 1
        if p <= 0: continue
        col = accent[1] if accent and ch == accent[0] else color
        al = a
        if p < 1:
            r = (1-p)*size*0.10
            if r > 0.4:
                al = cv2.GaussianBlur(a, (0, 0), r)
            al = np.clip(al*(0.6+0.4*p) + (1-p)*cv2.GaussianBlur(a, (0, 0), size*0.18)*0.35, 0, 255)
        blend(frame, al.astype(np.float32), col, x0+x, y0 + (1-p)*rise, p)
    return W, H

def seal(size, text='吉林', font=None, idx=0, seed=7):
    """Vermilion square seal, white carved characters (阴刻), worn edges."""
    S = int(size*4)
    im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, S-1, S-1], radius=int(S*0.06), fill=255)
    chars = list(text)
    if len(chars) <= 2:
        f = ImageFont.truetype(font, int(S*0.36), index=idx)
        slots = [((S/2), S*0.08 + (j+0.5)*(S*0.84)/len(chars)) for j in range(len(chars))]
    else:  # 3-4 chars: two columns, right column read first (traditional seal order)
        f = ImageFont.truetype(font, int(S*0.30), index=idx)
        cols = [chars[:2], chars[2:]]
        slots = []
        for ci, col in enumerate(cols):
            cx = S*0.73 if ci == 0 else S*0.27
            for j in range(len(col)):
                slots.append((cx, S*0.27 + j*S*0.46))
    for ch, (cx, cy) in zip(chars, slots):
        bb = f.getbbox(ch)
        d.text((cx - (bb[0]+bb[2])/2, cy - (bb[1]+bb[3])/2), ch, font=f, fill=0)
    a = np.asarray(im.resize((size, size), Image.LANCZOS)).astype(np.float32)
    rng = np.random.default_rng(seed)
    low = cv2.GaussianBlur(rng.random((size, size)).astype(np.float32), (0, 0), size*0.06)
    low = (low-low.min())/(low.max()-low.min()+1e-6)
    a *= 0.86 + 0.14*low                      # gentle uneven ink density
    fine = rng.random((size, size))
    a[(fine < 0.025) & (a > 0)] *= 0.45        # sparse paper-tooth dropouts
    yy, xx = np.mgrid[0:size, 0:size]
    edge = np.minimum.reduce([xx, yy, size-1-xx, size-1-yy]).astype(np.float32)
    wear = cv2.GaussianBlur(rng.random((size, size)).astype(np.float32), (0, 0), 2.0)
    a[(edge < size*0.05) & (wear < 0.46)] *= 0.25   # worn border
    return np.clip(a, 0, 255)

# ------------------------------------------------------------------ media
def read_clip(path, W, H, offset, nframes):
    """Decode exactly nframes at 25fps from offset, cover-fit to W x H*1.06 working canvas."""
    cmd = ['ffmpeg', '-loglevel', 'error', '-ss', f'{offset:.3f}', '-i', str(path), '-an',
           '-vf', f'fps=25,scale={W}:{int(H*1.0)}:flags=lanczos:force_original_aspect_ratio=increase,crop={W}:{H},unsharp=5:5:0.55:5:5:0.0',
           '-frames:v', str(nframes), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    raw = subprocess.check_output(cmd)
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    if len(fr) < nframes:
        raise SystemExit(f'{path}: only {len(fr)} frames available from {offset}s, need {nframes}')
    return fr

def zoom(img, z, anchor=(0.5, 0.55)):
    if abs(z-1) < 1e-4: return img
    H, W = img.shape[:2]; ax, ay = anchor
    M = np.array([[z, 0, W*ax*(1-z)], [0, z, H*ay*(1-z)]], np.float32)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--font', default=None, help='overrides film.json font')
    ap.add_argument('--cwf', default=None, help='path to circular-world-film skill (timeline + reference score)')
    ap.add_argument('--width', type=int, default=2560)
    ap.add_argument('--crf', default='14'); ap.add_argument('--preset', default='slow')
    ap.add_argument('--frames', default='')
    ap.add_argument('--audio', default=None)
    a = ap.parse_args()
    global T
    cwf = find_cwf(a.cwf)
    T = json.loads((cwf/'assets/timeline.json').read_text())
    film = json.loads((a.project/'film.json').read_text(encoding='utf-8'))
    font = a.font or film.get('font', '/System/Library/Fonts/Supplemental/Songti.ttc')
    if not Path(font).is_absolute(): font = str(a.project/font)
    audio = a.audio or film.get('audio') or str(cwf/'assets/audio/reference-score.m4a')
    if not Path(audio).is_absolute() and (a.project/audio).exists(): audio = str(a.project/audio)
    TITLE, TITLE_EN, SEAL = film.get('title','中国·吉林'), film.get('title_en','JILIN · CHINA'), film.get('seal','吉林')
    END1, END2 = film.get('ending', ['冷是底色', '暖是吉林'])
    ACC = film.get('accent_char', END2[0])
    FI = film.get('font_index', {'regular': 6, 'bold': 1, 'latin': 3, 'seal': 0})
    W = a.width; H = W*9//16; sc = H/1080
    P = a.project
    bank = json.loads((P/'scene-bank.json').read_text(encoding='utf-8'))
    labels = {r['scene_id']: r for r in bank['scenes']}
    clips = {r['scene_id']: {'file': r.get('file', f"clips/{r['scene_id']}.mp4"), 'offset': r.get('offset', 0.8),
             **{k: r[k] for k in ('closing_offset', 'label_y', 'anchor', 'polarity') if k in r}} for r in bank['scenes']}
    G = Glyphs(font, FI['regular'], FI['latin'])
    GB = Glyphs(font, FI['bold'], FI['latin'])
    only = set(int(x) for x in a.frames.split(',')) if a.frames else None
    S = seal(int(84*sc), text=SEAL, font=font, idx=FI['seal'])
    grains = [np.clip(np.random.default_rng(900+i).normal(0, 1.6, (H, W)), -7, 7).astype(np.int16) for i in range(6)]

    enc = None
    if only is None:
        enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
            '-r', '25', '-i', '-', '-i', audio, '-map', '0:v', '-map', '1:a', '-t', '20.08',
            '-c:v', 'libx264', '-preset', a.preset, '-crf', a.crf, '-pix_fmt', 'yuv420p', '-tune', 'grain',
            '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', str(a.out)], stdin=subprocess.PIPE)
    count = 0
    keys = T['closing']['keyframes']
    for s in T['shots']:
        sid, n = s['scene_id'], s['frames']; c = clips[sid]; lab = labels[sid]
        need = n if not s.get('closing') else n
        off = c.get('closing_offset', c.get('offset', 0.3)) if s.get('closing') else c.get('offset', 0.3)
        if only is not None and not any(s['start_frame'] <= g < s['end_frame'] for g in only):
            count += n; continue
        frames = read_clip(P/c['file'], W, H, off, need)
        band = frames[0][int(H*.2):int(H*.36), int(W*.3):int(W*.7)]
        lum = float(cv2.cvtColor(band, cv2.COLOR_BGR2GRAY).mean())
        color = INK if lum > 150 else IVORY
        if c.get('polarity') == 'ink': color = INK
        if c.get('polarity') == 'ivory': color = IVORY
        label_y = c.get('label_y', 300)
        for f in range(n):
            g = s['start_frame'] + f
            if only is not None and g not in only:
                count += 1; continue
            fr = frames[f].copy()
            if not s.get('closing'):
                fr = zoom(fr, 1.0 + 0.025*f/max(1, n-1), tuple(c.get('anchor', (0.5, 0.55))))
                if s['shot'] == 1:
                    # hero title: 中国 · 吉林 in bold, seal stamps in, English line resolves
                    cy = label_y*sc
                    Wt, Ht = draw_line(fr, GB, TITLE, 92*sc, 0.42, W/2 - 40*sc, cy, color, f, n, 885, stagger=3, dur=9, rise=14*sc)
                    sp = smooth((f-14)/6)
                    if sp > 0:
                        zz = 1.0 + (1-sp)*0.35
                        ss = cv2.resize(S, None, fx=zz, fy=zz, interpolation=cv2.INTER_CUBIC)
                        blend(fr, ss, VERMILION, W/2 + Wt/2 - 40*sc + 40*sc - (ss.shape[1]-S.shape[1])/2, cy - ss.shape[0]/2, sp*0.92)
                    draw_line(fr, G, TITLE_EN, 24*sc, 0.6, W/2, cy + 86*sc, color, f, n, 33, stagger=0.6, dur=8, latin=True, delay=10, rise=0)
                else:
                    size = (70 if len(lab['label']) <= 5 else 62)*sc
                    L = max(1, len(lab['label'])); du = min(5.0, max(1.4, 0.22*n)); st = min(1.4, max(0.3, (0.42*n - du)/L))
                    draw_line(fr, G, lab['label'], size, 0.36, W/2, label_y*sc, color, f, n, 885+s['shot'], stagger=st, dur=du, rise=8*sc)
                    draw_line(fr, G, lab['en'], 18*sc, 0.62, W/2, label_y*sc + 62*sc, color, f, n, 40+s['shot'], stagger=0.3, dur=du+2, latin=True, delay=min(2, 0.12*n), rise=0)
                frame = fr
            else:
                rise = float(np.interp(g, [k['frame'] for k in keys], [k['rise_px'] for k in keys]))
                pic = zoom(fr, 1.0 + 0.02*(g-400)/102, (0.5, 0.6))
                shift = round((730-rise)*sc)
                fill = pic[:max(1, round(24*sc))].reshape(-1, 3).mean(0).astype(np.uint8)
                frame = np.empty_like(pic); frame[:] = fill
                if 0 <= shift < H:
                    frame[shift:] = pic[:H-shift]
                    F = min(H-shift, round(320*sc))
                    wv = (np.linspace(0, 1, F, dtype=np.float32)**1.6)[:, None, None]
                    frame[shift:shift+F] = (pic[:F].astype(np.float32)*wv + fill.astype(np.float32)*(1-wv)).astype(np.uint8)
                fl = float(np.dot(fill[::-1].astype(np.float32), [0.299, 0.587, 0.114]))
                base = INK if fl > 150 else COOL
                ty = (462-rise)*sc + 50*sc
                if g < T['closing']['switch_frame']:
                    draw_line(frame, G, END1, 86*sc, 0.5, W/2, ty, base, g-402, 30, 450, stagger=3, dur=10, rise=12*sc)
                elif g < 480:
                    draw_line(frame, G, END2, 86*sc, 0.5, W/2, ty, base, g-T['closing']['switch_frame'], 40, 451, stagger=3, dur=10,
                              rise=12*sc, accent=(ACC, VERMILION))
                else:
                    cy = max(label_y*sc, ty)
                    Wt, Ht = draw_line(frame, GB, TITLE, 92*sc, 0.42, W/2 - 40*sc, cy, base, g-480, 22, 885, stagger=2, dur=7, rise=10*sc)
                    sp = smooth((g-489)/5)
                    if sp > 0:
                        zz = 1.0 + (1-sp)*0.35
                        ss = cv2.resize(S, None, fx=zz, fy=zz, interpolation=cv2.INTER_CUBIC)
                        blend(frame, ss, VERMILION, W/2 + Wt/2 - 40*sc + 40*sc - (ss.shape[1]-S.shape[1])/2, cy - ss.shape[0]/2, sp*0.92)
                    draw_line(frame, G, TITLE_EN, 24*sc, 0.6, W/2, cy + 86*sc, base, g-486, 16, 33, stagger=0.5, dur=8, latin=True, rise=0)
            frame = np.clip(frame.astype(np.int16) + grains[g % 6][..., None], 0, 255).astype(np.uint8)
            if only is not None:
                cv2.imwrite(str(a.out.parent/f'v2_{g:03d}.jpg'), frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
            else:
                enc.stdin.write(frame.tobytes())
            count += 1
        print(f"shot {s['shot']:02d} {sid} {lab.get('label','')}", flush=True)
    assert count == 502, count
    if enc:
        enc.stdin.close(); enc.wait()
        if enc.returncode: sys.exit('ffmpeg failed')

if __name__ == '__main__':
    main()
