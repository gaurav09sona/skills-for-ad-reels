# Estilo: sempre o da referência, nunca 3D

Esta regra vale para todo vídeo recriado com esta skill.

## A regra

- O estilo é o do vídeo de referência, tirado dos quadros dele. Não é o estilo que a IA acha que é.
- Nos Shorts de história ilustrada (o formato Zelva), o estilo é **2D ilustrado**. Nenhum personagem, objeto ou efeito pode sair com cara de 3D.
- O cenário pode ter profundidade, luz de pôr do sol e desfoque, desde que continue pintado como na referência.

## Como o estilo chega na IA: pelos quadros, não por palpite

1. **Folha de estilo.** Depois de limpar os quadros-chave (sem legenda e sem logo), monte a folha:
   ```
   python scripts/estilo.py folha <pasta>/limpo <pasta>/estilo/folha_estilo.jpg
   ```
   Se ainda não houver quadros limpos, use `key/` com `--borrar 0.68,0.86` para borrar a faixa da legenda.
2. **Anexe a folha em toda geração.**
   - **Imagem:** anexe o quadro do plano e a folha de estilo.
   - **Vídeo:** use os quadros limpos da referência como início e fim. Se a ferramenta aceitar mais imagens (ingredientes, elementos ou referência), anexe a folha também.
3. **Descreva só o que se vê.** O bloco de estilo dos prompts é escrito olhando a folha. Cada traço citado precisa aparecer num quadro dela. Não use nome de estúdio, de artista nem de gênero ("estilo Ghibli", "anime", "Pixar"): isso é palpite e puxa o modelo para outro lugar.

## O estilo Zelva, como aparece nos quadros (V28 e V27)

Há uma folha pronta com 9 quadros aprovados na skill `estilo-zelva` (`folha_zelva.jpg`). Quando o usuário disser "estilo zelva", use essa skill.

Use como ponto de partida. Confira sempre contra a folha do vídeo novo.

- **Personagens:**
  - ilustração 2D com contorno preto de nanquim, grosso e contínuo, em rosto, mãos, roupa e objetos;
  - cor chapada, com no máximo um tom de sombra de borda dura;
  - pele rosada, com bochecha em círculo chapado;
  - olho grande com contorno e brilho branco;
  - cabelo em massa preta chapada.
- **Textura:** desenhada em traço. Tricô e casaco levam riscos curtos e hachura de linha. Não há textura fotográfica.
- **Cenário:** pintado, com profundidade, desfoque de fundo e luz quente de contraluz. Mesmo com a luz bonita, não vira render.
- **Efeitos:** fogo, fumaça, hálito, neve e lágrima são formas gráficas chapadas e desenhadas. O fogo é um brilho laranja de forma simples, não uma chama realista.

Bloco de estilo do V28, em inglês:

`Flat 2D hand-drawn illustration: thick continuous black ink outlines on every character, hand and object; flat color fills with one hard-edged shadow tone; pink skin with flat round rosy cheeks; large outlined eyes; knitwear and coat texture drawn as short ink strokes; painted background with soft depth of field and warm backlight; fire, smoke, breath and snow drawn as simple flat graphic shapes. Match the attached style sheet exactly.`

Proibição, no fim de todo prompt de imagem e de vídeo:

`Not a 3D render, no CGI, no clay or plastic look, no realistic skin texture, no realistic fire or smoke simulation.`

## A palavra "3D" não entra no prompt

Não escreva "3D" no sentido positivo, nem em "3D camera move" nem em "3D background". O modelo entende como pedido de render. Para a câmera, escreva "one smooth continuous camera move". Para o cenário, escreva "painted background with depth".

## O que reprova um take (prova anti-3D)

Monte a prova de cada take, com os quadros da referência do plano por cima:
```
python scripts/estilo.py prova takes/P3.mp4 <pasta>/check/prova_P3.jpg key/P3_ini.jpg key/P3_fim.jpg
```
Reprove o trecho que tiver qualquer um destes sinais:
- personagem ou objeto sem contorno preto;
- sombreado macio e degradê de render na pele, na mão, no pé ou na roupa;
- volume de massinha, plástico ou boneco;
- textura realista de pele (poros, rugas, sujeira pintada em relevo);
- fogo, fumaça ou neve com cara de simulação: chama realista, partículas, fumaça volumétrica.

Casos reais do V28 (take G2): a fogueira saiu como chama realista e os pés saíram com textura de pele e sombra macia. Os dois estão na referência em 2D chapado. Era para ter reprovado e gerado esses planos de novo.

Ao reprovar:
1. corte o trecho na montagem, se o plano ainda fechar sem ele;
2. se não fechar, gere de novo com a proibição reforçada e com os quadros limpos de início e fim mais próximos.

Nunca entregue um trecho com cara de 3D sem avisar.
