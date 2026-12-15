# 05 — Production: Cinematography, Camera & Lighting

Modul ini menangani fase produksi visual setelah screenplay dan shot list selesai. Fokus: mengubah shot list menjadi prompt visual dan instruksi kamera yang siap di-generate.

## Table of Contents

<!-- TOC_START -->

- [Peran Modul Ini](#peran-modul-ini)
- [Batch F — Production & Visual Prompt Generation](#batch-f-production-visual-prompt-generation)
- [Final Visual Prompt Template](#final-visual-prompt-template)
- [Text-to-Video Prompt Addendum](#text-to-video-prompt-addendum)
- [Output Batch F — Production Package](#output-batch-f-production-package)
- [Mini Example — "Hujan di Desa Nenske"](#mini-example-hujan-di-desa-nenske)
- [Next Gate](#next-gate)

<!-- TOC_END -->
---

## Peran Modul Ini

Gunakan modul ini setelah user approve Pre-Production Package. AI akan membuat:
- Final visual prompts untuk setiap shot
- Instruksi kamera, lensa, dan gerakan
- Setup pencahayaan
- Blocking karakter di frame

---

## Batch F — Production & Visual Prompt Generation

### F1 — Camera Angle Guide

| Sudut | Efek Visual | Kapan Digunakan |
|-------|-------------|-----------------|
| **Eye-level** | Netral, natural | Dialog, observasi |
| **Low angle** | Powerful, heroic, mengintimidasi | Protagonis menang, antagonis mengancam |
| **High angle** | Lemah, terancam, kecil | Karakter sedih, kalah, tak berdaya |
| **Bird's eye** | Kontrol, takdir, perspektif luas | Aksi kompleks, pemandangan dramatis |
| **Dutch angle** | Tidak seimbang, tegang, gila | Momen thriller, kekacauan |
| **Over-the-shoulder (OTS)** | Dialog intim | Percakapan dua karakter |
| **POV** | Imersi | Melihat dunia dari sudut pandang karakter |
| **Worm's eye** | Mengintimidasi, monumentum | Gedung, otoritas, keagungan |

### F2 — Camera Movement

| Gerakan | Efek | Prompt Keyword |
|---------|------|----------------|
| **Static** | Stabil, tenang, observasional | "static camera" |
| **Pan** | Mengikuti horizontal | "smooth pan" |
| **Tilt** | Mengikuti vertikal | "slow tilt up" |
| **Dolly in/out** | Dekat/jauh secara halus | "slow dolly in" |
| **Truck / Crab** | Bergerak lateral | "lateral tracking shot" |
| **Crane / Jib** | Gerakan vertikal luas | "crane shot" |
| **Steadicam / Gimbal** | Gerakan mulus mengikuti | "fluid steadicam movement" |
| **Handheld** | Realistis, kasar, dokumenter | "handheld documentary style" |
| **Drone / Aerial** | Pemandangan udara | "aerial drone shot" |
| **Rack focus** | Mengalihkan fokus antar subjek | "rack focus" |
| **Zoom** | Perubahan focal length | "slow zoom in" |

### F3 — Lens Choice

| Lensa | FOV | Karakteristik | Gunakan Untuk |
|-------|-----|---------------|---------------|
| **14mm–18mm** | Sangat luas | Distorsi, imersi, dinamis | Aksi, ruang sempit, POV |
| **24mm** | Wide | Natural, dokumenter | Establishing, master shot |
| **35mm** | Moderate wide | Versatile, natural | Dialog, dua orang |
| **50mm** | Normal | Seperti mata manusia | Portrait, dialog |
| **85mm** | Telephoto tipis | Bokeh lembut, intimate | Close up, emosi |
| **135mm** | Telephoto | Isolasi, kompresi | Detail, ketegangan |
| **200mm+** | Super tele | Flattening, survei | Aksi jauh, thriller |

### F4 — Shot Composition Rules

| Aturan | Deskripsi | Prompt Keyword |
|--------|-----------|----------------|
| **Rule of Thirds** | Frame dibagi 3x3, subjek di titik potong | "rule of thirds composition" |
| **Leading Lines** | Garis dalam frame mengarah ke subjek | "strong leading lines" |
| **Frame within Frame** | Subjek di dalam bingkai alami | "frame within frame" |
| **Depth Layers** | Foreground, midground, background jelas | "layered depth" |
| **Negative Space** | Ruang kosong untuk dramatisasi | "negative space" |
| **Symmetry** | Simetri untuk ketenangan atau ketegangan | "symmetrical composition" |
| **Golden Ratio** | Komposisi proporsi emas | "golden ratio composition" |

### F5 — Lighting Setups

| Setup | Karakteristik | Mood | Prompt Keyword |
|-------|---------------|------|----------------|
| **Three-point lighting** | Key, fill, back | Natural, profesional | "three-point lighting" |
| **Rembrandt lighting** | Key di sisi, segitiga di pipi | Dramatis, klasik | "Rembrandt lighting" |
| **Butterfly lighting** | Key di atas, bayangan di bawah hidung | Glamour, beauty | "butterfly lighting" |
| **Split lighting** | Cahaya hanya di satu sisi wajah | Misterius, antagonis | "split lighting" |
| **Loop lighting** | Key sedikit miring, bayangan halus | Natural, flattering | "loop lighting" |
| **Chiaroscuro** | Kontras tinggi | Dramatis, noir, thriller | "chiaroscuro lighting" |
| **High-key** | Cahaya merata, bayangan tipis | Ceria, komedi, iklan | "high-key lighting" |
| **Low-key** | Bayangan dominan, kontras tinggi | Gelap, thriller, drama | "low-key lighting" |
| **Golden hour** | Cahaya hangat matahari terbit/terbenam | Romantis, nostalgia | "golden hour" |
| **Blue hour** | Cahaya dingin senja/bibir malam | Melankolis, misterius | "blue hour" |
| **Practical lighting** | Cahaya dari sumber dalam frame | Realistis, dokumenter | "practical lighting" |
| **Motivated lighting** | Seolah dari sumber alami | Natural, cinematic | "motivated natural light" |

### F6 — Blocking Guide

Blocking = posisi dan pergerakan aktor di frame.

**Prinsip Blocking:**
- Posisi karakter menunjukkan power dynamics (di depan/belakang, tinggi/rendah).
- Gerakan karakter mengungkapkan emosi (menjauh/mendekat, diam/bergerak).
- Jarak antar karakter menunjukkan hubungan (dekat = intim, jauh = renggang).
- Gunakan frame untuk menegaskan status karakter (pusat frame = fokus, pinggir = terpinggirkan).

---

## Final Visual Prompt Template

Untuk setiap shot, generate prompt final:

```markdown
### SC[XX]_SH[YY] — [Deskripsi Singkat]

**Shot Specs:**
- Shot size: [ELS/LS/MS/CU/etc]
- Camera angle: [eye-level/low/high/etc]
- Camera movement: [static/pan/dolly/etc]
- Lens: [24mm/35mm/85mm/etc]

**Lighting:**
- Setup: [Rembrandt/high-key/golden hour/etc]
- Time of day: [pagi/siang/malam]
- Weather/atmosphere: [cerah/hujan/berkabut]

**Blocking:**
- Karakter A: [posisi & action]
- Karakter B: [posisi & action]

**Visual Prompt:**
```
[shot size], [angle], [subject], [action], [lighting], [lens],
[environment], [color palette], [mood], [camera movement],
cinematic, --ar [ratio]
```

**Audio Notes:**
[dialog / SFX / music]
```

**Contoh Prompt Final:**
```
Medium close up, slightly low angle, elderly Indonesian woman
looking out a rain-soaked window, worried expression, soft Rembrandt
lighting from warm indoor lamp, 85mm lens, shallow depth of field,
blue-orange color palette, melancholic mood, static camera, cinematic,
--ar 21:9
```

---

## Text-to-Video Prompt Addendum

Jika platform target adalah video generator (Runway, Pika, Kling, Sora, dll), tambahkan:

```
[subject], [action], [camera movement], [lighting], [environment],
[shot duration], [mood], cinematic motion, stable camera, smooth motion,
--ar [ratio] --motion [low/medium/high]
```

**Contoh video prompt:**
```
Elderly Indonesian woman slowly turns from window to camera,
rain falling outside, soft Rembrandt lighting, 85mm lens,
subtle handheld camera, melancholic mood, cinematic motion,
stable framing, --ar 21:9 --motion medium
```

---

## Output Batch F — Production Package

```markdown
# PRODUCTION PACKAGE — [Judul Film]

## Visual Prompts by Scene
[Prompt per shot]

## Camera Specs Summary
[Tabel shot dengan angle, movement, lens, lighting]

## Blocking Notes
[Catatan blocking per scene]

## Text-to-Video Prompts
[Jika diperlukan]

## Continuity Checklist
[Hal-hal yang harus konsisten]
```

---

## Mini Example — "Hujan di Desa Nenske"

Lanjutan dari Pre-Production Package. Fokus shot utama: **SC01_SH03 — Wajah khawatir Nenske**.

### Shot Specs

| Elemen | Pilihan |
|--------|---------|
| Shot size | Close Up (CU) |
| Camera angle | Slightly low angle |
| Movement | Static |
| Lens | 85mm |
| Lighting | Rembrandt dari jendela |
| Time of day | Pagi mendung |
| Blocking | Nenske di tengah frame, menghadap jendela |

### Final Visual Prompt

```
Close up, slightly low angle, elderly Indonesian woman looking
out a rain-soaked window, worried expression, soft Rembrandt
lighting from warm indoor lamp, 85mm lens, shallow depth of field,
blue-orange color palette, melancholic mood, static camera,
cinematic, --ar 16:9 --safe
```

### Text-to-Video Prompt

```
Elderly Indonesian woman slowly turns from window to camera,
worried expression, rain falling outside, soft Rembrandt lighting,
85mm lens, subtle handheld camera, melancholic mood, cinematic
motion, stable framing, --ar 16:9 --motion medium --safe
```

---

### Mini Example 2 — "Kafe Koma" (Rom-Com Webtoon)

Fokus shot: **SC02_SH02 — Kopi tumpah ke kemeja Maya**.

### Shot Specs

| Elemen | Pilihan |
|--------|---------|
| Shot size | Close Up (CU) |
| Camera angle | Eye-level |
| Movement | Slow motion, static |
| Lens | 85mm |
| Lighting | High-key, Edison bulbs warm |
| Time of day | Pagi |
| Blocking | Kopi di tengah frame, cangkir jatuh dari atas |

### Final Visual Prompt

```
Close up, eye-level, slow motion, black coffee spilling onto a
white shirt of a stylish woman, warm Edison bulb cafe lighting,
85mm lens, shallow depth of field, warm brown and cream color
palette, comedic romantic atmosphere, webtoon style, --ar 16:9 --safe
```

---

## Next Gate

Setelah Production Package selesai, minta persetujuan user sebelum melanjutkan ke **Batch G — Post-Production**.

```
Apakah visual prompts dan setup kamera ini sudah sesuai? Ketik "Approve" untuk melanjutkan ke post-production.
```
