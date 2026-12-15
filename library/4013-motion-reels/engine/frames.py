"""Cut a video (site walk-through, screen recording, phone clip) into a 30 fps JPEG frame sequence for the clip() layer.
usage: frames.py <video> <cut.json> <outdir>
cut.json: {"crop": [x, y, w, h] (source px, optional), "size": [w, h] (output px, default = crop size),
           "segments": [{"in": "0:02.0", "out": "0:08.5", "speed": 1}, ...]}   (times m:ss.s or seconds; speed 2 = 2x faster)
Writes <outdir>/f00001.jpg ... and <outdir>/clip.json {n, fps, sw, sh, segments:[{in, out, speed, t_clip, dur}], source}.
t_clip = where each segment starts in clip time. Audio is ignored. Frames are JPEG q2 (near-lossless)."""
import json, os, subprocess, sys
FPS = 30
def sec(v):
    if isinstance(v, (int, float)): return float(v)
    p = [float(x) for x in str(v).split(':')]; s = 0.0
    for x in p: s = s * 60 + x
    return s
src, cj, od = sys.argv[1], sys.argv[2], sys.argv[3]
C = json.load(open(cj, encoding='utf-8')); os.makedirs(od, exist_ok=True)
if any(f.endswith('.jpg') for f in os.listdir(od)): sys.exit('ERR outdir already has frames; use a new folder')
crop = C.get('crop'); sw, sh = C.get('size') or (crop[2:] if crop else [None, None])
vf_tail = (f",crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}" if crop else '') + (f",scale={sw}:{sh}:flags=lanczos" if sw else '')
segs, tc, k0 = [], 0.0, 1
for s in C['segments']:   # one ffmpeg per segment, input-seeked (one long filter graph can run out of memory)
    a, b, k = sec(s['in']), sec(s['out']), float(s.get('speed', 1))
    before = len([f for f in os.listdir(od) if f.endswith('.jpg')])
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-i', src, '-an',
                    '-vf', f"setpts=(PTS-STARTPTS)/{k},fps={FPS}{vf_tail},setsar=1", '-q:v', '2', '-start_number', str(k0),
                    os.path.join(od, 'f%05d.jpg')], check=True)
    got = len([f for f in os.listdir(od) if f.endswith('.jpg')]) - before
    segs.append({'in': s['in'], 'out': s['out'], 'speed': k, 't_clip': round((k0 - 1) / FPS, 3), 'dur': round(got / FPS, 3), 'frames': got}); k0 += got
n = len([f for f in os.listdir(od) if f.startswith('f') and f.endswith('.jpg')])
if not sw:
    import struct
    with open(os.path.join(od, 'f00001.jpg'), 'rb') as f: data = f.read()
    i = 2
    while i < len(data):
        m, L = data[i + 1], struct.unpack('>H', data[i + 2:i + 4])[0]
        if m in (0xC0, 0xC2): sh, sw = struct.unpack('>HH', data[i + 5:i + 9]); break
        i += 2 + L
json.dump({'n': n, 'fps': FPS, 'sw': sw, 'sh': sh, 'segments': segs, 'source': os.path.basename(src), 'crop': crop},
          open(os.path.join(od, 'clip.json'), 'w'), indent=1)
print('ok', n, 'frames', f'{n / FPS:.2f} s', f'{sw}x{sh}', flush=True)
