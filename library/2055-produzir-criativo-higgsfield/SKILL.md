---
name: produzir-criativo-higgsfield
description: Desenvolve roteiro e direção de criativos e de vídeos de demonstração (exercícios, produto) com o usuário, gera imagens de referência, consulta o custo na API Higgsfield, envia a geração aprovada e recupera o MP4 ou PNG. Use para produção por prompt, personagem consistente entre clipes, estimativa de gastos ou acompanhamento de uma geração já solicitada à Higgsfield.
---

# Produzir criativo com Higgsfield

Comece do ponto em que o usuário já está. Para um criativo novo, confirme apenas os detalhes que afetam o resultado: objetivo e público, oferta real, formato e duração, tom e CTA. Transforme o briefing em cenas com tempo aproximado, ação, enquadramento, falas e transições. Mantenha o texto falado curto o suficiente para cada cena. Revise com o usuário quando ele estiver cocriando. Para criação só por prompt, consolide as cenas e as instruções de voz num único prompt. Priorize uma fala ou ação por trecho. Indique quando texto legível, marca ou fala precisa de revisão no resultado gerado. Prompts detalhados funcionam melhor: descreva pessoa, roupa, cenário, câmera, movimento, ritmo e o que não deve aparecer.

## Usar a API

O script relativo a esta skill é scripts/higgsfield.mjs. Use o caminho absoluto ao executá-lo. Node.js 24 é suficiente. `node scripts/higgsfield.mjs models` lista os modelos, durações, resoluções e entradas aceitas. Trabalhe a partir de um arquivo JSON por geração, com os campos:

- prompt (texto completo a enviar, até 4000 caracteres)
- model (padrão wan-3.0). Vídeo: wan-3.0, seedance-2.0, seedance-2.5 (texto); wan-3.0-i2v, seedance-2.0-i2v, seedance-2.5-i2v (primeiro e último quadro); wan-3.0-ref, seedance-2.5-ref (imagens de referência). Imagem: qwen-image-3 (texto), qwen-image-3-edit (1 a 3 referências), grok-image-2 (0 a 10 referências).
- duration (só vídeo; segundos, inteiro, dentro do limite do modelo)
- resolution (vídeo: 480p, 720p ou 1080p conforme o modelo, padrão 480p; imagem: 1k ou 2k, padrão 1k)
- aspect_ratio (padrão 9:16 no vídeo e 1:1 na imagem; seedance-2.5-i2v não aceita: o quadro segue a imagem)
- generate_audio (só vídeo, booleano, padrão true). Criativo sai sempre com áudio: o script recusa false, a não ser que o JSON traga "_sem_audio": "<motivo>" (por exemplo, demonstração de exercício sem fala)
- image_url e end_image_url (só -i2v, URLs https)
- image_urls (só -ref, qwen-image-3-edit e grok-image-2; lista ordenada de URLs https)
- seed (wan-3.0*, qwen*; inteiro de 1 a 2147483647; repete o resultado do mesmo pedido, não garante a mesma pessoa entre prompts diferentes)
- negative_prompt e prompt_extend (só qwen; prompt_extend false impede a API de reescrever o prompt)
- quality (só grok-image-2: low ou medium)
- campos que começam com _ são anotações e não vão para a API

O script recusa campos desconhecidos e valores fora do aceito antes de consultar preço.

### Material real (PDF, páginas, produto)

Padrão: texto-para-vídeo (o usuário preferiu o visual, mais bonito, em 2026-12-06). Avise que o texto de fundo gerado pode sair embaralhado. Use o caminho abaixo só quando o usuário pedir fidelidade ao material real. Exporte as páginas (pdftoppm), monte o quadro inicial em 9:16 e um quadro final (zoom da mesma imagem) e envie cada um com node scripts/higgsfield.mjs upload IMAGEM, que devolve a public_url para image_url/end_image_url. No prompt, peça movimento só de câmera e que todo texto e ilustração fiquem idênticos. Prefira 1080p quando houver texto pequeno. Nunca peça para a IA escrever a legenda: sobreponha a legenda depois (ffmpeg overlay de um PNG renderizado com `swift scripts/legenda.swift "texto" saida.png CENTRO_Y`, só no macOS; trechos entre **asteriscos** saem em destaque), com o texto exato do roteiro e dentro da área segura do 9:16 (250 px livres em cima, 350 px embaixo). Confira quadros em tamanho real antes de entregar.

### Mesma pessoa em vários clipes

Texto-para-vídeo inventa uma pessoa nova a cada geração. Para manter a mesma pessoa:

1. Gere uma ficha da personagem com qwen-image-3 (ou grok-image-2): corpo inteiro, de frente, de perfil e de costas, fundo neutro, roupa definida. Aprove a ficha com o usuário antes de qualquer vídeo.
2. Envie a ficha (e, se quiser, um close do rosto) com upload. Use as public_url em image_urls de wan-3.0-ref ou seedance-2.5-ref, sempre na mesma ordem.
3. No prompt, diga que a pessoa é a das imagens de referência e repita a descrição da roupa. A API não documenta sintaxe para citar cada imagem (como @image1); descreva em texto.
4. As URLs de saída valem 7 dias. Baixe a ficha aprovada e reenvie com upload quando precisar.

Mesmo com referência, a semelhança não é garantida: confira rosto, cabelo e roupa em cada clipe.

### Falas e vozes

A API da Higgsfield não tem campo de voz (nem id, gênero, sotaque ou idioma) e não tem modelo de texto-para-fala nem de sincronia labial (documentação conferida em 2026-12-13). O modelo escolhe a voz sozinho a partir do prompt e da imagem. Por isso:

1. **Ficha de voz por personagem.** Todo personagem que fala ganha, junto com a ficha visual, uma ficha de voz fixa em inglês: gênero, idade aparente, timbre, ritmo, energia, sotaque e idioma. Exemplo: `Voice: adult Brazilian woman, about 35, warm medium-pitched voice, calm friendly pace, natural São Paulo accent, speaking Brazilian Portuguese.` A ficha combina com o avatar (idade, gênero e jeito da pessoa na imagem) e é copiada palavra por palavra em todo prompt em que ele fala. Guarde as fichas num arquivo do projeto (por exemplo, personagens.md) e aprove com o usuário antes de gerar.
2. **Fala no prompt.** Escreva a fala exata entre aspas, em português, dizendo quem fala: `The woman looks at the camera and says in Brazilian Portuguese: "Seu aluno sabe o que é corrente elétrica?"`. Uma fala curta por clipe (cerca de 2 a 3 palavras por segundo de duração). Sem fala de narrador e de personagem no mesmo clipe. Cena sem fala: diga `no speech, only <som ambiente/música>`.
3. **Prefira modelos com personagem de referência** (wan-3.0-ref, seedance-2.5-ref) quando o mesmo avatar fala em vários clipes: a imagem igual ajuda a voz a sair parecida, mas nada garante a mesma voz entre clipes.
4. **Confira cada clipe ouvindo:** idioma, voz combinando com o avatar, a mesma voz dos outros clipes, a fala completa e sem palavras trocadas, e a boca acompanhando a fala. Clipe que errou a fala não vai para a montagem.
5. **Não confirmado ainda:** os modelos -ref aceitam audio_urls na API (amostra de voz), mas a documentação não diz se isso copia a voz; o script ainda não envia áudio. Para voz idêntica garantida, a alternativa é gerar a narração num serviço de voz externo e sobrepor na edição.

### Demonstração de exercício

Vídeo que a pessoa vai imitar: a fidelidade do movimento vale mais que a estética. Parta sempre do texto oficial do exercício (passos, dose, erro comum) e traduza para o prompt em inglês. Modelo de prompt:

```
The woman from the reference images (same face, hair and outfit: <roupa>) demonstrates one exercise.
Setting: <cenário fixo: canto de escritório com parede clara, cadeira firme sem rodinhas, mesa; ou tapete cinza no chão>. Soft window light from the front.
Camera: locked-off static camera on a tripod, <perfil exato / de frente / 3/4 / de costas>, <corpo inteiro | da cintura para cima>, vertical 9:16. No zoom, no pan, no cuts, no camera shake.
Start position: <posição inicial exata>.
Movement: <cada passo com direção, amplitude e parte do corpo que se move e a que fica parada>.
Must NOT happen: <erro comum da biblioteca, escrito como proibição>; no jerky or fast motion; no facial expression of pain.
Timing: one single repetition, in phases: <0–Xs still in start position; X–Ys movement; Y–Zs hold; Z–Ws return; W–end still>. Begin and end in the same start position so the clip loops seamlessly.
Exclude: text, captions, numbers, logos, other people, mirrors.
```

- Use generate_audio false com "_sem_audio": "demonstração de exercício sem fala". Código, nome e dose entram depois, como legenda sobreposta (veja Material real).
- Duração: uma repetição só, com as fases somadas (veja a revisão obrigatória). As 2 ou 3 repetições do vídeo final saem do loop na edição.
- Enquadramento fechado (pescoço, ombros): use também um recorte da ficha no mesmo enquadramento como referência.
- Movimentos sutis (pescoço, pelve, escápulas) e exercícios no chão são os que mais saem errados. Comece por um piloto barato (wan-3.0-ref em 480p) com os exercícios mais difíceis e só suba resolução depois de aprovar o movimento.
- Revise cada clipe contra o texto: posição inicial, direção do movimento, erro comum ausente, mãos e articulações sem deformação, mesma pessoa, ponto de loop. Vídeo de exercício precisa também da revisão do profissional de saúde responsável pelo conteúdo.
- Em anúncio com pessoa gerada por IA, confira a regra de rótulo de IA da plataforma antes de publicar.

### Revisão obrigatória do prompt (antes de toda cotação)

Exigência do usuário (2026-12-12), depois de um vídeo pago sair errado: nenhum prompt vai para cotação ou envio sem esta revisão. Escreva a revisão num arquivo ao lado do JSON (NOME.revisao.md), com cada item marcado e o trecho do prompt que o atende, e mostre ao usuário um resumo dela junto com a cotação. Se algum item falhar, corrija o prompt e revise de novo; não envie "para ver no que dá".

1. **Fonte:** cada passo do texto oficial (posição inicial, direção, amplitude, pausa, volta) tem um trecho correspondente, e nada foi inventado além do texto.
2. **Isolamento:** o prompt diz, de forma afirmativa, quais partes do corpo se movem e quais ficam paradas ("chest, shoulders and arms stay completely still"), não só numa lista de proibições.
3. **Ambiguidade:** sem rótulos que o modelo associa a outro gesto (como "chin tuck" ou "posture"). O movimento está descrito pela geometria: direção, linha, referência fixa (por exemplo, a orelha sobre o ombro).
4. **Contraste visível:** a posição inicial deixa o movimento perceptível (no E01, cabeça levemente à frente da linha dos ombros, como manda o briefing da ilustração).
5. **Negações:** poucas e curtas. Sempre que der, troque "não inclina" por "o queixo fica na mesma altura".
6. **Uma ação por clipe:** uma repetição só, com fases simples. As repetições saem do loop na edição. Não peça para o modelo contar repetições.
7. **Duração = soma das fases:** a duração do JSON é a soma das fases descritas, sem sobra (sobra vira movimento inventado ou deriva da câmera).
8. **Enquadramento sem conflito:** o texto não descreve partes que ficam fora do quadro (pés e tênis num close), e as imagens de referência combinam com o enquadramento pedido (para um close, inclua um recorte próximo da ficha).
9. **Câmera:** tripé fixo, fundo e quadro imóveis o clipe inteiro, sem zoom nem pan.
10. **Loop:** começa e termina na mesma pose.
11. **Parâmetros:** modelo, resolução, generate_audio false, seed, ordem das referências e URLs corretas.
12. **Áudio e voz (criativo):** generate_audio true; se há fala, a ficha de voz do personagem está copiada sem mudança, a fala está entre aspas em português com quem fala, e cabe na duração; se não há fala, o prompt diz que som deve ter.
13. **Lições anteriores:** cada erro visto em tentativas anteriores do mesmo exercício ou de outros tem uma correção explícita no prompt.

Lições já vistas (wan-3.0-ref, 480p):
- Movimento sutil de cabeça vira "sentar mais reto", com peito e ombros se mexendo, quando o isolamento só aparece como proibição.
- Em clipe de 16 s a câmera derivou cerca de 16 px; clipes curtos derivam menos.
- Ficha de corpo inteiro como única referência puxa o enquadramento para o corpo inteiro, mesmo pedindo da cintura para cima.
- "Right side profile" saiu do lado oposto; descrever pela tela ("faces the right edge of the frame") funcionou.
- A pausa pedida de 3 s saiu com cerca de 1,6 s num movimento de cabeça; dá para alongar na edição.
- Mesmo em 8 s a câmera pode derivar uns 14 px; compense com um corte móvel na edição (ffmpeg crop com x em função de t).
- Corpo na horizontal (exercício no chão) não cabe no 9:16: mão e pé saem do quadro. Gere em 16:9 e monte dentro do vertical.

### Imagens (ilustrações, fichas, quadros)

Use qwen-image-3 para gerar do zero e qwen-image-3-edit ou grok-image-2 para manter personagem e estilo a partir de referências. Para estilo constante, fixe o texto de estilo, use prompt_extend false e um negative_prompt (texto, setas, marcas d'água). A resolução 2k no quadrado sai com 1536 × 1536 px: se a entrega pede mais que isso, avise que vai precisar de ampliação. Baixe com download ID arquivo.png (o script recusa extensão diferente da entregue).

### Fluxo de custo

Escolha o modelo pela cena e pelo orçamento. Para algo que exceda o limite do modelo, estime cada segmento e some os custos. Não prometa continuidade perfeita entre clipes. [Modelo Wan 3.0](https://open.higgsfield.ai/models/alibaba/wan-3.0/text-to-video/api-reference) fornece áudio nativo, mas a fala e a qualidade precisam de verificação.

1. Quando a parte técnica for necessária, execute node scripts/higgsfield.mjs connection. Se faltar chave, oriente o usuário a executar o comando setup no próprio terminal. Ele pede a chave sem eco e a guarda em diretório privado (~/.corte-lab/higgsfield, nome mantido por compatibilidade; CORTE_HF_DIR muda o local). Pode usar HF_API_KEY já configurada em ambiente. Não solicite que o usuário cole a chave na conversa. O comando test consulta uma estimativa de exemplo e não submete vídeo. Se o provedor autenticar a chave mas o preço estiver num formato desconhecido, setup guarda a chave e marca quoteReadable como false. Para investigar, rode test, que exibe somente a estrutura de campos, sem valores do provedor. Mantenha a geração dependente de uma cotação legível.
2. Só depois da revisão obrigatória do prompt (seção acima), execute node scripts/higgsfield.mjs estimate ARQUIVO.json, ou estimate PASTA (todos os .json dela) para um lote. O lote valida todos os arquivos antes de consultar preço e devolve um ID por arquivo e o total. Mostre modelo, resolução, duração, valor estimado em USD e quantidade de gerações. Ao ver priceSource provider_rate_card, explique que a API devolveu a tarifa padrão da resolução e o total foi calculado pela duração. Reserve a expressão cotação da conta para provider_estimate. Para várias versões, apresente o total e fale quais são alternativas. Se não houver acesso à conta, cite a tarifa pública e identifique o cálculo como previsão, não débito.
3. Com a autorização do usuário para aquele envio e valor, execute node scripts/higgsfield.mjs submit ID MAX_USD, usando ponto decimal. Para um lote aprovado pelo total, use submit-batch TETO_TOTAL_USD ID ID ...: nada é enviado se a soma das cotações passar do teto, e cada envio é barrado se o preço daquele item subir. O ID preserva o prompt e as configurações aprovadas. Pode usar um teto já autorizado para a geração solicitada. Se o preço subir ou a cotação vencer, apresente a atualização antes de novo envio. Uma estimativa é válida por 30 minutos localmente.
4. Acompanhe com node scripts/higgsfield.mjs status ID [ID ...]. Quando concluído, execute node scripts/higgsfield.mjs download ID /caminho/saida.mp4 (ou .png; para várias imagens, um terceiro argumento escolhe a número N). Informe o ID da requisição, a estimativa aprovada e o arquivo. Separe valor estimado de valor efetivamente debitado, que deve ser conferido no console. Em caso de envio incerto, consulte o painel antes de qualquer nova cobrança. Se localizar o ID da mesma requisição, use attach ID ID_HIGGSFIELD para retomar a consulta.

O arquivo fica no computador que executou a skill. Consulte [cobrança e retenção](https://docs.higgsfield.ai/docs/concepts/billing-and-retention.md) se houver divergências ou necessidade de recuperar um arquivo: falhas não são cobradas e as saídas ficam disponíveis por 7 dias.
