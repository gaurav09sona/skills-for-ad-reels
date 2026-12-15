"""Modo B: gera o pacote de prompts para a pessoa criar o video em qualquer ferramenta.

Uso:  python pacote.py <pasta>/plano.json [--ferramenta flow|kling|higgsfield|runway|hailuo|grok|sora|gemini|outra]

Saidas em <pasta>/pacote/:
  index.html   pagina local (abre no navegador): quadros da referencia, prompts com botao copiar,
               configuracoes e passo a passo da ferramenta, tempo de cada plano na edicao
  PROMPTS.md   o mesmo em texto (para colar em qualquer IA ou imprimir)
  img/         quadros da referencia usados como entrada
"""
import argparse, html, json, os, shutil

FERR = {
 'flow': dict(nome='Google Flow (Nano Banana + Veo)', site='https://flow.google.com',
   imagem=['Crie um projeto novo. No seletor da caixa de prompt: Imagem, Nano Banana, 9:16, x1 (custa 0 créditos).',
           'Clique no "+" do topo > Enviar e suba os quadros da referência (pasta img/).',
           'Clique com o botão direito no quadro > "Incluir no comando", cole o prompt de imagem e gere.',
           'Baixe em 1K (botão direito > Fazer o download > 1K). Não use "2K Aprimorada".'],
   video=['No seletor: Vídeo > Frames > 9:16 > Veo 3.1 Lite (10 créditos por 8 s) ou Fast (20). Confira o custo antes de gerar.',
          'Clique em "Início" e escolha a imagem inicial do plano; clique em "Fim" e escolha a final.',
          'Cole o prompt de vídeo e gere. Baixe em 720p (tamanho original).',
          'Conta grátis: 50 créditos por dia (5 vídeos no Lite). Omni 1.2 Flash faz 10 s com vários planos (30 créditos em 720p).']),
 'kling': dict(nome='Kling AI', site='https://klingai.com',
   imagem=['Gere as imagens em outra ferramenta (Flow/Nano Banana, ChatGPT ou Gemini) com o prompt de imagem e o quadro da referência anexado.'],
   video=['Image to Video > modo "Start & End frames" (ou só Start frame se o plano não tiver final definido).',
          'Proporção 9:16, duração 5 ou 10 s, modo Professional para movimento de câmera mais estável.',
          'Cole o prompt de vídeo. Negative prompt: text, subtitles, watermark, morphing, extra limbs.']),
 'higgsfield': dict(nome='Higgsfield', site='https://higgsfield.ai',
   imagem=['Image > modelo Nano Banana ou Seedream, anexe o quadro da referência e cole o prompt de imagem.'],
   video=['Video > escolha Kling, Seedance ou Veo; envie a imagem inicial (e final, se o modelo aceitar).',
          'Use os presets de câmera só se combinarem com o movimento descrito; senão, descreva no prompt.',
          'Confira o custo em créditos antes de gerar.']),
 'runway': dict(nome='Runway', site='https://runwayml.com',
   imagem=['Gere as imagens com References/Frames (anexe o quadro da referência) e o prompt de imagem.'],
   video=['Gen-4 / Gen-4 Turbo > Image to Video, 9:16; use a imagem inicial como primeiro quadro (e a final como último, se disponível).',
          'Cole o prompt de vídeo; descreva a câmera primeiro, depois a ação.']),
 'hailuo': dict(nome='Hailuo (MiniMax)', site='https://hailuoai.video',
   imagem=['Gere as imagens em outra ferramenta com o prompt de imagem e o quadro anexado.'],
   video=['Image to Video, envie a imagem inicial (ou inicial + final), 9:16, 6 s.', 'Cole o prompt de vídeo.']),
 'grok': dict(nome='Grok Imagine', site='https://grok.com/imagine',
   imagem=['Anexe o quadro da referência e peça com o prompt de imagem.'],
   video=['Abra a imagem gerada > Make video / Animate; cole o prompt de vídeo (modo normal, não "spicy").']),
 'sora': dict(nome='ChatGPT / Sora', site='https://sora.chatgpt.com',
   imagem=['No ChatGPT, anexe o quadro da referência e cole o prompt de imagem (peça formato vertical 9:16).'],
   video=['No Sora: Upload da imagem inicial > 9:16 > cole o prompt de vídeo.']),
 'gemini': dict(nome='Gemini app (Nano Banana + Veo)', site='https://gemini.google.com',
   imagem=['Anexe o quadro da referência e cole o prompt de imagem.'],
   video=['Ferramentas > Vídeo (Veo): anexe a imagem inicial e cole o prompt de vídeo. Cota diária limitada.']),
 'outra': dict(nome='Qualquer ferramenta', site='',
   imagem=['Use o recurso de imagem com referência (image-to-image / edit) anexando o quadro e colando o prompt de imagem.'],
   video=['Use image-to-video com imagem inicial (e final, se houver); 9:16; cole o prompt de vídeo.']),
}

ap = argparse.ArgumentParser(); ap.add_argument('plano'); ap.add_argument('--ferramenta', default='flow')
A = ap.parse_args()
P = json.load(open(A.plano, encoding='utf-8')); B = os.path.dirname(os.path.abspath(A.plano))
F = FERR.get(A.ferramenta, FERR['outra'])
OUT = os.path.join(B, 'pacote'); IMG = os.path.join(OUT, 'img'); os.makedirs(IMG, exist_ok=True)
e = lambda s: html.escape(str(s or ''))

def copia(rel):
    if not rel: return ''
    src = rel if os.path.isabs(rel) else os.path.join(B, rel)
    if not os.path.exists(src): return ''
    dst = os.path.join(IMG, os.path.basename(src)); shutil.copy(src, dst)
    return 'img/' + os.path.basename(src)

leg = P.get('legendas') or []
FOLHA = copia(P.get('folha_estilo') or 'estilo/folha_estilo.jpg')
SEM3D = ('Not a 3D render, no CGI, no clay or plastic look, no realistic skin texture, '
         'no realistic fire or smoke simulation.')
SINAIS = ['personagem ou objeto sem contorno preto',
          'sombreado macio de render na pele, na mão, no pé ou na roupa',
          'volume de massinha, plástico ou boneco',
          'textura realista de pele',
          'fogo, fumaça ou neve com cara de simulação (chama realista, partículas)']
def falas(p):
    return ' / '.join(t for s, t in leg if p['inicio'] - .01 <= s < p['fim'])

md = [f"# Pacote de prompts: recriação plano a plano\n",
      f"Ferramenta: {F['nome']} {F['site']}\n",
      f"Duração: {P['dur']} s | Formato 9:16 | Estilo: {P.get('estilo', '')}\n",
      "## Como usar\n",
      "**Estilo: sempre o da referência, nunca 3D.** Anexe a folha de estilo ("
      + (FOLHA or 'estilo/folha_estilo.jpg') + ") em TODA geração, junto com o quadro do plano.",
      f"Termine todo prompt com: {SEM3D}\n",
      "1. Para cada plano, gere a imagem inicial e a final (prompt de imagem + quadro da referência + folha de estilo anexados).",
      "2. Anime cada plano com o prompt de vídeo, usando a imagem inicial e a final.",
      "3. Na edição, cada plano ocupa exatamente o intervalo indicado. Acelere ou corte o take para as ações caírem no mesmo tempo da referência.",
      "4. Legenda: uma frase por vez, no tempo indicado. Voz: frases no mesmo tempo.",
      "5. Antes de usar um take, reprove o trecho que tiver: " + '; '.join(SINAIS) + ". Gere de novo ou corte.\n",
      "### Imagem, passo a passo", *[f"- {x}" for x in F['imagem']],
      "\n### Vídeo, passo a passo", *[f"- {x}" for x in F['video']], ""]

cards = []
for p in P['planos']:
    if not p.get('prompt_video') or p['prompt_video'].startswith('(mesmo take'):
        continue
    qi, qf = copia(p.get('quadro_ini')), copia(p.get('quadro_fim'))
    dur = p['fim'] - p['inicio']
    md += [f"## {p['id']}  ({p['inicio']:.2f} s a {p['fim']:.2f} s, {dur:.2f} s, entrada: {p.get('entrada', 'corte')})",
           f"- Ação: {p.get('acao', '')}", f"- Câmera: {p.get('camera', '')}",
           f"- Fala nesse plano: {falas(p)}", f"- Quadro inicial da referência: {qi}", f"- Quadro final da referência: {qf}",
           "\n**Prompt de imagem (inicial):**", "```", p.get('prompt_imagem_ini', ''), "```",
           "**Prompt de imagem (final):**", "```", p.get('prompt_imagem_fim', ''), "```",
           "**Prompt de vídeo:**", "```", p.get('prompt_video', ''), "```",
           f"Observações: {p.get('notas', '')}\n"]
    blocos = ''.join(
        f'<div class="pr"><div class="lb">{t}<button onclick="cp(this)">Copiar</button></div><pre>{e(v)}</pre></div>'
        for t, v in (('Prompt de imagem: quadro inicial', p.get('prompt_imagem_ini')),
                     ('Prompt de imagem: quadro final', p.get('prompt_imagem_fim')),
                     ('Prompt de vídeo', p.get('prompt_video'))) if v)
    cards.append(f'''<section class="card"><header><h2>{e(p['id'])}</h2>
<span>{p['inicio']:.2f} s a {p['fim']:.2f} s &middot; {dur:.2f} s &middot; entrada: {e(p.get('entrada', 'corte'))}</span></header>
<div class="row"><figure>{f'<img src="{qi}">' if qi else ''}<figcaption>Referência: início</figcaption></figure>
<figure>{f'<img src="{qf}">' if qf else ''}<figcaption>Referência: fim</figcaption></figure>
<div class="info"><p><b>Ação</b> {e(p.get('acao'))}</p><p><b>Câmera</b> {e(p.get('camera'))}</p>
<p><b>Fala</b> {e(falas(p))}</p><p><b>Observações</b> {e(p.get('notas'))}</p></div></div>{blocos}</section>''')

legs = ''.join(f'<tr><td>{s:.2f} s</td><td>{e(t)}</td></tr>' for s, t in leg)
passos = lambda xs: ''.join(f'<li>{e(x)}</li>' for x in xs)
page = f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>Pacote de prompts</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>
:root{{--bg:#0b0d12;--card:#141821;--line:#232a36;--tx:#e8ecf3;--mu:#8c96a8;--ac:#3B82F6}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--tx);font:15px/1.55 system-ui,Segoe UI,Arial}}
main{{max-width:1100px;margin:0 auto;padding:32px 20px 80px}}h1{{font-size:26px;margin:0 0 6px}}.mu{{color:var(--mu)}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;margin:18px 0}}
header{{display:flex;gap:14px;align-items:baseline;flex-wrap:wrap}}header h2{{margin:0;font-size:20px;color:var(--ac)}}header span{{color:var(--mu)}}
.row{{display:flex;gap:14px;margin:14px 0;flex-wrap:wrap}}figure{{margin:0;width:150px}}figure img{{width:150px;border-radius:8px;display:block}}
figcaption{{font-size:12px;color:var(--mu);margin-top:4px}}.info{{flex:1;min-width:260px}}.info p{{margin:0 0 6px}}
.pr{{margin-top:10px}}.lb{{display:flex;justify-content:space-between;align-items:center;font-weight:600;margin-bottom:4px}}
pre{{white-space:pre-wrap;background:#0e1118;border:1px solid var(--line);border-radius:8px;padding:12px;margin:0;font:13px/1.5 Consolas,monospace}}
button{{background:var(--ac);color:#fff;border:0;border-radius:6px;padding:5px 12px;cursor:pointer;font-weight:600}}
table{{border-collapse:collapse;width:100%}}td{{border-bottom:1px solid var(--line);padding:6px 8px}}ol li{{margin:4px 0}}
</style></head><body><main>
<h1>Pacote de prompts</h1><p class="mu">{e(F['nome'])} {e(F['site'])} &middot; {P['dur']} s &middot; 9:16</p>
<section class="card"><h2 style="margin:0 0 8px">Estilo travado: sempre o da referência, nunca 3D</h2>
{f'<p><img src="{FOLHA}" style="max-width:100%;border-radius:10px"></p><p class="mu">Folha de estilo com os quadros da referência. Anexe esta imagem em TODA geração, junto com o quadro do plano.</p>' if FOLHA else ''}
<div class="pr"><div class="lb">Bloco de estilo<button onclick="cp(this)">Copiar</button></div><pre>{e(P.get('estilo'))}</pre></div>
<div class="pr"><div class="lb">Fim de todo prompt (proibição de 3D)<button onclick="cp(this)">Copiar</button></div><pre>{e(SEM3D)}</pre></div>
<p><b>Reprove o take que tiver:</b></p><ul>{''.join(f'<li>{e(x)}</li>' for x in SINAIS)}</ul></section>
<section class="card"><h2 style="margin:0 0 8px">Como fazer</h2>
<p><b>1. Imagens</b> (quadro inicial e final de cada plano)</p><ol>{passos(F['imagem'])}</ol>
<p><b>2. Vídeos</b> (um por plano)</p><ol>{passos(F['video'])}</ol>
<p><b>3. Edição</b> (CapCut ou montar.py): cada plano entra no tempo indicado; acelere/corte o take para a ação cair no mesmo instante da referência. Não use mistura de quadros ao acelerar. Confira com a referência lado a lado.</p></section>
{''.join(cards)}
<section class="card"><h2 style="margin:0 0 8px">Legendas e fala</h2><table>{legs}</table></section>
</main><script>function cp(b){{navigator.clipboard.writeText(b.parentNode.nextElementSibling.innerText);b.textContent='Copiado';setTimeout(()=>b.textContent='Copiar',1200)}}</script></body></html>'''
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)
md += ["## Legendas", *[f"- {s:.2f} s: {t}" for s, t in leg]]
open(os.path.join(OUT, 'PROMPTS.md'), 'w', encoding='utf-8').write('\n'.join(md))
print('pacote:', os.path.join(OUT, 'index.html'))
