"""Analisa um video de referencia quadro a quadro.

Uso:
  python analisar.py <link_ou_arquivo> <pasta_trabalho> [--dur 10] [--fps 24] [--limiar 3.0]
  python analisar.py <arquivo> <pasta> --so-folhas      (so folhas numeradas, para conferir takes)

Gera em <pasta>:
  ref/ref.mp4            video baixado (ou copiado)
  quadros/0001.jpg ...   todos os quadros (270x480) no intervalo pedido
  folhas/folha_001.jpg   24 quadros por folha, com numero e tempo
  key/                   quadro inicial e final de cada plano em resolucao cheia
  analise.json           duracao, fps, cortes detectados, planos e diferenca quadro a quadro
  plano.json             esqueleto do plano para preencher (so se ainda nao existir)
Requer: ffmpeg, Pillow, numpy (e yt-dlp para links).
"""
import argparse, json, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw


def sh(*a):
    subprocess.run(a, check=True)


def obter_video(src, pasta):
    os.makedirs(os.path.join(pasta, 'ref'), exist_ok=True)
    dst = os.path.join(pasta, 'ref', 'ref.mp4')
    if os.path.exists(dst):
        return dst
    if src.startswith('http'):
        sh('yt-dlp', '-f', 'bv*[height<=1920]+ba/b', '--merge-output-format', 'mp4', '-o', dst, src)
    else:
        shutil.copy(src, dst)
    return dst


def info(video):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                          'stream=width,height,r_frame_rate:format=duration', '-of', 'json', video],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out); s = j['streams'][0]; n, d = s['r_frame_rate'].split('/')
    return dict(w=s['width'], h=s['height'], fps=float(n) / float(d), dur=float(j['format']['duration']))


def folhas(dir_q, dir_out, fps, por=24, cols=8):
    os.makedirs(dir_out, exist_ok=True)
    fs = sorted(f for f in os.listdir(dir_q) if f.endswith('.jpg'))
    for k in range(0, len(fs), por):
        grupo = fs[k:k + por]
        w, h = Image.open(os.path.join(dir_q, grupo[0])).size
        rows = (len(grupo) + cols - 1) // cols
        S = Image.new('RGB', (cols * w, rows * h)); D = ImageDraw.Draw(S)
        for j, f in enumerate(grupo):
            i = int(f[:-4]); x, y = (j % cols) * w, (j // cols) * h
            S.paste(Image.open(os.path.join(dir_q, f)), (x, y))
            D.rectangle([x, y, x + 100, y + 22], fill='black')
            D.text((x + 4, y + 4), f'{i}  {(i - 1) / fps:.2f}s', fill='yellow')
        S.save(os.path.join(dir_out, f'folha_{k // por + 1:03d}.jpg'), quality=88)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('pasta')
    ap.add_argument('--dur', type=float, default=10.0)
    ap.add_argument('--inicio', type=float, default=0.0)
    ap.add_argument('--fps', type=float, default=24.0)
    ap.add_argument('--limiar', type=float, default=3.0, help='corte = diferenca > limiar x mediana')
    ap.add_argument('--so-folhas', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.pasta, exist_ok=True)

    if a.so_folhas:
        q = os.path.join(a.pasta, 'quadros'); os.makedirs(q, exist_ok=True)
        sh('ffmpeg', '-v', 'error', '-y', '-i', a.src, '-vf', f'fps={a.fps},scale=270:480', '-q:v', '3', os.path.join(q, '%04d.jpg'))
        folhas(q, os.path.join(a.pasta, 'folhas'), a.fps)
        print('folhas em', os.path.join(a.pasta, 'folhas')); return

    video = obter_video(a.src, a.pasta)
    inf = info(video)
    q = os.path.join(a.pasta, 'quadros'); os.makedirs(q, exist_ok=True)
    sh('ffmpeg', '-v', 'error', '-y', '-ss', str(a.inicio), '-t', str(a.dur + 0.05), '-i', video,
       '-vf', f'fps={a.fps},scale=270:480', '-q:v', '3', os.path.join(q, '%04d.jpg'))
    folhas(q, os.path.join(a.pasta, 'folhas'), a.fps)

    # corte = muda a distribuicao de cor (histograma) E a estrutura (correlacao) ao mesmo tempo.
    # Movimento de camera muda a estrutura mas quase nao muda o histograma, entao nao dispara.
    fs = sorted(f for f in os.listdir(q) if f.endswith('.jpg'))
    H, S = [], []
    for f in fs:
        im = Image.open(os.path.join(q, f)).convert('RGB')
        c = np.asarray(im.resize((90, 160))) // 32
        h = np.bincount((c[..., 0] * 64 + c[..., 1] * 8 + c[..., 2]).ravel(), minlength=512).astype(float)
        H.append(h / h.sum())
        g = np.asarray(im.convert('L').resize((32, 57)), float); g -= g.mean(); S.append(g / (np.linalg.norm(g) + 1e-6))
    dif = [0.0] + [float(0.5 * np.abs(H[i] - H[i - 1]).sum() * (1 - (S[i] * S[i - 1]).sum())) for i in range(1, len(fs))]
    med = float(np.median(dif[1:])) or 1e-4
    picos = [i for i in range(2, len(dif)) if dif[i] > a.limiar * 8 / 3 * med and dif[i] > 0.04 and
             dif[i] >= max(dif[max(0, i - 3):i + 4])]
    # agrupa picos proximos (chicote e zoom de transicao geram varios) e fica com o maior
    limpo = []
    for c in picos:
        if limpo and c - limpo[-1] <= 6:
            if dif[c] > dif[limpo[-1]]: limpo[-1] = c
        else:
            limpo.append(c)
    bordas = [0] + limpo + [len(fs)]

    kd = os.path.join(a.pasta, 'key'); os.makedirs(kd, exist_ok=True)
    planos = []
    for n, (i0, i1) in enumerate(zip(bordas, bordas[1:])):
        t0, t1 = i0 / a.fps, i1 / a.fps
        pid = f'P{n + 1}'
        for nome, t in (('ini', t0 + 0.02), ('fim', max(t0, t1 - 1.5 / a.fps))):
            sh('ffmpeg', '-v', 'error', '-y', '-ss', str(a.inicio + t), '-i', video, '-frames:v', '1', '-q:v', '2',
               os.path.join(kd, f'{pid}_{nome}.jpg'))
        planos.append(dict(id=pid, inicio=round(t0, 3), fim=round(t1, 3),
                           quadro_ini=f'key/{pid}_ini.jpg', quadro_fim=f'key/{pid}_fim.jpg',
                           diferenca_no_corte=round(dif[i0], 1) if i0 else 0))

    analise = dict(video='ref/ref.mp4', origem=a.src, info=inf, inicio=a.inicio, dur=a.dur, fps=a.fps,
                   cortes_s=[round(c / a.fps, 3) for c in limpo], planos=planos,
                   diferenca=[round(d, 1) for d in dif],
                   aviso='Confira os cortes nas folhas: chicote e fusao podem enganar o detector.')
    json.dump(analise, open(os.path.join(a.pasta, 'analise.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    pj = os.path.join(a.pasta, 'plano.json')
    if not os.path.exists(pj):
        esq = dict(ref='ref/ref.mp4', ref_inicio=a.inicio, dur=a.dur, fps=24, w=1080, h=1920,
                   estilo='DESCREVA O ESTILO OLHANDO A FOLHA DE ESTILO (so o que se ve; ex.: 2D chapado, contorno de nanquim grosso, pele rosa, cenario pintado com profundidade e luz quente). Nunca escreva 3D. Ver referencia/estilo.md',
                   planos=[dict(id=p['id'], inicio=p['inicio'], fim=p['fim'], entrada='corte',
                                quadro_ini=p['quadro_ini'], quadro_fim=p['quadro_fim'],
                                acao='', camera='', prompt_imagem_ini='', prompt_imagem_fim='', prompt_video='',
                                notas='', take=f"takes/{p['id']}.mp4",
                                tempo=[[p['inicio'], 0.0], [p['fim'], round(p['fim'] - p['inicio'], 3)]])
                           for p in planos],
                   legendas=[], legenda_estilo=dict(fonte='', tamanho=74, cor=[255, 214, 64], contorno=[52, 30, 10], y=0.775),
                   audio=dict(voz='voz/voz_sync.wav', trilha='', trilha_volume=0.12, whoosh='', whoosh_tempos=[]))
        json.dump(esq, open(pj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    print(f"video {inf['w']}x{inf['h']} {inf['fps']:.3f} fps, {inf['dur']:.1f} s")
    print('cortes detectados (s):', analise['cortes_s'])
    for p in planos:
        print(f"  {p['id']}: {p['inicio']:.2f} - {p['fim']:.2f} s")
    print('folhas:', os.path.join(a.pasta, 'folhas'), '| plano:', pj)


if __name__ == '__main__':
    main()
