# 08 — Film Prompt Engineering

Modul ini membantu Anda membuat prompt film yang kuat, konsisten, dan siap generate untuk berbagai AI image/video/audio generator. Fokus: struktur prompt, konsistensi karakter, kontrol seed/gaya, batch generation, dan workflow profesional.

> **Cross-reference**: untuk detail platform-specific, limitasi, dan strategi integrasi workflow, lihat `modules/09-ai-platform-guide.md`.

---

## Table of Contents

<!-- TOC_START -->

- [Struktur Prompt Film yang Kuat](#struktur-prompt-film-yang-kuat)
- [Chain-of-Thought Prompting](#chain-of-thought-prompting)
- [Negative Prompts](#negative-prompts)
- [Seed & Konsistensi](#seed-konsistensi)
- [Style Locking & Consistency](#style-locking-consistency)
- [Batch Prompt Generation](#batch-prompt-generation)
- [A/B Testing Prompts](#ab-testing-prompts)
- [Metadata & Tagging](#metadata-tagging)
- [Parameter AI Image Generator](#parameter-ai-image-generator)
- [Parameter AI Video Generator](#parameter-ai-video-generator)
- [Prompt per Platform Target](#prompt-per-platform-target)
- [Safety & Bias Control](#safety-bias-control)
- [Checklist Prompt Final](#checklist-prompt-final)
- [Quick Formula Cheat Sheet](#quick-formula-cheat-sheet)

<!-- TOC_END -->
---

## Struktur Prompt Film yang Kuat

Gunakan formula ini untuk setiap prompt visual:

```
[subject], [action], [shot size], [camera angle], [camera movement],
[lens], [lighting], [environment], [color palette], [mood/style],
[cinematic keywords], --ar [ratio] --style [style]
```

### Urutan Prioritas

1. **Subject**: Siapa/objek utama
2. **Action**: Apa yang dilakukan
3. **Shot size**: ELS, LS, MS, CU, ECU
4. **Camera**: Angle, movement, lens
5. **Lighting**: Setup, time of day
6. **Environment**: Lokasi, cuaca
7. **Color & mood**: Palette, atmosphere
8. **Technical**: --ar, --style, --seed

### Contoh Prompt Terstruktur

```
Elderly Indonesian woman, looking out a rain-soaked window,
close up, slightly low angle, static camera, 85mm lens,
Rembrandt lighting, traditional Javanese house interior,
blue-orange color palette, melancholic mood, cinematic,
photorealistic, --ar 16:9 --style realistic --safe
```

---

## Chain-of-Thought Prompting

Ajukan AI untuk memikirkan langkah demi langkah sebelum generate prompt.

**Template:**

```
Sebelum generate prompt visual, pikirkan langkah demi langkah:
1. Apa shot size terbaik untuk scene ini?
2. Apa angle kamera yang paling mendukung emosi?
3. Apa lens yang cocok?
4. Bagaimana lighting setup-nya?
5. Apa color palette dan mood yang diinginkan?
6. Apa subject, action, dan environment?

Setelah itu, generate prompt final dengan format yang konsisten.
```

---

## Negative Prompts

Tambahkan hal-hal yang harus dihindari agar output lebih bersih.

### Negative Prompt Umum

```
--no blur, low quality, distorted face, extra limbs, watermark,
text, logo, cropped, bad anatomy, deformed hands, ugly,
duplicate, poorly drawn, nsfw, gore, violence, offensive stereotype
```

### Negative Prompt per Genre

| Genre | Negative Prompt |
|-------|-----------------|
| Realistic | --no cartoon, anime, illustration, oversaturated |
| Cartoon | --no photorealistic, 3d render, uncanny |
| Anime | --no realistic, 3d, western cartoon |
| Sci-Fi | --no medieval, fantasy elements |

---

## Seed & Konsistensi

Seed adalah angka acak yang menentukan output awal AI. Seed yang sama dengan prompt yang sama akan menghasilkan output yang sangat mirip.

### Cara Menggunakan Seed

1. Generate beberapa variasi.
2. Pilih output paling cocok.
3. Catat seed dari output tersebut.
4. Untuk shot berikutnya, gunakan seed yang sama dengan deskripsi visual inti yang sama.

```
[nama karakter], [deskripsi visual inti], [shot size], [action],
[lighting], --seed 12345 --ar 16:9 --style expressive
```

**Seed Log:**

| Asset | Seed | Prompt Hash | Notes |
|-------|------|-------------|-------|
| Nenske still | 12345 | [hash] | Master reference |
| Nenske walking | 12345 | [hash] | Same seed, different action |
| Village establishing | 67890 | [hash] | Environment reference |

---

## Style Locking & Consistency

### Core Visual Signature (CVS)

Setiap karakter/lokasi harus punya deskripsi inti yang identik di setiap prompt:

```
CVS — Nenske:
"elderly Indonesian woman, short gray hair, warm brown eyes,
wrinkled kind face, faded batik dress, mid-height"
```

### Style Reference (SREF) & Character Reference (CREF)

Untuk Midjourney:

```
[subject], [action], [shot], [lighting], --sref [style_url]
--cref [character_url] --ar 16:9 --style raw --safe
```

**Character Weight (`--cw`):**
- `--cw 100`: Wajah + pakaian + rambut dari reference
- `--cw 0`: Hanya wajah

---

## Batch Prompt Generation

Generate prompt untuk banyak shot dari satu screenplay.

**Prompt untuk AI:**

```
Saya punya screenplay scene dan master shot list di bawah.
Generate final visual prompt untuk setiap shot ID dalam format markdown.
Gunakan struktur: shot size, angle, subject, action, lighting, lens,
color, mood, --ar [ratio] --safe.
Selalu gunakan Core Visual Signature (CVS) untuk setiap karakter.
```

---

## A/B Testing Prompts

Gunakan A/B testing untuk menemukan prompt paling konsisten.

```markdown
## A/B Test — [Shot ID]

### Variasi A
[Prompt A]

### Variasi B
[Prompt B]

### Evaluasi
| Kriteria | A | B | Winner |
|----------|---|---|--------|
| Consistency | ⭐ | ⭐⭐ | B |
| Style match | ⭐⭐ | ⭐⭐ | Tie |
| Safety | ✅ | ✅ | Tie |
```

---

## Metadata & Tagging

Setiap prompt harus memiliki metadata agar bisa ditelusuri.

```yaml
---
prompt_id: SC01_SH03
project: "Hujan di Desa Nenske"
shot_id: SC01_SH03
seed: 12345
style: realistic
mood: melancholic
lighting: rembrandt
lens: 85mm
ar: 16:9
safety: safe
status: approved
---
```

---

## Parameter AI Image Generator

### Midjourney

| Parameter | Fungsi | Contoh |
|-----------|--------|--------|
| `--ar` | Aspect ratio | `--ar 16:9` |
| `--style` | Gaya output | `--style expressive` / `--style realistic` |
| `--s` | Stylize (0-1000) | `--s 250` |
| `--seed` | Konsistensi | `--seed 12345` |
| `--no` | Negative prompt | `--no blur, text` |
| `--cref` | Character reference | `--cref [url]` |
| `--sref` | Style reference | `--sref [url]` |

### Stable Diffusion / ComfyUI

| Parameter | Fungsi | Contoh |
|-----------|--------|--------|
| CFG Scale | Seberapa mengikuti prompt (1-30) | `CFG 7.5` |
| Steps | Iterasi sampling (20-50) | `Steps 30` |
| Sampler | Algoritma | `DPM++ 2M Karras` |
| Seed | Konsistensi | `Seed 12345` |

---

## Parameter AI Video Generator

### Runway Gen-3

| Parameter | Fungsi | Contoh |
|-----------|--------|--------|
| Camera motion | Gerakan kamera | "slow dolly in", "static" |
| General motion | Level gerakan | `Low` / `Medium` / `High` |
| Duration | Durasi | 4s / 10s |

### Prompt Template Video

```
[subject], [action], [camera movement], [lighting], [environment],
[duration], [mood], cinematic motion, smooth camera, stable framing,
--ar [ratio] --motion [level]
```

---

## Prompt per Platform Target

### YouTube / 16:9

```
Cinematic wide shot, [subject], [action], [lighting],
professional film look, shallow depth of field, --ar 16:9
```

### TikTok / Instagram Reels / 9:16

```
Vertical cinematic shot, [subject], [action], center composition,
bright and engaging, hook in first 3 seconds, --ar 9:16
```

### Film Festival / Cinema

```
Anamorphic cinematic shot, [subject], [action], film grain,
shallow depth of field, 35mm film look, --ar 2.39:1
```

---

## Safety & Bias Control

- Selalu tambahkan `--safe` atau safety keyword di setiap prompt.
- Hindari deskripsi yang memperkuat stereotip negatif.
- Gunakan representasi budaya yang akurat dan menghormati.
- Review setiap output sebelum digunakan.
- Dokumentasikan negative prompt untuk setiap project.

---

## Checklist Prompt Final

Sebelum generate, periksa:

- [ ] Subject jelas dan konsisten dengan character bible
- [ ] Shot size sesuai dengan master shot list
- [ ] Camera angle/movement sesuai dengan cinematography plan
- [ ] Lighting setup konsisten dengan scene sebelumnya
- [ ] Environment match dengan lokasi yang sudah di-set
- [ ] Aspect ratio sesuai platform target
- [ ] Style keyword konsisten (realistic/cartoon/anime)
- [ ] Negative prompt bersih dan aman
- [ ] Seed diatur untuk konsistensi jika diperlukan
- [ ] `--safe` atau safety keyword ada di setiap prompt

---

## Quick Formula Cheat Sheet

| Output | Formula |
|--------|---------|
| **Still image** | subject + action + shot + camera + lighting + color + style + --ar + --style |
| **Character consistency** | core visual description + pose + expression + --seed |
| **Storyboard panel** | shot + angle + subject + action + rough sketch + notes + --ar 16:9 |
| **Text-to-video** | subject + action + camera movement + duration + --ar + --motion |
| **Voice** | character + age + accent + tone + sample line |
