---
description: Recria um Short/Reel/TikTok plano a plano (analisa quadro a quadro; gera tudo ou entrega o pacote de prompts)
---

# /recriar-short

Leia e siga `SKILL.md` da pasta `recriar-short` (copie a pasta inteira para dentro do workspace). Resumo:

1. Pergunte: link, quantos segundos, modo A (você gera tudo com a geração de imagem embutida + Flow no navegador para o vídeo) ou modo B (pacote de prompts), ferramenta, idioma da voz.
2. `python recriar-short/scripts/analisar.py "<link>" trabalho --dur <s>` e olhe todas as folhas em `trabalho/folhas`.
3. Monte a folha de estilo com os quadros da referência (`python recriar-short/scripts/estilo.py folha trabalho/limpo trabalho/estilo/folha_estilo.jpg`; sem quadros limpos, use `trabalho/key --borrar 0.68,0.86`). O estilo é sempre o da referência e nunca 3D: leia `recriar-short/referencia/estilo.md`.
4. Preencha `trabalho/plano.json` (modelo: `recriar-short/exemplo/plano_v27.json`) e mostre a tabela de planos.
5. Voz: `python recriar-short/scripts/voz.py trabalho "frase1 | frase2 | ..." --inicios "t1,t2,..."`.
6. Modo A: gere as imagens com a sua ferramenta de imagem (quadro da referência + folha de estilo como entrada, prompts de `recriar-short/referencia/prompts.md`), confira, peça autorização dos créditos e gere os vídeos (Flow > Vídeo > Frames). Faça a prova anti-3D de cada take (`recriar-short/scripts/estilo.py prova`) e descarte trecho com cara de 3D. Depois `python recriar-short/scripts/montar.py trabalho/plano.json`.
7. Modo B: `python recriar-short/scripts/pacote.py trabalho/plano.json --ferramenta <nome>` e entregue `trabalho/pacote/index.html`.
8. Siga `recriar-short/referencia/licoes.md`. Responda em português, sem emojis.
