<div align="center">
<br />

# 🎬 IniMotion Lyrics

### Multi-World "Found Lyrics" Kinetic Typography Engine & Universal AI Agent Skill for Remotion

[![License: MIT](https://img.shields.io/badge/License-MIT-fbbf24.svg?style=flat-square)](LICENSE)
[![Remotion](https://img.shields.io/badge/Remotion-4.0-38bdf8.svg?style=flat-square)](https://remotion.dev)
[![Format](https://img.shields.io/badge/Output-1080×1920%20@%2060fps-ff2e4c.svg?style=flat-square)](#-quick-start)
[![Agent Skill](https://img.shields.io/badge/AI%20Agent%20Skill-SKILL.md-22c55e.svg?style=flat-square)](#-install-as-an-ai-agent-skill)

<p align="center">
  <strong>IniMotion Lyrics</strong> turns any song into an expressive <strong>1080×1920 @ 60fps</strong> vertical video where every lyric line is <em>found, typed, or highlighted</em> inside a different dense, authentic real-world text environment — driven by 3D macro camera choreography, <strong>Dark ↔ Light</strong> editorial contrast, tactile optical FX, and real 60fps audio reactivity.
</p>

</div>

---

## ✨ Why IniMotion Lyrics?

**IniMotion Lyrics** is built around the **"Found Lyrics / Hidden in Plain Sight"** storytelling approach — turning every song into a visual journey where lyrics are discovered inside real, tactile media:

- **15+ Dense Real-World Text Environments** — Screenplays, aged broadsheet newspapers, clinical medical reports, midnight phone notes, printed poetry books, urban LED billboards, realistic WhatsApp chats, sports league standings, wedding/RAB cost receipts, handwritten ruled notebooks, search engines with **Skeleton Shimmer**, code editors with IntelliSense, redacted archival epilogues, and vinyl players.
- **Dark ↔ Light Editorial Rhythm** — Alternates tactile warm print paper (`#E8DFCE`, `#EFE7D8`, `#EBF1F6`) with deep OLED dark worlds (`#06080C`, `#0B141A`) for maximum retention and emotional pacing.
- **3D Macro Virtual Camera (`CameraRig`)** — Perspective 3D sweeps, Graph-Editor `whip` / `snapOut` transitions, organic handheld drift, automatic motion blur on fast pans, and musical bass micro-punches from real audio envelopes.
- **Tactile Optical FX (`TactileFX` & `OpticalFX`)** — Tilt-shift f/1.4 macro bokeh, 35mm film grain, fibrous paper texture, LED pixel dot-matrix, animated hand-drawn SVG circles/strikes, mouse cursor, skeleton shimmer loading, and non-dominant bottom watermark.
- **100% Ready-to-Use Starter + Universal AI Skill** — Works both as a standalone Remotion studio project **and** as a universal `SKILL.md` for AI coding agents.

---

## 📋 Prerequisites

Before starting, make sure you have:
- **Node.js** `>= 20.19.0`
- **FFmpeg** installed and available in your system `PATH` (required for slicing songs & extracting 60fps audio envelopes)

---

## 🚀 Quick Start

### 1. Clone & Install
```bash
git clone https://github.com/abdullohazis/inimotion-lyrics.git
cd inimotion-lyrics
npm install
```

### 2. Preview the Built-In Demo in Remotion Studio
```bash
npm run dev
```
Open Remotion Studio in your browser and select **`lyric` → `DemoShowcase`** to preview a copyright-free 3-world demo (*Dark Screenplay → Light Warm Newspaper → Dark LED Billboard*).

### 3. Add Your Own Song
1. Put your `.mp3`, `.mp4`, or `.wav` song inside `public/lyric/`.
2. Fetch official synced lyrics from LRCLIB (free, no API key):
   ```bash
   node scripts/fetch-lyrics.mjs "Song Title Artist Name"
   ```
3. Slice your chosen 35–55s segment & generate the 60fps audio envelope (`AUDIO_RMS` + `AUDIO_BASS`):
   ```bash
   node scripts/prep-lyric-audio.mjs my-song --input "public/lyric/my-song.mp3" --start 90 --duration 48
   ```
4. *(Recommended for `.mp4` music videos or live tracks)* Verify exact word timestamps via Whisper WebGPU:
   ```bash
   node scripts/transcribe.mjs lyric/my-song --audio audio.wav --model small --lang id
   ```
5. Build your scenes under `src/videos/lyric/my-song/` importing from `src/kits/inimotion-lyrics`, register in `src/Root.tsx`, preview in `npm run dev`, and render when final!

---

## 🤖 Install as an AI Agent Skill

Works with any AI coding agent that reads `SKILL.md` — including **Antigravity**, **Claude Code**, **Cursor**, **Windsurf**, **Codex CLI**, and **OpenCode**.

Copy this repo (or symlink it) into your project's skills folder:
```bash
# Example inside your Remotion project:
git clone https://github.com/abdullohazis/inimotion-lyrics.git .agents/skills/inimotion-lyrics
```
Then simply prompt your agent:
> *"Using the `inimotion-lyrics` skill, create a multi-world Found Lyrics video for `public/lyric/my-song.mp3`."*

The agent will automatically follow [`SKILL.md`](SKILL.md), [`references/worlds-catalog.md`](references/worlds-catalog.md), and [`references/visual-laws.md`](references/visual-laws.md) — including Whisper sync verification, Dark ↔ Light contrast, safe macro framing, zero layout shift, and preview-first handoff.

---

## 🌍 Built-In Worlds Catalog (15+ Archetypes)

| Mode | Worlds Included |
|---|---|
| **Dark Worlds** | Shooting Script / Screenplay · Midnight Phone Notes · Urban Night LED Billboard · Source Code Cameo (IntelliSense + Ghost Text) · Redacted Archival Epilogue · Street Banner & Stickers · Authentic Dark WhatsApp Chat · Vinyl & Live Waveform Player |
| **Light Worlds** | Warm Aged Broadsheet Newspaper · Crisp Clinical Medical Form · Warm Ivory Poetry Book Spread · Clean Search Engine (with Skeleton Shimmer) · Thermal / RAB Cost Receipt · Sports League Standings Table · Handwritten Ruled Notebook (`Caveat`) |

See [`references/worlds-catalog.md`](references/worlds-catalog.md) for full details and ideas for inventing custom worlds per song.

---

## 🛠 Scripts & Kit Reference

| Path | Purpose |
|---|---|
| `src/kits/inimotion-lyrics/` | Reusable modular kit (`CameraRig`, `Layer3D`, `OpticalFX`, `TypedSpan`, `Stabilo`, `TiltShiftLens`, `PaperTexture`, `LedDotMatrix`, `HandCircle`, `HandStrike`, `SkeletonBar`, `MouseCursor`, `WhipBridge`, `LyricWatermark`, `LYRIC_PALETTES`, `LYRIC_FONTS`) |
| `scripts/fetch-lyrics.mjs` | Zero-dep LRCLIB synced & plain lyrics fetcher |
| `scripts/prep-lyric-audio.mjs` | Zero-dep FFmpeg audio slicer + 60fps `AUDIO_RMS`/`AUDIO_BASS` generator |
| `scripts/transcribe.mjs` | Whisper WebGPU word-level timestamp verifier |
| `SKILL.md` | Universal AI Agent Skill instructions |
| `references/visual-laws.md` | 9 battle-tested visual & engineering laws |

---

## 📄 License

Released under the [MIT License](LICENSE).

<div align="center">
  <br />
  <sub>Created by <a href="https://github.com/abdullohazis">@abdullohazis</a> / <strong>@iniabdulloh</strong> · Star ⭐ this repo if it inspired your next lyric edit!</sub>
</div>
