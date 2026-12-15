# 09 — Components

← [SKILL.md](../SKILL.md) · Images: [`assets/07-components/`](../assets/07-components/) (17 refs)

Reference: [`grouped-list-*`](../assets/07-components/) · [`bottom-sheet-*`](../assets/07-components/) · [`tab-nav-bar-*`](../assets/07-components/) · [`music-app-*`](../assets/07-components/).

Every component below assumes the tokens in [reference/TOKENS.md](../reference/TOKENS.md). Motion for each is specified in [11 — Motion Transitions](11-motion-transitions.md).

---

## 9.1 Buttons

### Primary (filled)
| Property | Value |
|---|---|
| Background | Accent color, full opacity (optional subtle 180° gradient) |
| Label | White, Semibold 600, 17pt |
| Radius | 10–12pt, or capsule |
| Height | 44–50pt standard, 36pt compact |
| Padding | 20pt horizontal, 12pt vertical |
| Shadow | **None** — buttons are flat; depth comes from their container |
| Press | Scale 0.96–0.97, opacity 80%, instant (50–80ms) |
| Disabled | Background 40% opacity, label 40% opacity |

### Secondary (tinted / bordered)
- Background: accent at 10–20% opacity, **or** transparent with a 1pt accent border.
- Label: accent color, Semibold 17pt.
- Same dimensions as primary.
- Press: tint deepens to 20–30%, scale 0.97.

### Plain (text-only)
- No background, no border. Label: accent, Semibold or Medium, 17pt.
- Press: label opacity → 50%, no scale (or a very subtle 0.98).
- For: Cancel, Skip, Learn More, inline actions.

### Destructive
- Red filled (white label) or red at 10% tint (red label).
- Only for genuinely destructive, irreversible actions. Use sparingly.

### Icon-only
- 44 × 44pt hit area, glyph 20–24pt centered.
- No background by default. Press: a circular accent-at-10% highlight appears behind the glyph.

## 9.2 Navigation bar

| Property | Value |
|---|---|
| Height | 44pt standard · 96pt with large title (44 + 52pt title area) |
| Contents | Back button (left), title (center, Semibold 17pt), action(s) (right) |
| Background | Chrome material — blur 30–40px, saturate 180%, white 50% (light) |
| Bottom edge | **No border line.** A scroll-edge effect: a subtle blur/gradient mask appears where content passes under the bar, and is minimal when content is at rest at the top. |
| Back button | Left chevron (12 × 20pt) + previous screen's name, accent blue, Regular 17pt |

Large-title behavior: the 34pt title sits below the 44pt bar and collapses into the bar as content scrolls, cross-fading with the inline 17pt title.

## 9.3 Tab bar

| Property | Value |
|---|---|
| Height | 49pt + 34pt home-indicator inset = 83pt total |
| Items | 3–5 tabs, never more |
| Item layout | Icon 24pt above label 10–11pt, 4pt gap, vertically stacked |
| Active | Icon + label in accent; icon may switch to its filled variant |
| Inactive | Gray at ~60% opacity |
| Background | Chrome/translucent, blur 30–40px |
| Hit area | Bar width ÷ tab count × full height; ≥64pt wide per tab |
| Selection indicator | Apple's default is **color change only** — no pill. A capsule at accent-15–20% behind the selected icon is an accepted variant. |

iOS 26+ variant: the tab bar floats as a detached Liquid Glass capsule inset from the screen edges, and can shrink to a compact pill on scroll. See [`assets/07-components/tab-nav-bar-01`](../assets/07-components/).

## 9.4 Cards

### Standard
| Property | Value |
|---|---|
| Background | Secondary Grouped (`#FFFFFF` / `#2C2C2E`) |
| Radius | 14–16pt |
| Padding | 16pt all sides |
| Shadow | Y 2pt, blur 6–8pt, 8–10% |
| Border | None — the shadow provides separation |
| Gap between cards | 8–12pt in a stack |
| Gap between groups | 16–24pt |

### Elevated
Radius 16–20pt · Shadow Y 4–6pt, blur 16–20pt, 12%.

## 9.5 List / grouped table view

| Property | Value |
|---|---|
| Row height | 44pt standard · 60pt with subtitle or icon · variable for rich content |
| Row background | Secondary Grouped (white card on the blue-gray grouped background) |
| Row padding | 16pt left/right, 12–14pt top/bottom |
| Separator | 1pt hairline starting **16pt from the left** (aligned with the row's text, not the screen edge), running to the right edge. Gray @36% light / Gray4 @65% dark. |
| Section header | 13pt, Semibold/Medium, UPPERCASE, +0.06em tracking, gray. 16pt top margin, 6pt to first row. |
| Section footer | 13pt Regular gray, 6pt from last row, 16pt bottom margin. For explanatory text. |
| Corner treatment | **First and last rows** in a group get rounded outer corners (10–12pt); middle rows are square. This makes the group read as one block. |
| Chevron accessory | 8pt right-pointing chevron, gray, on rows that lead to another screen |
| Press | Row background changes instantly on pointer-down, releases on pointer-up |

## 9.6 Toggle / switch

| Property | Value |
|---|---|
| Size | 51 × 31pt |
| Off track | Gray 5 (light) / Gray 4 (dark) |
| On track | Green (system default) or accent, depending on context |
| Knob | White circle, 27pt diameter, 2pt inset from the track edge |
| Knob shadow | Y 1pt, blur 3pt, black 15–20% |
| Animation | Knob springs — damping 0.7–0.8, response 0.15–0.2; track color cross-fades simultaneously; 150–200ms visible |
| Hit area | The full 51 × 31pt region, plus padding to reach 44pt vertically |

## 9.7 Text input / search field

| Property | Value |
|---|---|
| Height | 36pt |
| Background | Gray 6 (light) / Gray 5 (dark) — a fill distinct from the parent |
| Radius | 10pt |
| Padding | 12pt horizontal, 8pt vertical |
| Placeholder | Tertiary foreground (~40%), Regular 17pt |
| Focus | Background shifts one step (Gray 5 light / Gray 4 dark); a 2pt accent cursor appears. **No border glow, no shape change** — Apple keeps focus calm. |
| Leading icon | Magnifying glass, 17pt, gray, 6pt after the left padding |
| Clear button | 17pt gray-filled circle with a white ×, appears only when text is present, 12pt from the right |

## 9.8 Alert / dialog

| Property | Value |
|---|---|
| Width | 270pt (iPhone) / 300pt (iPad) |
| Radius | 14pt |
| Background | Regular material, or solid Secondary Grouped if material is unavailable |
| Shadow | Y 8pt, blur 24pt, 14% |
| Title | Centered, Semibold 17pt, primary |
| Message | Centered, Regular 13pt, secondary, 6pt below title |
| Actions | Side-by-side for exactly 2; stacked vertically for 3+. Separated by 1pt hairlines; outer buttons inherit the alert's corner rounding. |
| Button text | 17pt. Default: accent, Semibold. Cancel: accent, Regular. Destructive: red. |
| Button height | 44pt |
| Scrim | Black at 40%, fading in over 150ms |

## 9.9 Notification banner

| Property | Value |
|---|---|
| Width | Screen width − 8pt each side |
| Position | Below the status bar, 8–12pt top offset |
| Height | Variable, ~64–80pt (icon + title + message) |
| Radius | 16pt |
| Background | Regular/Thick material |
| Shadow | Y 6pt, blur 20pt, 15% |
| Entry | Slides down from off-screen. Spring: damping 0.8, response 0.3 (slight settle at the bottom of travel) |
| Exit | Slides back up — same path. Damping 1.0, response 0.3 for programmatic dismissal. |
| Gesture dismissal | 1:1 finger tracking upward, release velocity handed to the exit spring |

## 9.10 Bottom sheet / action sheet

| Property | Value |
|---|---|
| Width | Full screen width |
| Top corners | 24pt radius; bottom flush with screen edge, no radius |
| Background | Regular/Thick material with backdrop blur |
| Shadow | Cast upward into the gap above the sheet: Y 0, blur 16–24pt, black 15% — separating it from the dimmed content behind |
| Drag handle | 36 × 5pt capsule, gray @30%, centered, 8pt from the sheet top |
| Detents | Common: medium (~50% height) and large (~92%). Dragging between them snaps by momentum projection. |

**Action sheet variant:** a list of 44pt-tall action buttons (centered 17pt text, hairline separators) inside one 14pt-radius rounded rectangle, with **Cancel** as a separate 14pt-radius rectangle 8pt below.

Entry/exit motion: [11 — Motion Transitions](11-motion-transitions.md) §3.

## 9.11 Popover

| Property | Value |
|---|---|
| Max width | 320pt (iPad) / screen width − margins (iPhone) |
| Radius | 14pt |
| Background | Regular material |
| Shadow | Y 4pt, blur 16pt, 12% |
| Arrow | Triangular pointer on the edge nearest the trigger, 20pt wide × 10pt tall, matching the popover background |
| Entry | Scale 0.92 → 1.0 + fade in, `transform-origin` at the **trigger**. Spring: damping 1.0, response 0.2 |
| Exit | Scale → 0.92 + fade out, same origin, same spring — symmetric |

## 9.12 Segmented control

| Property | Value |
|---|---|
| Height | 32pt |
| Track | Gray 5 (light) / Gray 4 (dark), radius 9pt |
| Selected segment | White (light) / Gray 3 (dark) pill, radius 7pt, 2pt inset, with a Y1 blur3 8% shadow |
| Label | 13pt, Medium when selected, Regular when not |
| Motion | The selected pill **slides** between positions — damping 0.85, response 0.25. Labels cross-fade weight. Never cut. |

## 9.13 Progress and loading

| Type | Spec |
|---|---|
| Determinate bar | 4pt tall, capsule, accent fill on Gray 5 track. Progress animates with ease-out, never linear jumps. |
| Activity spinner | Use only when duration is genuinely unknown and short |
| **Skeleton loader** | Preferred for content. Must match the final content's exact dimensions so there is **zero layout shift** on load. Shimmer: 1200–1500ms, linear, repeating. |
| Staggered reveal | When loaded content appears, stagger list items 30–50ms apart |

---

**Prev:** [08 — Iconography](08-iconography.md) · **Next:** [10 — Motion Core](10-motion-core.md)
