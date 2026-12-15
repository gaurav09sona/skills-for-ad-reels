#!/usr/bin/env python3
"""Genera un HTML interactivo antes/despues (slider) listo para grabar en pantalla.
Crea los assets <id>_before.jpg (revelado neutro) y <id>_after.jpg (graded) a 1800px,
y rellena la plantilla assets/compare_template.html.

Uso:
  python3 make_compare.py --sources A.ARW B.ARW ... --graded GRADED_DIR --out COMPARE_DIR
          [--title "..."] [--brand "Mi Estudio · Color Grading"] [--sub "..."]

Cada source debe tener su graded en GRADED_DIR/<basename>.jpg (mismo nombre).
Abre COMPARE_DIR/comparacion.html en el navegador para revisar.
"""
import sys, os, shutil
import numpy as np, imageio.v2 as imageio, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import develop_neutral

LONG = 1800
HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, '..', 'assets', 'compare_template.html')

def arg(name, default=None):
    a = sys.argv
    return a[a.index(name)+1] if name in a else default

def arglist(name):
    a = sys.argv
    if name not in a: return []
    i = a.index(name)+1; out = []
    while i < len(a) and not a[i].startswith('--'):
        out.append(a[i]); i += 1
    return out

def fit(img):
    h, w = img.shape[:2]; s = LONG/max(h, w)
    return cv2.resize(img, (int(w*s), int(h*s)), interpolation=cv2.INTER_AREA)

def main():
    sources = arglist('--sources')
    graded = arg('--graded', 'graded')
    outdir = arg('--out', 'compare')
    title = arg('--title', 'Color Grading · Antes / Después')
    brand = arg('--brand', 'Color Grading')
    sub = arg('--sub', 'Arrastra para revelar el grade')
    footer = arg('--footer', 'Procesado en lineal · Export full-res')
    os.makedirs(outdir, exist_ok=True)

    ids = []
    for src in sources:
        base = os.path.splitext(os.path.basename(src))[0]
        gpath = os.path.join(graded, base + '.jpg')
        if not os.path.exists(gpath):
            print(f"!! falta graded para {base} ({gpath}), salto"); continue
        before = fit(develop_neutral(src))
        after = fit(imageio.imread(gpath))
        imageio.imwrite(f"{outdir}/{base}_before.jpg", before, quality=90)
        imageio.imwrite(f"{outdir}/{base}_after.jpg", after, quality=90)
        ids.append(base); print("ok", base)

    html = open(TEMPLATE).read()
    html = (html.replace('__TITLE__', title).replace('__BRAND__', brand)
                .replace('__SUBTITLE__', sub).replace('__FOOTER__', footer)
                .replace('__IDS__', repr(ids).replace("'", '"')))
    out_html = f"{outdir}/comparacion.html"
    open(out_html, 'w').write(html)
    print(f"\n{out_html}  ({len(ids)} fotos)")

if __name__ == '__main__':
    main()
