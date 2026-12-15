# 04 — Layout, Spacing & Grid

← [SKILL.md](../SKILL.md) · Images: [`assets/01-foundations/`](../assets/01-foundations/), [`assets/08-platforms/`](../assets/08-platforms/)

---

## 4.1 The 8-point spatial system

Every margin, gap, and inset is a multiple of the base unit (4pt, with 8pt as the dominant rhythm). This produces the quiet "everything lines up" precision that reads as native; arbitrary values instantly read as foreign.

| Token | Value | Use |
|---|---|---|
| none | 0 | Elements touching directly |
| xxs | 2pt | Hairline gaps, icon-to-icon micro spacing |
| xs | 4pt | Tight inline spacing (icon to label), stacked tight elements |
| s | 8pt | Standard compact: icon-to-label, inline element gaps |
| **m** | **16pt** | **Default: card padding, list row gaps, component margins** |
| l | 24pt | Section spacing: between content sections, card-to-card in a grid |
| xl | 32pt | Major section breaks |
| xxl | 40pt | Page-level padding, major breathing room |
| xxxl | 48–56pt | Hero spacing, between major page sections |

### Additional rhythm values
| Value | Use |
|---|---|
| 4pt | Minimum gap between two adjacent interactive controls |
| 6pt | Between a label and its right-aligned value in a settings row |
| 10pt | Between a title and its subtitle within a component group |
| 12pt | Gap in a horizontal row of controls |
| 20pt | Between a nav bar and content below (when no safe-area padding) |
| **44pt** | **Minimum hit area — invisible, may exceed the visible element** |

## 4.2 Grids by platform

### iPhone (standard portrait)
| Metric | Value |
|---|---|
| Logical width | 375pt |
| Side margins | 16pt for full-width content |
| Standard content width | 343pt (375 − 16 − 16) |
| Text-heavy margins | 20pt (content width 335pt) |
| Minimum touch target | 44 × 44pt |

### iPad (standard portrait)
| Metric | Value |
|---|---|
| Side margins | 20pt compact, 24–32pt regular |
| Split-view sidebar | 320pt compact, 375pt regular |

### Mac
| Metric | Value |
|---|---|
| Title bar | 28pt standard, 38pt with toolbar |
| Window content margins | 16–20pt |
| Grouped content | 0 side margin (cells go edge-to-edge in the scroll area), 16pt internal padding |

## 4.3 Margins and safe areas

- Maintain generous, consistent outer margins. Apple layouts rarely let content touch the true viewport edge.
- Reserve extra clearance wherever floating chrome (toolbars, tab bars, home indicator) might overlap content. Real content is never obstructed by floating material.
- Bottom padding in scrollable content: **16–24pt minimum** so the last element scrolls clear of bottom bars.

## 4.4 Padding within components

### Cards and cells
| Context | Padding |
|---|---|
| Card, all sides | 16pt |
| Grouped-list cell | 16pt left/right, 12pt top/bottom (compact), 14–16pt (comfortable) |
| Title inside card | 16pt from left and top |
| Title → description gap | 4pt (tight, intra-component) |
| Description → card bottom | 16pt |

### Buttons
| Context | Padding |
|---|---|
| Horizontal, standard | 16pt minimum |
| Horizontal, prominent | 20–24pt |
| Vertical, standard | 10–12pt (total height ~44pt with 17pt text) |
| Vertical, primary CTA | 14–16pt (total height ~48–52pt) |
| Icon-only | 44 × 44pt hit area, icon 18–24pt centered |

### Input fields
| Context | Value |
|---|---|
| Horizontal padding | 12pt |
| Vertical padding | 8pt |
| Total height | ~36pt for 17pt text |

### Navigation bar
| Context | Value |
|---|---|
| Height | 44pt standard, 96pt with large title area |
| Content | Vertically centered in the 44pt band |
| Left/right buttons | 8pt from edge, 44 × 44pt touch area |

## 4.5 Alignment rules

| Rule | Detail |
|---|---|
| Left-align text | Default for left-to-right languages |
| Right-align numeric values | Settings rows, tables — values align at the right |
| Center-align **only** | Dialog text, empty states, button labels, short display headings, tab labels |
| **Never center-align** | Body paragraphs, list content — ragged left edges destroy scannability |
| Edge-to-edge | List rows, photo-grid images, background surfaces |
| Content-aligned | Everything inside a component shares one left edge — text, fields, labels |

## 4.6 Vertical rhythm

- Within a section, gaps between items are **constant** (e.g. always 16pt between cards).
- Between sections, the gap is **at least 1.5× larger** than the within-section gap (e.g. 16pt within, 24–32pt between). The difference must be visible, not merely measurable.
- First content element below a navigation bar: 16pt gap, or the safe-area inset if a scroll-edge effect is in play.

## 4.7 Grouping and proximity

- Physical proximity implies logical relationship. A control sits as close as possible to what it affects.
- A group of controls mirrors the arrangement of the things they control — stacked in the same order, aligned to the same axis.
- **Diagnostic:** if a control needs an explanatory label purely because its position doesn't make its function obvious, the mapping is weak. Move it before adding words.

## 4.8 Standard screen blueprints

### Standard iPhone screen, top to bottom
1. Status bar (safe area, ~44–54pt depending on device)
2. Navigation bar — 44pt, or 96pt with large title
3. 16pt gap
4. Content, 16pt side margins
5. 16–24pt bottom scroll padding
6. Tab bar — 49pt + 34pt home-indicator inset = 83pt total

### Settings screen
1. Large title (34pt) with 96pt nav area
2. Section header — 13pt uppercase Semibold, gray, +0.06em tracking, 16pt top margin, 6pt to first row
3. Grouped rows on a `#F2F2F7` background, white cells, 10–12pt outer radius on first/last rows only
4. Separator at 16pt inset from left
5. Section footer — 13pt regular gray, 6pt from last row, 16pt bottom margin
6. 24–32pt between groups

### Media / card grid
- 2-column on iPhone: 16pt outer margins, 12pt gutter → card width (375 − 32 − 12) / 2 = 165.5pt
- Consistent aspect ratio across all cards in one grid
- 16pt gap between rows, 24pt before a new section

### Hero / feature layout
1. 48–56pt top spacing
2. Display headline, 34pt+ Large Title or larger for marketing, −0.02em
3. 12–16pt to subheading (17–20pt, secondary color)
4. 24–32pt to primary CTA
5. 40pt+ below CTA before subsequent content

---

**Prev:** [03 — Color](03-color.md) · **Next:** [05 — Shape & Corners](05-shape-corners.md)
