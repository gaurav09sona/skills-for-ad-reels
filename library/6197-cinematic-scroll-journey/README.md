# 🎬 Cinematic Scroll Journey — AI Agent Skill

[![License: MIT](https://img.shields.io/badge/License-MIT-gold.svg)](https://opensource.org/licenses/MIT)
[![Framework: React 18](https://img.shields.io/badge/React-18-blue.svg)](https://react.dev)
[![Engine: Lenis + GSAP](https://img.shields.io/badge/Scroll_Engine-Lenis_%2B_GSAP-purple.svg)](https://lenis.studio)
[![Style: Tailwind CSS v4](https://img.shields.io/badge/Style-Tailwind_v4-06B6D4.svg)](https://tailwindcss.com)
[![Video: All-Intra MP4](https://img.shields.io/badge/Video-All--Intra_Scrubbing-emerald.svg)](https://ffmpeg.org)

An open-source, ultra-advanced AI Agent Skill designed for autonomous AI coding assistants (**Google DeepMind Antigravity**, **Claude Desktop / Artifacts**, **Cursor / Cline**, **OpenAI Code-Interpreter**). 

This skill imparts authoritative guidance, technical architectures, video physics optimization scripts, design token standards, and pre-engineered components to turn **any macro video journey or engineering narrative into a breathtaking, production-grade immersive scrollytelling web experience.**

---

## 🌟 What This Skill Does

When activated, this skill guides AI coding agents to execute a flawless, systematic engineering workflow:
1. **Requirements Gathering & Concept Refinement:** Extracts essential branding constraints, persona adjectives, and visual targets.
2. **AI Video Prompt Synthesis:** Generates high-end continuous 8-second macro video camera journeys across industry verticals for state-of-the-art AI generation models (*Sora, Runway Gen-4, Kling 1.6, Luma Ray 2, Veo 2*).
3. **All-Intra Zero-Lag Video Encoding:** Implements strict FFmpeg conversion techniques to convert predictive H.264 P-frame video streams into dedicated all-intra keyframes for instantaneous, jitter-free scroll-scrubbing.
4. **Lenis + GSAP Scroll Engine Architecture:** Ties scroll momentum directly to video playback time, ensuring fluid inertia without scroll-jacking, memory leaks, or DOM layout shifts.
5. **Editorial Luxury UI/UX Tokens:** Enforces sleek glassmorphism callout cards, typography grids (*Playfair Display & Inter*), kinetic velocity marquees, asymmetric parallax masonry galleries, and fixed bottom curtain footers.
6. **Robust Deployment Validation:** Verifies responsive breakpoint integrity and bundles assets cleanly for Vercel/Netlify instant deployments.

---

## 🏛️ Repository Structure

```
cinematic-scroll-journey/
├── SKILL.md                          # Main operational manual loaded by AI agents
├── skill.json                        # Skill metadata & specification schema
├── LICENSE                           # MIT Open Source License
├── README.md                         # Public repository documentation (this file)
├── references/                       # Comprehensive technical manuals
│   ├── aeris-vapor-example.md        # End-to-end brand implementation blueprint
│   ├── video-prompts.md              # AI macro video prompt library & model parameter guide
│   ├── scroll-engine-architecture.md # Math & mechanics of Lenis + GSAP video sync
│   └── ui-ux-design-tokens.md        # Luxury color palettes, glassmorphism specs & motion curves
├── examples/                         # Copy-paste production TypeScript React components
│   ├── useSmoothScroll.ts            # Lenis RAF ticker integration hook
│   ├── HeroScroller.tsx              # 380vh scroll-to-video timestamp binding component
│   ├── Preloader.tsx                 # Cinematic telemetry boot counter with animation locking
│   └── FooterCurtain.tsx             # Reveal-from-underneath fixed curtain layout
└── scripts/
    └── convert-video.sh              # Bash utility for zero-lag all-intra video encoding
```

---

## 📥 How to Install & Use with AI Agents

### Option 1: Google DeepMind Antigravity / Gemini IDE
Clone or download this folder directly into your standard customizations directory:
```bash
git clone https://github.com/NeelShah1505/cinematic-scroll-journey-skill.git ~/.gemini/config/skills/cinematic-scroll-journey
```
Your agent will automatically discover and load the skill whenever you prompt:
> *"Build an immersive scroll website from a video using the cinematic-scroll-journey skill."*

### Option 2: Claude Desktop, Cursor, Cline, or Custom MCP Agents
Link or copy this folder into your project's `.agents/skills/` or `.cursor/rules/` workspace directory, or instruct your LLM directly:
> *"Please review `SKILL.md` and all documentation inside `references/` before building our immersive motion video website."*

---

## ⚡ Quick Video Asset Preparation (Zero-Lag Scrubbing)

Standard video codecs use compressed predictive frames (P-frames/B-frames). When a web browser tries to scrub backward or forward across these frames via scroll velocity, rendering stalls, resulting in blank screens or stuttering.

Use our bundled tool in `scripts/` to convert any video into an instant-scrubbing **All-Intra MP4**:
```bash
# Make executable
chmod +x scripts/convert-video.sh

# Run on your input video
./scripts/convert-video.sh my_video.mp4 public/video/scrub.mp4
```

---

## 🎨 Sample Production Deployments

| Demo | Description | Live URL |
|---|---|---|
| **AETHER · MOTION** | Autonomous aviation luxury showcase | [aether-motion-ashy.vercel.app](https://aether-motion-ashy.vercel.app) |

---

## 📖 Key Principles Imparted to AI Agents

1. **Never use `overflow-hidden` on `<main>`:** Doing so completely breaks CSS `position: sticky` on child scroll scrubbing containers.
2. **Fixed elements have no document scroll coordinates:** Scrolling programmatically to a fixed footer MUST invoke `lenis.scrollTo(document.body.scrollHeight)` rather than an element ID anchor.
3. **Preloader completion synchronization:** Calling `ScrollTrigger.refresh(true)` after preloader exit animations prevents improper element offsets caused by zero-height pre-render DOM states.
4. **Mobile parallax disabling:** High-velocity vertical translateY parallax is dynamically disabled on mobile viewpoints (`isMobile ? [0, 0] : [-80, 80]`) to ensure clean touch ergonomics without card collisions.

---

## 🤝 Contributing

Contributions, bug reports, and prompt additions are warmly welcomed! 
1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingPrompt`)
3. Commit your Changes (`git commit -m 'Add: deep-space solar array prompt concept'`)
4. Push to the Branch (`git push origin feature/AmazingPrompt`)
5. Open a Pull Request

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for full details. Designed and engineered for high-performance motion design across modern web architectures.
