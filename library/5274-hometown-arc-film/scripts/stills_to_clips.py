#!/usr/bin/env python3
"""Fallback route: no image-to-video model? Turn each still into a short clip with code-driven
physical motion, then render with render_film.py exactly as with real I2V clips.

Input : <project>/images/sceneNN.png (any size, 16:9 preferred) and scene-bank.json
        (optional per-scene "fx": snow | glint | shimmer | steam | motes | drift)
Output: <project>/clips/sceneNN.mp4  (3 s each, scene01 8 s, 25 fps)

This is honest image animation (push-in + particles/refraction/light), not generated video.
"""
import argparse, json, math, subprocess
from pathlib import Path
import numpy as np, cv2

# ---------------------------------------------------------------- motion layers
class Snow:
    def __init__(self, W, H, seed, dens=1.0, warm=False):
        r = np.random.default_rng(seed); self.W, self.H = W, H
        self.layers = []
        for depth, count, rad, speed, blur in [(0, 260, 1.4, 70, 0), (1, 110, 2.6, 150, 1.2), (2, 22, 7.0, 330, 4.5)]:
            c = int(count*dens)
            self.layers.append(dict(x=r.uniform(0, W, c), y=r.uniform(-H*.2, H, c), ph=r.uniform(0, 6.3, c),
                                    sz=r.uniform(.6, 1.4, c)*rad, sp=r.uniform(.7, 1.3, c)*speed,
                                    sway=r.uniform(8, 30, c)*(1+depth), blur=blur, op=[.75, .85, .55][depth]))
        self.warm = warm
    def apply(self, frame, t):
        H, W = self.H, self.W
        for L in self.layers:
            m = np.zeros((H, W), np.uint8)
            ys = (L['y'] + L['sp']*t) % (H*1.2) - H*.1
            xs = (L['x'] + L['sway']*np.sin(L['ph'] + t*1.3) + 25*t) % W
            for x, y, s in zip(xs, ys, L['sz']):
                cv2.circle(m, (int(x*4), int(y*4)), max(1, int(s*4)), 255, -1, lineType=cv2.LINE_AA, shift=2)
            if L['blur']: m = cv2.GaussianBlur(m, (0, 0), L['blur'])
            a = (m.astype(np.float32)/255.*L['op'])[..., None]
            col = np.array([235, 242, 250] if not self.warm else [190, 225, 255], np.float32)
            frame[:] = (frame.astype(np.float32)*(1-a) + col*a).astype(np.uint8)

class Motes(Snow):
    def __init__(self, W, H, seed, warm=True):
        super().__init__(W, H, seed, dens=0.35, warm=warm)
        for L in self.layers: L['sp'] *= -0.12; L['sway'] *= 0.6; L['op'] *= 0.6

class Glint:
    """A soft specular band travels across bright material (screen blend weighted by luminance)."""
    def __init__(self, W, H, seed, strength=0.45):
        r = np.random.default_rng(seed); self.W, self.H = W, H
        self.ang = r.uniform(-0.5, 0.5); self.s = strength
        yy, xx = np.mgrid[0:H//4, 0:W//4].astype(np.float32)
        self.proj = (xx*math.cos(self.ang) + yy*math.sin(self.ang))*4
        yf = np.mgrid[0:H, 0:W][0].astype(np.float32)/H
        self.ymask = np.clip((yf-0.44)/0.14, 0, 1)
    def apply(self, frame, p):
        pos = -0.25*self.W + p*1.5*self.W
        band = np.exp(-((self.proj - pos)/(self.W*0.09))**2)
        band = cv2.resize(band, (self.W, self.H), interpolation=cv2.INTER_LINEAR)
        lum = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32)/255.
        w = (band*self.ymask*np.clip((lum-0.25)*1.6, 0, 1)*self.s)[..., None]
        f = frame.astype(np.float32)/255.
        frame[:] = np.clip((1-(1-f)*(1-w))*255, 0, 255).astype(np.uint8)

class Shimmer:
    """Liquid refraction: animated sinusoidal displacement in the lower material region."""
    def __init__(self, W, H, seed, amp=2.6, top=0.5):
        r = np.random.default_rng(seed); self.W, self.H = W, H; self.amp = amp
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); self.xx, self.yy = xx, yy
        self.k = r.uniform(.018, .03, 3); self.ph = r.uniform(0, 6.3, 3)
        m = np.clip((yy/H - top)/0.12, 0, 1); self.mask = m
    def apply(self, frame, t):
        dx = sum(np.sin(self.yy*k + t*(3+i) + ph) for i, (k, ph) in enumerate(zip(self.k, self.ph)))/3
        dy = np.sin(self.xx*self.k[0]*0.7 + t*2.3 + self.ph[1])
        mx = self.xx + dx*self.amp*self.mask; my = self.yy + dy*self.amp*0.6*self.mask
        frame[:] = cv2.remap(frame, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

class Steam:
    def __init__(self, W, H, seed, strength=0.22):
        r = np.random.default_rng(seed); self.W, self.H = W, H; self.s = strength
        n = r.random((H//8, W//8)).astype(np.float32)
        n = cv2.GaussianBlur(n, (0, 0), 6); n = (n-n.min())/(n.max()-n.min())
        self.tex = cv2.resize(np.clip((n-.45)*2.2, 0, 1), (W, H*2), interpolation=cv2.INTER_CUBIC)
        yy = np.mgrid[0:H, 0:W][0].astype(np.float32)/H
        self.mask = np.clip(1-np.abs(yy-0.5)/0.32, 0, 1)
    def apply(self, frame, t):
        off = int((t*90) % self.H)
        tex = self.tex[self.H-off:2*self.H-off] if off else self.tex[self.H:]
        a = (tex*self.mask*self.s)[..., None]
        frame[:] = (frame.astype(np.float32)*(1-a) + 245*a).astype(np.uint8)

def make_fx(kind, W, H, seed):
    return {'snow': lambda: [Snow(W, H, seed)], 'glint': lambda: [Glint(W, H, seed)],
            'shimmer': lambda: [Shimmer(W, H, seed), Glint(W, H, seed+1, 0.25)],
            'steam': lambda: [Steam(W, H, seed)], 'motes': lambda: [Motes(W, H, seed)],
            'spin': lambda: [Glint(W, H, seed, 0.35)], 'drift': lambda: []}[kind]()


def ease(p):
    return 0.5 - 0.5*math.cos(math.pi*min(1, max(0, p)))

def load(path, W, H):
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if im is None: raise SystemExit(f'cannot read {path}')
    s = max(W*1.08/im.shape[1], H*1.08/im.shape[0])
    im = cv2.resize(im, (round(im.shape[1]*s), round(im.shape[0]*s)), interpolation=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA)
    blur = cv2.GaussianBlur(im, (0, 0), 1.0)
    return cv2.addWeighted(im, 1.3, blur, -0.3, 0)

def frame_at(work, W, H, z, anchor=(0.5, 0.55)):
    sh, sw = work.shape[:2]; s = max(W/sw, H/sh)*z
    ax, ay = anchor; cx, cy = sw*ax, sh*ay
    M = np.array([[s, 0, W*ax - s*cx], [0, s, H*ay - s*cy]], np.float32)
    M[0, 2] = min(0, max(W - s*sw, M[0, 2])); M[1, 2] = min(0, max(H - s*sh, M[1, 2]))
    return cv2.warpAffine(work, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project', type=Path, required=True)
    ap.add_argument('--width', type=int, default=1920)
    a = ap.parse_args()
    W = a.width; H = W*9//16
    bank = json.loads((a.project/'scene-bank.json').read_text(encoding='utf-8'))
    (a.project/'clips').mkdir(exist_ok=True)
    for i, r in enumerate(bank['scenes']):
        sid = r['scene_id']; secs = r.get('clip_seconds', 8 if sid == 'scene01' else 3); n = int(secs*25)
        work = load(a.project/'images'/f'{sid}.png', W, H)
        layers = make_fx(r.get('fx', 'drift'), W, H, 1000+i)
        out = a.project/'clips'/f'{sid}.mp4'
        enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '25',
                                '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', str(out)], stdin=subprocess.PIPE)
        for f in range(n):
            p = f/max(1, n-1)
            fr = frame_at(work, W, H, 1.0 + 0.05*ease(p), tuple(r.get('anchor', (0.5, 0.55))))
            for e in layers:
                e.apply(fr, p if isinstance(e, Glint) else f/25 + i*0.37)
            enc.stdin.write(fr.tobytes())
        enc.stdin.close(); enc.wait()
        print('clip', sid, r.get('fx', 'drift'), f'{secs}s', flush=True)

if __name__ == '__main__':
    main()
