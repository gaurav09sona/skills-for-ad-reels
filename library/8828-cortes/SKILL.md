---
name: cortes
description: Use pra gerar cortes a partir de uma live do YouTube — descobre a live mais recente do canal, baixa transcript e vídeo, propõe cortes com títulos/descrição/tags e gera um guia de edição pro DaVinci Resolve.
---

# /cortes — Guia de cortes de lives (edição no DaVinci)

Pipeline gera **um único arquivo `.md` por dia** (`<CORTES_DIR>/YYYY-MM-DD/YYYY-MM-DD.md`) com guia de edição + AVISOS de tangentes pra cortar no DaVinci Resolve.

**Não corta MP4, não cria PNGs.** Thumbs (opcional) ficam só no Figma — o usuário solta a imagem manualmente lá antes de exportar.

**Pré-requisitos:** pacote `cortes-kav` instalado em `~/.local/cortes-kav` com config em `~/.config/cortes-kav/cortes.env` (ver README do repo). O passo de thumbs no Figma é **opcional** e requer o MCP do Figma autenticado + um component set de thumb no seu file.

## Estrutura de pastas

```
<LIVES_DIR>/YYYY-MM-DD/           ← só DATA (sem -ID)
  auto-sub.pt.vtt
  raw.mp4                         ← MELHOR qualidade disponível

<CORTES_DIR>/YYYY-MM-DD/          ← só DATA (sem -ID)
  _propostas.json                 ← machine-readable
  YYYY-MM-DD.md                   ← ÚNICO arquivo humano-legível

<CORTES_DIR>/_figma-config.json   ← cache global da discovery do componente
```

## Passos

Anuncie cada passo em uma frase. Em caso de erro, mostre e pergunte.

### Passo 1: Descobrir live mais recente

```bash
~/.local/cortes-kav/.venv/bin/cortes-discover
```

Parse JSON: `unprocessed` (lives sem pasta) e `all_recent`.

- 0 unprocessed: "Tudo processado." Fim.
- 1 unprocessed: prossegue direto.
- 2+: AskUserQuestion qual processar.

Se o usuário passar URL/ID explícita no prompt do `/cortes`, use essa.

### Passo 2: Preparar diretórios

Da live escolhida:
- `live_id` = id da live
- `live_folder` = **`YYYY-MM-DD`** (sem ID)
- `live_dir` = `<LIVES_DIR>/<live_folder>/`
- `cortes_dir` = `<CORTES_DIR>/<live_folder>/`

`mkdir -p` em ambos.

### Passo 3: Baixar transcript

Idempotência: se `<live_dir>/auto-sub.pt.vtt` existe, pula.

```bash
~/.local/cortes-kav/.venv/bin/cortes-fetch-transcript \
  --url "<live.webpage_url>" \
  --out-dir "<live_dir>"
```

### Passo 4: Ler transcript + propor cortes

Leia `<live_dir>/auto-sub.pt.vtt`. Se for >500KB, faça pre-process (extrai texto + timestamps).

Se você mantém guias de voz/estilo do canal (aponte `REFERENCIA_CANAL_DIR` no cortes.env), leia-os antes de propor — os cortes saem com o tom certo.

Idempotência: se `_propostas.json` existe, pergunta "Reusar ou regenerar?".

**Identifique cortes** com critérios:
- Target ~3 cortes; qualidade > quantidade (não forçar pra 3 com bloco fraco)
- Cada corte ≥ 5min de duração efetiva (estimada após tangentes)
- Estrutura Setup → Tensão → Payoff completa
- **Tangentes como AVISOS** — o usuário decide cortar no DaVinci
  - Inclui: agradecimento sub/donate, perguntas off-topic do chat, brincadeiras >10s, ruído puro
  - **NÃO inclui** argumentos do streamer (analogias, exemplos) mesmo que pareçam digressão
  - **Confira o final** do bloco: tangentes finais devem REDUZIR o `out`, não virar tangente — terminar limpo numa frase impactante
- Pra cada corte: 3 títulos ≤56 chars com ângulos emocionais distintos, 2 linhas de thumb (CAPS, balanceadas em nº de caracteres, sem cortar palavras), descrição, tags, tom, expressão sugerida

Construa JSON conforme `schemas.py` e valida:

```bash
echo '<json>' | ~/.local/cortes-kav/.venv/bin/python -c "
import json, sys
from cortes_kav.schemas import PropostasFile
PropostasFile(**json.load(sys.stdin))
print('VALID')
"
```

Salve em `<cortes_dir>/_propostas.json`. Campo `imagem_query` no schema é vestígio — pode pôr string vazia ou descrição genérica.

### Passo 5: Apresentar e pedir aprovação

Mostre lista numerada com: tema, in/out, duração estimada, justificativa breve, count de tangentes.

AskUserQuestion (multiSelect:true) se ≤4 cortes; se ≥5, peça via texto.

Se 0 aprovados: marca todos `❌ recusado` no statuses, gera o `.md`, fim.

### Passo 6: Baixar vídeo completo (best quality)

Idempotência: se `<live_dir>/raw.mp4` existe, pula.

```bash
~/.local/cortes-kav/.venv/bin/cortes-fetch-video \
  --url "<live.webpage_url>" \
  --out-dir "<live_dir>"
```

Avise: "Download em melhor qualidade pode levar 5-15 min pra live de 2h." Use `run_in_background` se for longa.

### Passo 7 (OPCIONAL — só com Figma configurado): thumbs

Requer MCP do Figma autenticado, `FIGMA_FILE_KEY` no cortes.env apontando pro seu file, e um **component set de thumb** com variantes (ex: tema/expressão) e text properties pras 2 linhas. Sem isso, pule pro Passo 8 — os textos de thumb já estão no `.md` final.

Processe cada corte aprovado sequencialmente (Figma serializa).

#### 7a. Discovery do componente (1ª execução só)

Se `<CORTES_DIR>/_figma-config.json` não existe:
- Skill `figma:figma-use`
- Inspecione o file `FIGMA_FILE_KEY` via `use_figma`:
  - node ID do component set de thumb, variantes, property keys das linhas de texto
  - slot names (ex: slot de imagem, linha 1, linha 2)
- Salva em `<CORTES_DIR>/_figma-config.json` (mapping de tom→variante, expressão→variante)

#### 7b. Criar 3 thumbs no Figma (sem imagem)

**Não busca imagem objeto-tema, não faz upload, não export PNG.**

Skill `figma:figma-use`. Use `use_figma` num único script:
- Cria/encontra page "Cortes <YYYY-MM>" e seta como current
- Pre-load todos os fonts dos TEXT nodes do COMPONENT_SET
- Encontra Y livre no canvas (após existing children)
- Cria autoLayout HORIZONTAL nomeado com o slug do corte
- Pra cada variante A/B/C:
  - Encontra o COMPONENT da variante mapeada
  - `createInstance()`, append na section
  - `setProperties()` com as 2 linhas de texto
  - **Não toca o slot de imagem** (fica no fill default — o usuário solta a imagem manualmente depois)
- Retorna node IDs (só pra log)

### Passo 8: Gerar arquivo único `YYYY-MM-DD.md`

```bash
~/.local/cortes-kav/.venv/bin/cortes-write-files \
  --propostas-json "<cortes_dir>/_propostas.json" \
  --out-dir "<cortes_dir>" \
  --lives-dir "<live_dir>" \
  --statuses '{"<slug1>": "✅ aprovado", "<slug2>": "❌ recusado", ...}'
```

Com Figma configurado, passe também `--figma-url "https://www.figma.com/design/<FIGMA_FILE_KEY>/<nome>"`.

Output: `<cortes_dir>/<YYYY-MM-DD>.md` único, com tudo (live info + cortes aprovados + tangentes).

### Passo 9: Resumo + notif

No macOS:

```bash
osascript -e 'display notification "<N> guias prontos" with title "/cortes finalizado"'
```

Print sumário:
- N guias gerados em `<cortes_dir>/<YYYY-MM-DD>.md`
- Próximos passos pro usuário:
  1. Abre o `<YYYY-MM-DD>.md` pra ver in/out + tangentes de cada corte
  2. Importa `raw.mp4` no DaVinci, marca in/out, confere tangentes, corta silêncio
  3. (Se Figma) abre o file na page "Cortes <YYYY-MM>", solta imagens nos 3 thumbs de cada corte, exporta
  4. Publica no canal de cortes

## Recuperação de erro

- Pasta da live persiste estado parcial (transcript, raw.mp4, propostas.json)
- Rerodar `/cortes` retoma de onde parou
- Pra forçar regen do propostas: deletar `_propostas.json` antes
- Pra regerar só o `.md` (mudou propostas manualmente): rodar `cortes-write-files` direto
