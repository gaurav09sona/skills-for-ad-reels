#!/usr/bin/env python3
"""Motor de color grading por codigo. Entrada RAW o imagen 8-bit -> grade -> JPEG/PNG.
Look base: natural premium, piel realista, ligeramente calido, blancos limpios,
negros con cuerpo, altas luces protegidas. Trabaja en lineal/float; encode al final.

Importable:  from grade import grade, load_linear, LOOK
CLI:         python3 grade.py SRC [--proxy] [--out DIR] [--P '{"exposure":1.2}'] [--png]

SRC puede ser .ARW/.CR2/.CR3/.NEF/.RAF/.DNG/.RW2... (RAW vía rawpy)
o .jpg/.jpeg/.png/.tif (8-bit sRGB; usado para frames de video).
"""
import sys, os, json
import numpy as np
import imageio.v2 as imageio
import cv2

RAW_EXT = {'.arw','.cr2','.cr3','.nef','.raf','.dng','.rw2','.orf','.pef','.srw','.raw'}

# ---------- parametros del look (LOOK base, override por foto/clip) ----------
LOOK = dict(
    temp=0.045,       # + calido (R up, B down)
    tint=-0.004,      # neg = neutraliza magenta
    exposure=1.30,    # ganancia lineal global
    black=0.003,      # punto de negro (resta en lineal)
    shadow_gamma=0.58,        # gamma de sombras en lineal (rescate contraluz). 1.0 = off
    shadow_gamma_scale=1.0,
    shadow_lift=0.25, # lift fino residual por luminancia
    shadow_range=0.22,
    hi_protect=0.85,  # proteccion de altas luces (rolloff filmico)
    contrast=0.20,    # S-curve en display
    pivot=0.42,
    sat=1.06,         # saturacion global
    vibrance=0.10,
    skin_warm=1.0,    # correccion calida activa en piel (R+/B-)
    skin_lift=0.06,
    skin_sat=0.13,
    shadow_warm=1.0,  # calienta sombras por luminancia (mata rebote azul)
    shadow_warm_range=0.45,
    split_shadow=(1.018, 1.002, 0.985),
    split_high=(0.998, 1.000, 1.006),
    water_protect=True,   # evita que el azul del agua/cielo vire
    adaptive_skin=True,   # autorregula la correccion de piel segun lo calida/saturada que ya este
)

def srgb_encode(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x*12.92, 1.055*np.power(x, 1/2.4) - 0.055)

def srgb_decode(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.04045, x/12.92, np.power((x+0.055)/1.055, 2.4))

# ---- S-Log3 / S-Gamut3.Cine (Sony) -> lineal Rec.709 ----
# Matriz S-Gamut3.Cine -> Rec.709 (Sony, oficial)
_SG3CINE_TO_709 = np.array([
    [ 1.6410233797, -0.3248032942, -0.3162200805],
    [-0.6636628587,  1.6157474524,  0.0479154064],
    [ 0.0117218943, -0.0082474494,  0.9965255550]], dtype=np.float32)

def slog3_decode(x):
    """S-Log3 (signal 0-1) -> reflexion lineal de escena (0.18 = gris medio)."""
    x = np.asarray(x, np.float32)
    return np.where(x >= 171.2102946929/1023.0,
        (np.power(10.0, (x*1023.0 - 420.0)/261.5))*(0.18+0.01) - 0.01,
        (x*1023.0 - 95.0)*0.01125000/(171.2102946929-95.0)).astype(np.float32)

def slog3_to_linear709(img, expand_range=False):
    """Frame S-Log3/S-Gamut3.Cine (0-1) -> lineal Rec.709 (= primarios sRGB)."""
    if expand_range:  # legal 16-235 -> full
        img = np.clip((img - 16/255.0)/((235-16)/255.0), 0, 1)
    lin = slog3_decode(img)
    lin = lin @ _SG3CINE_TO_709.T
    return np.clip(lin, 0, None)

def linearize(img, mode='srgb', **kw):
    """img float 0-1 (display) -> lineal con primarios sRGB/709, segun mode."""
    if mode == 'slog3':
        return slog3_to_linear709(img, **kw)
    if mode == 'linear':
        return np.clip(img, 0, None)
    return srgb_decode(img)  # 'srgb' / 'rec709' aprox

def luminance(rgb):
    return 0.2126*rgb[...,0] + 0.7152*rgb[...,1] + 0.0722*rgb[...,2]

def develop_raw_linear(src):
    """Revela RAW a lineal float (WB de camara, sin auto-bright, 16-bit)."""
    import rawpy
    with rawpy.imread(src) as raw:
        rgb = raw.postprocess(
            use_camera_wb=True, no_auto_bright=True, output_bps=16,
            gamma=(1, 1), output_color=rawpy.ColorSpace.sRGB,
            highlight_mode=rawpy.HighlightMode.Clip,
        )
    return rgb.astype(np.float32) / 65535.0

def load_linear(src, mode='srgb'):
    """Carga cualquier entrada como RGB lineal float 0-1 (primarios sRGB/709).
    RAW -> revelado lineal. Imagen 8/16-bit -> linealiza segun mode
    ('srgb' default, 'slog3' para S-Log3/S-Gamut3.Cine, 'linear')."""
    ext = os.path.splitext(src)[1].lower()
    if ext in RAW_EXT:
        return develop_raw_linear(src)
    img = imageio.imread(src)
    if img.ndim == 2:
        img = np.stack([img]*3, -1)
    img = img[..., :3].astype(np.float32)
    img /= 65535.0 if img.max() > 255 else 255.0
    return linearize(img, mode)

def grade(lin, P, spatial=True):
    """Aplica el grade a una imagen RGB lineal float. Devuelve RGB display float 0-1.
    spatial=False -> sin desenfoque de mascaras (para hornear LUT 3D, por-pixel)."""
    img = lin.copy()

    # 1) White balance (lineal)
    img[...,0] *= (1 + P['temp']); img[...,2] *= (1 - P['temp'])
    img[...,1] *= (1 - P['tint']*0.5)
    img[...,0] *= (1 + P['tint']*0.25); img[...,2] *= (1 + P['tint']*0.25)

    # 2) Black point + exposure (lineal)
    img = np.clip(img - P['black'], 0, None) * P['exposure']

    # 3a) Shadow gamma (lineal): levanta zona baja anclando el negro
    g = P.get('shadow_gamma', 1.0)
    if g != 1.0:
        img = np.power(np.clip(img, 0, None), g) * P.get('shadow_gamma_scale', 1.0)

    # 3b) Shadow lift fino por luminancia
    lum = luminance(img)
    sh = np.clip(1 - lum / P['shadow_range'], 0, 1) ** 1.5
    img *= (1 + P['shadow_lift'] * sh)[..., None]

    # 4) Highlight rolloff filmico (Reinhard extendido)
    w = P['hi_protect']
    img = img * (1 + img/(w*w)) / (1 + img)

    # 5) Encode a display
    disp = srgb_encode(img)

    # 6) Contraste S-curve
    c, p = P['contrast'], P['pivot']
    d = disp - p
    disp = p + d + c * np.sin(np.clip(d/(1-p+1e-6), -1, 1) * np.pi) * (1-p) * 0.5
    disp = np.clip(disp, 0, 1)

    # 7) Split toning
    lum2 = luminance(disp)
    sm = np.clip(1 - lum2/0.5, 0, 1); hm = np.clip((lum2-0.5)/0.5, 0, 1)
    ss = np.array(P['split_shadow']); hs = np.array(P['split_high'])
    disp = np.clip(disp * (1 + (ss-1)*sm[...,None] + (hs-1)*hm[...,None]), 0, 1)

    # 7b) Shadow warm por luminancia (mata rebote azul, independiente del hue)
    swm = P.get('shadow_warm', 0.0)
    if swm:
        smask = np.clip(1 - lum2/P.get('shadow_warm_range', 0.45), 0, 1)**1.3
        disp[...,0] *= (1 + swm*0.06*smask); disp[...,2] *= (1 - swm*0.09*smask)
        disp = np.clip(disp, 0, 1)

    # --- mascara de piel (amplia: atrapa piel desaturada/fria por rebote) ---
    hsv0 = cv2.cvtColor((disp*255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    H0, S0, V0 = hsv0[...,0], hsv0[...,1], hsv0[...,2]
    skin = (((H0 <= 35) | (H0 >= 172)) & (S0 > 12) & (S0 < 210) & (V0 > 25)).astype(np.float32)
    Rd, Gd, Bd = disp[...,0], disp[...,1], disp[...,2]
    skin *= ((Rd >= Gd*0.95) & (Rd >= Bd*0.80)).astype(np.float32)
    if spatial: skin = cv2.GaussianBlur(skin, (0,0), 4)

    # 8) Saturacion global: vibrance + proteccion agua
    H, S, V = hsv0[...,0], hsv0[...,1], hsv0[...,2]
    Sn = S/255.0
    Sn = Sn + P['vibrance'] * (1 - Sn) * Sn * 4
    Sn *= P['sat']
    if P.get('water_protect', True):
        water = ((H >= 95) & (H <= 128)).astype(np.float32)
        if spatial: water = cv2.GaussianBlur(water, (0,0), 3)
        Sn *= (1 - water*0.10)
    hsv2 = np.stack([np.clip(H,0,179), np.clip(Sn*255,0,255), V], -1).astype(np.uint8)
    out = cv2.cvtColor(hsv2, cv2.COLOR_HSV2RGB).astype(np.float32)/255.0

    # 9) Correccion activa de piel en RGB (contrarresta rebote azul/frio)
    sw = P['skin_warm']; sl = P.get('skin_lift', 0.0); ssat = P.get('skin_sat', 0.0)
    if P.get('adaptive_skin', True):
        tot = float(skin.sum())
        if tot > 50:
            mr = float((out[...,0]*skin).sum()/tot)
            mg = float((out[...,1]*skin).sum()/tot)
            mb = float((out[...,2]*skin).sum()/tot)
            mx, mn = max(mr,mg,mb), min(mr,mg,mb)
            sat_mean  = (mx-mn)/(mx+1e-6)
            warm_mean = (mr-mb)/(mr+mb+1e-6)
            sat_f  = float(np.clip(1-(sat_mean -0.22)/0.20, 0, 1))
            warm_f = float(np.clip(1-(warm_mean-0.05)/0.15, 0, 1))
            ssat *= sat_f; sw *= (0.30 + 0.70*warm_f); sl *= (0.40 + 0.60*warm_f)

    sk = skin[..., None]
    warm = out.copy()
    warm[...,0] = out[...,0] * (1 + sw*0.10)
    warm[...,1] = out[...,1] * (1 + sw*0.015)
    warm[...,2] = out[...,2] * (1 - sw*0.12)
    if sl: warm = warm * (1 + sl)
    out = out*(1-sk) + warm*sk
    if ssat:
        gray = luminance(out)[...,None]
        out = out*(1-sk) + (gray + (out-gray)*(1+ssat))*sk

    return np.clip(out, 0, 1)

def grade_file(src, outdir='graded', P=None, proxy=False, proxy_long=1400, png=False, quality=95, input_mode='srgb'):
    """Graba el grade de un archivo a disco. Devuelve la ruta de salida."""
    P = dict(LOOK, **(P or {}))
    name = os.path.splitext(os.path.basename(src))[0]
    lin = load_linear(src, input_mode)
    if proxy:
        h, w = lin.shape[:2]; s = proxy_long/max(h, w)
        lin = cv2.resize(lin, (int(w*s), int(h*s)), interpolation=cv2.INTER_AREA)
    out8 = (grade(lin, P)*255).astype(np.uint8)
    os.makedirs(outdir, exist_ok=True)
    ext = 'png' if png else 'jpg'
    path = f"{outdir}/{name}{'_proxy' if proxy else ''}.{ext}"
    imageio.imwrite(path, out8, quality=(92 if proxy else quality))
    return path

def main():
    src = sys.argv[1]
    args = sys.argv
    outdir = args[args.index('--out')+1] if '--out' in args else 'graded'
    P = json.loads(args[args.index('--P')+1]) if '--P' in args else {}
    mode = args[args.index('--input')+1] if '--input' in args else 'srgb'
    path = grade_file(src, outdir=outdir, P=P, proxy='--proxy' in args, png='--png' in args, input_mode=mode)
    print(path)

if __name__ == '__main__':
    main()
