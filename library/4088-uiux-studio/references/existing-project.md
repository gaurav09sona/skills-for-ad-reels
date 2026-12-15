# Designing for a product that already exists

Most design work happens on something that is already live. The existing pages are the
**primary reference**: the brand has already decided its colors, type, spacing, components,
voice and motion, and its users have learned them. A new page that ignores them looks like a
different company made it. Your taste and the books guide *how you read and extend* the existing
design, not whether to keep it.

The books agree on this order of work:
- **Observe the space before you design for it.** Chimero describes Robert Irwin arriving at a
  gallery with no plan, studying the room's shape and light, and letting the context say what the
  work needs (Chimero, PDF pp. 63-65). The existing product is your room.
- **Know what you have before you plan what you need.** Redesigns start with an inventory or
  audit of the current site (Spencer, PDF pp. 178-183), and the current content and how it is
  used are the starting list for what comes next (Spencer, PDF p. 192).
- **Audit motion before you write motion rules.** Collect every animation, note its purpose,
  properties and personality, group them and consolidate (Head, PDF pp. 8-10).
- **The existing type is the anchor until shown otherwise.** Changing a typeface changes the
  voice (Spiekermann, PDF pp. 42-53). Brown's process of absorbing the text and the type
  (PDF pp. 25-35) starts from the faces already in use.

## When this mode applies

There is a codebase, a live URL or screenshots of a product that exists, and the request is to
add something to it (a page, a flow, a feature), redesign part of it, or improve it. Signals:
"my site", "our app", "add a checkout page", "redesign the login", "the store page feels off",
a repo path, a URL.

## The change ladder

Ask which rung the user wants, and recommend the lowest rung that meets the goal. Most requests
are rung 1 or 2.

| Rung | What changes | What stays |
| --- | --- | --- |
| 1 Match | Only what was asked: new pages and features built in the existing design language | Everything else, including tokens, components, voice and motion |
| 2 Refine | Also fix inconsistencies, one-off values and accessibility failures found in the scan | The identity: palette, typefaces, shapes, voice |
| 3 Refresh | Layout, components and motion are modernised | The brand core: logo, palette, typefaces, voice, labels people know |
| 4 Rebrand | A fresh identity, only when the user asks for one | URLs, flows and labels users rely on (Spencer: decide what must not change) |

Even on rung 3 or 4, carry over what users have learned. Occasional visitors rarely remember
paths, but regulars do, and broken URLs cost search traffic.

## Step 1: Scan

1. **Run the scanner** for a map of the codebase:
   ```bash
   python <skill-dir>/scripts/scan_ui.py <project-root> --out <scratch>/ui-scan.md
   ```
   It lists pages by role (home, login, signup, store, product, cart, checkout, account), the
   shared chrome, components, and recurring values: color tokens and hex counts, fonts, type
   sizes, radius, shadows, spacing, breakpoints, durations and easings, dark mode, RTL,
   currency format, accessibility signals and copy samples. Counts show what is the system and
   what is a one-off.
2. **Read the flagship pages in full**, the ones the report puts under "Read these in full
   first", plus the token or theme files and the shared layout, header and footer. The scanner
   is a map. These files are the territory.
3. **Look at it rendered** when you can: a running dev server, a live URL, or screenshots the
   user can send. Check desktop and phone widths, hover and focus states, an open menu, an
   empty form submitted (to see the error states) and an add-to-cart. Rendering shows
   proportion, rhythm, imagery and density that source code hides. If you cannot render it, say
   so and work from the code.
4. **Note what a scan cannot see:** photography and illustration style, icon style, the copy's
   voice, how dense the pages feel, and which quirks look intentional and which look accidental.

No codebase, only a live site? Use the browser to visit the same page roles, and read computed
styles for inspection, for example in the console:
`[...document.querySelectorAll('body,h1,h2,button,input,a')].map(e => { const s = getComputedStyle(e); return [e.tagName, s.fontFamily, s.fontSize, s.fontWeight, s.color, s.backgroundColor, s.borderRadius].join(' | ') })`.

## Step 2: Write the design DNA

Distil what you found into one page. It is the yardstick for every later decision and the
thing the user confirms in the interview. Save it beside the deliverable as `design-dna.md`.

```markdown
# Design DNA: <project>
Read from: <pages and files>, rendered: <yes, at which widths / no>

**Personality (inferred), three words:** <words>, because <evidence: hero copy, type, color>
**Color roles:** <token> <value>: <role>, seen on <where>; contrast pairs that pass or fail
**Type:** display <face>, body <face>; scale steps in use; weights; line heights; habits
  (for example uppercase eyebrows tracked 0.14em)
**Space and shape:** spacing scale; radius by component; elevation levels; border weights
**Layout:** container width; grid columns per breakpoint; section rhythm on key pages
**Components and states:** buttons (variants, height, shape), inputs (height, border, focus,
  error), cards (anatomy), badges, chips, toasts, nav, footer, with the class or component
  names to reuse
**Motion:** durations, easings, what animates and how; entrance and exit habits;
  reduced-motion status (Head's audit questions: purpose, properties, personality)
**Imagery and icons:** <style>
**Voice and labels:** tone; recurring labels; inconsistencies found
**Locale and money:** languages, direction, number and currency format as written
**Page patterns to borrow:** per page role, what to reuse (see the table below)
**Debts:** one-off values, label mismatches, accessibility failures, each marked keep or fix
```

## Step 3: Interview, existing-project version

The interview still happens; the user wants to be asked. It gets shorter and sharper because the
scan answered much of it. Turn findings into **confirmation questions** and spend your questions
on what code cannot tell you.

Round 1 for an existing project:
1. What is this change for, and what counts as success?
2. Which rung of the change ladder? (Recommend Match or Refine.)
3. "Here is the design language I found: <three-line DNA summary>. Is this the identity to
   keep?"
4. What feels wrong today, and is there evidence (analytics, complaints, support tickets)?

Then ask only the standard rounds that are still open (platforms, languages, money, motion,
content, build), as confirmations where the scan already found an answer. Follow-ups worth
asking: what must not change (URLs, flows, labels)? Should the debts found be fixed now or
listed for later? Which page do they think shows the brand at its best?

## Step 4: Design by extension

- **Reuse before you invent.** Build with the existing tokens, classes and components, by name.
  A new page is assembled from existing parts.
- **Borrow from the nearest sibling.** Every new page has a closest existing relative. Name it,
  and say what you took from it:

  | New page | Borrow from |
  | --- | --- |
  | Checkout | Cart (summary card, line items, totals) + signup/login (form fields, errors, button) |
  | Order confirmation | Home (headline voice, imagery) + cart (order summary) |
  | Account, orders, settings | Cart cards + auth form fields |
  | Wishlist, search results, collections | Store grid and product card |
  | Forgot or reset password | Login, exactly |
  | 404, empty states | Home hero voice, scaled down |
  | Landing or campaign page | Home sections and rhythm |

- **Extend scales, do not fork them.** If something is missing (a warning color, a third
  button size), add a token that follows the existing naming and step logic, and list it as new.
- **Keep the voice and the labels.** Use the site's own words: if it says "Basket", do not write
  "Cart". If it is inconsistent ("Sign in" in the header, "Log in" on the page), use the one the
  navigation uses and flag the other. Labels should be dull, obvious and the same everywhere
  (Spencer, PDF pp. 301-312).
- **Follow the motion habits.** Reuse the duration and easing tokens. If a principle is missing,
  such as a reduced-motion fallback, add it as a fix, not as a new style.
- **Shared chrome stays shared.** Header, navigation, footer and toasts are reused unchanged.
  Do not redesign them for one page.
- **Make every departure explicit.** List each change to the DNA under "Proposed changes" with
  its reason and source, for example: "Add visible labels to the signup fields: placeholders
  vanish while typing and fail WCAG 3.3.2." Beyond what was asked (rung 1), ask before applying.

## What each existing page teaches

| Page role | Study | Reuse for |
| --- | --- | --- |
| Home | The brand at its most expressive: hero structure, headline size and tone, section rhythm, imagery, CTA hierarchy, signature motion | Landing and campaign pages, onboarding, empty states, 404, confirmation pages |
| Login, signup, forgot password | The form system: field anatomy, label placement, heights, focus ring, error and help text, button width, social sign-in, links between the auth pages, trust copy | Every form: checkout, contact, account settings, newsletter, booking |
| Store, catalog | Product card anatomy, grid columns per breakpoint, filter and sort pattern, badges, price format, density, pagination | Search results, wishlist, related products, collections |
| Product detail | Media layout, price emphasis, variant pickers, stock and delivery messages, add-to-cart feedback | Bundles, gift boxes, quick view |
| Cart, checkout | Line items, summary card, totals hierarchy, the main CTA | Order history, invoices, payment steps |
| Account, dashboard | Data density, lists and tables, navigation inside the account | Admin and settings screens |
| Shared chrome | Header, navigation, footer, toasts and notifications | Every page, unchanged |

## Consistency check before handing over

- [ ] New pages use existing tokens only, or new tokens follow the existing naming and are listed
- [ ] Header, navigation and footer are the shared ones, unchanged
- [ ] Buttons, inputs and cards reuse the existing classes or components, with all their states
- [ ] Labels and copy use the site's own words and tone
- [ ] Prices, dates and numbers use the site's existing format
- [ ] Motion uses the existing durations and easings; reduced motion is handled
- [ ] Every departure from the DNA is under "Proposed changes" with a reason
- [ ] Side by side with its sibling page (screenshots if you can render them), would a visitor
      believe the same team made both?
