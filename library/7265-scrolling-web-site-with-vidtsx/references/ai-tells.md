# AI tells: what makes a page read as machine-made, checked by machine

The owner's verdicts on past builds were "it looks like AI slop" and "too simple". The
fresh-eyes critic (`fresh-eyes.md`) judges the whole screen; this file is the part a script
can measure, so the critic's time goes to taste instead of to tells a regex could have found.

Adapted from the gates of [Hallmark](https://github.com/nutlope/hallmark) (MIT, Together AI):
the tells it found models fall into, rewritten for this skill's TSX builds, Hebrew and RTL.
`scripts/verify.mjs` checks them on the rendered page at 1440x900 and 390x844, after a real
scroll, so they work for any framework and need no stamp or token convention.

## 1. Write without them

Read section 3 before writing the build spec, not after the sweep. A tell fixed in the spec
costs a line; one found by the sweep costs a rebuild of the section.

## 2. How the sweep grades them

| Grade | Meaning |
|---|---|
| `FAIL contrast` | A defect: text below 4.5:1 (3:1 at 24px, or 18.66px bold) against the real pixels behind it. |
| `TELL <id>` | Fails the build unless fixed or waived. |
| `WAIVED <id>` | `--waive id,id` was passed. The reason must be written in the build spec, about this page. |
| `WARN` | A single "·" join: allowed once, in a byline. |
| `PROOF` | Every big figure, quote and logo wall on the page: confirm each is real and the client's to use. Never fails. |

- **Contrast is measured, not computed.** Every glyph is made transparent, the screen is
  shot, and the median colour inside each text box is the background. Text over a photo, a
  video or a gradient is judged as a visitor sees it. That is how it caught text that passed
  every other check on a shipped landing page.
- **Decoration is exempt.** Text inside `aria-hidden`, `role="img"` or an SVG is part of a
  picture (a phone mockup, an illustration), which WCAG exempts. So that exemption must be
  honest: real information never lives only inside a decorative layer.
- **A waiver needs a reason that belongs to this page.** "The kicker joins the two ads'
  hooks, and a visitor from either ad reads their own" is a reason; "design choice" is not.
  The same tell waived on three sites in a row is a habit: fix the habit.
- **An existing site:** `--tells report` lists the tells without failing, to see a site's
  debt before a redesign (`SKILL.md`, "Redesigning an existing site").

## 3. The tells

| id | The tell | The fix |
|---|---|---|
| `first-screen` | The h1 runs below the first screen, or the first screen has no action (a filled button, a `tel:` or a WhatsApp link). Checked at 1440x900 and 390x844. | The headline, one sentence and the action fit the first screen. On phones, a sticky action bar counts. |
| `eyebrow` | A short small line (six words or fewer) right above a section heading: "FEATURES", "How it works". | Delete it. The heading says it. A real fact (a date, a place) goes in a sentence. |
| `tracked-label` | Small text (15px or less) in uppercase, small caps, or tracked 0.04em or more. | The body face a step smaller, sentence case, no tracking. Hebrew never takes letter-spacing (`rtl-hebrew.md`). |
| `dots` | A meta string joined by two or more "·", "•" or "\|": "5 min read · Product · 2026". | Line breaks, columns, or one sentence. One dot in a byline at most. |
| `arrow-link` | An arrow glyph glued to a label: "Learn more →". | The label alone, or an icon with its own spacing and an RTL mirror. |
| `accent-word` | One or two words of a heading set apart by colour, italics or a gradient. | One colour and weight per heading. A whole line may change (it is a second line, not a highlight). |
| `twin-buttons` | Two filled buttons side by side on the first screen. | One filled primary; the second action outlined or a text link. |
| `ai-gradient` | A gradient whose colours all sit between blue and pink, from 185 to 345 degrees (purple to blue, purple to pink). | One anchor hue. A gradient that is a real ramp (thermal, sunset, a material) passes. |
| `emoji-icon` | An emoji standing in for an icon. | An inline SVG drawn for the brand, or no icon. |
| `card-in-card` | A bordered or shadowed rounded panel inside another one at 40% of its width or more. | One surface per level: the inner one becomes rows, rules or type. |
| `transition-all` | `transition: all`, which animates layout properties too. | Name the properties: `transform` and `opacity` (`tsx-motion-law.md`). |
| `hidden-without-js` | Text that stays invisible with no JavaScript (a reveal at `opacity: 0` by default). | Gate the hidden state on a class the script adds (`.js .reveal { opacity: 0 }`), or animate from visible. |

The fixture `scripts/fixtures/tells.html` commits every one of them. After any change to
`verify.mjs`, serve that folder and run the sweep on it: every id must print a `TELL` line.

## 4. Tells only an eye can catch

The critic's prompt (`fresh-eyes.md` section 4) carries these. The builder checks them in the
spec first:
- **Invented proof:** a metric, a testimonial, a logo wall or a case count nobody gave. A fact
  not given is absent, never filled in. `PROOF` lines list what to confirm.
- **One idea per screen:** a hero is a headline (about seven words), one sentence and its
  actions. A screen past about 80 words reads as a document. The exception is the
  answer-first passage of `seo-geo.md` (40 to 60 words under a question heading).
- **The default run:** hero, three stats, three steps, three cards, an FAQ and a CTA band.
  The page is built from what the visitor came to do (`landing-craft.md` section 4).
- **Capped width:** at 1920 the gutters grow; the measure and the grids do not.
- **Template punctuation** in copy: slogan pairs ("Fast. Simple. Yours."), everything in threes.

## 5. Score the plan before the code (pre-emit critique)

Before STEP 2, score the planned page from 1 to 5 on six axes. Anything under 3 is revised in
the spec first. Write one line in the spec: the six scores, the weakest axis, and the fix.

| Axis | 3 | 5 |
|---|---|---|
| **Philosophy** | has a tone | has an argument a reader could disagree with |
| **Hierarchy** | needs a second look | one focal point per screen |
| **Execution** | two or three loose details | would pass the sweep first time |
| **Specificity** | fits the category | could belong to no other business (the swap test) |
| **Restraint** | keeps one decoration too many | lost something the builder liked |
| **Variety** | differs from the owner's other sites on half the decisions | shares almost nothing with the last three |

Never invent a weakness to fill the line. Straight 5s name what was cut to earn them.

## 6. What this skill does not take from Hallmark, and why

- **Every colour through a token, spacing on a 4px grid:** good hygiene, but on this skill's
  pages they flagged hundreds of lines and hid the dozen that mattered.
- **Pictures at most a third of the page, buttons 44 to 52px, 120px between sections:**
  taste rules that fight a cinematic, full-bleed page. The critic judges balance instead.
- **The stamp comment and the build log:** this skill records its decisions in the build
  spec.
- **Its image generator** (a paid API) and **its edit-time hook** (it changes the user's
  editor settings). Nothing paid, nothing installed behind the user's back.
- **Its themes are taken,** as an option the user chooses: see `themes.md`.
