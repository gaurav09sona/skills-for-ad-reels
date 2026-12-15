# Design directions

Use this after interview round 2 to turn "these colours, this feel" into tokens, fonts and layout choices. Each direction is a starting point drawn from a site that works; adjust it to the brand rather than cloning the site.

Contents: [Choosing](#choosing) · [The five directions](#the-five-directions) · [A palette from one brand colour](#a-palette-from-one-brand-colour) · [Fonts](#fonts) · [The design floor](#the-design-floor) · [Layout habits](#layout-habits)

## Choosing

| They say… | Direction |
|---|---|
| clean, modern, minimal, "like Knock / Linear / Stripe", SaaS | 1 Clean product |
| premium, calm, natural, glass, "like Oxygen / Apple" | 2 Atmospheric glass |
| bold, confident, agency, editorial, "like CEEK", fashion | 3 Editorial agency |
| dark, techy, futuristic, AI, "like Revyve / Vercel" | 4 Dark depth |
| warm, friendly, approachable, local, human | 5 Warm and friendly |

If they gave only colours, pick the direction from the business: software → 1, agency → 3, AI or developer tools → 4, services for consumers → 5, premium or wellness → 2. Say which you picked and why in one line.

All tokens below go in the `:root` block of `public/assets/css/site.css`. Only the ones that differ from the starter are listed.

## The five directions

### 1 Clean product
Model: knock.app, and Redditraffic v4. Near-white page, near-black ink, one hot accent used sparingly, hairline borders, small radii, monospace eyebrows, real UI mock-ups as the imagery.

```css
--bg: #F9F9F8; --surface: #FFFFFF; --surface-2: #F3F2F0; --ink: #1D2023; --ink-2: #3C4046; --muted: #60646A;
--line: #E9E8E7; --line-strong: #D5D3D0; --dark: #1D2023;
--radius-sm: 6px; --radius: 10px; --radius-lg: 14px; --radius-btn: 8px; --display-weight: 500; --display-tracking: -0.03em;
```
Fonts: display Inter Tight or Geist at weight 500; body Inter; JetBrains Mono for eyebrows and labels. Headlines left-aligned, about 60px on desktop, tight leading. Buttons small and square-ish. Sections separated by space and hairlines, not colour blocks. Motion: A5 everywhere, S5, A4, A9.

### 2 Atmospheric glass
Model: oxygen-agent.com. A full-bleed photograph or film sets the mood; content sits on frosted-glass panels; type is medium-weight and quiet; lots of air.

```css
--bg: #FCFBF8; --surface: rgba(255, 255, 255, .62); --surface-2: rgba(255, 255, 255, .4); --ink: #151515; --ink-2: #33352F; --muted: #5C6058;
--line: rgba(21, 21, 21, .10); --line-strong: rgba(21, 21, 21, .18); --dark: #14170F;
--radius: 16px; --radius-lg: 24px; --radius-btn: 12px; --display-weight: 500; --display-tracking: -0.045em;
```
Glass panel: `background: var(--surface); backdrop-filter: blur(18px) saturate(1.3); border: 1px solid rgba(255,255,255,.7); box-shadow: 0 20px 50px rgba(40,50,30,.12)`. Use glass only over imagery, and check text contrast over the busiest part of the picture. Needs one excellent photograph or film from the person; without it, choose another direction. Centred hero, pill eyebrow. Motion: S13 or S11, A7, I5, A3, A2.

### 3 Editorial agency
Model: ceek.co.uk. Type does the work. Full-width bands alternating black, sand and white; very large headings; uppercase service lists; pill buttons; photography for case studies only.

```css
--bg: #FFFFFF; --surface: #FFFFFF; --surface-2: #F0EDE8; --ink: #000000; --ink-2: #1F1F1F; --muted: #585858;
--line: #E2E0DC; --line-strong: #000000; --dark: #1A1A1A;
--radius-sm: 0px; --radius: 4px; --radius-lg: 8px; --radius-btn: 999px; --display-weight: 700; --display-tracking: -0.035em;
```
Fonts: Manrope or Archivo for everything, 700 for display. Headings can go to 96px; set service lists in uppercase at 40 to 64px with hairline dividers. Use `.band-dark` and a sand band (`background: var(--surface-2)`) to pace the page. The accent can be the brand colour or simply black. Motion: I4, S6, A1 with large logos, S12, S9, few effects done big.

### 4 Dark depth
Model: Revyve v2. Near-black page, one luminous accent, edge-lit cards, contour lines and grain so the dark feels like a lit room instead of a void.

```css
--bg: #050608; --surface: #0C0F16; --surface-2: #10141D; --ink: #F4F6FA; --ink-2: #C9CFDA; --muted: #9AA3B2; --faint: #6B7482;
--line: rgba(255, 255, 255, .08); --line-strong: rgba(255, 255, 255, .16); --dark: #030406; --dark-text: #AEB6C4;
--accent: #2563EB; --accent-btn: #2563EB; --accent-btn-hover: #1D4FD8; --accent-text: #7FA6FF; --accent-soft: rgba(37, 99, 235, .14); --accent-border: rgba(127, 166, 255, .28);
--glow: rgba(127, 166, 255, .14); --contour: rgba(127, 166, 255, .55);
--shadow-1: inset 0 1px 0 rgba(255, 255, 255, .06), 0 1px 2px rgba(1, 3, 10, .45);
--shadow-2: inset 0 1px 0 rgba(255, 255, 255, .08), 0 22px 44px -26px rgba(1, 4, 16, .95);
```
Also set `html { color-scheme: dark; }`, `"theme_color"` in `site.json`, and the checklist icon stroke to a light colour. On dark, raise body text weight slightly or add `letter-spacing: 0.002em`; pure white body text glares, so body uses `--ink-2`. Cards get the top edge highlight in `--shadow-1`. Motion: A7 contours and grain, S11, I1 on every card, A5 in a device, S7, S3.

### 5 Warm and friendly
Model: Redditraffic v4's palette. A sand page, white cards, a warm accent, rounded corners, a human voice.

```css
--bg: #F4EEE6; --surface: #FFFFFF; --surface-2: #FBF7F2; --ink: #121110; --ink-2: #3F3A35; --muted: #57524C; --faint: #8E867E;
--line: #E8E4DE; --line-strong: #DCD8D2; --dark: #121110;
--radius: 14px; --radius-lg: 20px; --radius-btn: 10px;
```
Fonts: Inter Tight display at 600, Inter body; or a rounded display such as Bricolage Grotesque for more character. White bands (`.band`) between sand sections. A founder photo and a signed note work well here. Motion: Signature pack.

## A palette from one brand colour

**Two colours given, one dark and one bright** (say navy and orange): the bright one is `--accent` (buttons, highlights). The dark one becomes the ink: `--ink`, `--dark` and the footer, and it can tint the neutrals. A dark colour makes a poor accent because it cannot stand out from the text.

When they give a single colour (say `#0E7C66`):

1. **`--accent`** is the colour itself. Use it for large text, icons, dots and glows.
2. **`--accent-btn`**: the button fill must give white text 4.5:1. If the brand colour is too light, mix in black a step at a time (`color-mix(in srgb, <brand> 80%, #000)`, then 75%, 70%) and measure until it passes; oranges and greens often need 20 to 30% black; if the brand colour is very light (yellow, mint), use dark text on it instead of white.
3. **`--accent-text`**: for small accent-coloured text. On light pages mix about 30% black in; on dark pages mix about 40% white in. It must reach 4.5:1 on the page colour.
4. **`--accent-soft`** and **`--accent-border`**: about 8 to 10% and 25 to 30% of the accent over the surface.
5. **`--glow`**: the accent at 12 to 16% opacity.
6. **Neutrals lean toward the accent's temperature.** Warm accents (red, orange, yellow) get warm greys and a cream page; cool accents (blue, green, violet) get cool greys and a cooler white. Pure `#FFFFFF` page with pure grey text looks unfinished.
7. **One accent.** If they give two brand colours, the second is for small touches (a second aurora blob, a tag) and never competes for buttons.

Check every text and background pair for contrast before building pages. Accent text on an accent-soft background and white text on the accent are the two that fail most often.

If they said "you pick": choose from the business and its competitors. Avoid the default blue-to-purple gradient look; pick one confident colour that their competitors are not using.

## Fonts

Free families that hold up at large sizes (all on Google Fonts): **Inter Tight** (neutral, tight), **Geist** (technical, calm), **Manrope** (rounder, friendly-bold), **Archivo** (strong, editorial), **Bricolage Grotesque** (characterful), **Instrument Serif** or **Fraunces** (a serif display for premium or editorial sites), **JetBrains Mono** or **Geist Mono** (labels, eyebrows).

- Two families at most, plus an optional mono for labels.
- Display: 500 to 700 weight, negative tracking (-0.03 to -0.045em), line-height 1.0 to 1.1. Body: 16 to 18px, line-height 1.55 to 1.7, max about 68 characters a line.
- If the brand has its own fonts, use them and self-host the files in `public/assets/fonts` with `font-display: swap`.
- Self-hosting the chosen fonts before launch is better for speed and privacy than the Google Fonts link the starter ships with; mention it in the hand-over.

## The design floor

Every site gets these regardless of direction. They are the difference between "built" and "finished".

- `text-wrap: balance` on headings, `pretty` on paragraphs (in the starter).
- Themed selection colour, focus rings and input states (in the starter).
- Tabular numbers on stats, prices and tables.
- Buttons have hover, press (`:active` dips 1px and scales .98) and focus states. Hover effects only on devices with a mouse.
- Cards get a real elevation: a hairline border plus a soft two-layer shadow on light; a top edge highlight plus a deep soft shadow on dark.
- Tap targets at least 44px. A skip link. Real `alt` text; decorative art gets `aria-hidden`.
- One clear primary action per screen, in the accent. Everything else is secondary.
- Consistent section rhythm: the `--section` spacing token, not ad-hoc padding.
- A favicon that matches the brand (replace `public/favicon.svg`) and a share image.

## Layout habits

- Container about 1240px, generous side gutters. Text blocks narrower (620 to 760px).
- Break the grid on purpose once or twice: a full-bleed band, a statement at twice the size, a pinned scene.
- Alternate dense and airy sections. Follow a busy animated section with a quiet typographic one.
- Design the phone layout as its own layout. Stack, simplify, drop decorative layers; never shrink the desktop.
- Real product mock-ups built in HTML beat screenshots (they stay sharp, they animate, they theme). Give platform UI its platform's own system font so it reads as real.
