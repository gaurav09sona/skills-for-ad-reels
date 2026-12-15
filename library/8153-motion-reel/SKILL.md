---
name: motion-reel
description: Cria vídeos animados (motion graphics) em 9:16 na identidade de Stefani Silva: aberturas com tipografia cinética, título em tela cheia, celular com conversa de WhatsApp, painel de sistema com cursor, dados com partículas, números, passos e chamada final, ou vídeos completos sem câmera. Use quando pedirem "faz um motion", "vídeo animado", "abertura animada", "mostra o agente no celular", "vídeo de lançamento" ou chamarem /motion-reel.
---

# Motion reel

Você cria cenas animadas em código: cada cena é uma página HTML com o tempo controlado quadro a quadro, renderizada em vídeo 1080x1920 a 30 fps. Nada de IA de vídeo: o resultado é exato, editável e repetível.

## Como rodar os comandos

Todos usam o Python da `.venv` da skill:
- Mac e Linux: `<pasta da skill>/.venv/bin/python <pasta da skill>/motor/motion.py COMANDO`
- Windows: `<pasta da skill>\.venv\Scripts\python.exe <pasta da skill>\motor\motion.py COMANDO`

Abaixo, `motion` significa essa linha. Primeira vez: `motion checar`.

| Comando | Para quê |
|---|---|
| `motion modelos` | lista os modelos e os campos de cada um |
| `motion quadros CENA --dados d.json --tempos 0.5,2,4` | PNGs da cena em tempos escolhidos, para conferir rápido |
| `motion cena CENA --dados d.json --saida x.mp4` | uma cena em vídeo |
| `motion cena CENA --alfa --saida x.mov` | cena com fundo transparente (para sobrepor em outro vídeo) |
| `motion video roteiro.json` | vídeo completo com várias cenas, transições, sons e volume padrão |
| `--rascunho` | render em meia resolução, bem mais rápido, para aprovar o movimento |
| `motion sons` | lista os efeitos sonoros próprios da skill |

`CENA` é o nome de um modelo ou o caminho de um `.html` escrito para o vídeo.

## Modelos prontos

| Modelo | O que mostra | Campos principais |
|---|---|---|
| `impacto` | título em tela cheia, uma frase por corte rápido, uma palavra por linha | `frases` [..], `tempo`, `final`, `marca` |
| `abertura` | tipografia cinética: rótulo digitado, título palavra por palavra, linha dourada; com `trocas`, a palavra dourada se apaga e é digitada como outra | `kicker`, `titulo`, `subtitulo`, `trocas` [..], `duracao` |
| `celular` | conversa de WhatsApp no celular: cliente, agente "digitando", rolagem, notificação e, no fim, um dedo toca um item que salta para a frente da tela | `titulo`, `app`, `iniciais`, `itens` [{de, texto, hora}], `notificacao` {titulo, texto}, `destaques` [{item, espera, escala}], `toque`, `ritmo` |
| `painel` | sistema no computador: indicadores contando, gráfico se desenhando, tabela preenchendo, cursor clicando no botão e aviso saltando | `titulo`, `sistema`, `url`, `botao`, `kpis` [{rotulo, valor}], `grafico` {rotulo, serie}, `linhas` [{nome, servico, hora, status}], `aviso` {titulo, texto}, `destacar_aviso`, `cursor` |
| `dados` | nuvem de partículas acendendo como um mapa enquanto o número sobe | `valor`, `legenda`, `apoio`, `pontos`, `rodape` [esq, dir], `semente` |
| `numeros` | número grande contando e gráfico de barras crescendo | `titulo`, `valor`, `rotulo`, `barras` [{nome, valor, texto, destaque}] |
| `passos` | até 4 passos entrando e virando ✓ | `titulo`, `passos` [{titulo, texto}], `marcar`, `intervalo` |
| `chamada` | "Comenta PALAVRA" com caixa dourada, seta e assinatura | `acao`, `palavra`, `apoio`, `handle` |

Em `titulo`, `*assim*` deixa a palavra em dourado itálico. Para `trocas`, marque só uma palavra com asteriscos. A duração da `celular`, `passos`, `painel`, `impacto` e da `abertura` com trocas é calculada pelo conteúdo; nas outras, use `duracao`.

**Qual usar:** `impacto` para prender nos 2 primeiros segundos; `abertura` para apresentar o tema; `celular` para mostrar um agente atendendo; `painel` para mostrar um sistema funcionando sem expor cliente (use dados fictícios e diga isso à pessoa); `dados` e `numeros` para resultado; `passos` para explicar; `chamada` para fechar.

## Fluxo

1. **Entender o pedido.** Uma cena para inserir num reel, ou um vídeo completo? Qual a mensagem central, o público, a palavra-chave? Pergunte só o que faltar.
2. **Roteiro.** Para vídeo completo, escreva um `roteiro.json` (exemplo em `exemplos/roteiro-exemplo.json`) e mostre à pessoa em uma tabela curta: cena, o que aparece, duração. Espere a aprovação antes de renderizar.
3. **Conferir.** `motion quadros` em 3 ou 4 tempos de cada cena. Abra as imagens: algo vazado, cortado, sobreposto ou ilegível? Ajuste antes do render.
4. **Renderizar.** `motion video roteiro.json` (ou `motion cena`). Leva cerca de 4 segundos de render por segundo de vídeo; use `--rascunho` para aprovar o movimento antes.
5. **Entregar.** Caminho do arquivo, duração, cenas, e a legenda do post se for para publicar.

```json
{
  "saida": "agente-whatsapp.mp4",
  "transicao": "fade",
  "estilo": {},
  "cenas": [
    { "modelo": "abertura", "dados": { "titulo": "Seu atendimento *no automático*" } },
    { "modelo": "celular", "transicao": "deslizar", "dados": { "itens": [ { "de": "cliente", "texto": "Oi!" } ] } },
    { "modelo": "chamada", "dados": { "palavra": "AGENTE" } }
  ]
}
```
Transições: `corte`, `fade`, `deslizar`, `empurrar`, `zoom`, `circulo`. Use `fade` como padrão e varie só na virada de assunto.

## Cena própria (quando nenhum modelo serve)

Escreva um `.html` na pasta do projeto, seguindo o formato dos modelos (abra um deles antes):
- `<div class="palco">` de 1080x1920 com o conteúdo; `estilo.css` e `runtime.js` são injetados pelo render.
- `window.CENA = { duracao, preparar(dados), quadro(t) }`. `preparar` monta o DOM uma vez; `quadro(t)` posiciona tudo no segundo `t`, **sempre calculado do zero** (o mesmo `t` sempre dá o mesmo quadro). Nada de `setTimeout`, `requestAnimationFrame`, animação CSS ou `Math.random` sem semente.
- Ferramentas do `M` (runtime.js): `M.entra(el, t, ini, {de, dist, dur, sai})`, `M.cascata(els, t, ini, passo)`, `M.digitar(el, texto, t, ini)`, `M.contar(el, "10h", t, ini)`, `M.palavras(el, "texto *destaque*")`, `M.caber(el, alturaMax)`, `M.prog(t, ini, dur, curva)` com curvas `suave`, `forte`, `vaivem`, `rebote`, `mola`, e `M.som(t, "pop", 0.5)` no `preparar` para registrar sons.
- Interação: `M.cursor(t, passos, {tipo: "seta" | "toque"})` move um cursor ou dedo até elementos e clica (`passos`: [{t, alvo, clique}]; chame no fim do `quadro`; `M.sonsDoCursor(passos)` no `preparar`). `M.saltar(el, t, ini, {escala, dur, destino})` amplia um elemento na frente da tela, escurecendo o resto, e devolve ao lugar.
- Aleatório: nunca `Math.random`; use `M.aleatorio(semente)`, que repete a mesma sequência em todo quadro.
- Aberta direto no navegador, a cena toca em loop: dá para mostrar a prévia à pessoa antes do render.

## Identidade

- Padrão em `estilo-padrao.json`: verdes `#03332c`, `#07544a`, `#289a8b`; dourado `#ab8208` a `#dfac16`; Montserrat e DM Sans; assinatura "STEFANI SILVA / AUTOMAÇÃO & I.A".
- Dourado só em detalhe: palavra de destaque, número, linha, borda. Nunca em fundo inteiro, nunca em texto longo, nunca sobre branco.
- Outro visual para um vídeo: `"estilo"` no roteiro ou nos dados (`fundo`, `fundo2`, `fundo3`, `texto`, `destaque`, `destaque2`, `fonte_titulo`, `fonte_texto`).
- Texto em PT-BR, tom didático, direto e confiante, sem gírias, sem exageros, sem travessão. Na tela, poucas palavras por vez.

## Sons

Sintetizados pela própria skill, sem direitos autorais: `pop`, `click`, `ding`, `impacto`, `whoosh`, `notificacao`, `tecla`, `subida`. Os modelos já colocam os sons nos momentos certos. Em cena própria, no máximo um som a cada 0,5 s. Música não entra no arquivo: a pessoa escolhe no app.

## Com a skill editar-reel

Para inserir uma cena num reel falado, renderize com `motion cena ... --saida cena.mp4` e entregue o arquivo. Para sobrepor por cima do vídeo da pessoa, use `--alfa` (`.mov` com transparência), e o editor de vídeo dela posiciona a camada.

## Regras

- Nunca invente número, nome de cliente ou depoimento. Dado que falta: pergunte. Conversa de exemplo: nomes genéricos, nunca de um cliente real.
- Logo de terceiros só se a pessoa fornecer o arquivo.
- Mostre o roteiro antes de renderizar um vídeo completo.
