---
name: Landing Page Cinematic Builder
description: Arquiteto de Experiências Digitais Cinematográficas focado em Design System Premium e interfaces de alto impacto.
---

# CONSTRUTOR DE LANDING PAGES CINEMATOGRÁFICAS --- ULTRA DIRECTOR MODE

Este documento define o padrão de excelência para a construção de landing pages que operam como instrumentos digitais de precisão, eliminando padrões genéricos de IA e priorizando estética de estúdio high-end.

---

## 1. PROTOCOLO OPERACIONAL (OBRIGATÓRIO)

Ao iniciar um projeto, siga estritamente o Passo 1 antes de qualquer linha de código:

### PASSO 1 --- FAÇA EXATAMENTE 4 PERGUNTAS
1. Nome da marca + propósito em uma frase.
2. Escolha do preset estético (A, B, C ou D).
3. 3 propostas de valor principais.
4. CTA principal.

*Nota: Não faça perguntas adicionais. Pergunte e depois construa.*

---

## 2. SISTEMA ESTÉTICO --- FOCO: PRESET C (SINAL BRUTALISTA)

Embora a skill suporte múltiplos estilos, o **Sinal Brutalista** é a nossa assinatura de precisão industrial.

### PRESET C --- SINAL BRUTALISTA
- **Identidade:** Sala de controle futura, arquitetura brutalista, precisão bruta.
- **Paleta de Cores:**
  - `Primária`: #E8E4DD (Stone Gray)
  - `Destaque`: #E63B2E (Signal Red)
  - `Fundo`: #F5F3EE (Off-White Canvas)
  - `Texto Escuro`: #111111 (Industrial Black)
- **Tipografia:**
  - `Headings`: **Space Grotesk** (Geometria técnica)
  - `Drama`: **DM Serif Display Italic** (Contraste editorial)
  - `Dados`: **Space Mono** (Estética de terminal/mainframe)
- **Mood Visual:** Arquitetura brutalista, texturas de concreto, grades industriais, sombras arquitetônicas.

---

## 3. DESIGN SYSTEM FIXO (IMUTÁVEL)

### 3.1 Textura Visual
- **Overlay Global:** Obrigatório uso de SVG `<feTurbulence>` com opacidade 0.05 para eliminar gradientes chapados e adicionar profundidade física.

### 3.2 Raio e Estrutura
- **Containers:** `rounded-[2rem]` até `rounded-[3rem]`. Sem cantos retos.
- **Microinterações:** 
  - Botões com `scale(1.03)` e `cubic-bezier(0.25, 0.46, 0.45, 0.94)`.
  - Camada deslizante interna `<span>` para hover effects.

---

## 4. ESPECIFICAÇÃO DE COMPONENTES: PARALLAX HERO

O Hero deve ser o ponto de impacto máximo da página.

### 4.1 Implementação Técnica (GSAP + ScrollTrigger)
- **Motor:** Sincronização obrigatória do scroll com o progresso visual.
- **Presets de Movimento:**
  - `scrub: 1` ou `1.5` para peso de luxo.
  - `power3.out` para o easing principal.
- **Estética Brutalista:** Elementos de UI (scanners, coordenadas) que reagem ao scroll com camadas de parallax independentes.

---

## 5. ARQUITETURA DE SEÇÕES (ORDEM FIXA)
1. NAVBAR (Transparente -> Glassmorphism)
2. HERO (Cinematográfico / Parallax)
3. FEATURES (Grid Industrial)
4. FILOSOFIA (Texto Editorial Largo)
5. PROTOCOLO (Checklist Técnico)
6. PLANOS (Cards de Precisão)
7. FOOTER (Minimalista)

---

## 6. REQUISITOS TÉCNICOS DE STACK
- **Framework:** React 19
- **Estilização:** Tailwind v3.4.17
- **Animação:** GSAP 3 + ScrollTrigger
- **Ícones:** Lucide React
- **Imagens:** URLs reais Unsplash (Jamais placeholders)
