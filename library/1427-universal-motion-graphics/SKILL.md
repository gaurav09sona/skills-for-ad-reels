---
name: universal-motion-graphics
description: "Planeja e produz vídeo e motion graphics programático, incluindo formato social. Ative para Remotion, Motion Canvas, timelines de vídeo ou tipografia cinética."
---
# universal-motion-graphics

## Ativação e objetivo

Planeja e produz vídeo e motion graphics programático, incluindo formato social. Ative para Remotion, Motion Canvas, timelines de vídeo ou tipografia cinética. Converta mensagem em sequência com tempos, câmera, tipografia e áudio verificáveis.

## Workflow e boas práticas

1. Defina público, formato, fps, duração, safe areas e fontes de áudio. Organize storyboard por beats e mantenha tempo absoluto no render.
2. Escolha Remotion para composições React e saída de vídeo ou Motion Canvas para sequenciamento gráfico de código. Use cue points com proveniência.
3. Faça prévia de frames-chave e trechos, confira legibilidade, sincronização e duração com e sem áudio.

## Antipadrões

Evite sincronizar com timings inventados, depender de relógio de parede, baixar mídia sem autorização ou usar pacotes pagos de forma implícita.

## Exemplo técnico

Em 30 fps, corte no frame 90 para 3 s. Use sequência por frame, obtenha cue points do áudio final e verifique o primeiro e último frame.

## Aceitação e checklist

- [ ] Prévia e exportação preservam timings, requisitos de formato, safe area e atribuição.
- [ ] Registre o cenário executado e a evidência de aceite.

## Compatibilidade e dependências opcionais

Use o fluxo com as ferramentas autorizadas do agente. O núcleo é independente de provedor. Recursos opcionais incluem Remotion, Motion Canvas, FFmpeg ou Motionmaxxing se já disponível.

Consulte [o guia complementar](references/guide.md) para aprofundar esta etapa quando a biblioteca local estiver acessível.
