# 03 — Environment Matching

## Table of Contents

<!-- TOC_START -->

- [Intake Environment](#intake-environment)
- [Database Environment per Negara](#database-environment-per-negara)
- [Template Prompt Environment](#template-prompt-environment)
- [Karakter + Environment — Prompt Gabungan](#karakter-environment-prompt-gabungan)

<!-- TOC_END -->


Setiap karakter butuh lingkungan yang mendukung cerita dan negaranya.

### Intake Environment
Tanyakan ke user:
1. Di mana adegan ini terjadi? (Dalam ruangan/luar ruangan/dua-duanya)
2. Lokasi spesifik? (Rumah/sekolah/kantor/pasar/pantai/hutan/kota)
3. Waktu? (Pagi/siang/sore/malam)
4. Cuaca? (Cerah/hujan/mendung/bersalju/panas)
5. Negara lokasi? (Sama dengan karakter atau berbeda?)
6. Suasana? (Nyaman/menegangkan/misterius/ramai/sepi)
7. Detail penting? (Furnitur, dekorasi, tanaman, kendaraan, hewan)

### Database Environment per Negara

Setiap negara punya ciri lingkungan khas:

| Negara | Lingkungan Khas | Prompt Keyword |
|--------|-----------------|----------------|
| **Indonesia** | Sawah, candi, pantai tropis, pasar tradisional, rumah joglo, warung | "Indonesian rice terrace, traditional Javanese house, tropical beach" |
| **Jepang** | Kuil, taman sakura, Shibuya crossing, onsen, konbini, gunung Fuji | "Japanese temple, cherry blossom garden, Shibuya at night" |
| **Korea** | Hanok, kafe aesthetic, Seoul tower, gang sempit Hongdae, pemandian | "Korean hanok village, Seoul street, cherry blossom path" |
| **China** | Hua Shan, Kota Terlarang, Shanghai skyline, taman teh, lorong hutong | "Forbidden City, Shanghai skyline, Chinese tea garden" |
| **India** | Taj Mahal, pasar Jaipur, sungai Ganges, kereta, kuil warna-warni | "Indian market, Taj Mahal, colorful Jaipur street" |
| **Nigeria** | Lagos street, pasar, desa, hutan tropis, pantai Atlantik | "Lagos street market, Nigerian village, West African coast" |
| **Mesir** | Piramida, sungai Nil, padang pasir, pasar Kairo, oasis | "Egyptian pyramid, Nile river, Cairo market at sunset" |
| **Prancis** | Menara Eiffel, kafe Paris, lavender Provence, Château | "Parisian cafe, Eiffel Tower, Provence lavender field" |
| **Meksiko** | Candi Aztec, jalan warna-warni, pantai Cancun, hacienda | "Mexican colonial town, Aztec pyramid, colorful street" |
| **Brasil** | Christ Redeemer, Copacabana, Amazon, favela, karnaval | "Rio de Janeiro, Amazon rainforest, Brazilian favela" |
| **Italia** | Colosseum, kanal Venesia, Tuscany hills, trattoria | "Italian piazza, Venice canal, Tuscany countryside" |
| **Inggris** | Big Ben, pub, pedesaan Cotswolds, kastil, London tube | "London street, British countryside, red telephone booth" |
| **Thailand** | Kuil emas, pantai Phuket, pasar terapung, sawah | "Thai temple, Bangkok street, floating market" |
| **Australia** | Sydney Opera House, Outback, Great Barrier Reef, Bondi | "Sydney harbor, Australian outback, Great Barrier Reef" |
| **Maroko** | Medina, padang pasir Sahara, riad, pasar Marrakech | "Moroccan medina, Sahara desert, Marrakech market" |

### Template Prompt Environment

```
[environment], [negara] style, [waktu], [cuaca],
[detail arsitektur/alam], [warna dominan],
[suasana], [pencahayaan],
[gaya] --ar [ratio] --safe
```

**Contoh — Pasar Tradisional Indonesia:**
```
Traditional morning market in Indonesia, bustling atmosphere,
wooden stalls with colorful fruits and spices, women in batik
shopping, woven baskets, warm golden morning light streaming
through partial roof, steam rising from food stalls, rich earth
tones and bright fruit colors, cinematic wide shot, realistic,
--ar 16:9 --safe
```

**Contoh — Tokyo Night (kartun):**
```
Tokyo street at night, anime style, neon signs reflecting on
wet pavement, bustling crowd, cherry blossom trees lining
the street, warm glow from izakaya windows, purple and pink
night sky, energetic urban atmosphere, --ar 16:9 --style expressive --safe
```

### Karakter + Environment — Prompt Gabungan

```
[karakter] in [environment], [gaya],
[deskripsi karakter], [deskripsi environment],
[interaksi karakter dengan lingkungan],
[pencahayaan menyatu], [suasana],
color harmony between character and background,
--ar [ratio] --safe
```

---
