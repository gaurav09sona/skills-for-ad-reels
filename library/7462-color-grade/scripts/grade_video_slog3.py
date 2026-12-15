#!/usr/bin/env python3
"""Grade de video LOG (Sony S-Log3) frame-by-frame con el motor del skill (mismo grade() que fotos).

Por que existe (NO usar grade_video.py para log): grade_video.py asume video sRGB/Rec.709
(hace srgb_decode). El footage S-Log3 es plano/log -> hay que INVERTIR la curva S-Log3 antes
del look, o sale lavado.

Gamut (decision EMPIRICA, no por el tag): en Sony S-Log3 el DEFAULT es SIN matriz. Incluso
cuando el XML dice S-Gamut3.Cine, la matriz suele meter tinte cian; con rec709 mete rosa;
sin matriz se ve natural. Usa --matrix solo si un frame NEUTRO con matriz se ve mejor (otra
camara/flujo). Decide siempre mirando el frame neutro con vs sin matriz: el natural gana.

Salida por extension:
  .mov  -> ProRes 422 HQ 10-bit (pipe 16-bit rgb48le, audio PCM)  [editar/mezzanine]
  otra  -> H.264 CRF16 8-bit + AAC                                 [redes/entrega]
Audio: el source Sony es PCM; -c:a copy NO sirve en mp4 -> se reencoda (AAC mp4 / PCM mov).

Uso:
  python3 grade_video_slog3.py IN.mp4 [--out OUT.(mov|mp4)] [--preset natural|a6700_daylight]
          [--matrix] [--ss S] [--t DUR] [--scale H] [--P '{"exposure":1.3}']
"""
import sys, os, json, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grade import grade, slog3_decode, slog3_to_linear709, LOOK

# Presets validados (override por foto/clip con --P). 'natural' = LOOK base del motor.
PRESETS = {
    'natural': {},
    # Sony a6700 S-Log3 daylight, 8-bit, exterior soleado. Piel ~60 IRE des-naranja, contraste premium.
    # Clave 8-bit: subir midtones/piel (exposure) pesa mas que saturar; adaptive_skin OFF para
    # poder des-saturar la piel; skin_warm negativo = enfria/des-naranja.
    'a6700_daylight': dict(exposure=1.45, black=0.006, hi_protect=0.87, shadow_gamma=0.80,
        shadow_lift=0.10, contrast=0.28, temp=0.008, sat=1.10, vibrance=0.18, shadow_warm=0.35,
        split_shadow=(1.004, 1.004, 1.012), split_high=(1.007, 1.0, 0.992),
        adaptive_skin=False, skin_sat=-0.28, skin_warm=-0.50),
    # CINE (cinematografico): teal-orange, contraste filmico, +color (sat 1.15), piel natural. Para material
    # 4K 10-bit bien expuesto (exposure 1.0; si viene subexpuesto, subir exposure por --P).
    # Da el feel cine en COLOR; la textura (grano+halacion+vineta) va aparte por ffmpeg (ver reference).
    'cine': dict(exposure=1.0, black=0.003, hi_protect=0.84, shadow_gamma=0.88, shadow_lift=0.10,
        contrast=0.20, temp=0.006, sat=1.15, vibrance=0.16, shadow_warm=0.0,
        split_shadow=(0.985, 1.0, 1.022), split_high=(1.014, 1.003, 0.984),
        adaptive_skin=False, skin_sat=-0.08, skin_warm=0.05),
}

def probe(path):
    out = subprocess.run(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','stream=width,height,r_frame_rate','-of','json',path],
        capture_output=True, text=True).stdout
    s = json.loads(out)['streams'][0]
    num, den = s['r_frame_rate'].split('/')
    return int(s['width']), int(s['height']), float(num)/float(den)

def av(a, key, default=None, cast=str):
    return cast(a[a.index(key)+1]) if key in a else default

def main():
    a = sys.argv
    src = a[1]
    out = av(a, '--out', os.path.splitext(src)[0]+'_graded.mov')
    preset = av(a, '--preset', 'natural')
    P = dict(LOOK, **PRESETS.get(preset, {}))
    if '--P' in a:
        P.update(json.loads(a[a.index('--P')+1]))
    scale = av(a, '--scale', None, int)
    ss = av(a, '--ss', None, float)
    t  = av(a, '--t', None, float)
    matrix = '--matrix' in a
    prores = out.lower().endswith('.mov')

    W, H, fps = probe(src)
    if scale and H > scale:
        W = int(round(W*scale/H/2))*2; H = scale
    print(f"in={src} {W}x{H}@{fps:.2f} preset={preset} matrix={matrix} ss={ss} t={t} -> {out} "
          f"[{'ProRes422HQ 10-bit' if prores else 'H.264 8-bit'}]")

    # decode: rgb48le (16-bit) para PRESERVAR el 10-bit del source (8-bit tambien ok). bt709 full-range Sony.
    dec = ['ffmpeg','-v','error']
    if ss: dec += ['-ss', str(ss)]
    if t:  dec += ['-t', str(t)]
    dec += ['-i', src, '-vf', f'scale={W}:{H}:in_range=full:in_color_matrix=bt709',
            '-f','rawvideo','-pix_fmt','rgb48le','-']

    pipe_fmt = 'rgb48le' if prores else 'rgb24'
    enc = ['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt',pipe_fmt,
           '-s',f'{W}x{H}','-r',str(fps),'-i','-']
    if ss: enc += ['-ss', str(ss)]
    if t:  enc += ['-t', str(t)]
    enc += ['-i', src, '-map','0:v:0','-map','1:a:0?']
    if prores:
        enc += ['-c:v','prores_ks','-profile:v','3','-pix_fmt','yuv422p10le','-c:a','pcm_s16le']
    else:
        enc += ['-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','medium','-c:a','aac','-b:a','192k']
    enc += ['-shortest', out]

    pdec = subprocess.Popen(dec, stdout=subprocess.PIPE)
    penc = subprocess.Popen(enc, stdin=subprocess.PIPE)
    fsize = W*H*3*2; n = 0   # 16-bit = 2 bytes/canal
    while True:
        buf = pdec.stdout.read(fsize)
        if len(buf) < fsize: break
        frame = np.frombuffer(buf, '<u2').reshape(H, W, 3).astype(np.float32)/65535.0
        lin = slog3_to_linear709(frame) if matrix else slog3_decode(frame)  # a6700 = sin matriz (default)
        g = np.clip(grade(lin, P), 0, 1)
        if prores:
            penc.stdin.write((g*65535.0+0.5).astype(np.uint16).tobytes())
        else:
            penc.stdin.write((g*255.0+0.5).astype(np.uint8).tobytes())
        n += 1
        if n % 50 == 0: print(f"\r  frames {n}", end="", flush=True)
    penc.stdin.close(); pdec.wait(); penc.wait()
    print(f"\r  listo: {n} frames -> {out}")

if __name__ == '__main__':
    main()
