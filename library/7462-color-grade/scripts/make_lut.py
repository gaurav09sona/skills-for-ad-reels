#!/usr/bin/env python3
"""Hornea el look del grade en una LUT 3D .cube (input/output Rec.709 / sRGB display).
Se aplica DESPUES de convertir el footage a 709 (p.ej. CST S-Log3/S-Gamut3.Cine -> Rec.709).

Ojo: una LUT es por-pixel; no reproduce las partes espaciales (suavizado de mascaras) ni la
auto-regulacion de piel que mide toda la imagen. Se hornea con `spatial=False`, `adaptive_skin=False`
y un set de piel suave/seguro. La exposicion y el rescate de contraluz NO se hornean (eso es por
toma): el colorista expone antes de la LUT.

Uso: python3 make_lut.py [--out look.cube] [--size 33] [--name "Nombre"] [--P '{...}']
"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grade import grade, srgb_decode, LOOK

# Look exposicion-neutral (sin rescate de contraluz; piel suave y restringida como en 1207)
LOOK_LUT = dict(LOOK,
    exposure=1.0, shadow_gamma=1.0, shadow_lift=0.10, black=0.003,
    shadow_warm=0.4, skin_warm=0.5, skin_sat=0.03, skin_lift=0.03,
    adaptive_skin=False,
)

def main():
    a = sys.argv
    out = a[a.index('--out')+1] if '--out' in a else 'look_1207.cube'
    N = int(a[a.index('--size')+1]) if '--size' in a else 33
    name = a[a.index('--name')+1] if '--name' in a else 'color-grade look (1207)'
    P = dict(LOOK_LUT, **(json.loads(a[a.index('--P')+1]) if '--P' in a else {}))

    # lattice con rojo variando mas rapido (spec .cube)
    ramp = np.linspace(0, 1, N, dtype=np.float32)
    r = np.tile(ramp, N*N)
    g = np.tile(np.repeat(ramp, N), N)
    b = np.repeat(ramp, N*N)
    inp = np.stack([r, g, b], axis=1).reshape(-1, 1, 3)  # display 709/sRGB

    lin = srgb_decode(inp)                 # 709 display -> lineal
    outv = grade(lin, P, spatial=False)    # -> 709 display graded
    outv = np.clip(outv, 0, 1).reshape(-1, 3)

    with open(out, 'w') as f:
        f.write(f'TITLE "{name}"\n')
        f.write(f'LUT_3D_SIZE {N}\n')
        f.write('DOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n')
        for px in outv:
            f.write(f'{px[0]:.6f} {px[1]:.6f} {px[2]:.6f}\n')
    print(f'{out}  ({N}x{N}x{N})')

if __name__ == '__main__':
    main()
