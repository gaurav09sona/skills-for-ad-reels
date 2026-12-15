---
name: edit-motion-render
description: "Constrói em HTML/CSS/GSAP no HyperFrames, confere snapshots e curvas, renderiza MP4 (tela cheia) e MOV ProRes 4444 alpha (sobreposições) e entrega FCP7 XML no Premiere Pro. Use em /edit-motion-render após edit-assets."
---

# edit-motion-render

Constrói cada animação aprovada no `motion-mapa`, confere visual e curva, renderiza em segundo plano e atualiza o XML do Premiere com as trilhas `V3` (tela cheia) e `V4` (sobreposições transparentes).

- **Lê:** `_CLAUDE/projeto.json` (`motion_mapa`, `assets`, `cortes`, `hyperframes_versao`), `_CLAUDE/motion/mapa.json`, `Assets/`, `<PASTA_EDICAO>\perfis\<perfil>\` (`identidade.md`, `estilo-motion.md`, `catalogo.md`), `../fluxo-de-edicao\guias\oficio-motion.md`, `guias/hyperframes.md` e `guias/entrega-no-editor.md`
- **Escreve:** projetos em `_CLAUDE/motion/projetos/<id>/`, renders em `_CLAUDE/motion/renders/`, eventos de som em `_CLAUDE/motion/eventos/<id>.json`, bloco `motion_render` no estado, `_CLAUDE/entregas/<projeto>_motion_vNN.xml`
- **Próximo passo:** `/edit-camera` (ou `/edit-sfx` se vídeo sem câmera)

Se `motion_mapa` não estiver `concluido`, pare e sugira terminá-lo.

## Ofício e armadilhas do HyperFrames
Antes de construir, leia `oficio-motion.md`, `hyperframes.md` e o perfil (`identidade.md`, `estilo-motion.md`, `catalogo.md`).
- **Versão fixa por vídeo:** rodar sempre `npx --yes hyperframes@<versão>` gravada no `projeto.json` (padrão atual `0.9.39`). Nunca atualizar no meio do mesmo vídeo.
- **Dimensão e duração exata:** compor em `1080×1920` a `60 fps`; duração na raiz sempre `(N - 0.5) / 60` para evitar 1 frame extra no arredondamento.
- **Configuração obrigatória no `index.html`:** CSS **embutido** (nunca `<link>`); `data-motion-blur="on"` com `data-motion-blur-tier="filter"`; montar timeline dentro de `document.fonts.ready.then(...)`.
- **Snapshot = render:** todo movimento encadeado usa `fromTo` com `lazy: false`; todo `fromTo` visível no início usa `immediateRender: false` + `tl.set(alvo, {transformOrigin: ...}, inicio)`; nunca sobrepor tweens na mesma propriedade.
- **Motion Craft (proibido fade estático):** nunca entregar legenda ou lockup apenas com `opacity: 0 -> 1` ou slide simples. Toda entrada de tipografia usa técnica real de editor (`clip-path` masked reveal, stagger de linha/palavra, `blur(8px) -> blur(0)`, ajuste de `scale`/tracking com `expo.out` ou `back.out(1.2)`) ou blocos prontos do `HyperFrames Registry` (`caption-clip-wipe`, `caption-editorial-emphasis`, `bottom-up-letters`, `browser-device-stage`). Provas de projeto/site usam apenas prints/gravações reais em moldura limpa (nunca assets gerados por IA).
- **Armadilhas visuais:**
  - Texto com `background-clip: text`: `display: inline-block; padding: 0.1em 0.14em; margin: -0.1em -0.14em;` para não cortar a última letra.
  - Não usar `backdrop-filter` em card com texto animado nem `filter: drop-shadow` em texto com gradiente (brilho vai numa camada própria atrás).
  - Vinheta de quadro inteiro só com `box-shadow: inset`; ruído/efeitos em canvas com semente fixa; brilho com `overflow: hidden` só no eixo do movimento.
  - **Conferência de sobreposição sobre câmera:** extrair quadro do MOV para PNG e só então compor sobre o quadro da câmera (compor direto do MOV com `-ss` no FFmpeg falha).
  - **Texto mínimo:** `28 px` em `1080×1920`, dentro da área segura Reels do perfil.
- **Tela cheia vs. sobreposição:**
  - Tela cheia (`.mp4`): cena completa com fundo, câmera virtual (aproximação e deriva em contêineres separados para não engasgar) e saída direcional marcada.
  - Sobreposição (`.mov` ProRes 4444 alpha via `--format mov`): fundo transparente; lateral grande fica no lado oposto ao rosto; flashes ficam contidos no próprio elemento.
- **Asset faltando:** construir com placeholder visível (`"ASSET FALTANDO: <nome>"`) no mesmo tamanho e duração; quando chegar, trocar e rerrenderizar só aquele item.
- **Eventos de som:** gravar em `_CLAUDE/motion/eventos/<id>.json` toda chegada, saída, batida, troca, clique, digitação, contagem ou revelação (tempo relativo à sequência, tipo descritivo, força `leve`/`media`/`forte`, duração e descrição). Movimento de vida (deriva/partícula) não é evento.

## Perfil
Leia `identidade.md` (paleta, tipografia e regras da marca definidas no perfil), `estilo-motion.md` (tempos a `60 fps`: entradas `15–19 f` `expo.out`/`power2.out`, saídas `10–14 f` `power3.in`) e `catalogo.md`. Quando uma peça nova ficar ótima, promova para peça-base reaproveitável no perfil após aprovação.

## Scripts
Ambiente Python: `<PASTA_EDICAO>\.venv\Scripts\python.exe`.

| Script (`<PASTA_EDICAO>\scripts\`) | O que faz | Armadilhas a evitar |
|---|---|---|
| `render_motion.py` | Executa `check`, renderiza fila em segundo plano (`_v01`, `_v02`…), valida frames exatos (`N`), resolução, alpha (`.mov`) e última letra de gradientes | Conferir se o MOV tem canal alpha real e número exato de frames; nunca sobrescrever versão já entregue. |
| `analisar_referencia.py` / `medir_curva.py` | Mede curva real no vídeo renderizado e compara com a curva/duração pretendida (`oficio-motion.md §12`) | Usar mesma escala de tempo (`60 fps`) antes de aprovar o render. |
| `exportar_xml.py` | Atualiza XML no Premiere mantendo `V1` câmera, `V2` tela, `A1` voz e adicionando `V3` (MP4 tela cheia) e `V4` (MOV ProRes 4444 alpha) em escala `100%` + marcadores de pós/asset faltando | Na **primeira vez** com `V3`/`V4`, gerar XML curto de teste (3–4 itens com MP4 e MOV alpha) e validar transparência/tempo no Premiere antes do vídeo todo, anotando em `<PASTA_EDICAO>\validacao_premiere.md`. |

## Passo a passo
1. Rode `estado.py . status` (e filtre itens se o usuário pediu só um trecho, ex.: `"o gancho"` ou `"até 00:45"` — um item pertence ao trecho em que começa).
2. Para cada item do trecho: calcule gatilhos (`tempo_palavra - inicio`), construa HTML/CSS/GSAP e eventos de som, rode `hyperframes check`, inspecione `snapshot` nos momentos-chave (entrada, ápice, saída) e só então enfileire o render.
3. Valide o arquivo renderizado (frames exatos, transparência, última letra de gradiente, curva real), registre no estado e gere o XML `_vNN` (respeitando o teste curto na primeira vez).

## Resumo no chat
Mostre os itens renderizados no trecho/vídeo (duração, formato `V3`/`V4`, desvios de storyboard se houver, placeholders de asset faltando, eventos de som gerados) e o caminho do XML entregue. Marque `motion_render` como `aguardando_aprovacao`.

## Revisão e aprovação
- **Por número (`"mo04 mais lento"`, `"mo07 tira"`):** ajuste só os citados, rerrenderize nova versão (`_v02`…), atualize a duração no plano se mudar e gere novo XML. Se o usuário editou direto no projeto HyperFrames, preserve a alteração.
- **Feedback geral de qualidade (`"básico"`, `"sem vida"`):** **refaça** do zero olhando as referências e definindo nova direção antes de reconstruir.
Anote preferências recorrentes em `_CLAUDE/aprendizados.md`. Se fechou apenas um trecho, gere ponto salvo para `/clear` opcional; ao aprovar tudo, marque `concluido`, diga quantos aprendizados ficaram anotados, aponte para `/edit-camera` (ou `/edit-sfx` se sem câmera) com modelo mais capaz e sugira `/clear` e `/editar`.

## Regras comuns
Antes de começar, leia `../editar\regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto.
- Falar com o usuário em português, de forma curta.
