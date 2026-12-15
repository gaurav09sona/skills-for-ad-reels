"""Monta o video final a partir dos takes, no tempo da referencia, e gera a comparacao lado a lado.

Uso:  python montar.py <pasta>/plano.json [--sem-comparacao]

plano.json (caminhos relativos a pasta do plano):
  dur, fps, w, h, ref, ref_inicio
  planos[]: id, inicio, fim, entrada ("corte" | "chicote" | "rosto"), take, tempo
     tempo = [[tempo_no_final, tempo_no_take], ...]  (linear entre as chaves; pode pular trechos
             criando dois planos seguidos com o mesmo take)
     zoom_centro (opcional, 0-1 vertical) para a entrada "rosto"
  legendas: [[inicio, "texto"], ...]  (ou deixe vazio e tenha voz/legendas.json)
  legenda_estilo: fonte (caminho .ttf), tamanho, cor [r,g,b], contorno [r,g,b], y (0-1)
  audio: voz, trilha, trilha_volume, whoosh, whoosh_tempos [s,...]
Saidas: final.mp4, comparacao.mp4, comparacao_folha.jpg (na pasta do plano).
Regra: ao acelerar, NUNCA misturar quadros (fantasma). Sempre o quadro mais proximo.
"""
import argparse, glob, json, os, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ap = argparse.ArgumentParser(); ap.add_argument('plano'); ap.add_argument('--sem-comparacao', action='store_true')
A = ap.parse_args()
P = json.load(open(A.plano, encoding='utf-8')); B = os.path.dirname(os.path.abspath(A.plano))
W, H, FPS, DUR = P.get('w', 1080), P.get('h', 1920), P.get('fps', 24), float(P['dur'])
TR = 0.17  # duracao do chicote / metade da entrada no rosto
R = lambda p: p if os.path.isabs(p) else os.path.join(B, p)

# extrai os quadros de cada take uma vez
TK = {}
for pl in P['planos']:
    tk = pl['take']
    if tk in TK: continue
    d = os.path.join(B, 'tmp_takes', os.path.splitext(os.path.basename(tk))[0]); os.makedirs(d, exist_ok=True)
    if not os.listdir(d):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', R(tk), '-vf',
                        f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}',
                        '-q:v', '2', os.path.join(d, '%05d.jpg')], check=True)
    TK[tk] = (d, len(os.listdir(d)))

cache = {}
def quadro(tk, ts):
    d, n = TK[tk]; i = min(n, max(1, int(round(ts * FPS)) + 1))
    if (tk, i) not in cache:
        if len(cache) > 40: cache.clear()
        cache[(tk, i)] = np.asarray(Image.open(f'{d}/{i:05d}.jpg').convert('RGB'), np.float32)
    return cache[(tk, i)]

def no_take(pl, t):
    k = pl['tempo']; t = min(max(t, k[0][0]), k[-1][0])
    for (a, sa), (b, sb) in zip(k, k[1:]):
        if a <= t <= b: return sa + (t - a) / max(1e-6, b - a) * (sb - sa)
    return k[-1][1]

def plano_em(t):
    for i, pl in enumerate(P['planos']):
        if pl['inicio'] <= t < pl['fim']: return i
    return len(P['planos']) - 1

img_de = lambda i, t: quadro(P['planos'][i]['take'], no_take(P['planos'][i], t))
u8 = lambda a: Image.fromarray(a.clip(0, 255).astype(np.uint8))

def borrao_x(a, px):
    px = int(abs(px))
    if px < 2: return a
    c = np.cumsum(np.pad(a, ((0, 0), (px, px), (0, 0)), mode='edge'), axis=1)
    return ((c[:, 2 * px:] - c[:, :-2 * px]) / (2 * px))[:, :a.shape[1]]

def zoom(a, z, cy):
    w, h = W / z, H / z; y0 = min(max(0, H * cy - h / 2), H - h)
    return np.asarray(u8(a).crop((int(W / 2 - w / 2), int(y0), int(W / 2 + w / 2), int(y0 + h))).resize((W, H), Image.LANCZOS), np.float32)

def desfoque(a, r):
    return a if r < .5 else np.asarray(u8(a).filter(ImageFilter.GaussianBlur(r)), np.float32)

# legenda
LE = P.get('legenda_estilo', {})
fonte = LE.get('fonte') or ''
cands = [fonte, os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\Windows\Fonts\Poppins-ExtraBold.ttf'),
         r'C:\Windows\Fonts\Poppins-ExtraBold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
         r'C:\Windows\Fonts\arialbd.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf']
FONTE = ImageFont.truetype(next(c for c in cands if c and os.path.exists(c)), int(LE.get('tamanho', 74)))
LEG = P.get('legendas') or (json.load(open(R('voz/legendas.json'), encoding='utf-8')) if os.path.exists(R('voz/legendas.json')) else [])
cor, cont, ly = tuple(LE.get('cor', [255, 214, 64])), tuple(LE.get('contorno', [52, 30, 10])), LE.get('y', 0.775)

def legenda(a, t):
    cur = [x for x in LEG if x[0] <= t]
    if not cur: return a
    t0, txt = cur[-1]; al = int(255 * min(1, (t - t0) / 0.12))
    im = u8(a).convert('RGBA'); L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    linhas, cur_l = [], ''
    for w in txt.split():  # quebra se passar de 88% da largura
        tst = (cur_l + ' ' + w).strip()
        if d.textlength(tst, font=FONTE) > W * .88 and cur_l: linhas.append(cur_l); cur_l = w
        else: cur_l = tst
    linhas.append(cur_l)
    y = H * ly
    for ln in linhas:
        x = (W - d.textlength(ln, font=FONTE)) / 2
        d.text((x + 5, y + 7), ln, font=FONTE, fill=cont + (int(al * .65),))
        d.text((x, y), ln, font=FONTE, fill=cor + (al,), stroke_width=7, stroke_fill=cont + (al,))
        y += FONTE.size * 1.15
    return np.asarray(Image.alpha_composite(im, L).convert('RGB'), np.float32)

OUT = os.path.join(B, 'tmp_final'); shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
N = int(round(DUR * FPS))
for f in range(N):
    t = f / FPS; i = plano_em(t); pl = P['planos'][i]
    ent = pl.get('entrada', 'corte')
    prox = P['planos'][i + 1] if i + 1 < len(P['planos']) else None
    # chicote: ultimos TR/2 do plano anterior saem para a esquerda, primeiros TR/2 do novo entram da direita
    if ent == 'chicote' and i > 0 and t < pl['inicio'] + TR / 2:
        u = (t - pl['inicio']) / (TR / 2); a = img_de(i, t); dx = (1 - u) ** 2 * W * .6
        a = borrao_x(np.roll(a, int(dx), 1), 40 + 220 * (1 - u))
    elif prox is not None and prox.get('entrada') == 'chicote' and t >= pl['fim'] - TR / 2:
        u = (t - (pl['fim'] - TR / 2)) / (TR / 2); a = img_de(i, t); dx = -u ** 2 * W * .6
        a = borrao_x(np.roll(a, int(dx), 1), 40 + 220 * u)
    # rosto: avanca e desfoca o fim do plano anterior, funde com o novo que vem de um zoom
    elif prox is not None and prox.get('entrada') == 'rosto' and t >= pl['fim'] - TR:
        v = (t - (pl['fim'] - TR)) / TR; cy = prox.get('zoom_centro', 0.40)
        a = desfoque(zoom(img_de(i, t), 1 + 2.2 * v * v, cy), 14 * v * v)
    elif ent == 'rosto' and i > 0 and t < pl['inicio'] + TR * .6:
        v = (t - pl['inicio']) / (TR * .6); cy = pl.get('zoom_centro', 0.40); ant = P['planos'][i - 1]
        a0 = desfoque(zoom(img_de(i - 1, ant['fim'] - .01), 3.2, cy), 14)
        a1 = desfoque(zoom(img_de(i, t), 1.35 - .35 * v, cy), 10 * (1 - v))
        a = a0 * (1 - v) + a1 * v
    else:
        a = img_de(i, t)
    u8(legenda(a, t)).save(f'{OUT}/{f + 1:05d}.jpg', quality=93)
    if f % 48 == 0: print(f'quadro {f}/{N}', flush=True)

# audio
AU = P.get('audio', {}); ins = ['-framerate', str(FPS), '-i', f'{OUT}/%05d.jpg']; fil, mix = [], []
n_in = [1]
def add(p):
    ins.extend(['-i', R(p)]); n_in[0] += 1; return n_in[0] - 1
if AU.get('voz') and os.path.exists(R(AU['voz'])):
    k = add(AU['voz']); mix.append(f'[{k}:a]')
if AU.get('trilha') and os.path.exists(R(AU['trilha'])):
    k = add(AU['trilha']); fil.append(f'[{k}:a]atrim=0:{DUR},volume={AU.get("trilha_volume", .12)},afade=t=out:st={DUR - .6:.2f}:d=0.6[tr]'); mix.append('[tr]')
wt = AU.get('whoosh_tempos') or [pl['inicio'] - .08 for pl in P['planos'][1:]]
if AU.get('whoosh') and os.path.exists(R(AU['whoosh'])) and wt:
    k = add(AU['whoosh']); fil.append(f'[{k}:a]asplit={len(wt)}' + ''.join(f'[w{j}]' for j in range(len(wt))))
    for j, s in enumerate(wt):
        ms = int(max(0, s) * 1000); fil.append(f'[w{j}]adelay={ms}|{ms},volume=0.55[x{j}]'); mix.append(f'[x{j}]')
final = os.path.join(B, 'final.mp4')
cmd = ['ffmpeg', '-v', 'error', '-y'] + ins
if mix:
    fil.append(''.join(mix) + f'amix=inputs={len(mix)}:normalize=0,apad,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5,aresample=48000[a]')
    cmd += ['-filter_complex', ';'.join(fil), '-map', '0:v', '-map', '[a]', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000']
cmd += ['-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-t', str(DUR), final]
subprocess.run(cmd, check=True); print('final:', final)

# comparacao lado a lado + folha
if not A.sem_comparacao and P.get('ref') and os.path.exists(R(P['ref'])):
    comp = os.path.join(B, 'comparacao.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(P.get('ref_inicio', 0)), '-t', str(DUR), '-i', R(P['ref']), '-i', final,
                    '-filter_complex', f'[0:v]fps={FPS},scale=540:960,setsar=1[a];[1:v]scale=540:960,setsar=1[b];[a][b]hstack[o]',
                    '-map', '[o]', '-map', '1:a?', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', comp], check=True)
    cf = os.path.join(B, 'tmp_comp'); shutil.rmtree(cf, ignore_errors=True); os.makedirs(cf)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', comp, '-vf', 'fps=2,scale=432:384', '-q:v', '3', f'{cf}/%03d.jpg'], check=True)
    fs = sorted(glob.glob(f'{cf}/*.jpg')); cols = 5; w, h = 432, 384; rows = (len(fs) + cols - 1) // cols
    S = Image.new('RGB', (cols * w, rows * h)); D = ImageDraw.Draw(S)
    for j, p in enumerate(fs):
        x, y = (j % cols) * w, (j // cols) * h; S.paste(Image.open(p), (x, y))
        D.rectangle([x, y, x + 150, y + 20], fill='black'); D.text((x + 4, y + 4), f'{j * .5:.1f}s  ref | nosso', fill='yellow')
    S.save(os.path.join(B, 'comparacao_folha.jpg'), quality=88)
    print('comparacao:', comp)
for d in ('tmp_final', 'tmp_comp'):
    shutil.rmtree(os.path.join(B, d), ignore_errors=True)
