<div align="center">

# NEXORA — Claude AI Connector Skill

**Latest-first release repository for the NEXORA Anime 3D Director Claude Skill.**

[![Latest Release](https://img.shields.io/github/v/release/razzaqinspires/claude-ai-connector-skill?display_name=tag&label=latest%20release)](https://github.com/razzaqinspires/claude-ai-connector-skill/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/razzaqinspires/claude-ai-connector-skill/total)](https://github.com/razzaqinspires/claude-ai-connector-skill/releases)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

### LATEST STABLE — v1.9.0

<a href="https://github.com/razzaqinspires/claude-ai-connector-skill/releases/latest/download/NEXORA-Claude-Skill-latest.zip"><strong>⬇ DOWNLOAD LATEST CLAUDE SKILL (.ZIP)</strong></a>

<a href="https://github.com/razzaqinspires/claude-ai-connector-skill/releases/latest">Release notes and version history</a>

</div>

---

## Start here — always use the latest version

| Need | Use this |
|---|---|
| Install/update the Skill in Claude | **[Download the latest Skill ZIP](https://github.com/razzaqinspires/claude-ai-connector-skill/releases/latest/download/NEXORA-Claude-Skill-latest.zip)** |
| See the current release and notes | [Latest GitHub Release](https://github.com/razzaqinspires/claude-ai-connector-skill/releases/latest) |
| Clone the latest repository source | `git clone https://github.com/razzaqinspires/claude-ai-connector-skill.git` |

The default `main` branch contains the current release source. The GitHub Release marked **Latest** carries the ready-to-upload Claude Skill ZIP. The stable asset name stays `NEXORA-Claude-Skill-latest.zip`, so the download URL does not need to change with every version.

## What is NEXORA?

NEXORA is a Claude Skill for planning and producing anime-style 3D animation projects. It coordinates creative direction and the bundled production scripts for project intake, character and scene planning, dialogue, voice direction, lip-sync inputs, choreography, camera direction, audio, rendering integrations, and quality checks.

### Production modes

- **Zero-Asset:** begin with a prompt and use available local/procedural capabilities; external media generation is only used when a compatible tool or provider is actually available.
- **Hybrid Asset:** combine supplied character, voice, music, reference, motion, or environment assets with generated missing components.
- **Full Asset:** organize and use supplied models, motion, dialogue, music, and timing data while preserving source media.

## Install in Claude

1. Download **NEXORA-Claude-Skill-latest.zip** from the Latest Release link above.
2. In Claude, open the Skills area and choose the option to upload a Skill.
3. Upload the downloaded ZIP.
4. Start a conversation and ask Claude to use the NEXORA Anime 3D Director Skill.

The ZIP is a Claude Skill package with `SKILL.md` at its root. Do not upload the whole Git repository ZIP in place of the release asset.

## Important capability boundaries

A Skill provides instructions and bundled resources; it does not independently grant terminal access, network access, a GPU, model weights, API credentials, or control of external desktop applications. Actual 3D rendering, Whisper transcription, Rhubarb alignment, MediaPipe pose extraction, external generation, neural TTS, or DaVinci Resolve operations depend on the relevant runtime, software, models, and permissions being available. NEXORA must report unavailable or untested stages instead of claiming they completed.

The v1.9.0 package has passed its release-package integrity checks and offline regression checks. Integrations that require external applications, models, credentials, or a full 3D rendering environment are documented but are not represented as end-to-end verified by that package audit. See `docs/RELEASE_AUDIT_v1.9.0.md` and `docs/COMPLETE_CAPABILITY_MATRIX.md`.

## Repository layout

- `SKILL.md` — Claude Skill instructions.
- `scripts/` — production, validation, audio, lip-sync, motion, and integration scripts.
- `web/` — browser-side animation and cinematic helpers.
- `docs/` — setup, contracts, integrations, capabilities, and validation reports.
- `examples/` — example prompts, motion plans, subtitles, and mapping data.
- `release-assets/` — the ready-to-upload latest Skill ZIP and SHA-256 checksum.

## For contributors

The repository intentionally prioritizes the latest usable Skill package rather than a catalogue of every historical ZIP. The ready-to-upload release asset is the single stable download target. Source updates should be committed to `main`, followed by a versioned GitHub Release marked **Latest** and an updated `NEXORA-Claude-Skill-latest.zip` asset.

See [PUBLISHING.md](PUBLISHING.md) for the release workflow.

---

<div align="center">
<strong>Need the Skill? Download the latest release — not the repository source archive.</strong>
</div>
