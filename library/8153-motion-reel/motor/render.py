"""Render quadro a quadro de uma cena HTML.

A cena é aberta no navegador (Chrome do sistema ou o Chromium do Playwright),
o tempo avança quadro a quadro com CENA.quadro(t) e cada quadro vira imagem.
O ffmpeg junta as imagens, mistura os sons da cena e entrega o vídeo.
"""
import json
import os
import platform
import shutil
import subprocess
import tempfile
from pathlib import Path

MOTOR = Path(__file__).resolve().parent
SKILL = MOTOR.parent
MODELOS = SKILL / "modelos"
FPS = 30

CHROMES = {
    "Darwin": ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
               "/Applications/Chromium.app/Contents/MacOS/Chromium"],
    "Windows": ["C:/Program Files/Google/Chrome/Application/chrome.exe",
                "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
                os.path.expandvars("%LOCALAPPDATA%/Google/Chrome/Application/chrome.exe")],
    "Linux": ["/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"],
}


def achar_chrome():
    if os.environ.get("CHROME") and Path(os.environ["CHROME"]).exists():
        return os.environ["CHROME"]
    for c in CHROMES.get(platform.system(), []):
        if Path(c).exists():
            return c
    return None


def achar_cena(nome):
    p = Path(nome).expanduser()
    if p.is_file():
        return p.resolve()
    m = MODELOS / f"{nome}.html"
    if m.is_file():
        return m
    raise SystemExit(f"Cena não encontrada: {nome}. Modelos: {', '.join(listar_modelos())}")


def listar_modelos():
    return sorted(p.stem for p in MODELOS.glob("*.html"))


def estilo_padrao():
    arq = SKILL / "estilo-padrao.json"
    if arq.exists():
        return {k: v for k, v in json.loads(arq.read_text(encoding="utf-8")).items() if not k.startswith("_")}
    return {}


def carregar_dados(dados):
    if dados is None:
        dados = {}
    elif isinstance(dados, (str, Path)):
        dados = json.loads(Path(dados).expanduser().read_text(encoding="utf-8"))
    dados = dict(dados)
    dados["estilo"] = {**estilo_padrao(), **(dados.get("estilo") or {})}
    return dados


class Palco:
    """Navegador aberto com uma cena pronta para receber o tempo."""

    def __init__(self, cena, dados, alfa=False, escala=1.0):
        from playwright.sync_api import sync_playwright

        self.alfa = alfa
        self._pw = sync_playwright().start()
        chrome = achar_chrome()
        opcoes = {"args": ["--force-color-profile=srgb", "--hide-scrollbars"]}
        if chrome:
            opcoes["executable_path"] = chrome
        try:
            self._nav = self._pw.chromium.launch(**opcoes)
        except Exception as erro:
            self._pw.stop()
            raise SystemExit(
                "Não consegui abrir o navegador. Instale o Google Chrome ou rode:\n"
                "  python -m playwright install chromium\n"
                f"Detalhe: {erro}"
            )
        self.pagina = self._nav.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=escala)
        estilo_url = (MOTOR / "estilo.css").as_uri()
        self.pagina.add_init_script(
            f"window.DADOS = {json.dumps(dados, ensure_ascii=False)};\n"
            + (MOTOR / "runtime.js").read_text(encoding="utf-8")
            + f"""
document.addEventListener('DOMContentLoaded', () => {{
  const l = document.createElement('link');
  l.rel = 'stylesheet'; l.href = {json.dumps(estilo_url)};
  document.head.prepend(l);
  {"document.documentElement.style.background='transparent'; document.body.style.background='transparent';"
   " const p=document.querySelector('.palco'); if (p) p.classList.add('transparente');" if alfa else ""}
}});"""
        )
        self.pagina.goto(Path(cena).resolve().as_uri() + "?render=1")
        try:
            self.pagina.wait_for_function("window.__CENA_PRONTA__ === true", timeout=45000)
        except Exception:
            self.fechar()
            raise SystemExit("A cena não ficou pronta. Ela define window.CENA com duracao e quadro(t)?")
        self.duracao = float(self.pagina.evaluate("window.CENA.duracao"))

    def quadro(self, t, formato="jpeg"):
        self.pagina.evaluate(f"window.CENA.quadro({t:.5f})")
        if formato == "png":
            return self.pagina.screenshot(type="png", omit_background=self.alfa)
        return self.pagina.screenshot(type="jpeg", quality=92)

    def sons(self):
        return self.pagina.evaluate("window.M.sons")

    def fechar(self):
        try:
            self._nav.close()
        finally:
            self._pw.stop()


def _arquivo_de_som(nome):
    p = Path(str(nome)).expanduser()
    if p.is_file():
        return p
    from sons import garantir
    biblioteca = garantir()
    if nome in biblioteca:
        return biblioteca[nome][0]
    print(f"Aviso: som '{nome}' não existe; ignorado. Sons: {', '.join(biblioteca)}")
    return None


def renderizar_cena(cena, dados=None, saida="cena.mp4", alfa=False, rascunho=False, duracao=None):
    """Gera o vídeo da cena. alfa=True gera .mov com fundo transparente (para sobrepor)."""
    dados = carregar_dados(dados)
    palco = Palco(achar_cena(cena), dados, alfa=alfa, escala=0.5 if rascunho else 1.0)
    dur = float(duracao or palco.duracao)
    n = max(1, round(dur * FPS))
    saida = Path(saida).expanduser().resolve()
    saida.parent.mkdir(parents=True, exist_ok=True)
    temp_video = saida.with_suffix(".sem-som" + (".mov" if alfa else ".mp4"))

    formato = "png" if alfa else "jpeg"
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
           "-c:v", "png" if alfa else "mjpeg", "-i", "-"]
    if alfa:
        cmd += ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le"]
    else:
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                "-vf", "scale=1080:1920:flags=lanczos" if rascunho else "null"]
    cmd += [str(temp_video)]
    ffmpeg = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for i in range(n):
            ffmpeg.stdin.write(palco.quadro(i / FPS, formato))
            if i % FPS == 0:
                print(f"\r  {i / FPS:4.1f} s de {dur:.1f} s", end="", flush=True)
        sons = palco.sons()
    finally:
        palco.fechar()
        ffmpeg.stdin.close()
        ffmpeg.wait()
    print(f"\r  {dur:.1f} s de {dur:.1f} s")
    if ffmpeg.returncode != 0:
        raise SystemExit("O ffmpeg falhou ao montar o vídeo.")

    _misturar_sons(temp_video, sons, dur, saida, alfa)
    return saida, dur, sons


def _misturar_sons(video, sons, dur, saida, alfa):
    entradas, filtros, rotulos = [], [], []
    for k, s in enumerate(sons):
        arq = _arquivo_de_som(s["som"])
        if not arq or s["t"] >= dur:
            continue
        entradas += ["-i", str(arq)]
        n = len(rotulos) + 1
        filtros.append(
            f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={float(s.get('volume', 0.6))},"
            f"adelay={int(s['t'] * 1000)}:all=1[s{n}]"
        )
        rotulos.append(f"[s{n}]")
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(video)] + entradas
    cmd += ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    silencio = len(rotulos) + 1
    mix = f"[{silencio}:a]" + "".join(rotulos)
    filtros.append(f"{mix}amix=inputs={len(rotulos) + 1}:duration=first:normalize=0[a]")
    cmd += ["-filter_complex", ";".join(filtros), "-map", "0:v", "-map", "[a]", "-c:v", "copy"]
    cmd += ["-c:a", "pcm_s16le"] if alfa else ["-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
    cmd += ["-t", f"{dur:.3f}", str(saida)]
    subprocess.run(cmd, check=True)
    Path(video).unlink(missing_ok=True)


def quadros(cena, dados=None, tempos=(), pasta="quadros"):
    """Salva PNGs da cena em tempos escolhidos, para conferir antes do render."""
    dados = carregar_dados(dados)
    palco = Palco(achar_cena(cena), dados)
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    tempos = tempos or [round(palco.duracao * f, 2) for f in (0.15, 0.4, 0.7, 0.98)]
    saidas = []
    try:
        for t in tempos:
            arq = pasta / f"{Path(str(cena)).stem}-{t:05.2f}.png"
            arq.write_bytes(palco.quadro(t, "png"))
            saidas.append(arq)
    finally:
        palco.fechar()
    return saidas


def padronizar_volume(arquivo, alvo=-14.0, pico=-1.0):
    medida = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(arquivo), "-af",
         f"loudnorm=I={alvo}:TP={pico}:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    ).stderr
    try:
        m = json.loads(medida[medida.rindex("{"):medida.rindex("}") + 1])
        if float(m["input_i"]) < -60:
            return
    except (ValueError, KeyError):
        return
    filtro = (
        f"loudnorm=I={alvo}:TP={pico}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    )
    temp = Path(arquivo).with_suffix(".volume.mp4")
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(arquivo), "-c:v", "copy",
                    "-af", filtro + ",aresample=48000", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(temp)], check=True)
    temp.replace(arquivo)
