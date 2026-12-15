# Google Flow Vertical Ads Director

Uma skill para o **Google Antigravity** que atua como diretor de criação e especialista técnico em **Google Flow** (Veo 3.1, Frames to Video, Ingredients to Video e Scenebuilder), focado exclusivamente em **anúncios verticais (9:16)** para Instagram Reels, TikTok e YouTube Shorts.

---

## 🚀 Como Funciona

A skill opera em duas fases sequenciais e rígidas:

1. **Fase 1: Gate de Briefing Obrigatório**
   * Coleta e validação de informações indispensáveis (produto/oferta, estilo visual, ativos de referência, duração, tom, áudio/fala e diretrizes de marca).
2. **Fase 2: Mini-Storyboard + Prompts Técnicos em Inglês**
   * Estruturação de clipes atômicos de 4s a 8s (Hook, Demonstração/Valor, Fechamento).
   * Respeito às *safe zones* 9:16 (reserva dos 25% inferiores e borda direita para UI e legendas).
   * Escolha precisa do modo de geração do Flow (*Ingredients to Video*, *Frames to Video*, *Text to Video*, *Extend*).
   * Prompts estruturados em 6 blocos (Estilo/Câmera, Sujeito, Ação Atômica, Ambiente, Iluminação/Cor, Áudio).
   * Guia complementar de pós-produção (CapCut, Premiere, DaVinci).

---

## 📦 Como Instalar no Google Antigravity

Clone este repositório no diretório de skills do seu ambiente Antigravity:

```bash
mkdir -p ~/.gemini/antigravity/skills
cd ~/.gemini/antigravity/skills
git clone https://github.com/Damascenopog/google-flow-vertical-ads.git
```

Crie o link simbólico na pasta global de configurações para descoberta automática:

```bash
mkdir -p ~/.gemini/config/skills
ln -sf ~/.gemini/antigravity/skills/google-flow-vertical-ads ~/.gemini/config/skills/google-flow-vertical-ads
```

---

## 📄 Estrutura

```text
google-flow-vertical-ads/
├── SKILL.md       # Definição e instruções detalhadas da skill
└── README.md      # Visão geral e guia de instalação
```

---

## 👤 Autor

Desenvolvido por **[Damascenopog](https://github.com/Damascenopog)**.
