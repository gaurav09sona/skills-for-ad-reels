# 🎬 GSAP Skill for Claude

> A production-grade Claude skill that gives Claude deep, accurate knowledge of the entire **GSAP v3 animation library** — including all 34 plugins, every ease, every API method, and the most common pitfalls to avoid.

[![GSAP Version](https://img.shields.io/badge/GSAP-v3.14.2-88CE02?style=flat-square&logo=greensock)](https://gsap.com)
[![Claude Skill](https://img.shields.io/badge/Claude-Skill-CC785C?style=flat-square)](https://claude.ai)
[![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](LICENSE)

---

## 🤔 What Is This?

This is a **Claude Skill** — a structured knowledge file that teaches Claude exactly how to use GSAP before writing any animation code. Instead of Claude guessing at GSAP syntax, it:

1. Reads the skill and identifies the right plugin for the job
2. Fetches the live GSAP documentation link for that plugin
3. Applies correct, production-ready patterns from 2,000+ lines of curated knowledge
4. Avoids the most common GSAP mistakes automatically

**Built from reading every single page of the GSAP v3 documentation** — docs, resources, all 34 plugins, all eases, cheatsheet, accessibility guide, React guide, SVG guide, ScrollTrigger mistakes, common mistakes, keyframes, position parameter, and more.

---

## ✨ What It Covers

| Category | Coverage |
|----------|----------|
| **Core** | Tween, Timeline, all 30+ special properties, control methods |
| **Scroll** | ScrollTrigger (all 40+ config options), ScrollSmoother, ScrollToPlugin |
| **Text** | SplitText (v3.13+ features), ScrambleText, TextPlugin |
| **SVG** | DrawSVG, MorphSVG, MotionPath, MotionPathHelper |
| **UI** | Flip, Draggable, InertiaPlugin, Observer |
| **Physics** | Physics2D, PhysicsProps |
| **Eases** | All core eases, EasePack, CustomEase, CustomBounce, CustomWiggle, SlowMo, RoughEase, ExpoScaleEase, SteppedEase |
| **Internal Plugins** | AttributesPlugin, ModifiersPlugin, SnapPlugin, EndArrayPlugin |
| **Rendering** | PixiPlugin, EaselPlugin |
| **Dev Tools** | GSDevTools, MotionPathHelper |
| **React** | useGSAP hook, contextSafe, component patterns, exit animations |
| **Performance** | quickSetter, quickTo, ticker, lag smoothing |
| **Accessibility** | prefers-reduced-motion, FOUC prevention, SplitText aria |
| **Patterns** | Staggers, Keyframes, Position Parameter, gsap.context(), matchMedia() |
| **Mistakes** | 8 GSAP + 10 ScrollTrigger documented pitfalls with fixes |

---

## 📁 File Structure

```
gsap-skill/
├── SKILL.md                     # Main skill — Claude reads this first (1,173 lines)
│   ├── Plugin Selector Table    # 34 plugins → correct doc URL
│   ├── Installation guide
│   ├── Core Tween reference
│   ├── Timeline + Position Parameter
│   ├── ScrollTrigger (full)
│   ├── ScrollSmoother
│   ├── SplitText
│   ├── Flip Plugin
│   ├── All Eases
│   ├── CSS Plugin + transforms
│   ├── Staggers + Keyframes
│   ├── Utility Methods (all 17)
│   ├── quickSetter + quickTo
│   ├── Ticker
│   ├── matchMedia() + accessibility
│   ├── gsap.context() cleanup
│   ├── React integration (full)
│   ├── SVG animation guide
│   └── Common mistakes (18 total)
│
├── references/
│   └── plugins-deep.md          # Deep plugin reference (880 lines)
│       ├── ScrollTrigger (all 40+ properties + all static methods)
│       ├── Draggable (all properties + static methods)
│       ├── InertiaPlugin (velocity tracking, snap, duration config)
│       ├── Observer (all 20+ callbacks)
│       ├── MotionPath (all config + helper methods)
│       ├── SplitText (all config options)
│       ├── Flip (all config + Flip.fit + Flip.batch)
│       ├── Physics2D + PhysicsProps
│       ├── GSDevTools (keyboard shortcuts, config)
│       ├── EaselPlugin (ColorFilter, ColorMatrixFilter)
│       ├── PixiPlugin (colors, filters, directional rotation)
│       ├── ScrollToPlugin (autoKill, offset, config)
│       ├── CSSRulePlugin (deprecated, CSS variables alternative)
│       ├── Internal Plugins (Attributes, EndArray, Modifiers, Snap)
│       └── EasePack (RoughEase, SlowMo, ExpoScaleEase, CustomBounce, CustomWiggle)
│
├── README.md                    # This file
├── INSTALL.md                   # Installation guide
├── CHANGELOG.md                 # Version history
└── LICENSE                      # MIT License
```

---

## 🚀 Quick Install

### Option 1: Download `.skill` file (Easiest)

1. Download `gsap.skill` from the [Releases](../../releases) page
2. In Claude.ai, go to **Settings → Skills**
3. Click **Install Skill** and upload `gsap.skill`
4. Done — Claude now has full GSAP knowledge

### Option 2: Clone and install manually

```bash
git clone https://github.com/YOUR_USERNAME/gsap-skill.git
```

Then follow [INSTALL.md](INSTALL.md) for detailed setup instructions.

---

## 💡 How It Works

When you ask Claude anything related to GSAP, it will:

```
User: "Create a scroll-triggered text reveal animation"

Claude:
1. Reads SKILL.md → identifies ScrollTrigger + SplitText needed
2. Fetches https://gsap.com/docs/v3/Plugins/ScrollTrigger/
3. Fetches https://gsap.com/docs/v3/Plugins/SplitText/
4. Writes production-ready code with correct API, accessibility, cleanup
```

**Without the skill**: Claude might use wrong syntax, miss `registerPlugin()`, forget cleanup, use deprecated APIs, or apply animations that break on mobile.

**With the skill**: Every animation follows the official docs, avoids documented pitfalls, includes accessibility patterns, and uses the right plugin for the job.

---

## 🎯 Example Prompts

These all trigger the skill automatically:

```
"Add ScrollTrigger animations to my landing page"
"Make text animate in letter by letter on scroll"
"Create a smooth horizontal scroll section"
"Build a particle system with GSAP"
"Animate SVG paths drawing on"
"Create a Flip layout transition"
"Add GSAP to my React component"
"Make elements drag and throw with momentum"
"Morph this SVG circle into a star"
"Create a parallax effect with data-speed"
"Build a scroll-pinned animation sequence"
"Scramble text effect on hover"
```

---

## 🔗 All Documentation Links Inside the Skill

The skill embeds direct links to every relevant GSAP page:

| Resource | Link |
|----------|------|
| GSAP Docs Home | https://gsap.com/docs/v3/ |
| Installation | https://gsap.com/docs/v3/Installation |
| Cheatsheet | https://gsap.com/cheatsheet |
| Tween | https://gsap.com/docs/v3/GSAP/Tween |
| Timeline | https://gsap.com/docs/v3/GSAP/Timeline |
| CSS Plugin | https://gsap.com/docs/v3/GSAP/CorePlugins/CSS |
| Eases | https://gsap.com/docs/v3/Eases |
| ScrollTrigger | https://gsap.com/docs/v3/Plugins/ScrollTrigger/ |
| ScrollSmoother | https://gsap.com/docs/v3/Plugins/ScrollSmoother/ |
| SplitText | https://gsap.com/docs/v3/Plugins/SplitText/ |
| Flip | https://gsap.com/docs/v3/Plugins/Flip/ |
| Draggable | https://gsap.com/docs/v3/Plugins/Draggable/ |
| MorphSVG | https://gsap.com/docs/v3/Plugins/MorphSVGPlugin |
| DrawSVG | https://gsap.com/docs/v3/Plugins/DrawSVGPlugin |
| MotionPath | https://gsap.com/docs/v3/Plugins/MotionPathPlugin |
| Observer | https://gsap.com/docs/v3/Plugins/Observer/ |
| InertiaPlugin | https://gsap.com/docs/v3/Plugins/InertiaPlugin/ |
| React (useGSAP) | https://gsap.com/resources/React |
| SVG Guide | https://gsap.com/resources/svg |
| Accessibility | https://gsap.com/resources/a11y |
| Common Mistakes | https://gsap.com/resources/mistakes |
| ST Mistakes | https://gsap.com/resources/st-mistakes |
| Position Parameter | https://gsap.com/resources/position-parameter |
| Keyframes | https://gsap.com/resources/keyframes |

---

## 📊 Skill Stats

| Metric | Value |
|--------|-------|
| Total lines | 2,053 |
| SKILL.md lines | 1,173 |
| Deep reference lines | 880 |
| Plugins covered | 34 |
| Doc links embedded | 60+ |
| GSAP version | v3.14.2 |

---

## 🛠️ Contributing

Found an outdated API? Missing a pattern? PRs welcome!

1. Fork the repo
2. Edit `SKILL.md` or `references/plugins-deep.md`
3. Test with Claude by asking GSAP questions
4. Submit a PR with what changed and why

Please keep the doc links up to date when GSAP releases new versions.

---

## 📄 License

MIT — use freely, attribution appreciated.

---

## 🙏 Credits

- **GSAP** by [GreenSock](https://gsap.com) — the animation library that inspired this skill
- Documentation sourced from https://gsap.com/docs/v3/ (v3.14.2)
- Built for use with [Claude](https://claude.ai) by Anthropic
