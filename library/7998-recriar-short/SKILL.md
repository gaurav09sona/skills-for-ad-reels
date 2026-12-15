---
name: recriar-short
description: Recria um Short/Reel/TikTok de referência plano a plano. Analisa o vídeo quadro a quadro, descobre os planos, cortes, ações e movimentos de câmera, e então (A) gera tudo sozinho com as ferramentas de imagem e vídeo da IA em uso, ou (B) entrega um pacote com os prompts de imagem e de vídeo de cada plano, os quadros da referência e o passo a passo para a pessoa gerar em qualquer ferramenta. Use quando o usuário mandar um link ou arquivo de vídeo e pedir para "recriar", "refazer", "copiar o estilo", "fazer igual" ou "me dar os prompts" desse vídeo.
---

# Recriar Short a partir de uma referência

Responda em português do Brasil. Não use emojis. Antes de começar, mostre ao usuário a lista do que vai fazer e depois informe o andamento a cada etapa.

**Regra de estilo (vale para todo vídeo):** o estilo é o da referência, tirado dos quadros dela, e nunca 3D. Os quadros da referência vão anexados em toda geração, como folha de estilo, para a IA ver o estilo de fato em vez de adivinhar. Leia `referencia/estilo.md` antes de escrever qualquer prompt.

## 0. Perguntas iniciais (uma vez, juntas)

1. Link ou arquivo do vídeo de referência.
2. Quantos segundos recriar (padrão: os 10 primeiros).
3. Modo:
   - **A - A IA cria tudo:** só se você tiver ferramentas de gerar imagem e vídeo (ou acesso ao navegador do usuário logado numa ferramenta como Google Flow). Diga quais ferramentas você tem.
   - **B - Pacote de prompts:** você analisa e entrega prompts + quadros + instruções; a pessoa gera.
   Se você não tem geração de vídeo, ofereça só o B (ou A parcial: você gera as imagens, a pessoa anima).
4. Idioma da narração e se quer voz (padrão: português, voz edge-tts).
5. Ferramenta que a pessoa vai usar no modo B (Flow/Veo, Kling, Higgsfield, Runway, Hailuo, Grok, Sora/ChatGPT, Gemini, outra). Se não souber, recomende Google Flow (Nano Banana grátis + Veo).

## 1. Análise quadro a quadro (os dois modos)

Se você executa código:
```
python scripts/analisar.py "<link ou arquivo>" <pasta_trabalho> --dur 10
```
Isso baixa o vídeo, extrai todos os quadros a 24 fps, detecta os cortes, gera folhas numeradas (`folhas/folha_XXX.jpg`, 24 quadros por folha), tira o quadro inicial e final de cada plano (`key/`) e escreve `analise.json`.

Se você NÃO executa código (ChatGPT/Gemini no navegador): peça ao usuário para enviar o vídeo, ou prints a cada 0,25 s. Analise os quadros recebidos do mesmo jeito.

Depois, **olhe todas as folhas, uma por uma**, e para cada plano anote em `plano.json` (modelo em `exemplo/plano_v27.json`):
- início e fim (s), e se a entrada é corte seco, chicote (borrão lateral) ou entrada no rosto (zoom com desfoque);
- enquadramento inicial e final (close, médio, aberto, plongée, contraplongée);
- ação de cada personagem (vira a cabeça, sorri, pega objeto, anda) e em que tempo acontece;
- movimento de câmera (avanço, recuo, grua, órbita, panorâmica, tilt) e velocidade;
- legenda: texto de cada frase e o tempo em que entra; estilo (cor, contorno, posição);
- som: narração, trilha, efeitos e onde caem.

Confira os cortes do `analise.json` contra as folhas: o detector pode marcar chicote como corte ou perder fusões. Corrija à mão.

Mostre ao usuário a tabela de planos antes de seguir.

**Estilo travado pelos quadros:** monte a folha de estilo com os quadros da referência e escreva o bloco de estilo olhando para ela, com cada traço citado visível num quadro. Siga `referencia/estilo.md`:
```
python scripts/estilo.py folha <pasta>/limpo <pasta>/estilo/folha_estilo.jpg
```
Até os quadros estarem limpos, use `key/` com `--borrar 0.68,0.86`. Refaça a folha com `limpo/` assim que houver.

Diagnóstico obrigatório: diga como a referência foi feita. Se os personagens viram o rosto, mudam expressão, pegam objetos ou a câmera atravessa um cenário em perspectiva real, é imagem animada por IA de vídeo (ou 3D), e recorte 2.5D não chega lá. Leia `referencia/licoes.md`.

## 2. Roteiro e voz

- Traduza/adapte a fala mantendo uma frase de legenda por frase da referência.
- `python scripts/voz.py <pasta> "<texto>" --frases "<inicio1>|<inicio2>|..."` gera a voz com edge-tts, recorta por frase e coloca cada uma no tempo da frase original (`voz/voz_sync.wav`, `voz/words.json`).

## 3A. Modo A: a IA cria tudo

Leia `referencia/prompts.md` e `referencia/ferramentas.md`.

1. **Imagens-chave (quadro inicial e final de cada plano):** gere com a ferramenta de imagem anexando o quadro da referência e a folha de estilo (`estilo/folha_estilo.jpg`).
   - Prompt: o de edição neutra de `referencia/prompts.md`, que tira legenda e logo e mantém o resto. Se a ferramenta recusar, use a lição 13.
   - Salve em `limpo/<plano>_ini.jpg` e `limpo/<plano>_fim.jpg`.
   - Confira cada uma contra a referência: composição, personagem, estilo e nada de 3D. Refaça a que não bater.
2. **Aba do Flow:** peça o link da aba que a pessoa quer usar (`https://flow.google.com/u/<N>/project/<id>`). O `u/N` é a conta, e os créditos são dessa conta. Use só essa aba. Veja `referencia/ferramentas.md`.
   **Custos:** antes de gerar vídeo, veja quantos créditos há e quanto custa cada vídeo. Diga o total ao usuário e **peça autorização antes de gastar**. Se pedir, faça 1 plano de teste primeiro.
3. **Vídeo de cada plano:** use o modo "quadro inicial + final" (Frames), em 9:16, com os quadros limpos e o prompt de vídeo do plano.
   - Se a ferramenta aceitar mais imagens, anexe a folha de estilo.
   - Prefira takes curtos, de cerca de 6 s, com início e fim próximos. Takes longos de vários planos perdem o estilo.
   - Salve em `takes/<plano>.mp4`.
4. **Confira cada take:**
   - Faça a folha de quadros: `python scripts/analisar.py takes/P1.mp4 <pasta>/check_P1 --so-folhas`. Anote em que segundo do take cada ação acontece.
   - Faça a prova anti-3D: `python scripts/estilo.py prova takes/P1.mp4 <pasta>/check/prova_P1.jpg key/P1_ini.jpg key/P1_fim.jpg`.
   - Olhe a prova e reprove todo trecho com cara de 3D, pelos sinais de `referencia/estilo.md`. Esse trecho não entra na montagem.
5. **Tempo:** em `plano.json`, preencha `tempo` de cada plano: pares `[tempo_no_video_final, tempo_no_take]`. As ações do take caem no mesmo instante das ações da referência. Pule trechos ruins do take (morfose, efeitos não pedidos) quebrando o plano em dois.
6. **Montagem:** `python scripts/montar.py <pasta>/plano.json`. Gera `final.mp4` e `comparacao.mp4` (referência e recriação lado a lado) e `comparacao_folha.jpg`.
7. **Revisão:** olhe a folha de comparação. Corrija tempo, cortes e legenda. Entregue os caminhos e uma lista honesta do que ficou igual e do que difere.

## 3B. Modo B: pacote de prompts

1. Preencha em `plano.json`, para cada plano, `prompt_imagem_ini`, `prompt_imagem_fim`, `prompt_video` e `notas` (modelos em `referencia/prompts.md`).
2. Coloque no pacote a folha de estilo (`estilo/folha_estilo.jpg`) e diga, em cada plano, para anexar a folha junto com o quadro. Inclua a lista de sinais de 3D para a pessoa reprovar o take sozinha.
3. `python scripts/pacote.py <pasta>/plano.json --ferramenta flow` gera `pacote/index.html` (abre no navegador, com botões de copiar) e `pacote/PROMPTS.md`. Cada plano traz: quadros da referência, prompt de imagem, prompt de vídeo, configurações, passo a passo da ferramenta escolhida, e o tempo exato em que o plano entra na edição.
4. Inclua o passo final: como juntar (CapCut ou `montar.py` com os vídeos que a pessoa baixar).
5. Sem código: escreva o mesmo pacote direto na resposta, plano por plano, no formato de `referencia/prompts.md`.

## Regras

- Nunca gaste créditos pagos sem autorização. Nunca digite senha. Se a ferramenta pedir login, pare e peça ao usuário.
- Use só a conta e o navegador do próprio usuário.
- Recrie a composição, a ação e o estilo; não copie marca d'água, logo ou legenda da referência.
- Estilo sempre o da referência e nunca 3D. Folha de estilo anexada em toda geração, sem a palavra "3D" no prompt e com a proibição de render no fim. Prova anti-3D em todo take antes de montar.
- Ao acelerar um take, nunca misture quadros (gera fantasma). Pegue o quadro mais próximo.
- Arquivos pesados no disco com espaço; confira os quadros gerados antes de montar.
