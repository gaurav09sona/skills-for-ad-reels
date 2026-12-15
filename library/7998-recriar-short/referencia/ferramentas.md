# Ferramentas: o que cada IA consegue fazer neste fluxo

| IA que está rodando a skill | Análise quadro a quadro | Gera imagem | Gera vídeo | Modo indicado |
|---|---|---|---|---|
| Claude Code / Claude com navegador | sim (scripts + visão) | via navegador (Flow) ou API | via navegador (Flow) | A |
| Antigravity (Gemini) | sim (scripts + visão) | sim (embutida) | via navegador (Flow) | A |
| Codex / Cursor / outro agente com terminal | sim (scripts) | depende das ferramentas | depende | A ou B |
| ChatGPT (web) | sim, com vídeo ou prints enviados | sim | Sora (se disponível) | A parcial ou B |
| Gemini (web) | sim, com vídeo enviado | sim (Nano Banana) | Veo (cota diária) | A parcial ou B |
| IA só de texto | só se receber prints | não | não | B |

## Google Flow (recomendado, tem uso grátis)

- **Imagem:** Nano Banana, 0 créditos.
- **Vídeo:**
  - Omni 1.1 Flash: 15 créditos por 10 s em 720p, ou 10 créditos por 6 s. Com quadro inicial e final, takes de 6 s mantêm o estilo; 10 s com vários planos perdeu o estilo no V28.
  - Veo 3.1 Lite: 10 créditos por 8 s em 720p.
  - Veo 3.1 Fast: 20 créditos.
  - Omni 1.2 Flash: 30 créditos por 10 s em 720p, ou 10 em 360p. Faz vários planos num vídeo.
- **Conta grátis:** 50 créditos por dia, renovados num horário fixo (aparece no menu da conta).
- **Aba e conta certas (o erro mais comum):**
  - O URL do Flow diz qual conta Google está em uso: `https://flow.google.com/u/<N>/project/<id>`. `u/0` é a primeira conta logada no navegador, `u/1` a segunda, e assim por diante.
  - Os créditos são por conta. Gerar na aba de outra conta gasta, ou não acha, o crédito errado.
  - Antes de gerar, peça ao usuário o link da aba do Flow que ele quer usar, com o `/u/N/` e o projeto. Trabalhe só nessa aba. Se houver outra aba do Flow aberta, não use.
  - Confira no topo da página o saldo de créditos dessa conta antes de pedir autorização.
- **Para automatizar pelo navegador** (agente com Chrome):
  - Anexar imagem: botão direito no item > "Incluir no comando". Ou, no modo Frames, clique em "Início"/"Fim" e busque pelo nome.
  - Escrever o prompt: `document.execCommand('insertText', false, texto)` na caixa "O que você quer criar?".
  - Gerar: clique de verdade no botão "Iniciar geração". Clique feito por script não dispara.
  - Baixar: botão direito > Fazer o download > 1K (imagem) ou 720p (vídeo).
  - Enviar arquivo: "+" do topo > Enviar > input de arquivo.

## Outras

O passo a passo de cada uma está em `scripts/pacote.py` (FERR): Kling, Higgsfield, Runway, Hailuo, Grok, Sora, Gemini.

**Regra geral para qualquer ferramenta:**
- imagem com referência anexada;
- vídeo image-to-video com o quadro inicial (e o final, se aceitar);
- formato 9:16;
- prompt de vídeo no formato de `prompts.md`;
- custo conferido antes de gerar.
