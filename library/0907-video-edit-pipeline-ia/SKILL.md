---
name: video-edit-pipeline-ia
description: Preparar uma maquina de edicao e executar um pipeline completo de video longo para corte limpo, transcricao, revisao narrativa, normalizacao de codec e entrega de timelines editaveis em Final Cut Pro e Premiere Pro. Usar quando o usuario pedir instalacao do ambiente de edicao, download de YouTube, recorte de podcast/live/webinar/entrevista, pacote XML/FCPXML, captions, motion ou acabamento com HyperFrames.
---

# Video Edit Pipeline IA

Entregar um pacote que outro editor consiga abrir, revisar e continuar. Tratar o render como referencia; construir as timelines sobre a fonte completa.

## Preparar uma maquina nova

1. Clonar o repositorio e entrar na pasta:

```bash
git clone https://github.com/digitalvisualis-cloud/video-edit-pipeline-ia.git
cd video-edit-pipeline-ia
```

2. No macOS, executar:

```bash
bash scripts/install_macos.sh
```

3. Em qualquer sistema, garantir no `PATH`: `ffmpeg`, `ffprobe`, `yt-dlp`, `python3`, `git`, `node`, `npm` e `npx`. Instalar `whisper-cli` para transcricao local.

4. Instalar ou atualizar as skills de video:

```bash
npx --yes skills add heygen-com/hyperframes --all
npx hyperframes skills check || npx hyperframes skills update
```

5. Validar:

```bash
bash scripts/check_requirements.sh
npx hyperframes doctor
```

Docker, Kokoro TTS e MusicGen sao opcionais. Nao bloquear recorte limpo, transcricao, XML/FCPXML ou render basico pela ausencia deles.

## Fazer o briefing

Confirmar antes de editar: fonte ou link; objetivo; publico; duracao; formato; software do editor; entrega limpa ou acabada; elementos proibidos; necessidade de legenda, motion, b-roll, musica e identidade visual.

Se o pedido for apenas corte limpo, nao adicionar GC, lower-third, card, contador, legenda embutida ou motion.

## Executar o pipeline

1. Baixar e normalizar a fonte:

```bash
python3 scripts/youtube_to_edit_codec.py "URL" --out-dir projeto/fontes --codec h264
```

2. Verificar o codec real com `ffprobe`. Mesmo um `.mp4` pode conter AV1 ou VP9. Para Premiere, usar fonte completa H.264 ou H.265, com audio AAC e pixel format compativel.

3. Transcrever a fonte quando a selecao depender do conteudo falado. Preservar frases completas, sujeito claro, contexto, prova, exemplo e fechamento.

4. Copiar `templates/cuts.yml`, preencher `name`, `start`, `end` e `reason`, e revisar os timecodes contra a transcricao.

5. Gerar o pacote:

```bash
python3 scripts/build_edit_package.py \
  --source projeto/fontes/video_editavel_h264.mp4 \
  --cuts projeto/cuts.yml \
  --out-dir projeto/entrega_editavel
```

6. Transcrever o render final e revisar frase comida, pronome sem referente, emenda sem contexto, repeticao e fechamento incompleto:

```bash
bash scripts/transcribe_final_cut.sh \
  projeto/entrega_editavel/referencia/referencia_render.mp4 \
  projeto/entrega_editavel/transcricao
```

7. Ajustar `cuts.yml` e gerar outra versao ate a narrativa passar.

## Usar HyperFrames somente quando couber

Ler primeiro a skill `hyperframes`. Atualizar a skill especializada antes de usa-la:

```bash
npx hyperframes skills update NOME-DO-FLUXO
```

- `embedded-captions`: legendas sobre talking head.
- `talking-head-recut`: cards, lower-thirds e overlays em fala existente.
- `motion-graphics`: pecas curtas em que o movimento e a mensagem.
- `media-use`: b-roll, imagem, icone, voz, trilha e SFX.
- `general-video`: composicao customizada que nao encaixa nos fluxos anteriores.

Nao usar HyperFrames para inventar acabamento quando o usuario pediu somente corte editavel.

## Regras da timeline

- Apontar Final Cut e Premiere para o mesmo video completo.
- Aplicar os cortes pelos `in/out` da fonte original.
- Transcodificar a fonte completa quando o codec for AV1, VP9 ou instavel.
- Tratar clipes separados com handles apenas como proxy ou contingencia.
- Entregar `xml/FinalCut_IMPORTAR.fcpxml` e `xml/Premiere_IMPORTAR_ORIGINAL_TIMECODES.xml`.
- Informar caminho da pasta, ZIP se houver, codec, arquivo de importacao e orientacao de relink.

## Verificacao final

Confirmar: codec de edicao; audio e video presentes; duracao; arquivos XML/FCPXML; caminhos de midia; transcricao final; narrativa coerente; ausencia de elementos nao pedidos; abertura compreensivel sem contexto anterior; fechamento completo.
