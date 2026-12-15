"""Motion reel: comandos da skill.

  python motor/motion.py checar
  python motor/motion.py modelos
  python motor/motion.py quadros CENA [--dados dados.json] [--tempos 0.5,2,4] [--pasta quadros]
  python motor/motion.py cena CENA [--dados dados.json] [--saida cena.mp4] [--alfa] [--rascunho]
  python motor/motion.py video roteiro.json [--saida video.mp4] [--rascunho]
  python motor/motion.py sons

CENA é o nome de um modelo (abertura, celular, numeros, passos, chamada)
ou o caminho de um arquivo .html escrito para o vídeo.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import render as R  # noqa: E402

TRANSICOES = {
    "corte": None,
    "fade": "fade",
    "deslizar": "slideup",
    "empurrar": "smoothleft",
    "zoom": "zoomin",
    "circulo": "circleopen",
}


def cmd_checar(_):
    ok = True
    for prog in ("ffmpeg", "ffprobe"):
        achou = shutil.which(prog)
        print(f"{'OK ' if achou else 'FALTA'} {prog}")
        ok &= bool(achou)
    try:
        import playwright  # noqa: F401
        print("OK  playwright")
    except ImportError:
        print("FALTA playwright  (rode o instalador da skill)")
        ok = False
    chrome = R.achar_chrome()
    print(f"{'OK ' if chrome else 'AVISO'} navegador: {chrome or 'Chrome não achado; será usado o Chromium do Playwright'}")
    sys.exit(0 if ok else 1)


def cmd_modelos(_):
    for nome in R.listar_modelos():
        html = (R.MODELOS / f"{nome}.html").read_text(encoding="utf-8")
        m = re.search(r"/\* Dados:(.*?)\*/", html, re.S)
        campos = " ".join(m.group(1).split()) if m else ""
        print(f"{nome}\n    {campos}\n")


def cmd_quadros(a):
    tempos = [float(x) for x in a.tempos.split(",")] if a.tempos else ()
    for arq in R.quadros(a.cena, a.dados, tempos, a.pasta):
        print(arq)


def cmd_cena(a):
    saida = a.saida or (Path(a.cena).stem + (".mov" if a.alfa else ".mp4"))
    arq, dur, sons = R.renderizar_cena(a.cena, a.dados, saida, alfa=a.alfa, rascunho=a.rascunho)
    print(f"Pronto: {arq} ({dur:.1f} s, {len(sons)} sons)")


def _duracao(arq):
    return float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arq)],
        capture_output=True, text=True, check=True).stdout.strip())


def cmd_video(a):
    roteiro_arq = Path(a.roteiro).expanduser().resolve()
    roteiro = json.loads(roteiro_arq.read_text(encoding="utf-8"))
    base = roteiro_arq.parent
    cenas = roteiro["cenas"]
    estilo = roteiro.get("estilo") or {}
    padrao_trans = roteiro.get("transicao", "fade")
    dur_trans = float(roteiro.get("duracao_transicao", 0.35))
    saida = Path(a.saida or roteiro.get("saida") or roteiro_arq.with_suffix(".mp4")).expanduser()
    if not saida.is_absolute():
        saida = base / saida

    temp = Path(tempfile.mkdtemp(prefix="motion-"))
    partes, duracoes = [], []
    for i, c in enumerate(cenas, 1):
        nome = c.get("modelo") or c.get("html")
        if c.get("html") and not Path(c["html"]).is_absolute():
            nome = str(base / c["html"])
        dados = dict(c.get("dados") or {})
        dados["estilo"] = {**estilo, **(dados.get("estilo") or {})}
        if c.get("duracao"):
            dados["duracao"] = c["duracao"]
        print(f"[{i}/{len(cenas)}] {Path(str(nome)).stem}")
        arq, dur, _ = R.renderizar_cena(nome, dados, temp / f"cena-{i:02d}.mp4", rascunho=a.rascunho)
        partes.append(arq)
        duracoes.append(_duracao(arq))

    entradas, filtros = [], []
    for p in partes:
        entradas += ["-i", str(p)]
    v_atual, a_atual, acumulado = "0:v", "0:a", duracoes[0]
    for i in range(1, len(partes)):
        tipo = TRANSICOES.get(cenas[i].get("transicao", padrao_trans), "fade")
        d = dur_trans if tipo else 0.04
        tipo = tipo or "fade"
        offset = acumulado - d
        filtros.append(f"[{v_atual}][{i}:v]xfade=transition={tipo}:duration={d}:offset={offset:.3f}[v{i}]")
        filtros.append(f"[{a_atual}][{i}:a]acrossfade=d={d}[a{i}]")
        v_atual, a_atual = f"v{i}", f"a{i}"
        acumulado += duracoes[i] - d
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + entradas
    if filtros:
        cmd += ["-filter_complex", ";".join(filtros), "-map", f"[{v_atual}]", "-map", f"[{a_atual}]"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(saida)]
    subprocess.run(cmd, check=True)
    if roteiro.get("volume_padrao", True):
        R.padronizar_volume(saida)
    shutil.rmtree(temp, ignore_errors=True)
    print(f"\nPronto: {saida} ({acumulado:.1f} s, {len(partes)} cenas)")


def cmd_sons(_):
    from sons import garantir
    for nome, (arq, uso) in garantir().items():
        print(f"  {nome:<12} {uso}")


def main():
    ap = argparse.ArgumentParser(description="Motion reel")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("checar").set_defaults(f=cmd_checar)
    sub.add_parser("modelos").set_defaults(f=cmd_modelos)
    sub.add_parser("sons").set_defaults(f=cmd_sons)
    s = sub.add_parser("quadros")
    s.add_argument("cena")
    s.add_argument("--dados")
    s.add_argument("--tempos")
    s.add_argument("--pasta", default="quadros")
    s.set_defaults(f=cmd_quadros)
    s = sub.add_parser("cena")
    s.add_argument("cena")
    s.add_argument("--dados")
    s.add_argument("--saida")
    s.add_argument("--alfa", action="store_true")
    s.add_argument("--rascunho", action="store_true")
    s.set_defaults(f=cmd_cena)
    s = sub.add_parser("video")
    s.add_argument("roteiro")
    s.add_argument("--saida")
    s.add_argument("--rascunho", action="store_true")
    s.set_defaults(f=cmd_video)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
