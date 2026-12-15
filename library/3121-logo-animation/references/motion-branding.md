# Motion Branding e Identidade Cinética

Repertório avançado para transformar logotipos e sistemas visuais em linguagens de movimento coerentes, inspirado em estúdios de referência (DIA Studio, Pentagram, Ordinary Folk) e design engineering moderno.

## 1. De "Efeito de Entrada" para Comportamento Autoral de Marca

Uma animação de logo de estúdio raramente responde à pergunta *"qual efeito aplico?"* — ela responde a *"qual lei física, rítmica ou narrativa governa esta marca?"*:
- **Supere o clichê padrão de animação vetorial:** desenhar contorno (`stroke-dashoffset`) → preencher cor → encaixar uma peça lateral → subir letras uma por uma em stagger é o equivalente animado do "ícone geométrico padrão". Só use desenho de contorno quando o gesto de traçar for a própria verdade conceitual da marca (caligrafia, desenho arquitetônico, costura).
- **Ritmo e caráter de curva:** uma marca técnica/arquitetônica usa aceleração decidida e chegada amortecida sem overshoot; uma marca esportiva usa impulso direcional e corte seco; uma marca editorial ou artesanal pode usar cadência escalonada (*stepped 12 fps*, corte rítmico seco, pressão de prensa gráfica) ou fluidez orgânica.
- **Coerência com o sistema (`brand-identity-system`):** a mesma lei de movimento que constrói o logo deve aparecer nas transições de seção do site, no loading do produto, nas cartelas sociais e nos elementos gráficos dinâmicos.
- **Estado de repouso soberano (sem travar transformações intermediárias):** o quadro final resolvido preserva integralmente o master aprovado, mas **transformações intermediárias conceituais** (metamorfose, compressão tipográfica, tensão de kerning, transição objeto→marca) são plenamente válidas quando autorizadas e motivadas pelo conceito.

## 2. Repertório de Técnicas Autorais

| Família de gesto | Como construir com rigor | Onde brilha |
| --- | --- | --- |
| **Transformação conceitual / metamorfose** | Uma forma do universo da marca (luz, dobra de papel, onda sonora, dobra de tecido, glifo em expansão) transforma-se organicamente na marca final sem parecer efeito de transição | Lançamentos, vinhetas autorais, marcas culturais e de produto |
| **Tipografia cinética e tensão de kerning** | Anime eixos variáveis (`wght`, `wdth`, `opsz`, `slnt`), condensação/expansão de kerning ou encaixe magnético de ligaturas até o equilíbrio óptico final | Wordmarks autorais, estúdios, editoras, sistemas tipo-cêntricos (*DIA*, *COLLINS*) |
| **Coreografia de máscara e ritmo editorial** | Cortes secos em colunas/fendas, revelações sincronizadas com ritmo tipográfico, deslocamento de contrapeso entre símbolo e nome em vez de stagger linear previsível | Identidades editoriais, moda, arquitetura, mídia digital |
| **Derivação geométrica e traço vivo** | Quando a marca for de fato caligráfica ou modular, conduza o movimento pela ordem real da pena/escrito ou eixo construtivo — evitando `dashoffset` mecânico em blocos sólidos | Lettering caligráfico, monogramas cursivos, sistemas modulares |
| **Morphing marca ↔ interface** | Transforme o símbolo ou wordmark em contêiner de navegação, moldura de mídia, indicador de carga ou estado real da UI com continuidade espacial | Apps, produtos digitais, headers interativos, splash→workspace |
| **Assinatura interativa / generativa** | Conecte o comportamento da marca a variáveis reais (ponteiro, scroll, áudio, telemetria, tempo) com reversão interrompível e `prefers-reduced-motion` | Palcos web interativos, identidades responsivas e sonoras |

## 3. Matriz Honesta de Motores e Formatos

Escolha pela intenção, ambiente real, manutenção e licença:

| Motor / Formato | Melhor uso | Atenção prática e licenciamento |
| --- | --- | --- |
| **SVG + CSS / WAAPI** | Microgestos em web/UI, hover, revelações limpas e leves | Zero bundle extra; preserve `viewBox`, IDs e `prefers-reduced-motion` |
| **Motion (`motion/react`)** | React/Next.js: layout compartilhado (`layoutId`), molas interrompíveis, transições símbolo↔componente | MIT; ideal para marcas integradas à interface real |
| **GSAP (Timelines / MorphSVG / DrawSVG)** | Coreografias multiestágio precisas, morphing de paths complexos, sincronismo com scroll | Verificar termos da GSAP Standard License para uso comercial |
| **Rive (`rive-wasm` / State Machines)** | Marcas e personagens interativos guiados por máquinas de estado e *Data Binding* em tempo real | Runtime web/WASM é MIT sem royalties; criar/exportar `.riv` exige conta Rive e o plano gratuito inclui splash screen |
| **Lottie (`lottie-web` / dotLottie)** | Reprodução vetorial linear exportada de After Effects / Lottie Creator | MIT player; evitar JSONs gigantes com máscaras/gradientes pesados; sempre prover fallback estático |
| **HyperFrames / Remotion / Motion Canvas** | Vinhetas audiovisuais, Reels/Stories, aberturas e exports MP4/WebM alpha/ProRes determinísticos | Separar composição editável da transcodificação FFmpeg; conferir licença do motor (ex.: termos comerciais do Remotion) |
| **Canvas 2D / WebGL / WebGPU / 3D** | Refração, partículas conceituais, luz física, materiais metálicos/vidro e integração DOM↔Canvas | Controlar orçamento de GPU, `dpr ≤ 2`, fallback estático e descarte de recursos |

## 4. Calibração Contextual (Sem Tempos Dogmáticos)

- **Microgesto em interface recorrente** (ex.: retorno ao topo, hover do logo no header, transição rápida de estado): breve e silencioso (muitas vezes 200–700 ms ou instantâneo sob alta repetição), nunca bloqueando cliques nem deslocando layout.
- **Abertura / assinatura em landing ou produto:** suficiente para a forma se revelar com clareza e assentar com presença, liberando leitura imediata e respeitando `prefers-reduced-motion` (troca direta ou fade suave para a marca completa).
- **Vinheta audiovisual / social:** tempo guiado pela narrativa, batida sonora e janela confortável de leitura da assinatura final (inclusive sem som).

## 5. Áudio Sincronizado (Quando Aplicável)

Quando houver identidade sonora ou trilha:
- **Causalidade:** o som nasce do gesto visual (um encaixe, um toque, um assentamento).
- **Harmonia no mesmo quadro:** ataque sonoro alinhado ao quadro exato do contato/resolução visual.
- **Utilidade:** silêncio também é design — nunca adicione efeitos genéricos de "whoosh" em toda aparição, e prove sempre a eficácia da peça no mudo.
