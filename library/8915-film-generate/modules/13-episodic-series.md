# 13 — Episodic & Series Workflow

Modul ini menangani produksi film serial, web series, anthology, atau multi-episode arcs. Fokus: menjaga konsistensi cerita, karakter, dan visual di banyak episode sekaligus membuat setiap episode tetap memiliki arc sendiri.

## Table of Contents

<!-- TOC_START -->

- [Peran Modul Ini](#peran-modul-ini)
- [Kapan Menggunakan](#kapan-menggunakan)
- [Batch K — Series Intake](#batch-k-series-intake)
- [Episode Breakdown](#episode-breakdown)
- [Series Production Pipeline](#series-production-pipeline)
- [Release Strategy](#release-strategy)
- [Output Batch K — Series Package](#output-batch-k-series-package)
- [Safety & Quality Notes](#safety-quality-notes)
- [Mini Example — "Hujan di Desa Nenske: The Series"](#mini-example-hujan-di-desa-nenske-the-series)
- [Next Gate](#next-gate)

<!-- TOC_END -->
---

## Peran Modul Ini

Gunakan modul ini saat user ingin membuat film serial atau episodic content. Modul ini memetakan workflow A–G ke skala serial dengan menambahkan lapisan perencanaan season, episode, dan continuitas.

---

## Kapan Menggunakan

- Web series (YouTube, streaming platform, social media)
- TV series atau miniseries
- Anthology series (episode per episode punya cerita berbeda)
- Multi-episode narrative arcs
- Franchise / spin-off

---

## Batch K — Series Intake

### K1 — Identitas Serial

Tanyakan ke user (maks 7 per pesan):

1. **Format serial**: Limited series / Ongoing series / Anthology / Mini-series
2. **Jumlah episode target**: [contoh: 6 episode x 15 menit]
3. **Durasi per episode**: [1–10 menit / 15–30 menit / 45–60 menit]
4. **Release pattern**: Weekly / All-at-once (binge) / Daily
5. **Platform utama**: YouTube / Netflix-style / TikTok/Reels / TV
6. **Arc utama serial**: [over-arching story across episodes]
7. **Tone per episode**: [consistent atau varied per episode]

### K2 — Series Bible

```markdown
# SERIES BIBLE — [Judul Serial]

## Identitas
- Format: [Limited / Ongoing / Anthology]
- Total episodes: [jumlah]
- Durasi per episode: [durasi]
- Release: [weekly / binge / daily]
- Platform: [platform]
- Rating target: [rating]

## Logline Serial
[1–2 kalimat]

## Premis Serial
[2–3 kalimat]

## Tema & Pesan Serial
- Tema besar: [tema]
- Pesan: [pesan]
- Emotional journey: [perjalanan emosi audiens]

## Dunia & Aturan
[Era, lokasi, aturan internal, mood visual]

## Target Audience
[Demografi, interest, ekspektasi]
```

### K3 — Season/Episode Arc

**Season Arc Template:**

```markdown
## SEASON ARC — [Judul Season]

### Episode 1 — [Judul]
- **Function**: Pilot / setup
- **Story arc**: [setup dunia & karakter]
- **Cliffhanger**: [jika ada]
- **Key locations**: [lokasi]
- **Guest characters**: [jika ada]

### Episode 2 — [Judul]
- **Function**: Develop conflict
- **Story arc**: [apa yang berkembang]
- **Cliffhanger**: [jika ada]
- **Key locations**: [lokasi]
- **Guest characters**: [jika ada]

[... repeat untuk setiap episode]

### Season Finale
- **Function**: Resolution atau cliffhanger besar
- **Story arc**: [resolusi]
- **Setup season 2**: [jika ada]
```

**Episode Types:**

| Type | Fungsi | Contoh |
|------|--------|--------|
| **Pilot** | Memperkenalkan dunia dan karakter | Episode 1 |
| **Filler** | Karakter development sementara | Episode di tengah season |
| **Rise** | Konflik meningkat | Episode menjelang akhir |
| **Climax** | Episode paling intens | Episode akhir |
| **Teaser** | Hook pendek sebelum episode utama | Trailer / bonus |
| **Recap** | Ringkasan sebelum season baru | Opening season 2 |

### K4 — Continuity & Lore Tracker

**Character Continuity Tracker:**

| Karakter | Episode 1 | Episode 2 | Episode 3 | ... |
|----------|-----------|-----------|-----------|-----|
| Nenske | Khawatir | Bertekad | Lelah tapi kuat | ... |
| Cucu | Sakit | Sedikit sembuh | Sembuh | ... |

**Lore Tracker:**

| Lore Element | Introduced | Status | Notes |
|--------------|------------|--------|-------|
| Payung kayu | Ep 1 | Intact | Simbol perlindungan |
| Rumah sakit desa | Ep 2 | Revealed | Lokasi penting |

**Prop/Costume Continuity:**

| Prop | Episode 1 | Episode 2 | Episode 3 | Notes |
|------|-----------|-----------|-----------|-------|
| Payung | Warna natural | Warna natural | Sedikit rusak | Konsisten |
| Batik Nenske | Motif A | Motif A | Motif A | Jangan ganti |

---

## Episode Breakdown

Setiap episode tetap mengikuti workflow A–G, tetapi dengan scope per episode.

```markdown
# EPISODE BREAKDOWN — [Judul Episode]

## Identitas Episode
- Episode number: [#]
- Title: [judul]
- Function: [pilot / rise / climax]
- Duration: [durasi]
- Main characters: [karakter utama]
- Locations: [lokasi]

## Story Brief (mini)
- Logline: [1 kalimat]
- Three-act summary: [singkat]
- Theme: [tema episode]
- Cliffhanger/ending: [hook ke episode berikutnya]

## Characters in Episode
- [Nama]: [peran, arc di episode ini]

## Environments in Episode
- [Lokasi]: [fungsi]

## Production Notes
- VFX: [efek yang diperlukan]
- Music: [cue penting]
- Guest cast: [jika ada]
```

---

## Series Production Pipeline

```
PHASE 1 — SERIES PLANNING
├── Series Bible
├── Season Arc
├── Character Arcs across episodes
└── Lore/Continuity Tracker

PHASE 2 — PER-EPISODE PIPELINE (A → G)
├── Batch A — Story per episode
├── Batch B — Characters per episode
├── Batch C — Environments per episode
├── Gate 1 — Episode Production Bible Approval
├── Batch D–E — Screenplay & Shot List per episode
├── Gate 2 — Pre-Production Approval
├── Batch F — Visual Prompts per episode
├── Gate 3 — Visual Approval
└── Batch G — Post-Production per episode

PHASE 3 — SEASON ASSEMBLY
├── Episode order final
├── Title sequence / intro
├── Recap / previously-on (jika perlu)
├── Season finale editing
└── Release package
```

---

## Release Strategy

| Release Model | Keuntungan | Cocok Untuk |
|---------------|------------|-------------|
| **Binge (all-at-once)** | Momentum tinggi, social spikes | Streaming, fanbase kuat |
| **Weekly** | Retention, diskusi antar episode | YouTube, series regular |
| **Daily** | Viral potential | Short-form series, TikTok/Reels |
| **Hybrid** | Teaser → weekly → binge finale | Campaign besar |

**Release Calendar Template:**

```markdown
| Week | Content | Platform | Notes |
|------|---------|----------|-------|
| 1 | Teaser trailer | YouTube / Instagram | Build hype |
| 2 | Episode 1 | YouTube | Premiere |
| 3 | Episode 2 | YouTube | Behind-the-scenes |
| 4 | Episode 3 | YouTube | Cast interview |
| 5 | Season finale | YouTube | Q&A live |
```

---

## Output Batch K — Series Package

```markdown
# SERIES PACKAGE — [Judul Serial]

## Series Bible
[Dokumen identitas, tema, dunia]

## Season Arc
[Episode breakdown dan function per episode]

## Character Arcs
[Perjalanan karakter antar episode]

## Continuity Tracker
[Karakter, lore, prop, costume]

## Episode Production Bibles
[One per episode]

## Release Plan
[Calendar dan strategi]

## Marketing Assets
[Poster, trailer, social cuts]
```

---

## Safety & Quality Notes

- Pastikan setiap episode tetap mengikuti safety gate dan rating target serial.
- Jangan biarkan karakter berubah sifat tanpa arc yang jelas antar episode.
- Catat semua lore dan aturan dunia agar tidak kontradiktif di episode berikutnya.
- Untuk serial anak-anak, pastikan cliffhanger tidak terlalu menakutkan.
- Dokumentasikan visual style guide agar episode konsisten.

---

## Mini Example — "Hujan di Desa Nenske: The Series"

### Series Bible

- **Format**: Limited series, 3 episode x 10 menit
- **Arc**: Perjalanan Nenske mengantar cucu ke rumah sakit desa
- **Episode 1 — "Pagi Hujan"**: Setup, Nenske sadar cucunya demam tinggi.
- **Episode 2 — "Jalan Becek"**: Perjalanan melewati desa dan jembatan kecil.
- **Episode 3 — "Rumah Sakit Desa"**: Tiba di rumah sakit, cucu ditolong.

### Continuity Tracker

| Element | Ep 1 | Ep 2 | Ep 3 |
|---------|------|------|------|
| Payung | Intact | Sedikit rusak | Rusak tapi masih berfungsi |
| Mood Nenske | Khawatir | Bertekad | Lega |
| Cucu | Demam | Lemas | Sempat sadar, ditolong |

---

## Next Gate

Setelah Series Package selesai:

```
Apakah Series Bible dan Season Arc ini sudah sesuai? Ketik "Approve" untuk mulai episode pertama.
```
