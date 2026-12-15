# Catatan Perubahan

## Table of Contents

<!-- TOC_START -->

- [v1.0 — Stable Open Source Release (2026-07-25)](#v10-stable-open-source-release-2026-07-25)
- [v0.9-beta — Episodic Series, Advanced Prompt Engineering & Sample Production Bible](#v09-beta-episodic-series-advanced-prompt-engineering-sample-production-bible)
- [v0.8-beta — VFX, Audio, Business & Production Bible Template](#v08-beta-vfx-audio-business-production-bible-template)
- [v0.7-beta — Structure Simplification & Super Complete Expansion](#v07-beta-structure-simplification-super-complete-expansion)
- [v0.6-beta — Modular Film Director Rewrite](#v06-beta-modular-film-director-rewrite)
- [v0.1-beta — Original Character Encyclopedia](#v01-beta-original-character-encyclopedia)

<!-- TOC_END -->


## v1.0 — Stable Open Source Release (2026-07-25)

### Added
- **Open-source foundation**: LICENSE (MIT), CONTRIBUTING.md, CODE_OF_CONDUCT.md, SECURITY.md.
- **Professional README**: badges, table of contents, contributing section, disclaimer.
- **Modular film director pipeline**: Batch A–G utama + Batch H–K opsional (VFX, audio/music, budget/legal, episodic series).

### Changed
- **Merged prompt engineering modules**: `modules/08-film-prompt-engineering.md` sekarang berisi basic + advanced prompt engineering (menghapus `modules/14-advanced-prompt-engineering.md`).
- **Re-versioned to v1.0**: semua versi internal sebelumnya (v0.x-beta) dikonsolidasikan menjadi release v1.0.

### Removed
- `modules/14-advanced-prompt-engineering.md` (tergabung ke `modules/08-film-prompt-engineering.md`).

---

## v0.9-beta — Episodic Series, Advanced Prompt Engineering & Sample Production Bible

### Added
- **New module `13-episodic-series.md`**: Workflow film serial, web series, anthology, season bible, continuity tracker, dan release strategy.
- **New module `14-advanced-prompt-engineering.md`**: Teknik prompt engineering lanjut: chain-of-thought, style locking, seed management, batch generation, A/B testing, metadata tagging.
- **Sample Production Bible**: `examples/hujan-di-desa-nenske-production-bible.md` berisi contoh lengkap Production Bible + screenplay + shot list.
- Updated `README.md`, `SKILL.md`, `modules/00-quickstart.md`, dan `modules/99-module-map.md` dengan modul dan contoh baru.

---

## v0.8-beta — VFX, Audio, Business & Production Bible Template

### Added
- **New module `10-vfx-animation.md`**: VFX & animation pipeline lengkap (particle FX, simulation, compositing, render passes, AI tools).
- **New module `11-audio-music-scoring.md`**: Audio design, music scoring, sound design, voice/dialogue pipeline, AI audio tools.
- **New module `12-budget-legal-distribution.md`**: Film budgeting, legal clearance, contracts, distribution strategy, festival & marketing.
- **New `templates/production-bible-template.md`**: Templat Production Bible + screenplay + master shot list siap pakai.
- Updated `README.md`, `SKILL.md`, and `modules/99-module-map.md` dengan daftar modul baru.

---

## v0.7-beta — Structure Simplification & Super Complete Expansion

### Changed
- **Merged 02a–02e**: `modules/02a-character-fundamentals.md`, `02b-character-assets.md`, `02c-character-arcs.md`, `02d1-character-expressions-hands.md`, `02d2-character-demographics.md`, dan `02e-character-story-context.md` digabung menjadi satu file `modules/02-character-design.md`.
- **Merged 07a–07d3b**: Seluruh sub-modul prompt bank digabung menjadi satu file `modules/07-prompt-bank.md`.
- **Simplified module list**: Struktur sekarang rapi dari `00` hingga `09` tanpa sub-sub-modul membingungkan.
- **Updated references**: `README.md`, `SKILL.md`, `modules/99-module-map.md`, `modules/00-quickstart.md`, `modules/01-story-intake.md`, dan `modules/06-post-production.md` sudah diperbarui ke file baru.

### Added
- **New AI Platform Guide**: `modules/09-ai-platform-guide.md` covering Claude, ChatGPT, Gemini, Midjourney, Sora, Runway, ElevenLabs, Suno, Udio, and more.
- **Platform-specific prompt examples**: Sora/Runway video prompt dan ElevenLabs voice settings example.
- **Context limit documentation**: README.md, SKILL.md, dan modules/99-module-map.md sekarang menyertakan panduan context limit dan strategi upload.

---

## v0.6-beta — Modular Film Director Rewrite

### Added
- **Modular architecture**: single `SKILL.md` dipecah menjadi 17 modul di `modules/`.
- **Film pipeline lengkap**:
  - `modules/01-story-intake.md` — Story & universe intake
  - `modules/04-pre-production.md` — Screenplay, storyboard, shot list
  - `modules/05-production.md` — Cinematography, camera, lighting
  - `modules/06-post-production.md` — Editing, color, sound, delivery
- **Module map**: `modules/99-module-map.md` untuk referensi cepat.
- **Troubleshooting section** di `SKILL.md` dan `README.md`.
- **End-to-end mini example** di `SKILL.md` dan modul 04/05/06.
- **Table of Contents** di modul 01, 04, 05, 06, 99.
- **CHANGELOG.md** ini.

### Changed
- `SKILL.md` sekarang menjadi master workflow, bukan lagi ensiklopedia karakter.
- Konten desain karakter dari versi awal dipindah ke modul `02a`–`02e`.
- Bank prompt dari versi awal dipindah ke modul `07a`–`07d3`.
- `README.md` diperbarui dengan daftar modul baru dan panduan context limit.

### Removed
- `SKILL.legacy.md` dihapus dari working tree (tersimpan di git history).

### Migration Guide
- Jika Anda menggunakan versi awal, konten karakter sudah digabung ke dalam `modules/02-character-design.md`.
- Bank prompt sudah digabung ke dalam `modules/07-prompt-bank.md`.
- Untuk workflow film lengkap, mulai dari `SKILL.md` dan ikuti Batch A → G.
- Lihat `modules/99-module-map.md` untuk mengetahui file mana yang harus dimuat.

---

## v0.1-beta — Original Character Encyclopedia

- Single-file `SKILL.md` berisi ensiklopedia desain karakter.
- Fitur utama: desain karakter kartun/realistis per negara, model sheet, voice casting, wardrobe, props, dll.