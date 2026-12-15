#!/usr/bin/env python3
"""Color grade de video frame-por-frame con el mismo motor que las fotos.
Lee el video por pipe rawvideo (sin temp en disco), grada cada frame y re-encoda
conservando el audio original. Mismo look = consistencia foto/video.

Uso:
  python3 grade_video.py IN.mp4 [--out OUT.mp4] [--P '{"exposure":1.2}']
          [--scale 1080]   # alto max para acelerar (default: nativo)
          [--preview 2.0]  # graba solo los primeros N segundos para revisar rapido

Requiere ffmpeg + ffprobe en PATH. Revisa SIEMPRE el OUT (o el --preview) con tus ojos.
"""
import sys, os, json, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grade import grade, linearize, LOOK

def probe(path):
    out = subprocess.run(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','stream=width,height,r_frame_rate','-of','json',path],
        capture_output=True, text=True).stdout
    s = json.loads(out)['streams'][0]
    num, den = s['r_frame_rate'].split('/')
    return int(s['width']), int(s['height']), float(num)/float(den)

def main():
    a = sys.argv
    src = a[1]
    out = a[a.index('--out')+1] if '--out' in a else os.path.splitext(src)[0]+'_graded.mp4'
    P = dict(LOOK, **(json.loads(a[a.index('--P')+1]) if '--P' in a else {}))
    scale = int(a[a.index('--scale')+1]) if '--scale' in a else None
    preview = float(a[a.index('--preview')+1]) if '--preview' in a else None
    mode = a[a.index('--input')+1] if '--input' in a else 'srgb'   # 'srgb' | 'slog3' | 'linear'

    W, H, fps = probe(src)
    if scale and H > scale:
        W = int(round(W*scale/H/2))*2; H = scale
    print(f"in={src}  {W}x{H} @ {fps:.2f}fps -> {out}")

    dec = ['ffmpeg','-v','error','-i',src]
    if preview: dec = ['ffmpeg','-v','error','-t',str(preview),'-i',src]
    dec += ['-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-']

    enc = ['ffmpeg','-v','error','-y',
           '-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-']
    if preview: enc += ['-t',str(preview)]
    enc += ['-i',src,'-map','0:v:0','-map','1:a:0?','-c:v','libx264','-pix_fmt','yuv420p',
            '-crf','16','-preset','medium','-c:a','copy','-shortest',out]

    pdec = subprocess.Popen(dec, stdout=subprocess.PIPE)
    penc = subprocess.Popen(enc, stdin=subprocess.PIPE)
    fsize = W*H*3; n = 0
    while True:
        buf = pdec.stdout.read(fsize)
        if len(buf) < fsize: break
        frame = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)/255.0
        lin = linearize(frame, mode)             # frame -> lineal 709 (srgb o slog3)
        g = (grade(lin, P)*255).astype(np.uint8) # grade -> display
        penc.stdin.write(g.tobytes())
        n += 1
        if n % 30 == 0: print(f"\r  frames: {n}", end="", flush=True)
    penc.stdin.close(); pdec.wait(); penc.wait()
    print(f"\rlisto: {n} frames -> {out}")

if __name__ == '__main__':
    main()
