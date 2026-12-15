# 99 — Module Map

Peta modul ini membantu AI dan user mengetahui file mana yang harus dimuat pada setiap fase workflow.

## Table of Contents

<!-- TOC_START -->

- [Workflow Map](#workflow-map)
- [References Folder](#references-folder)
- [AI Load Order by Context Limit](#ai-load-order-by-context-limit)
- [Sub-Module History](#sub-module-history)
- [Quick Reference](#quick-reference)

<!-- TOC_END -->
---

## Workflow Map

| Fase | Batch | File yang Harus Dimuat | Output Utama |
|------|-------|------------------------|--------------|
| Setup | — | `SKILL.md` | Instruksi utama, workflow, safety |
| Story | A | `01-story-intake.md` | Story Brief |
| Character | B | `02-character-design.md` | Fundamen, model sheet, arc, expressions, demographics, story context |
| Environment | C | `03-environment-world.md` | Environment designs |
| Pre-Production | D–E | `04-pre-production.md` | Screenplay, storyboard, shot list |
| Production | F | `05-production.md` | Visual prompts, camera specs, lighting |
| Post-Production | G | `06-post-production.md` | EDL, color grade, sound, music, delivery |
| Prompts | Any | `07-prompt-bank.md` | Culture, adaptation, depth, production, audio, QC prompts |
| VFX & Animation | H | `10-vfx-animation.md` | VFX shot list, animation workflow, render passes |
| Audio & Music | I | `11-audio-music-scoring.md` | Cue sheet, music score, sound design, voice assets |
| Budget & Distribution | J | `12-budget-legal-distribution.md` | Budget, legal clearance, distribution plan |
| Episodic & Series | K | `13-episodic-series.md` | Series bible, season arc, continuity tracker |
| Reference | Any | `99-module-map.md` | This file |

---

## References Folder

Folder `references/` berisi konten ensiklopedik yang dipisahkan dari modul utama untuk menghemat token:

| File | Isi |
|------|-----|
| `references/02-countries.md` | Database ciri fisik per negara, gaya animasi lokal, template prompt per negara, & expanded country database |
| `references/02-prompts.md` | 500+ prompt siap pakai untuk karakter dari berbagai negara, genre, dan situasi |
| `references/07-culture.md` | Ensiklopedia budaya: pakaian tradisional, tutup kepala, alas kaki, iklim, gestur, transportasi, alat musik, tarian, makanan, rumah, kerajinan, & taboos |
| `references/07-depth.md` | Sistem kedalaman: psychological depth, voice encyclopedia, animation bible, costume bible, age design, world building, color psychology, consistency system |
| `references/07-body-design.md` | Referensi desain tubuh: rambut, tangan, mata, kulit, & seni tubuh |
| `references/07-specialized.md` | Referensi spesialis: historical period, fantasy/sci-fi, religious/spiritual, sound design, lip sync, & character evolution |

**Cara pakai:** Upload `references/` file yang relevan saat AI membutuhkan referensi mendalam. Untuk workflow normal, cukup muat modul utama (`02-character-design.md` atau `07-prompt-bank.md`) — modul-modul tersebut sudah berisi link ke `references/` yang sesuai.

---

## AI Load Order by Context Limit

### Context Limit Tinggi (Claude, GPT-4, Gemini)
Muat semua file sekaligus.

### Context Limit Menengah (GPT-4o dan model ~128K lainnya)
Muat modul aktif + `SKILL.md` + `99-module-map.md`. Hindari upload `02-character-design.md` dan `07-prompt-bank.md` bersamaan dengan modul lain.

### Context Limit Kecil (GPT-4, model lokal, atau model <32K)
Ikuti urutan bertahap:
1. `SKILL.md` + `01-story-intake.md` + `99-module-map.md`
2. `SKILL.md` + `02-character-design.md` (Batch B)
3. `SKILL.md` + `03-environment-world.md` (Batch C)
4. `SKILL.md` + `04-pre-production.md` (Batch D–E)
5. `SKILL.md` + `05-production.md` (Batch F)
6. `SKILL.md` + `06-post-production.md` (Batch G)
7. `SKILL.md` + `07-prompt-bank.md` hanya saat butuh referensi prompt

---

## Sub-Module History

> Catatan: modul karakter (`02`) dan prompt bank (`07`) pernah dipecah menjadi banyak sub-modul. Saat ini keduanya telah digabung kembali menjadi `02-character-design.md` dan `07-prompt-bank.md` agar struktur repo lebih rapi. Jika context limit terlalu ketat, muat file tersebut sendiri atau pecah lagi sesuai kebutuhan.

> Token counts di seluruh dokumentasi ini adalah perkiraan kasar; penggunaan token aktual tergantung pada tokenizer model yang digunakan.

---

## Quick Reference

| Butuh... | Muat... |
|----------|---------|
| Story Brief | `01-story-intake.md` |
| Desain karakter | `02-character-design.md` |
| Environment | `03-environment-world.md` |
| Screenplay | `04-pre-production.md` |
| Shot list | `04-pre-production.md` |
| Sinematografi | `05-production.md` |
| Color grading / sound | `06-post-production.md` |
| Prompt bank | `07-prompt-bank.md` |
| Prompt engineering film | `08-film-prompt-engineering.md` |
| Panduan platform AI | `09-ai-platform-guide.md` |
| VFX & animation | `10-vfx-animation.md` |
| Audio & music scoring | `11-audio-music-scoring.md` |
| Budget, legal & distribution | `12-budget-legal-distribution.md` |
| Episodic & series workflow | `13-episodic-series.md` |
| Production Bible template | `templates/production-bible-template.md` |
| Sample Production Bible | `examples/hujan-di-desa-nenske-production-bible.md` |
