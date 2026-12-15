---
name: criar-projeto-hyperframes
description: >-
  Cria vídeos programáticos, motion graphics, intros, cutscenes, trailers,
  overlays WebM transparentes e engenharia reversa de animações com HyperFrames
  (HTML+CSS+GSAP) 100% locais e gratuitos em projetos/<canal-ou-projeto>/<nome-entrega>/.
---

# Skill: Criar Projeto HyperFrames (Motion Graphics, Cutscenes e Trailers)

Use esta skill sempre que o usuário pedir uma animação programática, cutscene, trailer de evento, intro/outro animada, overlay transparente ou engenharia reversa de animação de referência usando `hyperframes`.

---

## Pré-requisitos Obrigatórios e Regra 100% Local

1. Ativar o ambiente isolado na raiz do repositório antes de rodar comandos:
   - **Windows (PowerShell):** `. .\activate-env.ps1`
   - **Linux/macOS (Bash):** `source ./activate-env.sh`
   *(Garante `node_modules/.bin` no `PATH`, `HYPERFRAMES_CACHE_DIR` em `.cache/hyperframes`, `HF_HOME` em `.cache/huggingface` e variáveis `IAEDITOR_*` carregadas.)*
2. **Fluxo 100% local e gratuito:** **nunca** exigir login, assinatura ou créditos pagos da HeyGen (`auth login`, `cloud`, `--quality best` em áudio remoto ou `media-use generate` pago). Usar apenas comandos e modelos locais (`render`, `check`, `keyframes`, `preview`, `measure`, `diff`, `beats`, `audio --quality local`, `tts -l pt-br`, `remove-background --device $env:IAEDITOR_REMOVE_BG_DEVICE`).
3. Nunca modificar originais em `video-bruto/`. Usar `.cache/trabalho/<nome-entrega>/` para intermediários descartáveis e salvar o vídeo final em `video-pronto/<canal-ou-projeto>/`.

---

## Contrato Técnico do HyperFrames (Evita Erros de Render)

1. **Estrutura temporal:** todo elemento temporizado tem `class="clip"`, `data-start` e `data-duration` em segundos; o `#root` define `data-composition-id`, `data-start="0"`, `data-duration`, `data-fps`, `data-width` e `data-height`.
2. **Registro de timeline:** cada composição cria uma timeline pausada e registra ao final: `window.__timelines["<data-composition-id>"] = tl;` (e `tl.seek(0)`). Em arquivos de subcomposição em `compositions/*.html`, envolver tudo em `<template>` e manter o id do host igual ao `data-composition-id` da cena.
3. **Determinismo total:** **nunca** usar `Date.now()`, `Math.random()` sem seed, `requestAnimationFrame`, `setTimeout`, fetches de rede ou `repeat: -1`. Todo pixel deve ser função determinística do tempo da timeline.
4. **Animação segura:**
   - **Nunca** usar `gsap.from(...)` dentro de subcomposições (usar sempre `gsap.fromTo(...)` com estado inicial e final explícitos).
   - **Nunca** animar `display`, `visibility`, `autoAlpha` ou `transform` diretamente em um `.clip`: anime um elemento filho dentro do `.clip`.
   - **Nunca** definir `transform` no CSS de um elemento que o GSAP também transforma (defina o estado inicial dentro do `gsap.fromTo`).
5. **Mídia e Áudio:**
   - Todo `<audio>` deve ter `id` único (senão é ignorado na mixagem). Nunca usar `crossorigin` em mídia local.
   - Todo `<video>` temporizado deve declarar `data-has-audio="true"` ou `muted`.
6. **Fontes e Caminhos:**
   - Use caminhos relativos locais sem `/` inicial (`assets/...`).
   - Fontes fora da lista nativa do HyperFrames (`Inter`, `Montserrat`, `Outfit`, `Nunito`, `Oswald`, `Archivo Black`, `Space Mono`, `JetBrains Mono`, `Roboto`, `Poppins`, etc.) devem ser declaradas com `@font-face` apontando para `assets/fonts/...` dentro da pasta do projeto.

---

## Regras de Craft de Motion Design (Anti-Genérico)

- **Chegue devagar, saia limpo (*Arrive slow, leave clean*):** entradas usam caudas longas (`expo.out`, `power4.out`) ou springs controlados (`back.out(1.2–1.4)`); saídas aceleram (`power3.in`) e duram **40–50% menos** que a entrada.
- **Sobreposição e *Stagger*:** o próximo elemento começa quando o anterior completou `30–50%` (evite entradas 100% em fila robótica ou tudo simultâneo). Use *stagger* de `60–120 ms` entre palavras e `40–80 ms` entre itens/cards.
- **Hierarquia e Estabilidade:** um título que pousou fica **parado e legível** (sem ficar "respirando/pulsando" em loop infinito); o movimento passa para o próximo elemento, fundo ou câmera.
- **Ritmo ligado ao som:** quando houver música/narração, use `npx hyperframes beats` ou `npx hyperframes audio --quality local --json` para alinhar trocas de cena, impactos e transições aos *beats*/*onsets*.
- **Templates reutilizáveis:** para overlays transparentes rápidos (`hook-banner`, `lower-third`, `kinetic-caption`, `stat-popup`), copie de `projetos/_templates/<nome>/` e adapte variáveis/paleta.

---

## Passo a Passo de Execução

### 1. Briefing e Estrutura Portável (`projetos/<canal-ou-projeto>/<nome-entrega>/`)
- Confirmar orientação (`16:9`, `9:16`, `1:1`, `4:5`), resolução, FPS, duração, estilo/modelo de `modelos-de-edicao/` e caminho do projeto.
- **Portabilidade obrigatória:** nunca gravar caminhos absolutos (`C:\Users\...`) nos scripts Python ou HTML. Derivar `PROJECT_ROOT` de `__file__` e `WORKSPACE_ROOT` dinamicamente (`os.path.abspath(os.path.join(PROJECT_ROOT, "..", "..", ".."))`).
- Copiar `gsap.min.js` de `WORKSPACE_ROOT/node_modules/hyperframes/dist/vendor/npm/gsap@3.15.0/dist/gsap.min.js` para `assets/vendor/gsap.min.js` do projeto, e manter em `assets/` do projeto apenas sprites/áudios/fontes usados por ele.

### 2. Áudio, Narração Local e Recorte de Fundo (Quando Aplicável)
- **Narração PT-BR local gratuita (`Kokoro-82M`):** quando precisar de voz guia/locução rápida offline:
  ```bash
  npx hyperframes tts -l pt-br -o assets/audio/narracao.wav "<texto>"
  ```
- **Recorte de fundo transparente local:** para separar pessoa/objeto sem tela verde:
  ```bash
  npx hyperframes remove-background --device $env:IAEDITOR_REMOVE_BG_DEVICE -o assets/video/sujeito.webm <entrada.mp4>
  ```
- Mixar áudio master em `48000 Hz` estéreo com *ducking* na fala e loudness alvo (`-13` a `-14 LUFS` para curtos; `-14` a `-16 LUFS` para trailers/longos; True Peak `<= -1.0 dBTP`).

### 3. Modo Engenharia Reversa de Animação (Clonar Referência com Precisão)
Sempre que o usuário pedir para **recriar/clonar o movimento de uma animação ou vídeo de referência** (inspirado no fluxo frame-a-frame de *reanimate*):
1. **Medir a referência:** rodar `npx hyperframes measure events <ref.mp4> --map`, `npx hyperframes measure ink <ref.mp4>` (tipografia/caixas) e `npx hyperframes measure curve <ref.mp4> --from <t0> --to <t1> --roi <x,y,w,h>` para obter início, duração, *overshoot* e curva GSAP mais próxima.
2. **Construir o código em HTML+CSS+GSAP** reproduzindo a hierarquia, *stagger* e curvas medidas.
3. **Validar e iterar frame-a-frame (2 a 4 rodadas):**
   - Rodar `npx hyperframes check --json <projeto>` e `npx hyperframes keyframes --shot .cache/trabalho/<id>/motion.png --selector '#alvo'`;
   - Renderizar trecho de teste e comparar contra a referência usando `npx hyperframes diff <render.mp4> <ref.mp4>` e `npx hyperframes snapshot --at <t1,t2,t3> --against <ref.mp4>`;
   - Inspecionar os sheets/diferenças com `read_file` e refinar tempos/eases até o movimento casar.

### 4. Diagnóstico, Renderização e Entrega
1. Rodar `npx hyperframes check --json <projeto>` e corrigir 100% dos erros antes de renderizar.
2. Para **vídeo completo:** renderizar com `npx hyperframes render <projeto> -o video-pronto/<canal-ou-projeto>/<Nome_Entrega>.mp4` (ou combinar vídeo + áudio master via `ffmpeg` se mixado externamente).
   Para **overlay transparente (para compor sobre outro vídeo):** garantir `background: transparent` em `html, body, #root` e usar `npx hyperframes render <projeto> --format webm -o <overlay.webm>`.
   *(Opcional: `npx hyperframes preview <projeto>` abre preview interativo local no navegador caso o usuário queira ajustar visualmente antes do render final.)*
3. **Verificação pós-render obrigatória:**
   - `ffprobe` confirmando resolução, FPS constante e diferença entre `video.duration` e `audio.duration` `<= 0.04s`;
   - `ffmpeg -af ebur128` confirmando loudness e True Peak (quando houver áudio);
   - Extrair frames-chave de cada cena/ato (ou usar `npx hyperframes snapshot`) e inspecionar visualmente com `read_file`.
4. Ao finalizar a entrega, **perguntar ao usuário se deseja limpar os arquivos residuais** (`.cache/trabalho/`, `.hyperframes/` temporários) com `clean.ps1` / `clean.sh`.
