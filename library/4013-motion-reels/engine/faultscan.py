"""Render-fault scan of a finished block or reel, plus a contact sheet for the self-review.
usage: faultscan.py <video.mp4> [--sheet contact.png] [--every 1.0]
Checks every frame:
  dark   - more than 2 % of the frame below luminance 40 (a black or noise band). Dark photos are legitimate:
           look at each flagged time and decide.
  flash  - a frame that differs from both neighbours much more than the neighbours differ from each other
           (a ghost copy of an earlier drawing, or a one-frame glitch). Score = mean |diff| on a 54x96 grey copy.
Exit 0 = nothing flagged, 1 = flagged times printed (inspect them by eye before anything is sent)."""
import subprocess, sys, json
import numpy as np
def opt(name, dflt):
    if name in sys.argv:
        i = sys.argv.index(name); v = sys.argv[i + 1]; del sys.argv[i:i + 2]; return v
    return dflt
SHEET = opt('--sheet', None); EVERY = float(opt('--every', '1.0')); FLASH = 1.0
src = sys.argv[1]
info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', src]))['streams'][0]
w, h = info['width'], info['height']; a, b = info['r_frame_rate'].split('/'); fps = float(a) / float(b)
sw, sh = (54, 96) if h > w else (96, 54); bw, bh = (270, 480) if h > w else (480, 270)
def frames(W, H):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    n = W * H
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n: break
        yield np.frombuffer(buf, np.uint8).reshape(H, W).astype(np.float32)
dark, small = [], []
for k, f in enumerate(frames(bw, bh)):
    if (f < 40).mean() > 0.02: dark.append(k)
    small.append(np.array(f.reshape(sh, bh // sh, sw, bw // sw).mean(axis=(1, 3))))
S = np.stack(small); flash = []
for i in range(1, len(S) - 1):
    d1 = np.abs(S[i] - S[i - 1]).mean(); d2 = np.abs(S[i + 1] - S[i]).mean(); d0 = np.abs(S[i + 1] - S[i - 1]).mean()
    score = (d1 + d2) / 2 - d0
    if score > FLASH: flash.append((i, round(float(score), 2)))
def spans(ix):
    out = []
    for i in ix:
        if out and i == out[-1][1] + 1: out[-1][1] = i
        else: out.append([i, i])
    return out
for a_, b_ in spans(dark): print('dark  %6.2f-%6.2f s (%d frames)' % (a_ / fps, b_ / fps, b_ - a_ + 1))
for i, s in flash: print('flash %6.2f s  score %.2f' % (i / fps, s))
print('frames', len(S), '| dark spans', len(spans(dark)), '| flashes', len(flash))
if SHEET:
    from PIL import Image
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps=1/{EVERY},scale={bw}:{bh}', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
    import io; ims = []; sig = b'\x89PNG'; parts = p.split(sig)[1:]
    for x in parts: ims.append(Image.open(io.BytesIO(sig + x)).convert('RGB'))
    cols = 6 if h > w else 4; G = 8; rows = (len(ims) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (bw + G) + G, rows * (bh + G) + G), (244, 239, 232))
    for k, im in enumerate(ims): r, c = divmod(k, cols); sheet.paste(im, (G + c * (bw + G), G + r * (bh + G)))
    sheet.save(SHEET); print('sheet', SHEET, len(ims), 'frames, one every', EVERY, 's')
sys.exit(1 if (dark or flash) else 0)
