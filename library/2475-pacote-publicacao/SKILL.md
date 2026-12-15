---
name: pacote-publicacao
description: >-
  Gera o pacote de publicação de um vídeo aprovado: legenda do Instagram,
  legenda do TikTok, título e descrição do YouTube Shorts, hashtags, capa e
  fontes. Use quando o aluno disser "pacote de publicação", "preparar para
  publicar", "legenda do vídeo", "/pacote-publicacao <tema>" ou quando um
  vídeo acabou de ser aprovado.
argument-hint: "<tema> (nome da pasta em Meus Videos/)"
---

# pacote-publicacao

Depois que o vídeo foi **aprovado**, gera tudo que o aluno precisa para
publicar à mão no Instagram, no TikTok e no YouTube Shorts. Nada é publicado,
agendado ou conectado.

## Antes de começar

1. Leia `Meu Canal/regras-canal.md` e `Meu Canal/voz.md`.
2. Confirme que `Meus Videos/<tema>/video.mp4` existe e foi aprovado. Sem
   vídeo aprovado, pare.
3. Crie `Meus Videos/<tema>/publicacao/` e copie para lá os modelos de
   `Meu Canal/modelos/` (`instagram.md`, `tiktok.md`, `youtube.md`,
   `checklist.md`). As fontes já estão em `Meus Videos/<tema>/fontes.md`.

## 1. Fontes primeiro

Cada número e fato do roteiro precisa estar em `fontes.md` com link. O que não
tiver fonte confirmada **não entra** em legenda, título ou capa.

## 2. Textos por plataforma (nunca a mesma legenda nas três)

- **Instagram** (`instagram.md`): skill `ig-caption`. Linha 1 com até 125
  caracteres, corpo curto com palavras de busca, uma chamada, até 5 hashtags
  específicas em português, texto alternativo da capa.
- **TikTok** (`tiktok.md`): mais curto e conversacional, pergunta do vídeo na
  frente, chamada para comentar, 3 a 5 hashtags.
- **YouTube Shorts** (`youtube.md`): título buscável (até 100 caracteres, com
  o assunto e a dúvida que as pessoas digitam), descrição de 1 a 3 frases, 3
  hashtags.

Hashtags: nada de `#viral`, `#fyp`, `#explore`. Prefira o tema e o assunto.

## 3. Capa

```bash
node Sistema/motor/scripts/capa.mjs <tema>
```

Sai em `publicacao/capa.png` (a cena de abertura). Abra e confira se o título
está legível. Para usar outra cena: `node Sistema/motor/scripts/capa.mjs <tema> 3`.

## 4. Entrega

Monte `publicacao/publicar.txt`, fácil de copiar no celular:

```
INSTAGRAM (Reels)
<legenda>

TIKTOK
<legenda>

YOUTUBE SHORTS
Título: <título>
Descrição: <descrição>
```

Mostre os três textos e a capa. Explique como mandar o vídeo para o celular
(WhatsApp para si mesmo como documento, Google Drive ou cabo) e lembre:
publicar é com o aluno. Depois de alguns dias, os resultados voltam pelo
`ig-audit`.

## Não fazer

- Publicar, agendar, conectar contas, pedir senha ou token.
- Alterar o vídeo aprovado.
- Inventar dado ou chamada sensacionalista.
