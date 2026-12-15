---
name: revops-video-pipeline
description: Repete a operacao de baixar/transcrever/recortar um video longo e exportar pacote editavel para Final Cut Pro e Premiere Pro.
---

# RevOps Video Pipeline

Use esta skill quando o usuario pedir para transformar um video longo em corte limpo editavel, especialmente para conteudos de RevOps, HubSpot, podcast, live, webinar ou entrevista.

## Principio

O trabalho nao e "fazer um video bonito" direto. O trabalho e entregar uma ilha limpa e confiavel para o editor continuar.

## Fluxo

1. Leia `docs/INSTALACAO.md` se a maquina ainda nao tiver dependencias.
2. Leia `docs/FRAMEWORK_NARRATIVO_MARKETING.md`.
3. Leia `docs/FLUXO_DO_EDITOR.md`.
4. Baixe o video com `scripts/youtube_to_edit_codec.py`.
5. Confira o codec com `ffprobe`.
6. Transcreva a fonte, se necessario.
7. Monte um `cuts.yml` com os trechos escolhidos e uma funcao narrativa em cada `reason`.
8. Gere o pacote com `scripts/build_edit_package.py`.
9. Transcreva o render final.
10. Revise se a narrativa encaixa.
11. Se houver frase comida, ajuste o mapa e gere nova versao.
12. Entregue Final Cut + Premiere.

## Criterios De Corte

- Preservar frases completas.
- Evitar comecar bloco com pronome sem referente.
- Evitar terminar bloco antes da palavra final.
- Cortar fugas de assunto, piadas internas e housekeeping.
- Manter autoridade: dados, exemplos, tese e fechamento.
- Se for RevOps, priorizar ferramenta versus resultado, operacao integrada, dados/contexto, IA, processo, pessoas e exemplo aplicado.
- Pensar a narrativa como hook, dor, contexto, prova, solucao, exemplo e fechamento.

## Codec

Obrigatorio:

- H.264 ou H.265 para edicao.
- Nada de AV1/VP9 no pacote final do editor.

## Premiere

Para Premiere, o XML principal deve apontar para o video completo original e aplicar cada corte pelos timecodes `in/out` da fonte. Isso permite que o editor recupere, alongue ou refaca qualquer trecho diretamente na gravacao integral.

Se o original estiver em AV1/VP9 ou outro codec instavel no Premiere, transcodifique o video completo para H.264/H.265 antes de gerar o XML. Nao substitua a fonte principal por clipes recortados. Clipes com handles sao apenas proxy ou contingencia opcional.

## Final Cut

Para Final Cut Pro atual, gere FCPXML apontando para o video completo original e usando os timecodes `in/out`. Se a midia mudar de lugar, faca o relink para essa fonte completa.

## Regra Da Timeline Editavel

- Final Cut e Premiere devem montar a timeline sobre o mesmo video completo.
- O mapa `cuts.yml` define os `in/out` no timecode da fonte original.
- O render de referencia serve apenas para conferencia.
- Clipes recortados nao devem ser a midia principal dos XMLs.

## Skills Complementares

Se estiverem instaladas, consulte `docs/SKILLS_E_AGENTES.md`.

Nao acione skills de graficos, legendas ou motion quando o cliente pediu apenas corte limpo.
