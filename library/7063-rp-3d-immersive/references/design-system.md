# Phase 6a · The GWD house system

This is Contract 3. It is fixed. Read it before `design-tokens.md`, which covers the one layer that is not fixed.

## Why this file exists

Point any capable language model at "build a premium landing page" and it produces the same artefact: a centred hero, a headline in a bold grotesque at about 3rem, a subtitle in grey, two buttons, three rounded feature cards with icons, a violet-to-pink gradient somewhere, and every transition at 500ms. It is competent. It is also the default output of the entire industry, which is exactly why it reads as cheap: the visitor has seen it four hundred times, and recognising a template is the opposite of feeling that something was made for them.

Luxury on screen is not a colour palette and it is not a font. It is **restraint applied consistently**: very few elements, very large jumps between sizes, very little colour, and motion that is slower than feels natural at first. Those are structural properties, so they can be specified as numbers and enforced as tests. That is what follows.

**The system below does not vary between projects.** A pastry film and a jewellery film get different palettes and different words, and the identical spacing ratio, type ratios, tracking, motion curves and restraint rules.

---

## The token block

Paste this into `globals.css` and fill only the four marked values. Do not add tokens outside the scale; the scale existing but being bypassed is the same as not having one.

```css
:root {
  /* ---- DERIVED PER PROJECT. Everything else on this page is fixed. ---- */
  --ground: #0B0B0C;          /* pulled from the footage, see design-tokens.md */
  --ink:    #F2F0EC;          /* the readable extreme against ground */
  --accent: #B99154;          /* exactly one, pulled from something in frame */
  --font-display: 'Family A', Georgia, serif;
  --font-ui:      'Family B', system-ui, sans-serif;
  /* -------------------------------------------------------------------- */

  /* ink steps. derive by opacity, never by picking new hex values */
  --ink-70: color-mix(in srgb, var(--ink) 70%, transparent);
  --ink-40: color-mix(in srgb, var(--ink) 40%, transparent);
  --ink-15: color-mix(in srgb, var(--ink) 15%, transparent);
  --hairline: 1px solid var(--ink-15);

  /* space. Fibonacci, because the large gaps are the point.
     section padding comes from --s-8 and --s-9 only. */
  --s-1: 4px;   --s-2: 8px;   --s-3: 12px;  --s-4: 20px;  --s-5: 32px;
  --s-6: 52px;  --s-7: 84px;  --s-8: 136px; --s-9: 220px;

  /* type. four sizes on a page, no more. the gap between them is the design. */
  --t-display:   clamp(3.2rem, 11vw, 13rem);
  --t-statement: clamp(1.9rem, 4.2vw, 3.6rem);
  --t-body:      clamp(1rem, 1.05vw, 1.15rem);
  --t-label:     11px;

  /* tracking. large type tightens, small type opens. this single pair of
     rules does more for perceived quality than any font choice. */
  --tr-display: -0.03em;
  --tr-statement: -0.02em;
  --tr-body: 0;
  --tr-label: 0.22em;

  /* leading */
  --lh-display: 0.94;
  --lh-statement: 1.06;
  --lh-body: 1.6;

  /* motion. two bands, never one. */
  --d-react: 220ms;                                  /* hover, press, toggle */
  --d-reveal: 900ms;                                 /* dissolve, reveal, film */
  --ease-out-soft:  cubic-bezier(0.22, 1, 0.36, 1);
  --ease-in-out-film: cubic-bezier(0.65, 0, 0.35, 1);

  /* surface */
  --r: 2px;                                          /* UI corners */
  --r-plate: 6px;                                    /* the video plate only */
  --shadow-ambient: 0 24px 60px -30px rgb(0 0 0 / 0.55);
}

html { -webkit-font-smoothing: antialiased; }
body {
  background: var(--ground);
  color: var(--ink);
  font-family: var(--font-ui);
  font-size: var(--t-body);
  line-height: var(--lh-body);
  overflow-x: clip;      /* clip, not hidden. hidden breaks position: sticky. */
}
@media (prefers-reduced-motion: reduce) {
  * { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
}
```

## The rules behind the numbers

**Scale contrast, not scale variety.** Display over body is roughly 8:1 here. The generic look comes from filling the middle: a 1.5rem subhead, a 1.25rem lead, a 1.1rem body, each barely distinguishable from the next. Four sizes with big gaps reads as edited. Seven sizes with small gaps reads as accidental, whatever the values are.

**Tracking is the cheapest luxury signal there is.** Display type tightened to `-0.03em` and 11px uppercase labels opened to `0.22em` will make a free font look considered. Both defaults, `normal` tracking on a 13rem headline and `normal` on an uppercase micro-label, look wrong to a trained eye and neither is obvious until you have seen it corrected.

**Leading under 1.0 on display type.** `0.94` is deliberate. Headlines that sit on the default `1.2` float apart and read as a web page; headlines set tight read as print.

**One accent, under five percent.** The accent exists to be rare. If it appears in a button, a label, a rule, an icon, and a hover state, it stops meaning anything. Budget: **the accent covers less than 5% of the pixels in any full-viewport screenshot.** This is measured, not estimated, in the audit.

**At most two true hues in the whole page.** Ground and ink are the same hue family at opposite ends. Accent is the second. Everything else is an opacity step of ink. A third hue is where "designed" turns into "assembled".

**Two duration bands, never one flat number.** A hover that takes 500ms feels broken; a film dissolve that takes 220ms feels cheap. Using one value for both is the single most common motion mistake, and it is why so many otherwise careful pages feel sluggish and rushed at the same time. The 400 to 600ms range is banned as a general-purpose default for exactly this reason.

**No overshoot.** No spring, no bounce, no `cubic-bezier` with a negative or above-one control point on the y axis. Overshoot reads as playful. Playful is a legitimate design language and it is not this one.

**Corners stay near square.** `2px` on UI, `6px` on the video plate, nothing above `8px` on anything holding content. The 12 to 16px rounded card is the visual signature of the template era.

**Hairlines, not borders.** `1px` at 15% ink. If a border is visible as a line rather than felt as an edge, it is too strong.

**One ambient shadow, never a glow.** A coloured `box-shadow` is a neon effect, and neon is the opposite of expensive. The commonest instance is a small marker dot given a soft accent glow, `box-shadow: 0 0 14px rgba(accent, 0.9)`. Every build made with this skill so far reached for it, which is exactly why it is on the list. The fix is not a dimmer glow, it is no glow: let the dot be the accent colour at full opacity against the ground and give it a hairline halo of negative space instead. It reads sharper at every size and it survives being screenshotted.

**Nothing is centred by default.** Set the main content column asymmetrically, for example columns 2 through 8 of a 12 column grid, and reserve full centring for one deliberate statement moment per page. Centred-everything is the strongest single tell of a generated layout.

**One section per page should be mostly empty.** More than 60% negative space. This feels wasteful while building and is the thing visitors read as confidence.

**Vary the section structure.** Three consecutive sections with the same shape (heading, paragraph, three cards) is a template. Alternate: full-bleed plate, then a quiet asymmetric spread, then a horizontal rail, then a single line of type alone on the screen.

**Grain, gently.** A noise overlay at 0.04 to 0.06 opacity, animated in discrete steps rather than smoothly, unifies photographic frames with type sitting on them. Above 0.08 it stops being texture and starts being dirt.

**A scrim sized to the text, not the frame.** Text over picture needs a soft directional or radial darkening behind the text block itself. Darkening the whole frame to keep one line legible flattens the image you spent Phase 2 encoding well.

## The blocklist

Enforced by `scripts/audit-design.mjs`. Each of these is a specific, recognisable tell.

| banned | why |
| --- | --- |
| Gradients between two different hues | The purple-to-pink signature. A gradient from a colour to a transparent version of itself is fine and is how scrims are built. |
| `backdrop-filter: blur()` on a translucent card with a light border | Glassmorphism. Dated on arrival and applied by default by every model. |
| Coloured or neon `box-shadow` | Glow reads as arcade, not atelier. |
| `border-radius` above 8px on content surfaces | The template-era rounded card. |
| Emoji anywhere in markup, copy or CSS content | Instantly reads as machine-written. |
| A single transition duration used site-wide | See the two-band rule above. |
| `text-align: center` on body-length copy | Centred paragraphs are hard to read and signal a generated hero. |
| Inter, Poppins, Montserrat, Roboto, Open Sans, Lato or Nunito as the **display** face | These are the industry defaults. Fine as a functional UI face where it genuinely suits; never as the voice of the page. |
| Three or more font families | Two is the count. |
| `01 / 02 / 03` section numbering | Covered in SKILL.md. It is a slide deck habit. |
| Em dashes in copy | House style. |
| "elevate", "unleash", "seamless", "game-changing", "cutting-edge", "revolutionize", "in today's world", "we don't just" | Marketing filler that says nothing. |
| `repeat(auto-fit, minmax(...))` with a known item count | Leaves orphaned cells. Use an explicit `repeat(N, 1fr)` with breakpoints. |
| Hard-coded hex values outside the token block | The scale existing but bypassed is the same as no scale. |

## Audit it

```bash
node scripts/audit-design.mjs
```

It scans `app/`, `components/` and `lib/` for every rule above, checks that the GWD credit is present in the markup, and exits non-zero on any hit. It is not a style opinion at that point, it is a build gate. Run it before handover, and fix what it reports rather than adding an exception for it.

The one thing it cannot check by grep is the accent budget, which is measured from real screenshots in [verification.md](verification.md).

Now go to [design-tokens.md](design-tokens.md) for the layer that does change per project.
