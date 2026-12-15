"""Folha de estilo (anexar em toda geração) e prova anti-3D de cada take.

Uso:
  python estilo.py folha <pasta_quadros> <saida.jpg> [--borrar 0.68,0.86]
      Junta até 6 quadros da referência numa folha 3x2. Use os quadros limpos
      (sem legenda e sem logo). Arquivos que começam com "_" são ignorados.
      Com --borrar, borra a faixa da legenda (frações da altura) quando os
      quadros ainda têm texto. A folha vai anexada em TODA geração de imagem
      e de vídeo como referência de estilo.

  python estilo.py prova <take.mp4> <saida.jpg> <ref1.jpg> [ref2.jpg ...] [--passo 0.5]
      Monta a prova do take: na primeira linha os quadros da referência do
      plano (REF), embaixo um quadro do take a cada --passo segundos.
      Olhe a prova e reprove todo trecho com cara de 3D (ver
      referencia/estilo.md). Uma medida automática de contorno foi testada no
      V28 e errou para os dois lados; quem julga é o olho.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

EXT = {".jpg", ".jpeg", ".png", ".webp"}
W, H = 270, 480


def _rotulo(im, txt, cor):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 8 + 9 * len(txt), 22), fill="black")
    d.text((4, 4), txt, fill=cor)


def folha(pasta, saida, borrar=None):
    arqs = sorted((p for p in Path(pasta).iterdir()
                   if p.suffix.lower() in EXT and not p.name.startswith("_")),
                  key=lambda p: [float(x) if x[0].isdigit() else x
                                 for x in re.findall(r"\d+(?:\.\d+)?|\D+", p.stem)])
    if not arqs:
        sys.exit(f"nenhuma imagem em {pasta}")
    if len(arqs) > 6:
        passo = (len(arqs) - 1) / 5
        arqs = [arqs[round(i * passo)] for i in range(6)]
    w, h = 360, 640
    rows = (len(arqs) + 2) // 3
    out = Image.new("RGB", (w * 3, h * rows), "black")
    for i, p in enumerate(arqs):
        im = Image.open(p).convert("RGB").resize((w, h))
        if borrar:
            y0, y1 = int(h * borrar[0]), int(h * borrar[1])
            faixa = im.crop((0, y0, w, y1)).filter(ImageFilter.GaussianBlur(14))
            im.paste(faixa, (0, y0))
        out.paste(im, ((i % 3) * w, (i // 3) * h))
    out.save(saida, quality=92)
    print(f"folha de estilo: {saida} ({len(arqs)} quadros: "
          + ", ".join(p.name for p in arqs) + ")")


def prova(video, saida, refs, passo=0.5):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf",
                        f"fps=1/{passo}", f"{tmp}/q_%04d.jpg"], check=True)
        qs = sorted(Path(tmp).glob("q_*.jpg"))
        cols = 6
        linhas_take = (len(qs) + cols - 1) // cols
        out = Image.new("RGB", (W * cols, H * (1 + linhas_take)), (20, 20, 20))
        for i, r in enumerate(refs[:cols]):
            im = Image.open(r).convert("RGB").resize((W, H))
            _rotulo(im, f"REF {Path(r).stem}", (255, 214, 64))
            out.paste(im, (i * W, 0))
        for i, q in enumerate(qs):
            im = Image.open(q).convert("RGB").resize((W, H))
            _rotulo(im, f"take {i * passo:.2f}s", "white")
            out.paste(im, ((i % cols) * W, H * (1 + i // cols)))
    out.save(saida, quality=90)
    print(f"prova: {saida}")
    print("Olhe agora. Reprove o trecho que tiver: personagem sem contorno preto, "
          "pele ou objeto com sombreado macio de render, volume de massinha ou "
          "plástico, fogo/fumaça/neve com cara de simulação 3D, textura realista "
          "de pele. Corte esse trecho na montagem ou gere o plano de novo.")


def _opt(args, nome, padrao):
    if nome in args:
        i = args.index(nome)
        v = args[i + 1]
        del args[i:i + 2]
        return v
    return padrao


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "folha":
        b = _opt(a, "--borrar", None)
        folha(a[1], a[2], [float(x) for x in b.split(",")] if b else None)
    elif len(a) >= 4 and a[0] == "prova":
        p = float(_opt(a, "--passo", 0.5))
        prova(a[1], a[2], a[3:], p)
    else:
        print(__doc__)
