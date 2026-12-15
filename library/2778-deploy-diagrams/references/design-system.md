# Design system — Deploy animated diagrams

Match these exactly. The family reads as one system because the palette, type,
surface, and motion are consistent. Deviating on any one of them (a stray hue, a
gradient, a green up-arrow) is what makes a new diagram look bolted-on.

## Table of contents
1. Color tokens
2. The "no" rules (why the family looks restrained)
3. Typography
4. The viewport card shell (copy-paste CSS)
5. Motion timing constants
6. Accessibility

---

## 1. Color tokens

**Accent (indigo) — the only chromatic color in the system.**

| Token | Hex | Use |
|---|---|---|
| Brand primary | `#474DEF` | Primary buttons, the strongest accent moment |
| Accent | `#5B61E0` | Diagram default accent: cores, pulses, active strokes |
| Accent muted | `#4B4FB0` | Secondary accent, quieter fills |
| Accent soft | `#8487D6` | Secondary lines, less-important marks |
| Accent light | `#A6ABFF` / `#C4C7FF` | Highlights, core gradient inner stop, small text on dark |
| Accent deep | `#33367A` / `#383C8A` / `#2A2C66` | Verdict serif text, core gradient outer stop |

Accent as translucent strokes: `rgba(75,79,176,.20–.42)` for faint/active links,
`rgba(91,97,224,.20–.5)` for core rings.

**Greys / neutrals (everything non-accent).**

| Where | Hex |
|---|---|
| Dark bg (page/hero) | `#08080E`, `#0B0B14`, `#0D0D14` |
| Dark panel | `#101019`, `#12121D`, `#171725` |
| Muted text on light | `#8A8BA3`, `#9A9AAB`, `#6E6E84`, `#4B4C66` |
| Faint meta on light | `#B0B1C6`, `#B7B8C8` |
| Light surface | `#FFFFFF`, `#F6F6FB`, `#F1F1FA`, `#F7F7FC` |
| Light border | `#E8E8F1`, `#ECECF4`, `#E6E7F2` |
| Grey mark (inactive/neutral) | `#C6C7D4`, `#C7C8DE`, `#DBDCE6` |

**Asset brand colors** (only when literally drawing token logos): BTC `#F7931A`,
ETH `#627EEA`, SOL gradient `#9945FF→#19D3FF`, HYPE `#50d2c1`. These are the *one*
place brand gradients are allowed, because they're logos, not UI.

## 2. The "no" rules

These exist because the family was explicitly cleaned up to look like a precise
fintech-AI system, not a web3 poster.

- **No gradient backgrounds** on buttons, cards, or sections. Use flat solids.
  If you're tempted to add a radial glow behind something, don't — use a solid
  surface and let the motion carry the life. (Chart *area fills* under a line
  inside an SVG may fade to transparent; that's data-viz shading, not a
  background, and is optional.)
- **No glows as decoration.** Prefer soft drop *shadows*. A colored box-shadow
  bloom around a button/card reads as dated. The one sanctioned "glow" is the
  small `feGaussianBlur` on a *moving pulse dot*, which sells the motion.
- **No green/red** for long vs short vs up/down. Show state with accent (active)
  vs grey (inactive) and the text label. This keeps the system on one hue and
  avoids the traffic-light cliché.
- **One accent hue.** Don't add teal/purple/amber "for variety". Variety comes
  from value (light vs deep indigo) and from grey, not from new hues.

## 3. Typography

Reference by these family names — the Webflow site already hosts them, and for
local rendering the browser falls back gracefully.

- **`Geistmono`** (mono): status headers, axis labels, small caps labels,
  legends, numbers inside dense tables. Letter-spacing `.05–.2em` for the
  all-caps micro-labels.
- **`Seasonserif`** (serif): the big statement numbers and single-word verdicts
  (`SHORT`, `+171%`). This serif-for-numerals move is a signature of the family.
- **`Inter`** / system sans: body copy, section ledes.

Standalone files can pull Geist Mono + Fraunces (a close Seasonserif stand-in) +
Inter from Google Fonts; in the pushed embed just name the families and let the
site fonts resolve.

## 4. The viewport card shell (copy-paste)

Every diagram sits in this shell. Namespace the classes per diagram (shown here
with `vpx-`).

```html
<div class='vpx-vp'>
  <div class='vpx-head'>
    <span class='vpx-dot'></span>
    <span>super-perps &middot; signal bus</span>
    <span class='r'>18 inputs &middot; 6 groups &middot; 1 output</span>
  </div>
  <svg class='vpx-conv' id='vpxconv' viewBox='0 0 1000 440'></svg>
  <div class='vpx-foot' id='vpxfoot'></div>
</div>
```

```css
.vpx-vp{position:relative;border:1px solid #E8E8F1;border-radius:24px;
  background:#fff;overflow:hidden;box-shadow:0 40px 90px -64px rgba(70,70,130,.4);}
.vpx-head{display:flex;align-items:center;gap:10px;padding:16px 22px;
  border-bottom:1px solid #ECECF4;font-family:'Geistmono',ui-monospace,monospace;
  font-size:11.5px;color:#8A8BA3;}
.vpx-head .r{margin-left:auto;color:#B0B1C6;}          /* right-aligned meta */
.vpx-dot{width:8px;height:8px;border-radius:50%;background:#5B61E0;
  animation:vpxp 2.4s infinite;}
@keyframes vpxp{0%{box-shadow:0 0 0 0 rgba(91,97,224,.5)}
  70%{box-shadow:0 0 0 8px rgba(91,97,224,0)}100%{box-shadow:0 0 0 0 rgba(91,97,224,0)}}
.vpx-conv{width:100%;height:auto;display:block;}
.vpx-foot{display:flex;flex-wrap:wrap;gap:8px 20px;justify-content:center;
  padding:16px 20px 20px;border-top:1px solid #ECECF4;
  font-family:'Geistmono',ui-monospace,monospace;font-size:12px;color:#8A8BA3;}
```

Notes:
- The header is a fake terminal status line: a live pulsing dot, a `product ·
  scene` label on the left, and a metric summary on the right. It frames the SVG
  as a live readout.
- Keep the SVG `width:100%;height:auto` and drive proportions from the `viewBox`
  so it scales cleanly and stays crisp.
- Dark variants exist (hero panels on `#101019`), but the canonical diagram
  surface is the light card above.

## 5. Motion timing constants

Consistency of *timing* matters as much as color. Use these defaults:

- Path draw-on: `1.2s`–`1.6s`, easing `cubic-bezier(.3,.7,.2,1)`, stagger
  siblings by `~0.08s * index`.
- Pulse travel along a link: `2.4s`–`3.6s` loop; run 2–3 pulses per link with
  `begin` offsets so the link always looks alive.
- State cycle (selection, phase advance): `~2s` per state.
- Core "breathing" ring: `3.2s` radius+opacity loop.
- Count-up: `1.3s`, easeOutCubic.
- Micro-transitions when toggling active state: `.3s`–`.45s` on
  `fill`/`stroke`/`opacity` so changes fade.

## 6. Accessibility

Add a reduced-motion guard so the diagram is calm for users who ask for it:

```css
@media(prefers-reduced-motion:reduce){
  .vpx-dot{animation:none;}
  /* also: skip setInterval cycling and long draw-ons in JS when
     window.matchMedia('(prefers-reduced-motion: reduce)').matches */
}
```

Keep text contrast AA: the muted greys above (`#6E6E84`, `#8A8BA3`) on white are
the floor; don't go lighter for anything that must be read.
