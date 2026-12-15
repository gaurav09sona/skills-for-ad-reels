# Token Reference

← [SKILL.md](../SKILL.md) · Machine-readable: [tokens.json](tokens.json) · CSS: [tokens.css](tokens.css)

Every numeric value in the system, in one place.

---

## Type scale

| Style | Size | Weight | Tracking | Leading |
|---|---|---|---|---|
| largeTitle | 34pt | 400 | −0.02em | 1.04 |
| title1 | 28pt | 400 | −0.015em | 1.07 |
| title2 | 22pt | 400 | −0.01em | 1.10 |
| title3 | 20pt | 400 | −0.01em | 1.13 |
| headline | 17pt | 600 | −0.01em | 1.20 |
| body | 17pt | 400 | 0 | 1.29 |
| callout | 16pt | 400 | 0 | 1.31 |
| subheadline | 15pt | 400 | 0 | 1.33 |
| footnote | 13pt | 400 | +0.005em | 1.38 |
| caption1 | 12pt | 400 | +0.007em | 1.33 |
| caption2 | 11pt | 400 | +0.007em | 1.36 |
| micro | 11pt | 500 | +0.01em | 1.40 |

**Weights:** 100 ultralight · 200 thin · 300 light · 400 regular · 500 medium · 600 semibold · 700 bold · 800 heavy · 900 black

## Color — semantic

| Token | Light | Dark |
|---|---|---|
| blue | `#007AFF` | `#409CFF` |
| green | `#34C759` | `#30D158` |
| indigo | `#5856D6` | `#5E5CE6` |
| orange | `#FF9500` | `#FF9F0A` |
| pink | `#FF2D55` | `#FF4062` |
| red | `#FF3B30` | `#FF453A` |
| yellow | `#FFCC00` | `#FFD60A` |
| teal | `#5AC8FA` | `#64D2FF` |
| purple | `#AF52DE` | `#BF5AF2` |
| mint | `#00C7BE` | `#40DED0` |
| brown | `#A2845E` | `#AC8E69` |
| gray | `#8E8E93` | `#98989D` |

## Color — neutral ramp

| Token | Light | Dark |
|---|---|---|
| gray2 | `#AEAEB2` | `#636366` |
| gray3 | `#C7C7CC` | `#48484A` |
| gray4 | `#D1D1D6` | `#3A3A3C` |
| gray5 | `#E5E5EA` | `#2C2C2E` |
| gray6 | `#F2F2F7` | `#1C1C1E` |

## Color — backgrounds

| Token | Light | Dark |
|---|---|---|
| background | `#FFFFFF` | `#000000` |
| groupedBackground | `#F2F2F7` | `#1C1C1E` |
| secondaryGrouped (cards) | `#FFFFFF` | `#2C2C2E` |
| tertiaryGrouped | `#F2F2F7` | `#3A3A3C` |
| separator | `#3C3C43` @ 36% | `#545458` @ 65% |

## Text opacity

| Level | Opacity |
|---|---|
| primary | 1.00 |
| secondary | 0.60 |
| tertiary | 0.38 |
| quaternary / disabled | 0.25 |

## Spacing

| Token | pt |
|---|---|
| none | 0 |
| xxs | 2 |
| xs | 4 |
| s | 8 |
| **m** | **16** |
| l | 24 |
| xl | 32 |
| xxl | 40 |
| xxxl | 48–56 |

Rhythm extras: 6 (label↔value) · 10 (title↔subtitle) · 12 (control row gap) · 20 (navbar↔content) · **44 (minimum hit area)**

## Corner radius

| Token | pt | Use |
|---|---|---|
| xxs | 4 | Badges, tiny tags |
| xs | 6–8 | Small buttons, chips |
| s | 10–12 | Standard controls, fields |
| **m** | **14–16** | **Cards, alerts, popovers** |
| l | 18–20 | Sheets, large cards |
| xl | 24–28 | Sheet tops, hero cards |
| 2xl | 32–40 | Large floating panels |
| full | height / 2 | Capsules |

Nesting: `inner = outer − padding`. Always continuous curvature.

## Shadows

| Level | Y | Blur | Spread | Opacity |
|---|---|---|---|---|
| hairline | 0.5 | 1 | 0 | 6% |
| low | 1–2 | 3–6 | 0 | 8–10% |
| medium | 3–5 | 8–16 | −1–0 | 10–14% |
| high | 6–10 | 20–32 | −2 | 12–16% |
| max | 12–20 | 40–60 | −4 | 16–20% |

Dark mode: multiply opacity by ~2×. Layered shadow = contact (Y2/blur4/8%) + ambient (Y10/blur28/10%).

## Materials

| Material | Blur | Fill light | Fill dark | Border |
|---|---|---|---|---|
| ultraThin | 20–30px | white 15–20% | black 15–20% | 0.5pt white 40% |
| thin | 30–40px | white 40–50% | black 40–50% | 0.5pt white 60% |
| regular | 40–60px | white 65–75% | black 65–75% | 0.5–1pt white 60%/30% |
| thick | 60–80px | white 80–90% | black 80–90% | 0.5pt white 70% |
| chrome | 30–40px + sat 150–180% | white 50–60% | black 50–60% | 0.5pt white 50% |

## Springs

| Name | Damping | Response |
|---|---|---|
| default | 1.0 | 0.3–0.4 |
| momentum | 0.8 | 0.3–0.4 |
| playful | 0.5–0.6 | 0.2–0.3 |
| snappy | 1.0 | 0.15–0.2 |
| toggle | 0.7–0.8 | 0.15–0.2 |

## Easing

| Name | Curve |
|---|---|
| push (signature) | `cubic-bezier(0.32, 0.72, 0, 1)` |
| pop (mirror) | `cubic-bezier(0, 0, 0.68, 0.32)` |
| morph | `cubic-bezier(0.4, 0, 0.2, 1)` |
| standard out | `ease-out` |

## Durations (non-spring)

| Event | ms |
|---|---|
| Button press | 50–80 |
| Color change | 80–100 |
| Fade in | 150–200 |
| Fade out | 100–150 |
| Scale appear | 150–200 |
| Push transition | 300–400 |
| Pop transition | 300–350 |
| Shared element | 300–450 |
| Shimmer loop | 1200–1500 |
| List stagger offset | 30–50 per item |

## Motion graphics timing (24fps)

| Unit | Frames | Seconds |
|---|---|---|
| accent | 6 | 0.25 |
| half beat | 12 | 0.5 |
| beat | 24 | 1.0 |
| bar | 96 | 4.0 |
| section | 192–288 | 8–12 |

Element offset: 2–6f · Hold after landing: 14–30f · Cross-dissolve: 12–20f · Logo reveal: 60–96f · Motion blur: 180° shutter

## Component quick dims

| Component | Key dimensions |
|---|---|
| Nav bar | 44pt / 96pt large-title |
| Tab bar | 49pt + 34pt inset |
| List row | 44pt / 60pt with subtitle |
| Toggle | 51 × 31pt, knob 27pt |
| Text field | 36pt tall, radius 10pt |
| Alert | 270pt wide, radius 14pt |
| Button | 44–50pt tall, radius 10–12pt |
| Segmented control | 32pt tall, radius 9pt |
| Sheet drag handle | 36 × 5pt |
| Settings icon square | 29 × 29pt, radius 7pt |
