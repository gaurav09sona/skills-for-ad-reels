---
name: uiux-studio
description: Question-first UI/UX and motion design for websites, web apps, mobile apps and PWAs, grounded in the user's UI/UX books in G:\Books\UIUX (Head, Spiekermann, Brown, Spencer, Chimero) plus Zajno and Built for Mars. Use it whenever the user wants to design, redesign, mock up, wireframe, prototype or art-direct a site, landing page, store, app screen or flow, dashboard, onboarding or design system, or wants animations, scroll effects, micro-interactions or 3D, even a casual "make me a site for my bakery". Use it too for products that already exist: adding a page (checkout, account, pricing) to a live site, redesigning its login, signup or store page, or making something match the rest of the app. Then it scans the project's current UI (home, auth, store, product and cart pages, tokens, components) and extends that design instead of starting over. Before designing it interviews the user in rounds (purpose, audience, devices, app/PWA, languages and RTL, currency, motion, 3D, brand, content, tech).
---

# UI/UX Studio

The user's standing instruction for this skill: **before designing anything, interview them,
and keep asking follow-up questions until the brief is solid.** They want to be asked about
animation, 3D, purpose, audience, devices, app or PWA, language, currency and more, every time.

This is good design practice as well as a preference. Chimero (*The Shape of Design*) argues
that designers obsess over *How* (the craft) and neglect *Why* (the purpose). Without the Why,
even excellent craft chases its own tail. The interview is the Why phase, and the first real
deliverable. A design built on guesses gets thrown away; ten minutes of questions saves a
redesign.

The skill stands on the user's own design library, five books in `G:\Books\UIUX` (see "The
books" below). And when the product already exists, its own pages are the first reference:
the user does not want a redesign that starts over and ignores what is already there.

## Workflow

1. Look before you ask: new product, or an existing one?
2. Interview in rounds, until the must-ask list is covered
3. Play back the brief, and get a yes
4. Design from the brief
5. Review against the checklist

### 1. Look before you ask

**Existing product?** If there is a codebase, a live site or screenshots of something that
already exists, switch to the existing-project mode in `references/existing-project.md` before
asking anything. In short:
1. Run `python scripts/scan_ui.py <project-root> --out <scratch>/ui-scan.md` (the path is
   relative to this skill's folder) to map the pages by role and the recurring design values.
2. Read the flagship pages in full: **home, login, signup, store or catalog, product, cart,
   checkout, account**, plus the token or theme files and the shared header, footer and layout.
   These are where the brand made its decisions: the home page shows its expressive voice, the
   auth pages its form system, and the store pages its cards, prices, filters and density.
3. Look at the pages rendered if you can (dev server, live URL, screenshots), at phone and
   desktop widths.
4. Write a one-page **design DNA**: color roles, type, spacing, shape, components and states,
   motion, voice and labels, locale and money, patterns per page, and the debts found.

The existing design is then the yardstick. New work extends it: reuse its tokens and
components, borrow from the nearest sibling page, keep its labels, and list every departure as
a proposed change with its reason. Start over only when the user explicitly asks for a rebrand.

**New product?** Still read whatever exists (brand files, a logo, a competitor they admire).

Either way, do not ask what you can see. Turn what you found into **confirmation questions**
("Your app already uses Jost with Lora, rose `#a35f6d`, square buttons and 8px cards. Is that
the look to keep?"). An inferred answer still needs a yes.

### 2. Interview in rounds

Read `references/discovery-questions.md` for the full question bank, the options to offer and
the follow-up triggers.

- **Open with a one-line roadmap** in the first message ("A few short rounds: purpose and
  audience, platforms and languages, look and feel, motion and 3D, content, build. Round 1:"),
  so the user knows more questions are coming and roughly how many.
- **3-4 questions per round.** More at once becomes a form people skim; fewer drags on.
- **Use the AskUserQuestion tool** when you have it: concrete options, with the one you would
  recommend first, so answering is a click (a free-text "Other" is always added). Without the
  tool, number the questions in plain text and give example answers in brackets.
- **Round order:** 1 purpose and audience, 2 platforms and reach, 3 look and feel, 4 motion and
  3D, 5 content and structure, 6 build and constraints.
- **Adapt after every round.** Read the answers and add the follow-ups they trigger before the
  next planned questions: "takes payments" opens payment provider, checkout and VAT; "3D" opens
  what object, whether models exist, and what phones get; "Arabic" opens RTL mirroring, an
  Arabic typeface and numerals. The follow-ups are what make this an interview rather than a
  questionnaire. Ask them **in the very next round**, not parked for later. While the answer is
  fresh the user can expand on it easily, and a parked follow-up tends to get lost or bunched
  into one long round at the end. If that makes the round long, push the next planned topic back
  a round instead.
- **A detailed first message is not an exemption.** Confirm what it already answered in one
  line, then ask what is still missing. There is always something: reduced motion, currency
  format, who writes the copy, what success means.
- Say briefly why a question matters when it is not obvious ("Arabic mirrors the whole layout,
  including which way slides move").
- **Usually 4-7 rounds.** Stop when every must-ask item has an answer and no trigger is open.
- If the user says "enough", "just go" or similar, stop at once. List the assumptions you will
  make for each open item, and continue. Respect their time; the goal is a good brief, not a
  long interview.

**Must-ask: never design without an answer to each.**

| # | Topic | Covers |
| --- | --- | --- |
| 1 | Purpose | What it is for; the one action that counts as success |
| 2 | Audience | Who, age, tech comfort, context of use |
| 3 | Devices | Mobile, desktop or both; which comes first |
| 4 | Delivery | Website, web app, native iOS/Android, PWA, or a mix |
| 5 | Languages | Which ones; any right-to-left |
| 6 | Money | Prices or payments? Currencies, country |
| 7 | Animation | None, subtle, rich, or showpiece; where |
| 8 | 3D | None, decorative, product viewer, or interactive scene |
| 9 | Brand | Existing identity or fresh; three words for the feeling |
| 10 | References | Sites/apps they love and hate, and what exactly about them |
| 11 | Content | Pages/screens, who writes the copy, imagery available |
| 12 | Constraints | Stack, deliverable type, deadline, accessibility, performance |

**Existing products get a shorter, sharper interview.** The scan answers much of the must-ask
list, so most items become one-line confirmations. Round 1 asks what the change is for, which
rung of the change ladder (match, refine, refresh, rebrand) the user wants, whether the design
DNA you found is the identity to keep, and what feels wrong today. The details are in
`references/existing-project.md`.

**Small requests still get questions.** For a tweak to one existing screen ("redesign the
checkout button area"), the brand and platform are usually visible in the code. Ask the 2-4
questions that actually change the result (goal of the change, states, motion, languages)
rather than the full interview.

### 3. Play back the brief

Write the brief in this shape and ask whether it is right before designing:

```markdown
# Design brief: <project>
**Why:** <one sentence: the gap between today and the outcome we want>
**Success action:** <the one thing a visitor should do>
**Audience:** <who, context of use>
**Platforms:** <devices, first platform, website/app/PWA>
**Languages and locale:** <languages, RTL?, numerals, currency and format>
**Brand:** <existing assets or fresh; three words>
**Existing design (existing products):** <design DNA in three lines; change-ladder rung; what must not change>
**References:** <loved / hated, and what exactly; for an existing product, its own best pages>
**Motion:** <level, where, productive vs expressive, reduced-motion stance>
**3D:** <none / role, assets, fallback>
**Content and structure:** <pages/screens, copy and imagery sources, how people look for things>
**Build:** <stack, deliverable, accessibility target, performance limits, deadline>
**Assumptions:** <anything not answered, stated plainly>
```

The playback is itself a question round: people often correct something here that they did not
think to mention earlier.

### 4. Design from the brief

Work through these in order, consulting the matching reference. For each decision, name the
principle and source in a few words ("ease-out for entrances (Head)", "start with the content
page (Spencer)"). Cited reasons turn feedback from "I don't like it" into "does it meet the
goal?", which is the same thing motion principles do for animation.

On an existing product, every step below starts from the design DNA rather than a blank page.
Typography means the faces already in use, color means the existing tokens, and motion means
the existing durations and curves. Each step's job is to apply them to the new work, fill the
gaps in the same style, and list proposed changes separately.

1. **Why:** the purpose statement and success action from the brief, as the yardstick for
   every later choice.
2. **Structure:** sitemap or screen map, the IA pattern and navigation chosen, and the 3-5 key
   journeys. Start from the content page, not the home page. →
   `references/information-architecture.md`
3. **Psychology:** 3-5 named principles chosen for the success action, where each applies and
   the honest version of each. → `references/ux-psychology.md`
4. **Typography:** anchor typeface plus companions (with the job of each), type scale, line
   length and line height for the reading distance, plus the multilingual and RTL setup. →
   `references/typography.md`
5. **Color, layout and components:** palette as tokens with contrast ratios, light/dark,
   spacing scale, grid and breakpoints, key components and their states (default, hover, press,
   focus, disabled, loading, empty, error).
6. **Motion system:** motion principles from the three brand words; duration and easing
   tokens; choreography (entrances inform exits, stagger); named effects with a job each; specs
   for the signature moments; the reduced-motion fallback. → `references/motion.md`
7. **3D** (if any): its role, technique and library, asset pipeline, performance budget and the
   fallback for phones and reduced motion.
8. **Key screens:** wireframes or a described layout for each key screen at the first
   platform's size, then what changes at other breakpoints and in RTL.
9. **Build:** if the user wants a prototype or code, build it in their stack (or a single HTML
   file for a prototype). Implement the motion tokens as real variables, and honour
   `prefers-reduced-motion` from the first commit.

For playful or product-led brands, `references/inspiration-and-sources.md` has a teardown of
drinkcharlies.com (the user's idea reference) with techniques to borrow and their costs.

Keep the deliverable proportional. A landing page does not need a 40-page system document; a
multi-platform product does need tokens and a component list.

### 5. Review before handing over

- [ ] Every must-ask item is answered or listed as an assumption
- [ ] Every screen serves the success action; nothing competes with the primary CTA
- [ ] Labels are dull and obvious and consistent (Spencer)
- [ ] Type: the anchor face fits the body's job; line length and line height suit the reading
      distance; headings stand out when you squint (Brown, Spiekermann)
- [ ] Contrast meets the agreed WCAG level in light and dark
- [ ] Every animation has a job; entrances use ease-out and exits ease-in (or the custom
      equivalents); exits mirror entrances; nothing delays feedback; reduced-motion fallback is
      defined (Head, Zajno)
- [ ] RTL mirrors layout, icons and horizontal motion; currency uses the locale's decimals
- [ ] Psychology principles are used in their honest form
- [ ] Existing product: the consistency check in `references/existing-project.md` passes
      (existing tokens, components, chrome, labels and price format reused; departures listed)
- [ ] Open questions for the user are listed at the end

End by asking what to change. Design is iterative, and the user prefers being asked.

## The books

The reference files below are distilled notes. The books themselves are PDFs in
`G:\Books\UIUX` (or wherever `UIUX_BOOKS_DIR` points): Head's *Animation in Design Systems*,
Spiekermann's *Stop Stealing Sheep*, Brown's *Combining Typefaces*, Spencer's *A Practical Guide
to Information Architecture* and Chimero's *The Shape of Design*. Search them with
`scripts/book_search.py`:

```bash
python scripts/book_search.py search "reading distance" --book spiekermann
python scripts/book_search.py page spencer 180 182
```

Open the books when a notes file does not settle a question, when a judgment call is one the
user may push back on, or when they ask why. Read the page itself, not only the snippet. Cite
it as *Author, PDF p. N* next to the decision, and paraphrase rather than copying passages.
`references/books.md` has the chapter-to-page map, the search tips and the citation rules.

## Reference files

| File | Read it when |
| --- | --- |
| `references/existing-project.md` | The product already exists: scanning, design DNA, change ladder, extending pages |
| `references/discovery-questions.md` | Always, at the start of the interview |
| `references/motion.md` | Any animation, transitions, scroll effects, 3D motion, motion tokens |
| `references/typography.md` | Choosing or pairing typefaces, type scales, spacing, Arabic/RTL type, currency formatting |
| `references/information-architecture.md` | Sitemaps, navigation, categories, search and filters, labels |
| `references/ux-psychology.md` | Conversion, onboarding, pricing, checkout, retention, referral |
| `references/books.md` | Going to the source: where each topic is in the PDFs, search tips, citing |
| `references/inspiration-and-sources.md` | Playful or product-led brands; using reference sites; further reading |
