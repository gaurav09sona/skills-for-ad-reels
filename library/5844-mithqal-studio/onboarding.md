# Onboarding — the user's visual identity

Ask everything in **one message**, numbered, each with lettered choices, so the user can reply «١أ ٢ب …».
Add at the end: «أو قول "اختار انت" وأنا أختار لك هوية متناسقة». Accept free answers too (a hex color, a font name, a logo).
If the user uploads a logo or brand colors, take the palette from them (ask nothing about colors then).

## The questions (send as written, adapt the dialect)

```
عشان أعمل لك هوية بصرية خاصة بيك، جاوبني على دول (اكتب رقم السؤال والحرف):

١. اسم الحساب بالعربي والإنجليزي، واليوزر؟
٢. أغلب محتواك إيه؟  أ) أدعية وأذكار  ب) قصص  ج) مواعظ  د) تفسير آيات  هـ) مزيج
٣. الإحساس اللي عايزه:  أ) هادي ودافي  ب) مشرق ومبهج  ج) فخم ورصين  د) ليلي وتأملي
٤. الألوان:
   أ) فجر — أزرق سماوي وخوخي      ب) صحراء — رملي وطوبي وزيتوني
   ج) زمرّد — أخضر زمردي ودهبي    د) ليل — كحلي ونيلي ودهبي
   هـ) ورد — وردي ترابي وأخضر هادي   و) بحر — تركواز ومرجاني
   (أو ابعت ألوانك / اللوجو)
٥. الخطوط:
   أ) عصري — Cairo + Reem Kufi       ب) تراثي — Amiri + Aref Ruqaa
   ج) قوي — Tajawal + Lalezar         د) أنيق — El Messiri + Markazi Text
٦. المكان اللي بتحصل فيه المشاهد:
   أ) صحن بزخارف وأقواس   ب) صحراء ونخيل   ج) أسطح مدينة قديمة ومآذن   د) حديقة ونافورة
٧. الشخصية (كلها من غير وش):
   أ) راجل بثوب وطاقية   ب) راجل بغترة   ج) راجل بشماغ أحمر   د) ولد صغير   هـ) من غير شخصيات — رموز ونور بس
   ولون الثوب: أبيض / بيج / رمادي / كحلي — وبلحية ولا من غير؟
٨. شكل الرسم:  أ) خط إيد بيتهز وورق محبب (دافي)   ب) خط نظيف مسطح (عصري)
٩. الكابشن:  أ) عربي بس   ب) عربي وتحته ترجمة إنجليزي
```

## Presets (map the answers)

| # | name | bg_top | bg_mid | bg_bottom | ink | accent (capsule) | highlight (key word) | blocks (6 tiles) |
|---|---|---|---|---|---|---|---|---|
| أ | فجر | #9cc9e8 | #d6ecf7 | #fde8d7 | #233047 | #e0685a | #ffb385 | #f6b8a0 #ffd9a8 #b9dcee #c9c3e8 #f3d6e4 #a9d8cf |
| ب | صحراء | #f1c98f | #f8e2bd | #fbf1df | #3b2a22 | #b4533a | #e8a33c | #d98c5f #e8b86b #a8a96a #cf9f7c #efd5a5 #8d9b6a |
| ج | زمرّد | #a9d8c7 | #dcefe6 | #fbf5e6 | #183b33 | #c4473d | #d9a520 | #2f8f6f #e0b84f #8fc9b0 #f1e2b6 #5aa58a #c9dcc0 |
| د | ليل | #1d2547 | #34407a | #5a5d97 | #0f1430 | #d9515c | #f2c14e | #3a4a8c #f2c14e #6f78c2 #2c346b #9aa3e0 #c8a63e |
| هـ | ورد | #e8c7c8 | #f4e1df | #fbf3ee | #3d2c33 | #b85c6a | #d79b5b | #d99aa3 #a8bfa0 #ecc7b5 #c7a6b8 #f2d9c4 #8fae96 |
| و | بحر | #8fd3d6 | #cdeeee | #fdf3e3 | #17323a | #e2614f | #ffb347 | #2f9c9f #ff8c69 #8fd3d6 #ffd08a #4fb3a9 #f6b0a0 |

Feeling (٣) adjusts the default lighting: أ day-warm, ب day-bright, ج day with deeper ink and gold, د night.
Never use Mithqal's own palette (coral/mustard/mint/lilac/sky/amber pastel tiles on cream) for a user.

Fonts (٥) → `hook` / `title` / `caption` / `small` (caption and small are always readable sans):
أ hook Reem Kufi 700, title Reem Kufi, caption Cairo 800, small Cairo 700 ·
ب hook Aref Ruqaa 700, title Aref Ruqaa, caption Cairo 800, small Tajawal 700 ·
ج hook Lalezar 400, title Lalezar, caption Tajawal 800, small Tajawal 700 ·
د hook El Messiri 700, title El Messiri, caption Cairo 800, small Cairo 700.
Quran verses always use Amiri (700) — never a decorative font. Never use IBM Plex Sans Arabic.

## mithqal-identity.json

```json
{
  "version": 1,
  "name_ar": "نور", "name_en": "Noor", "handle": "@noor.reels",
  "content": "mixed",
  "feeling": "warm",
  "palette": {"bg_top": "#9cc9e8", "bg_mid": "#d6ecf7", "bg_bottom": "#fde8d7", "ink": "#233047",
              "accent": "#e0685a", "highlight": "#ffb385",
              "blocks": ["#f6b8a0", "#ffd9a8", "#b9dcee", "#c9c3e8", "#f3d6e4", "#a9d8cf"]},
  "fonts": {"hook": "Reem Kufi", "hook_weight": 700, "title": "Reem Kufi", "caption": "Cairo", "small": "Cairo"},
  "world": "courtyard",
  "character": {"type": "man", "headwear": "kufi", "robe": "#ffffff", "beard": false},
  "style": {"hand_drawn": true},
  "captions": {"english": true},
  "type_colors": {"دعاء": "#ffd9a8", "قصة": "#f6b8a0", "تفسير": "#a9d8cf", "موعظة": "#b9dcee", "أذكار": "#c9c3e8"},
  "logo": null
}
```

- `world`: courtyard | desert | rooftops | garden.
- `character.type`: man | boy | none. `headwear`: kufi | ghutra | shemagh. `robe`: any hex.
- `type_colors`: the cover's type capsule colour per content type, taken from the palette blocks.
- `logo`: file name of an uploaded logo (shown small on the cover), or null.

## The identity card

`scripts/identity_card.py` draws: account name in the title font, the palette, the font samples, the character standing in
the chosen world in the default light, a sample hook (title + capsule) and a sample caption. Check it before sending: the hook
fits on one line, colours have contrast on the sky, the character reads clearly.
