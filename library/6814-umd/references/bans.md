# Bans

Use when: planning, and at every verify step. Banned practice is the default. An exception needs a recorded *because* tied to the product (Tier 0 needs the user's explicit written choice; 0.13 has none).

Tier 0 is correctness, Tier 1 the cheap-motion tells, Tier 2 our own habits. Tags: [D] docs, [P] paper, [V] vendor, [B] blog, [I] inference. Colour bans: [color](color.md). Space bans: [negative space](negative-space.md).

## Tier 0: hard bans
| # | Ban | Why | Detector |
|---|---|---|---|
| 0.1 | CSS animation or transition, `@keyframes`, Tailwind `animate-` or `transition-` classes, timer-driven animation | frames render out of order [D] | `tools/lint-determinism.mjs` |
| 0.2 | `Math.random`, `Date.now` in render paths | jitter across frames and renders [B] | `tools/lint-determinism.mjs` |
| 0.3 | network assets at render time, or assets not listed in the ledger | failed loads, irreproducible renders | `tools/lint-determinism.mjs` |
| 0.4 | text drawn before its font is confirmed loaded | - | font probe (`document.fonts.check`) |
| 0.5 | text clipped or outside the safe area on any sampled frame | "INSANELY HA" failure [V]; last-frame checks miss it [P] | `tools/analyze-boxes.mjs` |
| 0.6 | text overlapping text during animation | kinetic collisions [V] | `tools/analyze-boxes.mjs` |
| 0.7 | a reveal that never finishes its text | [V] | `tools/analyze-boxes.mjs` expected strings |
| 0.8 | drawn stand-ins for missing evidence; invented proof | - | `assets.md` BLOCKED |
| 0.9 | verification claimed without an evidence file | - | report cites files and frames |
| 0.10 | unlicensed audio, guessed BPM presented as sync | rights and honesty | rights line in cue map, `confidence` field |
| 0.11 | polishing before a complete low-fi render | most failed runs delivered nothing [P] | run log, `tools/deliver-check.mjs` |
| 0.12 | re-encoding or overwriting the last good file in place | truncated deliveries [P] | new path, probe, swap |
| 0.13 | flashing beyond WCAG 2.3.1 limits | safety floor | `tools/flash-check.mjs` (a screen, not a certificate) |
| 0.14 | delivered file fails its contract | file, not composition | `tools/deliver-check.mjs` |
| 0.15 | redrawn or imitated logo or mascot; guessed brand colours or type for a real brand | impersonation, generic | `tools/brand.mjs` |

## Tier 1: default bans
| # | Ban | Why | Detector |
|---|---|---|---|
| 1.1 | linear easing on position, scale or entrances | - | `tools/curve-audit.mjs` |
| 1.2 | the library's default spring, unreviewed | bounces by default [D] | `tools/curve-audit.mjs` |
| 1.3 | one curve on most elements | - | `tools/curve-audit.mjs` |
| 1.4 | uniform per-letter stagger as the default type move | no linguistic reason | [kinetic type](kinetic-type.md) pattern list |
| 1.5 | everything entering at once, or strict waits | pacing failure [V], stiff [B] | `tools/curve-audit.mjs` start frames |
| 1.6 | dead air: no declared hold and almost no motion | obvious in playback [V] | `tools/motion-energy.mjs` |
| 1.7 | animated-PowerPoint kit: rings, progress bars, card grids, pills | default vocabulary [B] | default-to-beat list |
| 1.8 | dark ground, glow blobs, glowing headline opener | genre default [V] | default-to-beat list |
| 1.9 | slow push-in on every shot | AI-video tell [V] | `tools/slideshow-check.mjs` camera labels |
| 1.10 | cutting on every beat | - | cue-use ratio |
| 1.11 | a whoosh on every transition; toy sounds; identical repeats | [sound](sound.md) | SFX inventory |
| 1.12 | loudness unmeasured, or true peak above -1 dBTP | clipping [B] | `tools/deliver-check.mjs` |
| 1.13 | fast moves without motion blur | strobing [B] | fast-frame still |
| 1.14 | visible banding in dark gradients | - | dark-gradient still |
| 1.15 | text under the phone legibility floor | weak scale [V] | `tools/analyze-boxes.mjs` |
| 1.16 | text held too short to read | subtitle rates as a floor [B] | dwell check in the type reference |
| 1.17 | generic stock imagery or voice as only proof | - | `assets.md` provenance |
| 1.18 | key text in platform UI zones | - | `tools/contact-sheet.mjs --safe` overlay |
| 1.19 | stock fades, slides, wipes as the only joins | slideshow look [B] | `tools/slideshow-check.mjs` |
| 1.20 | effect transitions (glitch, light leak) with no product reason | - | [transitions](transitions.md) |
| 1.21 | components covering the hero | focus lost [I] | `tools/analyze-boxes.mjs` |
| 1.22 | motion or joins with no link to the product, or no payoff | noise [I] | `tools/slideshow-check.mjs` |

## Tier 2: house-style watch
Review every release; these become tells once UMD is common.
| # | Habit | Why | Detector |
|---|---|---|---|
| 2.1 | all-caps display type everywhere | - | manual review |
| 2.2 | hook-problem-solution-CTA as the only shape | skeleton [V] | manual review |
| 2.3 | one accent on near-black ground | - | manual review |
| 2.4 | always ending on a centred logo on dark | sameness | manual review at storyboard |
| 2.5 | a 3 to 4 frame stagger with damping 14 | appears in two vendor tutorials [V] | `tools/curve-audit.mjs` token review |

## Exceptions
Record BAN, EXCEPTION FOR, BECAUSE, CHECKED BY.
