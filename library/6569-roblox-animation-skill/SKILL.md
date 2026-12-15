---
name: roblox-animation-skill
description: "Cria e revisa o pacote criativo de animações verticais em estilo Roblox para produção no Blender. Use para premissa, bíblia, roteiro, crítica, ambientação, stills, storyboard, decupagem, direção de câmera ou continuação."
---

# Roblox Animation Skill

Transforme a ideia em um pacote criativo pronto para direção. Se a pessoa pedir uma etapa específica, comece nela com o material já disponível. Se pedir a criação completa, conduza todas as etapas da mesma execução. Pare para aprovação intermediária quando a pessoa pedir esse fluxo.

## Idioma e público

Use o idioma pedido explicitamente para a entrega. Se a pessoa indicar só o público ou uma região, adapte a variante e o registro a eles. Quando ela não especificar o idioma, siga o idioma em que escreveu o pedido, tomando a instrução principal como referência quando houver citações ou material em outra língua.

Use esse idioma na conversa, na bíblia, no roteiro, na crítica, nas fichas de stills, na ambientação, na decupagem e no briefing. Adapte o diálogo, as expressões e o gancho para soar naturais para o público e o cenário. Preserve nomes próprios e falas em outro idioma quando forem intencionais. Ao repassar trabalho, informe o idioma de entrega e a variante ou o público, se indicados.

## Fluxo

1. **História.** Leia [Showrunner](references/showrunner.md). Defina regra, risco, protagonista, escalada, pistas, viradas e coda. Escreva a bíblia em `roteiros/NN-nome-biblia.md` e o roteiro em `roteiros/NN-nome-roteiro.md` com o [modelo de episódio](references/modelo-episodio.md). Para revisar ou continuar, preserve fatos confirmados e registre as mudanças.
2. **Crítica.** Aplique [Crítica de roteiro](references/critica-de-roteiro.md) ao roteiro inteiro. Corrija causas dos furos e salve o parecer em `outputs/NN-nome/critica_roteiro.md`. Use [o verificador](references/validacao.md) para pareceres independentes quando os CLIs estiverem disponíveis. Passe o idioma de entrega em `--language`. Registre o resultado da revisão e quais verificações puderam rodar.
3. **Ambientação.** Use [Ambientação](references/ambientacao.md). Registre lugares, elenco, paleta, luz, escala e objetos que provam a regra em `outputs/NN-nome/direcao/ambientacao.md`. Confira o que muda de uma cena para outra e o que exige continuidade.
4. **Stills.** Use [Stills](references/stills.md). Defina quadro zero, local, silhueta do elenco e detalhe da regra ou reação. Produza quadros com os recursos visuais disponíveis quando a entrega pedir imagens. Se a ferramenta visual estiver indisponível, entregue fichas prontas para montagem e registre a distinção entre fichas e imagens. Salve em `outputs/NN-nome/direcao/stills.md` e coloque as imagens ao lado, quando houver.
5. **Direção de câmera.** Use o roteiro revisado e respeite a aprovação intermediária quando a pessoa pedir. Delegue a etapa a um subagente no papel de Diretor de Câmera. Use a ferramenta nativa de subagentes em um contexto separado. Passe a [referência de direção](references/diretor-de-camera.md), o idioma de entrega, o roteiro e, quando disponíveis, a bíblia, a ambientação e os stills. Peça somente `decupagem.md` e `briefing-blender.md` em `outputs/NN-nome/direcao/`. Se o subagente trabalhar em cópia separada ou tiver acesso somente de leitura, peça o conteúdo dos dois arquivos e grave-os no projeto. Se a ferramenta de subagentes estiver indisponível, conduza a direção na própria sessão com a mesma referência. Confira ambas as entregas antes de responder.

## Conferência da entrega

Confira se os stills e a decupagem mostram a mesma regra que o roteiro promete, se cada corte tem motivo e se o primeiro segundo funciona no mudo. Informe caminhos, decisões pendentes e validações executadas. Os [métodos anteriores de roteiro](references/legado-roteiro-episodio.md) ficam disponíveis para revisar premissas, viradas e partes 2.

## Integração com Town Story Engine

Quando usado dentro deste repositório (`town-story-engine`), siga [Town Story Engine Bridge](references/town-story-bridge.md) para salvar os docs de pré-produção em `Project/<name>/preprod/` e converter o roteiro revisado + `decupagem` diretamente em `Project/<name>/script.txt` e `Project/<name>/plan.json` para renderização automática com `make_video.py`.
