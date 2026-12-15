# ndik-movie-skill 🎬

An AI Agent Skill (`SKILL.md` + ready-to-run Python/Blender pipeline) for generating **Ricks Clips** style vertical 3D stickman animated YouTube Shorts (9:16, 540×960, 24 fps) completely from code.

It combines **2D cartoon cutout characters** (thick black marker outlines, expressive faces, custom badges, Bezier noodle limbs) inside **glossy 3D Blender 5.x EEVEE environments** with **Google TTS** voiceover, procedural sound effects, emissive bloom, and word-by-word pop subtitles.

---

## ✨ Features

- **Hybrid 2D Cutout + 3D EEVEE Aesthetic:** Characters are generated as crisp `900×1300` RGBA 2D sprites with `Pillow` and mounted on alpha-clipped planes inside reflective 3D rooms (checkerboard glossy floors, beveled metallic wall panels, dynamic lighting).
- **Built-in Themes & Presets:**
  - 🚀 **Sci-Fi (`space`):** Spaceship bathroom with zero-G floating toilet paper, Earth horizon glowing outside the window, exterior *Lodestar* hull, and water jets freezing into glittering ice-crystal stars.
  - 👻 **Horror (`horror`):** Night-shift security corridor with flickering fluorescent lights, pulsing red emergency lamp, rattling heavy door with 3 knocks (`TOK!`), and a *Doppelgänger* window jumpscare.
- **Zero-API-Key Voiceover & Audio:** Fetches natural speech segments via Google Translate TTS (`translate.google.com/translate_tts`), trims silences, aligns exact timestamps, and synthesizes procedural `.wav` sound effects (water flush, vacuum hiss, crystal chimes, sub-bass horror drone, door knocks, heartbeat, jumpscare stinger).

---

## 🛠️ Prerequisites

Make sure the following are installed on your Linux/macOS system:

- **Blender 4.2+ / 5.x** (`blender` in `PATH`)
- **FFmpeg** (`ffmpeg` and `ffprobe` in `PATH`)
- **Python 3.10+** with `Pillow` (`pip install Pillow`)

---

## 📦 Installation as an Agent Skill

Clone this repository directly into your `~/.agents/skills/` (or `~/.claude/skills/`) directory:

```bash
git clone https://github.com/andywijaya15/ndik-movie-skill.git ~/.agents/skills/ndik-movie-skill
```

Once installed, your coding agent (Antigravity, Claude Code, Gemini CLI, Codex) will automatically discover `ndik-movie-skill` whenever you ask to create a Ricks Clips style 3D stickman video or invoke `/ndik-movie-skill`.

---

## 🚀 Quick Start (Standalone CLI Usage)

You can also run the 4-stage pipeline directly from the terminal:

```bash
# 1. Generate Google TTS narration & procedural sound effects
python3 scripts/tts_and_sfx.py --theme horror --out-dir ./build_horror

# 2. Generate 2D cartoon stickman cutout sprites & props
python3 scripts/make_sprites.py --theme horror --out-dir ./build_horror/sprites

# 3. Render 3D animation frames in Blender EEVEE (use --test-frames first for a fast 4-frame check)
blender -b --factory-startup -P scripts/build_scene.py -- --theme horror --work-dir ./build_horror

# 4. Add emissive bloom, word-by-word pop subtitles, and mux final MP4
python3 scripts/postprocess.py --theme horror --work-dir ./build_horror --output ./horror_short.mp4
```

Switch `--theme horror` to `--theme space` to build the Sci-Fi Space Toilet short.

---

## 📂 Repository Structure

```text
ndik-movie-skill/
├── SKILL.md                  # Agent skill definition & workflow rules
├── README.md                 # Documentation & CLI quick start
└── scripts/
    ├── tts_and_sfx.py        # Stage 1: Google TTS fetcher & procedural WAV SFX synthesizer
    ├── make_sprites.py       # Stage 2: 2D cartoon stickman & prop sprite generator (Pillow)
    ├── build_scene.py        # Stage 3: Blender 5.x EEVEE 3D environment & camera animation
    └── postprocess.py        # Stage 4: Screen-space bloom, Shorts pop subtitles & FFmpeg muxer
```
