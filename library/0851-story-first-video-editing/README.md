<div align="center">

# 🎬 Story-First Video Editing

### A free, open-source **taste layer** for AI video editing

*Your agent can already cut. This teaches it to cut like an editor.*

![License](https://img.shields.io/badge/license-MIT-blue?style=for-the-badge)
![Skill](https://img.shields.io/badge/Claude-Skill-D97757?style=for-the-badge)
![Editor](https://img.shields.io/badge/Palmier%20Pro-MCP%20Ready-1a1a1a?style=for-the-badge)
![Version](https://img.shields.io/badge/version-1.0-brightgreen?style=for-the-badge)
[![Stars](https://img.shields.io/github/stars/Fred-In-tech/Professional-editing-skill-for-Claude-palmier-pro-premiere-pro-and-davinchi-resolve-?style=for-the-badge&color=yellow)](https://github.com/Fred-In-tech/Professional-editing-skill-for-Claude-palmier-pro-premiere-pro-and-davinchi-resolve-/stargazers)

[Quick Start](#-quick-start-palmier-pro--claude) · [What It Does](#-what-it-does) · [Customize](#-make-it-yours) · [Why](#-why-this-exists)

</div>

---

## 🤖 The problem

AI agents can now operate a real video editor. [**Palmier Pro**](https://www.palmier.io/) — a free, open-source editor built for AI — exposes its timeline to Claude, Codex, and Cursor through a local MCP server. Your agent can trim, reorder, caption, and generate footage directly inside your project.

What it *doesn't* come with is **taste**.

Out of the box, an agent edits like a machine: technically clean, creatively flat. Shots linger. Cuts miss the beat. Every project gets the same treatment whether it's a wedding film or a TikTok. The result is footage that's been *assembled*, not *directed*.

This skill is the missing layer. 🎯

> Built from the real working principles we use at [**Freddyville Media**](https://freddyvillemedia.com/), a Houston video production company — not theory.

---

## ✨ What it does

Install it once, and every AI edit follows these rules automatically:

| | Rule | What it means |
|:--:|---|---|
| 📖 | **Story first** | Every edit is built on an arc — hook → build → climax → close. Never random assembly. |
| ⚡ | **Intent-driven pacing** | Sales content cuts fast and rhythmic. Story content breathes. The agent picks correctly. |
| ✂️ | **Cut discipline** | 2–3s for social, 2–4s for narrative. Hard caps that kill amateur lingering. |
| 🥁 | **Beat-accurate cutting** | Cuts land on the beat — especially drops. The #1 tell of an amateur edit, eliminated. |
| 🚫 | **Transition taste** | Hard cuts and immersive transitions in. Slides, swipes, and gimmick packs out. |
| ✅ | **Checkpoint workflow** | You approve the story pass, rough cut, and grade — instead of one big reveal at the end. |

---

## 🚀 Quick start (Palmier Pro + Claude)

```bash
git clone https://github.com/Fred-In-tech/Professional-editing-skill-for-Claude-palmier-pro-premiere-pro-and-davinchi-resolve-.git
```

**1. 📥 Get the editor**
Download [Palmier Pro](https://www.palmier.io/) — free and open source for macOS. Open a project and it exposes a local MCP server for agents.

**2. 🔌 Connect your agent**
In Palmier Pro: **Help → MCP Instructions**. Works with Claude Desktop, Claude Code, Codex, and Cursor.

**3. 🧠 Install the skill**
In Claude: **Settings → Capabilities → Skills → Upload skill**, then select the `.skill` file (or the `SKILL.md`).

**4. 🎬 Edit**
Ask Claude to cut your project. It now works on your actual timeline with a real editor's judgment — checking in with you at every checkpoint.

> 💡 **Editing somewhere else?** The framework is plain markdown. Point any agent at `SKILL.md` as a rules file, or follow it yourself in Premiere Pro, Resolve, or CapCut. The principles are editor-agnostic.

---

## 🎨 Make it yours

Taste is personal. This ships with professional defaults, but the real power comes from making it *your* editing DNA.

Open `SKILL.md`, scroll to **Make It Yours**, and fill in:

- 🎨 **Your signature color grade** — reference film, warmth, contrast, LUTs
- ⭐ **Your north star creators** — whose energy you're aiming at, per content type
- 🚷 **Your banned list** — transitions, effects, and habits you never want to see
- 🔊 **Your audio mix** — dialogue vs. music levels, natural sound, silence as a beat
- 🔤 **Your fonts** — typefaces for captions and creative text

Five minutes of writing turns a generic framework into an agent that edits like *you*.

---

## 💭 Why this exists

I run a video production company and started handing edits to AI agents inside Palmier Pro.

The cuts came back competent and taste-less — because my taste lived only in my head. Every project meant re-explaining the same things: cut on the beat, don't open a wedding film like a commercial, no swipe transitions, ever.

So I wrote it down. Once.

This is the generalized version of that document, shared so anyone with a free editor and an AI agent can produce work that feels **directed**, not generated. 🎥

---

## 🤝 Contributing

Fork it, tune it, open a PR. Especially interested in:

- 🎞️ Genre-specific presets (documentary, sports, real estate, gaming)
- 🛠️ Adaptations for other agent-operable editors
- 📐 Refinements to the cut-length and pacing rules from working editors

---

## 📄 License

**MIT** — use it, fork it, sell work made with it, build your own taste on top of it.

*Palmier Pro is a separate project under its own open-source license.*

---

<div align="center">

**Created by Fred** · [Freddyville Media](https://freddyvillemedia.com/) 🎥

*If this improved your edits, a ⭐ helps others find it.*

</div>
