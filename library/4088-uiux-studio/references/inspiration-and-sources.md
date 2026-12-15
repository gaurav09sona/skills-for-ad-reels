# Inspiration and sources

## Using references in the interview

When the user names a site or app they love, ask **what exactly** they love: the color, the
motion, the type, the tone of voice, the layout or the product photography. Then borrow the
*principle*, not the pixels. Copying a reference's surface without its reason produces a
costume, not a design (Chimero: ask Why, not only How).

When the product already exists, its own pages outrank any outside reference. Borrow an outside
idea only where the design DNA has a gap, and translate it into the existing tokens and
components (`existing-project.md`).

## Idea reference: Charlie's Organics (drinkcharlies.com)

The user offered this site as a source of ideas. Teardown from a visit on 2026-10-19:

**What it is:** a one-page, product-led site for an organic sparkling water. It feels playful,
bold and fresh, and it is built almost entirely from motion and color.

**Techniques worth borrowing:**
- **The product as the hero.** A large, tilted, 3D-rendered can floats in the centre of a
  full-bleed hero card. The product does the talking.
- **The color system *is* the product line.** Each flavour has its own saturated background
  (passionfruit yellow, orange and mandarin orange...). A round "TAP" sticker button cycles
  flavours: the whole hero recolours, the can swaps and rotates, and the "TASTE:" label
  updates. One interaction shows the whole range: navigation, product catalogue and brand
  expression in a single gesture.
- **Hand-made texture against digital polish.** Hand-lettered display type ("Brighten
  Charlie's") sits behind the can, with hand-drawn splash marks and a speckled grain over the
  flat color. It feels crafted, not templated.
- **Sticker and badge language.** Round sticker CTAs, "Organic" badges and "NEW NEW NEW" labels
  feel like packaging, not web UI, so the site feels like the product.
- **A floating pill navigation** at the bottom of the hero (Products, Our Story, FAQ, Contact,
  Store), with a persistent "Where to buy" button top-right. The nav stays small so the product
  dominates.
- **A scroll-driven card transition.** On scroll, the hero card shrinks and slides up into a
  compact header, and the next section (another rounded card, "Hydration...") rises in. This is
  continuity through transform (Zajno), and the page reads as a stack of cards.
- **Cheeky, short copy.** A mock "warning" that the drink is positively addictive, all-caps
  slogans, short fragments. Tone of voice and visual style agree, which is Head's point that
  motion and copy should share one personality.
- **A warm cream base** (around `#FFF5E6`) between saturated flavour cards stops the
  saturation from becoming exhausting.

**Translating it to other projects:**
- Product brands with a range (flavours, colours, collections): one interaction that recolours
  the scene per variant.
- Playful brands: an overshoot easing for the product (`easing.emphasis`), a stagger on
  splashes, and hand-drawn accents.
- Keep it accessible: the flavour switch needs a real button with a label ("Next flavour:
  Orange and Mandarin"); the color change must keep text contrast; reduced motion should swap
  the can instantly and skip the spin.
- Watch the cost: a 3D can and full-bleed imagery need a performance budget, and a static
  fallback on low-end phones.

## Books behind this skill

Local copies (PDF) live in `G:\Books\UIUX` (override with `UIUX_BOOKS_DIR`). Search them with
`python scripts/book_search.py search "<words>"`; `references/books.md` maps every chapter to
its PDF pages and says how to cite them:

| File | Book | Reference file |
| --- | --- | --- |
| `Animation-in-Design-Systems.pdf` | Val Head, *Animation in Design Systems* (Adobe, 2019) | motion.md |
| `stop_stealing_sheep.pdf` | Erik Spiekermann, *Stop Stealing Sheep & Find Out How Type Works* (4th ed., 2022) | typography.md |
| `combiningtypefaces.pdf` | Tim Brown, *Combining Typefaces* (Five Simple Steps, 2013) | typography.md |
| `PracticalGuideToInformationArchitecture.pdf` | Donna Spencer, *A Practical Guide to Information Architecture* | information-architecture.md |
| `tsod-1.01.pdf` | Frank Chimero, *The Shape of Design* (2012) | SKILL.md (Why before How) |

Websites: motion.zajno.com (motion techniques; motion.md), builtformars.com/ux-glossary
(psychology; ux-psychology.md), drinkcharlies.com (this file).

## Further reading (Vitaly Friedman's list, smart-interface-design-patterns.com)

Not loaded into this skill, but worth suggesting when a topic goes deeper:
- **Free:** *How To Design a Dashboard* (Matt David); *Business Thinking for Designers* (Ryan
  Rumsey); *Shape Up* (Ryan Singer); *Jobs to Be Done* (Intercom); *Practical Typography*
  (Matthew Butterick); *Designing For The Web* (Mark Boulton); *Giving a Damn About
  Accessibility* (Sheri Byrne-Haber); *The Onboarding Guide* (Phil Byrne); *Content Strategy: A
  Guide for UX Designers* (Liam King); *How To Make Sense Of Any Mess* (Abby Covert); *Why Do We
  Interface* (Ehsan Noursalehi).
- **Favourites:** *Just Enough Research* (Erika Hall); *Mismatch: How Inclusion Shapes Design*
  (Kat Holmes); *Design Systems* (Alla Kholmatova); *Universal Principles of Design* (Lidwell,
  Holden, Butler); *Envisioning Information* (Edward Tufte); *Form Design Patterns* (Adam
  Silver); *The Laws of Simplicity* (John Maeda); *The User Experience Team of One* (Leah
  Buley).
