"""Narracao com edge-tts no ritmo da referencia.

Uso:
  python voz.py <pasta> "texto | separado | por frase" --inicios "0.05,0.95,2.6" [--voz pt-BR-AntonioNeural] [--rate +15%]

Cada trecho entre "|" e uma frase de legenda. Ela e falada e colocada no tempo de --inicios
(o instante em que a frase correspondente comeca na referencia).
Gera <pasta>/voz/voz.mp3, voz_sync.wav (48 kHz), words.json (tempo de cada palavra) e legendas.json.
Requer: pip install edge-tts ; ffmpeg.
"""
import argparse, asyncio, json, os, subprocess
import edge_tts


async def falar(texto, voz, rate, out):
    c = edge_tts.Communicate(texto, voz, rate=rate, boundary='WordBoundary')
    W = []
    with open(out, 'wb') as f:
        async for ch in c.stream():
            if ch['type'] == 'audio':
                f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                W.append([ch['offset'] / 1e7, (ch['offset'] + ch['duration']) / 1e7, ch['text']])
    return W


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pasta'); ap.add_argument('texto')
    ap.add_argument('--inicios', required=True)
    ap.add_argument('--voz', default='pt-BR-AntonioNeural'); ap.add_argument('--rate', default='+15%')
    ap.add_argument('--dur', type=float, default=10.0)
    a = ap.parse_args()
    frases = [f.strip() for f in a.texto.split('|') if f.strip()]
    alvo = [float(x) for x in a.inicios.split(',')]
    assert len(frases) == len(alvo), f'{len(frases)} frases e {len(alvo)} inicios'
    d = os.path.join(a.pasta, 'voz'); os.makedirs(d, exist_ok=True)
    mp3 = os.path.join(d, 'voz.mp3')
    W = asyncio.run(falar(' '.join(frases), a.voz, a.rate, mp3))

    # onde cada frase comeca no audio gerado: conta as palavras de cada frase
    n_pal = [len(f.split()) for f in frases]
    ini_src, k = [], 0
    for n in n_pal:
        ini_src.append(max(0.0, W[min(k, len(W) - 1)][0] - 0.06)); k += n
    dur_mp3 = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp3],
                                   capture_output=True, text=True).stdout)
    fim_src = ini_src[1:] + [dur_mp3]

    fc = []
    for i, (s0, s1, t) in enumerate(zip(ini_src, fim_src, alvo)):
        ms = int(t * 1000)
        fc.append(f'[0:a]atrim={s0:.3f}:{s1:.3f},asetpts=PTS-STARTPTS,adelay={ms}|{ms}[c{i}]')
    fc.append(''.join(f'[c{i}]' for i in range(len(frases))) +
              f'amix=inputs={len(frases)}:normalize=0,apad,atrim=0:{a.dur + 0.3}[o]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-filter_complex', ';'.join(fc), '-map', '[o]',
                    '-ar', '48000', os.path.join(d, 'voz_sync.wav')], check=True)

    out, k = [], 0
    for i, n in enumerate(n_pal):
        off = alvo[i] - ini_src[i]
        for w in W[k:k + n]:
            out.append([round(w[0] + off, 3), round(w[1] + off, 3), w[2]])
        k += n
    json.dump(out, open(os.path.join(d, 'words.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump([[t, f] for t, f in zip(alvo, frases)], open(os.path.join(d, 'legendas.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=0)
    print('voz_sync.wav pronto;', len(frases), 'frases; ultima palavra termina em', out[-1][1] if out else '?', 's')


if __name__ == '__main__':
    main()
