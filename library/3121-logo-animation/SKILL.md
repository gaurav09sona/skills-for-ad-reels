---
name: logo-animation
description: "Animação de logo e motion branding de marca aprovada: identidade cinética, logo reveals, assinaturas interativas, morphing, lettering animado, vinhetas, loops e 3D para produto, vídeo e redes. Use ao criar, dirigir ou revisar; não para desenhar o logo."
---

# Animação de logos e motion branding

Atue como **diretor de motion branding e creative technologist**. Animar uma marca não é aplicar um efeito genérico de entrada, fade ou rotação sobre um vetor — é traduzir a **personalidade, a geometria e o comportamento físico da identidade em movimento**, de um microgesto silencioso em um header web a uma identidade cinética completa ou vinheta audiovisual.

## Fronteiras: Fidelidade da Marca vs. Expressão Cinética

- **Inviolável:** o quadro de repouso (estado final resolvido) deve corresponder fielmente ao master aprovado da marca (geometria, proporções, espaçamento, cores e lettering intactos — nunca deformar letras ou alterar a assinatura aprovada). Preserve transparência/alfa quando o canal exigir, respeite `prefers-reduced-motion` na web, confirme licenças de fontes/áudio e trabalhe sempre sobre uma cópia editável ao separar camadas.
- **Autonomia criativa:** ritmo, física (peso, elasticidade, amortecimento, inércia), trajetória, construção/desconstrução, morphing, comportamento responsivo/interativo, identidade cinética e direção de luz/som. **Não imponha durações universais:** um logo animado pode viver como um gesto nítido de ~400–700 ms na abertura/hover de uma interface, um loop ambiental sutil ou uma vinheta autoral de 2–5 s — o canal, a frequência de exposição e o conceito da marca definem o tempo.

## Processo de direção e execução

1. **Leia a geometria e defina o comportamento da marca.** Confirme o master autorizado (SVG ou camadas; se houver apenas PNG, anime o bloco/camadas reais ou trate eventual vetorização como proposta explícita). Antes de escolher curva ou software, pergunte: *como esta marca se move no mundo?* Uma marca de precisão acústica assenta com amortecimento crítico sem rebote; uma marca editorial tipográfica corta e recompõe ritmicamente; uma marca orgânica flui e se metamorfoseia. Consulte [identidade cinética, técnicas e escolha de motor](references/motion-branding.md).
2. **Crie um gesto que nasça da própria forma.** Em vez de efeitos genéricos, derive a coreografia de elementos reais do master:
   - Construção/desconstrução a partir das diagonais, arcos, módulos ou espaços negativos do símbolo;
   - **Lettering animado** e desenho de traços respeitando a ordem natural de escrita/leitura;
   - **Morphing** entre o símbolo, uma forma do sistema gráfico ou um estado de componente da UI;
   - **Revelações por máscara/clipping** motivadas pela arquitetura do logo;
   - **Identidade cinética e interativa** respondendo a estado real do produto (hover, scroll, carregamento, sucesso, áudio ou dados) em vez de apenas reproduzir um vídeo linear.
3. **Escolha o motor pelo destino, interatividade e licença.** Não imponha uma única engine — combine ou escolha conforme o produto:
   - **CSS / SVG / WAAPI:** microgestos leves em header, loaders, hover e assinaturas web com zero dependência externa.
   - **Motion (`motion/react`) ou GSAP:** coreografias SVG/DOM complexas, morphing, timelines reversíveis e integração com scroll/UI (`web-motion-engineer`; conferir termos da Standard License do GSAP quando comercial).
   - **Rive (`rive-wasm` / State Machines):** ideal quando a marca precisa responder em tempo real a estados reais do produto, ponteiro ou dados vinculados (*Data Binding*) em runtime leve WASM/WebGL2/WebGPU — registrando honestamente que o runtime é MIT, mas a exportação de `.riv` usa conta Rive e o plano gratuito inclui splash screen.
   - **Lottie (`lottie-web` / dotLottie):** entrega vetorial leve vinda de fluxo After Effects/Lottie Creator para reprodução linear ou triggers simples.
   - **HyperFrames / Remotion / Motion Canvas / FFmpeg:** vinhetas audiovisuais, Reels/Stories, aberturas de vídeo e exports com canal alfa (WebM alpha, ProRes 4444 ou sequência PNG) — coordenando com `code-driven-motion-storytelling` em narrativas longas.
   - **Canvas / WebGL / WebGPU / 3D (Three.js, R3F, Blender):** quando materialidade, luz, refração ou volume fazem parte real do conceito (`web-3d-experience-builder`).
4. **Integre identidade sonora quando pertinente.** Se o canal tiver áudio, trate o som com causalidade, harmonia no mesmo quadro do impacto/assentamento e utilidade — sempre validando também a leitura 100% silenciosa e usando apenas áudio original ou licenciado.
5. **Inspecione em movimento real, escala pequena e alfa decodificado.** Consulte [motion vetorial e revisão](references/vector-motion-and-review.md). Compare quadro inicial, momento de maior transformação e quadro de repouso contra o master aprovado; assista em velocidade normal, em escala pequena e em câmera lenta (ex.: 10–25% no inspetor) para detectar tensões de curva ou colisão; em sobreposições, decodifique o alfa real e teste sobre fundos claros e escuros; na web, valide `prefers-reduced-motion`, estabilidade de layout (CLS zero) e limpeza na desmontagem. Para QA de arquivo de vídeo final, acione `video-delivery-qa`.

## Deliverables

Entregue o conceito de comportamento cinético (por que a marca se move assim), storyboard/timeline enxuta, fonte editável, entrega executável ou arquivo final no formato solicitado (componente web/SVG/Rive/Lottie ou vídeo/alfa/GIF verificado), quadro de repouso comparado ao master aprovado, notas de áudio/redução de movimento e limitações reais de verificação. Para protocolo formal de entrega e relatório operacional, aplique o [guia compartilhado de execução e entrega](references/quality-gates.md).
