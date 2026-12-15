# Skill recriar-short

Esta skill recria qualquer Short, Reel ou TikTok plano a plano. O estilo é sempre o da referência, tirado dos quadros dela e anexado em toda geração. Nada sai com cara de 3D. A IA analisa o vídeo quadro a quadro e depois segue um destes dois modos:

- **Modo A (a IA cria tudo):** gera as imagens e os vídeos, monta no tempo da referência e entrega o vídeo final com a comparação lado a lado.
- **Modo B (pacote de prompts):** entrega uma página HTML local e um PROMPTS.md. Cada plano traz os quadros da referência, os prompts de imagem e de vídeo (com botão de copiar), as configurações e o passo a passo da ferramenta escolhida, mais as legendas com o tempo de cada uma.

## Como instalar em cada IA

| IA | Como instalar |
|---|---|
| Claude Code | Copie esta pasta para `%USERPROFILE%\.claude\skills\recriar-short\`. A skill é chamada sozinha quando você pede "recria esse short", ou com `/recriar-short`. |
| Antigravity | Copie esta pasta para o workspace e `adaptadores/antigravity/.agent/workflows/recriar-short.md` para `.agent/workflows/`. Depois use `/recriar-short`. |
| Codex, Cursor e outros agentes com terminal | Coloque a pasta no projeto e diga: "siga recriar-short/SKILL.md". |
| ChatGPT ou Gemini (web) | Siga `adaptadores/chatgpt-gemini/instrucoes.md` para criar um GPT ou um Gem. |

## O que precisa estar instalado (para os scripts)

- Python 3 com os pacotes `pillow`, `numpy` e `edge-tts`. Instale com `pip install pillow numpy edge-tts`.
- `ffmpeg`.
- `yt-dlp`, para baixar pelo link.

## Arquivos

| Arquivo | O que faz |
|---|---|
| `SKILL.md` | O fluxo completo, que a IA segue. |
| `scripts/analisar.py` | Baixa o vídeo, extrai os quadros, detecta os cortes, monta as folhas numeradas, tira os quadros-chave e cria `analise.json` e o esqueleto do `plano.json`. |
| `scripts/voz.py` | Gera a narração com edge-tts, cada frase no tempo da referência. |
| `scripts/estilo.py` | Monta a folha de estilo com os quadros da referência, anexada em toda geração, e a prova anti-3D de cada take. |
| `scripts/montar.py` | Monta o vídeo final a partir dos takes: remapeia o tempo, faz o chicote, a entrada no rosto, a legenda e o áudio a 48 kHz, e gera a comparação. |
| `scripts/pacote.py` | Gera o pacote do modo B. |
| `referencia/estilo.md` | A regra de estilo: sempre o da referência, tirado dos quadros, e nunca 3D. |
| `referencia/prompts.md` | Os modelos de prompt. |
| `referencia/ferramentas.md` | O que cada IA e cada ferramenta conseguem fazer neste fluxo. |
| `referencia/licoes.md` | As regras que vieram de reprovações reais. |
| `exemplo/plano_v27.json` | Um caso real e completo: a princesa, 10 s em 5 planos no Veo. |

## Teste rápido

Este comando cria `trabalho/folhas`, `trabalho/key`, `trabalho/analise.json` e `trabalho/plano.json`:

```
python scripts/analisar.py "https://youtube.com/shorts/XXXX" trabalho --dur 10
```
