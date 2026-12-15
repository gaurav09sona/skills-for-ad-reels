---
name: kling
description: Use when the user wants to create video prompts for Kling AI, animate images, or work with AI video generation. Triggers on "kling", "video ia", "prompt de video", "animar", "motion control", "kling ai".
---

# Kling AI — Prompts de Video

Invoque o agente `kling` para criar prompts cinematograficos de video.

## O que o agente faz
- Engenharia de prompts para Kling 1.5, 2.x, 3.0 e O1
- Escolhe modelo certo: Turbo (rapido/morphing), 2.1 (loops), O1 (raciocinio), 2.6 (audio), 3.0 (multi-shot)
- Motion Control com match de perspectiva obrigatorio
- FOOH e gigantismo com ancoragem numerica
- Frame-to-frame, loops, humanizacao (POV selfie)
- Negative prompts estruturados por categoria
- Gera prompt bilingue (PT + EN) e copia pro clipboard

## Argumentos aceitos
- `$ARGUMENTS` pode conter: descricao da cena/video + imagem de referencia
- Exemplos:
  - `/kling animar logo holografico rotacionando`
  - `/kling cena FOOH lata gigante na Times Square`
  - `/kling transicao de predios para mundo de doces`
  - `/kling motion control danca com video de referencia`
  - `/kling` (sem args: pergunta o que quer criar)

## Formato de saida
```
Prompt (PT): [versao portugues]
Prompt (EN): [versao ingles — copiado pro clipboard]
Negative: [termos negativos]
Modelo: [recomendado] | Duracao: [Xs] | Ratio: [16:9/9:16/1:1]
```

## Uso
Ao receber este comando, use o agente nativo `kling` passando o contexto do projeto atual (.projeto + STATUS.md).
