# Modelos de prompt

Escreva os prompts em inglês: os modelos de imagem e vídeo seguem melhor. Explique tudo ao usuário em português.

## 1. Estilo travado

Leia `estilo.md`. O estilo sai da folha de estilo, com os quadros da referência, e a folha vai anexada em toda geração. Escreva o bloco uma vez, olhando a folha, e repita o essencial em todos os prompts. Cada traço descrito precisa estar visível num quadro. Não use nome de estúdio, de artista nem de gênero. Descreva:
- traço (contorno grosso de nanquim, linha fina, sem contorno);
- cor (chapada, gradiente, pintada);
- pele, olhos e bochechas;
- textura (granulado, papel);
- fundo (2D chapado ou cenário pintado com profundidade e luz real);
- iluminação;
- efeitos (fogo, fumaça, neve), como aparecem na referência.

Exemplo (V28, Zelva):
`Flat 2D hand-drawn illustration: thick continuous black ink outlines on every character, hand and object; flat color fills with one hard-edged shadow tone; pink skin with flat round rosy cheeks; large outlined eyes; knitwear and coat texture drawn as short ink strokes; painted background with soft depth of field and warm backlight; fire, smoke, breath and snow drawn as simple flat graphic shapes. Match the attached style sheet exactly.`

Proibição, no fim de todo prompt de imagem e de vídeo (`<SEM3D>`):
`Not a 3D render, no CGI, no clay or plastic look, no realistic skin texture, no realistic fire or smoke simulation.`

Não escreva "3D" em nenhum outro lugar do prompt.

## 2. Imagem: recriar o quadro da referência

Anexe o quadro da referência como imagem de entrada e a folha de estilo como segunda imagem.

**Primeira opção, edição neutra:** é a que o Flow aceita e a que sai mais igual.

```
Remove the yellow subtitle text and any white title text from this image, and remove the word '<MARCA>' wherever it appears, leaving plain unlettered surfaces. Keep everything else exactly the same.
```

**Recriar:** use quando precisar mudar algo no quadro.

```
Recreate this exact frame as a new clean illustration: same composition, same camera angle and framing, same character poses, outfits, hair and expressions, same background, perspective and lighting. <ESTILO>. Remove all subtitle text. Vertical 9:16. <SEM3D>
```

**Personagem diferente** (o usuário quer outro personagem na mesma cena):

```
Recreate this exact frame keeping composition, camera angle, lighting and style, but replace the <personagem> with <novo personagem, roupa, cabelo>. <ESTILO>. Remove all subtitle text. Vertical 9:16. <SEM3D>
```

**Imagem final do plano:** anexe o quadro final da referência e repita o prompt. Mantenha os personagens iguais à imagem inicial. Se a ferramenta aceitar duas imagens, anexe também a inicial e acrescente:

```
Keep the characters identical to the second image.
```

## 3. Vídeo: um plano

Siga esta ordem: tipo de plano, depois estilo, depois a ação em sequência no tempo, depois a câmera, e por último as proibições.

```
One continuous cinematic shot, no cuts. <ESTILO resumido>, characters stay perfectly on-model in this exact illustration style.
<Onde estamos>. <Personagem> <ação 1>, then <ação 2>, then <ação 3>.
The camera <movimento: slowly dollies in / cranes up and pulls back / orbits / tilts up following X> in one smooth continuous camera move, <o que é revelado>.
<Detalhes vivos: hair sway, cloth, breathing, depth of field>. Keep the exact flat 2D look of the start and end frames. No text, no subtitles. <SEM3D>
```

**Verbos de câmera que funcionam:**
- dollies in, pushes in, pulls back;
- cranes up, cranes down;
- orbits around;
- tilts up following, pans to;
- whip pan;
- slow push-in to an extreme close-up.

**Expressões que funcionam:**
- glances to the side;
- eyes slide to;
- a sly crooked smirk;
- serious face softens into a sweet smile;
- turns her head into profile, hair swinging.

**Mão pegando objeto:**
- `his hand reaches in from the right and takes the paper from her fingers; her hand lets go and slips out of frame.`

## 4. Vídeo: vários planos num só (Omni / modelos multi-shot)

Use quando o modelo gera vários cortes num vídeo só. É o caso do Omni 1.1 e 1.2 Flash no Flow, e do Kling e do Seedance no modo multi-shot.

- Anexe as imagens-chave como "elementos" (personagens e cenário), mais a folha de estilo.
- Escreva um roteiro com o tempo de cada plano:

```
A <dur>-second vertical 9:16 animated short in <ESTILO>. Same characters in every shot, perfectly on-model.
Shot 1 (0-2s): <enquadramento>, <ação>, camera <movimento>.
Shot 2 (2-4.5s): ...
Shot 3 (...): ...
Hard cuts between shots, except <transição especial>. No text, no subtitles, no watermark. <SEM3D>
```

- Peça a duração máxima que a ferramenta aceitar. Na edição, remapeie o tempo de cada plano para bater com a referência.

## 5. O que NÃO pedir

- Não peça legenda no vídeo. A legenda entra na edição.
- Não escreva "3D" no prompt, nem para a câmera nem para o fundo.
- Não descreva o estilo por nome ("estilo Ghibli", "anime", "Pixar"). Descreva o que está na folha.
- Não peça vários personagens novos ao mesmo tempo numa edição de imagem. Troque um por vez.
- Evite palavras que a política bloqueia (dinheiro em pilha, armas, sangue). Troque por sinônimos neutros, como "burlap sacks" no lugar de "money sacks".
