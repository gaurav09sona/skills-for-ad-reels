# 02 — Typography

← [SKILL.md](../SKILL.md) · Images: [`assets/02-typography/`](../assets/02-typography/)

Reference sheets: [`sf-pro-specimen-01…05`](../assets/02-typography/) (letterform structure, weight comparison, fallback candidates) · [`kinetic-type-01…05`](../assets/02-typography/) (type in motion).

---

## 2.1 The typeface

**SF Pro (San Francisco)** for all user-facing interfaces. Neo-grotesque sans-serif.

| Attribute | Specification |
|---|---|
| Structure | Clean, open counters. Moderate stroke contrast. Nearly monolinear. |
| Apertures | Open — gaps in `c`, `e`, `s` are generous, aiding small-size readability |
| Terminals | Cut at slight angles or rounded — never serif flourishes |
| x-height | ~70–73% of cap height — unusually large, keeps lowercase legible when small |
| `a` and `g` | Double-story: `a` has bowl + stem, `g` has a descending loop |
| Dots on `i`/`j` | **Square/rectangular**, not circular — signature detail |
| Capital `I` | Has small serifs top and bottom, distinguishing it from `l` (tailed) and `1` (angled flag) |
| Italic | True italic forms, not oblique. `a` becomes single-story, `f` gains a curled descender, `l` gains a tail |

### Fallback stack
When SF Pro is unavailable, in order of fidelity:

```css
font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display",
             "Inter", "Helvetica Neue", Helvetica, Arial, sans-serif;
```

`-apple-system` resolves to genuine SF on Apple platforms. Inter is the closest free substitute — it shares the large x-height and open apertures but has a squarer `G` and circular dots; compensate with slightly tighter tracking at display sizes.

## 2.2 Optical sizes

SF Pro ships three optical variants with genuine structural differences — not scaled copies.

### SF Pro Display — large text, >20pt
- Tighter letter-spacing built into the font
- Slightly narrower letterforms
- More open apertures for crispness at size
- Thinner stroke weight relative to size (reads more refined)
- Slightly taller x-height ratio

### SF Pro Text — body copy, ≤17pt
- Wider letterforms than Display
- Larger, more open counters
- Slightly thicker strokes for small-size legibility
- Generous built-in tracking

### SF Pro Rounded — playful/friendly contexts
Rounded stroke terminals, geometric roundness in `O`/`C`/`G`, slightly larger x-height. Warm, approachable. Used for children's apps, fitness, some notifications.

### SF Mono — code, numerics, timers, passwords
Monospaced, slab-inspired flat terminals, even spacing designed for scanning columns.

### NY (New York) — serif, editorial only
High contrast, book-like. Books and long-form News articles. **Never for UI.**

**Rule:** switch from Text to Display at 20pt. Using Text at 34pt looks loose and soft; using Display at 13pt looks cramped and fragile.

## 2.3 The complete type scale

| Style | Size | Weight | Tracking | Leading (ratio / pt) | Use |
|---|---|---|---|---|---|
| Large Title | 34pt | Regular 400 | −0.02em | 1.04 / 41pt | Top-level page titles, hero headings |
| Title 1 | 28pt | Regular 400 | −0.015em | 1.07 / 34pt | Major section headings |
| Title 2 | 22pt | Regular 400 | −0.01em | 1.10 / 28pt | Secondary headings, dialog & card titles |
| Title 3 | 20pt | Regular 400 | −0.01em | 1.13 / 25pt | Tertiary headings, sheet titles |
| Headline | 17pt | **Semibold 600** | −0.01em | 1.20 / 25pt | Emphasized body, row titles, list headers |
| **Body** | **17pt** | **Regular 400** | **0** | **1.29 / 25pt** | **Default paragraph text** |
| Callout | 16pt | Regular 400 | 0 | 1.31 / 25pt | Secondary body, cell detail |
| Subheadline | 15pt | Regular 400 | 0 | 1.33 / 25pt | Tertiary content, metadata under titles |
| Footnote | 13pt | Regular 400 | +0.005em | 1.38 / 22pt | Captions, fine print, timestamps |
| Caption 1 | 12pt | Regular 400 | +0.007em | 1.33 / 20pt | Secondary captions, badges, counters |
| Caption 2 | 11pt | Regular 400 | +0.007em | 1.36 / 18pt | Micro-labels, tab bar labels, hints |
| Micro (floor) | 11pt | Medium 500 | +0.01em | 1.40 / 15pt | Tab indicators, status bar elements |

**11pt is the absolute floor** for any interactive or user-facing text. Below 11pt, bump weight to Medium for legibility.

## 2.4 Tracking (letter-spacing) law

**Tracking is always size-specific. Never apply one letter-spacing value across all text.**

| Size band | Tracking | Reason |
|---|---|---|
| Marketing display, 72pt+ | −0.035em | Letters drift apart dramatically at large sizes |
| Large display, 28–34pt | −0.02em | Same effect, milder |
| Medium, 17–24pt | −0.01em → 0 | Near-neutral zone |
| Small, 13–16pt | 0 → +0.005em | Beginning to need air |
| Tiny, 11–12pt | +0.007 → +0.01em | Small letters mush together without it |
| **ALL-CAPS labels** | **+0.05 → +0.08em** | All-caps without tracking is *always* wrong |
| Tab / micro labels | +0.01 → +0.03em | Legibility at a glance |
| Text over translucent glass | **+0.005em on top of base** | Background noise costs legibility |

## 2.5 Leading (line-height) law

**Leading is inversely proportional to size.** Tight for large, loose for small.

| Context | Ratio |
|---|---|
| Headlines 22pt+ | 1.05 – 1.10 — tight leading makes a multi-line headline read as one solid block |
| Subheadings 17–22pt | 1.15 – 1.25 |
| Body copy 15–17pt | 1.35 – 1.45 |
| Small body / captions 13pt | 1.45 – 1.55 |
| Micro 11–12pt | 1.50 – 1.60 |

**Single-line text** may use tighter leading than multi-line — but if the text *might* wrap, use the multi-line value.

**Exception — dense data/UI:** in tightly packed tables, sidebars, and compact chrome (not flowing paragraphs), reduce leading by one step: body 1.40 → 1.20.

## 2.6 Weight hierarchy

| Weight | Value | Use |
|---|---|---|
| Ultralight | 100 | Decorative only — giant numerals (battery %, weather temp). Almost never sentences. |
| Thin | 200 | Oversized numerals, decorative large-type displays |
| Light | 300 | Generous large-type contexts; elegant, airy |
| **Regular** | **400** | **The default. Body text, standard labels.** |
| Medium | 500 | Slightly emphasized body, nav items, section labels, text over glass |
| Semibold | 600 | Strong emphasis: headlines in body, button labels, list headers |
| Bold | 700 | Maximum UI emphasis: important labels, active states, alerts |
| Heavy | 800 | Marketing, banners, emphasis within bold contexts |
| Black | 900 | Marketing only — ad and keynote display headlines |

**Never rely on size alone for hierarchy.** "Semibold 17pt at 1.2 leading" creates a headline feel without jumping to a larger size — that combination is the Apple move.

**Floor rule:** at 11–13pt, minimum weight is Regular 400. Light or Thin at small sizes is an anti-pattern — the strokes disappear.

## 2.7 Type and color

| Level | Opacity of foreground | Use |
|---|---|---|
| Primary | 100% | Majority of text |
| Secondary | ~60% | Supporting metadata, descriptions, timestamps |
| Tertiary | ~35–40% | Placeholders, inactive labels, hints |
| Quaternary / disabled | ~25% | Disabled controls |

Derive these by lowering the **opacity of the foreground color**, never by picking a fixed gray hex. A fixed gray breaks in the opposite mode and over materials; an opacity-derived value adapts automatically.

## 2.8 Dynamic Type / responsive typography

- Every text style must scale with the user's preferred text size, up to the maximum accessibility setting.
- Layouts must **reflow, not clip**. At large sizes, horizontal label/value rows become stacked vertical rows.
- Icons paired with text scale with it, preserving the optical relationship.
- Line-length ceiling: 60–75 characters for comfortable reading. On wide viewports, constrain the text column rather than letting it span full width.
- Test at both the minimum and maximum supported sizes. If either breaks, the layout is wrong — not the setting.

## 2.9 Typography in motion

See [12 — Motion Graphics](12-motion-graphics.md) §4 for full kinetic-type specification. Core UI rules:

- **Text animates purposefully only**: slides, fades, or numeric count transitions. Never random/wobble effects.
- **Numbers count, they don't cut.** A changing value rolls or counts to its new state (150–300ms), giving the change weight.
- **Per-character stagger** for an entrance: 15–30ms per character, maximum ~12 characters before it reads as slow. For words, 40–60ms per word.
- **Never animate `font-size` or `font-weight`** — both trigger layout. Animate `transform: scale()` on a wrapper, or cross-fade two pre-rendered weights.
- **Optical size shifts during scale:** if text scales past the 20pt Text/Display boundary during an animation, it should visually resolve at the correct optical variant when it settles.

---

**Prev:** [01 — Philosophy](01-philosophy.md) · **Next:** [03 — Color](03-color.md)
