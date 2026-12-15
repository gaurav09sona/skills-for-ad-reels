---
name: build-website
description: Design and build a complete, animated marketing website from scratch, the way the Redditraffic and Revyve sites were built. Runs a short interview first (the copy, the colours and style, then the animations, with ideas drawn from oxygen-agent.com, ceek.co.uk and knock.app and shown in a live animation gallery), then builds a fast static site with smooth scroll animations, always-running loops and hover effects, checks it in the browser and hands it over ready to deploy. Use this skill whenever someone asks to make, build, create, design or redesign a website, landing page, homepage, marketing site, agency site, product site or one-pager, or says things like "make a site for my client", "I need a landing page for X", "build us a new homepage", "website like knock.app", or asks for scroll animations, a pinned hero, a logo marquee or other web animation on a site, even if they never say the word "skill". Not for web apps, dashboards, or one small fix to an existing page.
---

# Build a website

This skill turns a brief into a finished marketing website with motion that feels expensive: a hero that enters, sections that respond to the scroll, product mock-ups that act themselves out, and loops that keep the page alive. It packages what worked on the Redditraffic and Revyve sites, plus the techniques studied on Oxygen, CEEK and Knock.

What you get to work with:

| Path | What it is |
|---|---|
| `scripts/new_site.py` | Creates the project folder from the starter and sets up browser previews |
| `assets/starter/` | The site template: a tiny Python build, shared partials, `site.css` (look), `motion.css` + `motion.js` (every animation, switched on with `data-` attributes) |
| `assets/gallery/index.html` | A live page showing all 30 animations with codes (A1, S4, I2 …) for the person to pick from |
| `references/animation-menu.md` | The animation catalogue in plain language, the three packs, and how to recommend |
| `references/animation-recipes.md` | The HTML for each animation, how to build custom scenes, and the rules that keep motion smooth |
| `references/design-directions.md` | Five proven looks with ready token sets, fonts, and how to build a palette from one brand colour |
| `references/copywriting.md` | How to write the copy, and which pages and sections a site needs |
| `scripts/site-probe.js` | Run in the browser on any reference site to list its animations, fonts and colours |

The work goes in this order: **set up → interview (copy, then design, then animations) → plan → build → verify → hand over.** The interview is three short rounds, and it happens before any page is written, because a site built on guessed copy, guessed colours and guessed motion gets thrown away.

## 1. Set up

Read whatever the person has already given you (a brief, a pasted document, an existing site, files in the folder) so you never ask for something you were told. Then create the project so the animation gallery is ready by the time you need it:

```bash
python3 <skill>/scripts/new_site.py <folder-for-the-site> --name "Brand name"
```

It prints two preview names. `<slug>-site` is the website. `<slug>-gallery` serves the animation gallery at `/_gallery/`. Use the brand name for the folder if they gave one, otherwise a sensible working name; do not ask about folder names.

The script also adds those two previews to the nearest `.claude/launch.json`, which is where the desktop app's browser preview (`preview_start`) looks for servers. Where there is no preview tool, pass `--no-launch`, start the two servers yourself in the background with the `python3 -m http.server` commands it prints, and give the person the addresses to open.

If the person named a site they like, open it in the browser and run `scripts/site-probe.js` on it, then scroll it and screenshot the tall or pinned sections. Do this before the animation round so your suggestions are specific to what they admire.

## 2. The interview

Ask one round at a time and wait for the answer. Use the question tool if you have one (`AskUserQuestion`), otherwise ask in plain numbered text. Keep each round to what you need; people answer three sharp questions and abandon ten.

If the person says "you decide" or "just build it" at any point, stop asking, make the choices yourself, say each choice in one line, and carry on. That is an answer, not a gap.

### Round 1: the copy

Ask: **"Do you have the website copy, or should I write it?"** Offer three choices: they have it (paste it or point to the file), you write it, or they have some and you fill the gaps.

- **They have it:** use their words. Tidy for clarity and fit, but do not rewrite their voice. Tell them what you changed.
- **You write it:** you need five things before you can write honestly. Ask only for the ones you do not already have: what the business sells, who buys it, the one action the site should get (book a call, buy, sign up), real proof (numbers, client names, testimonials, years), and which pages they want. Then read `references/copywriting.md`.

Never invent a statistic, a testimonial, a client logo or a price. Where a fact is missing, write a labelled placeholder in square brackets like `[Client result: +X% in Y months]`. The build lists every placeholder left, so nothing made-up reaches a live site.

### Round 2: the design

Ask two things:

1. **Colours.** "What colours do you want? Give me brand colours or hex codes if you have them, or I can pick." Also ask whether they have a logo and whether they want a light or dark site.
2. **Style, briefly.** "In a few words, what feel are you going for?" Offer the directions in `references/design-directions.md` as quick choices (clean product, atmospheric glass, editorial agency, dark depth, warm and friendly), and always accept their own words or a site they like instead.

Read `references/design-directions.md` to turn the answers into tokens and fonts.

### Round 3: the animations

This round matters most. Animation is the reason people hire this skill, so do not ask "what animations do you want?" into a void. Most people cannot name an animation, but everyone can point at one. So show, recommend, then ask.

1. **Open the gallery** with `preview_start` on `<slug>-gallery` and go to `/_gallery/`, adding their colours so it already looks like their brand: `/_gallery/?accent=E2481F&bg=F4EEE6&ink=121110` (hex without the `#`; add `&dark=1` for a dark site). Tell them it is open and that every animation has a code.
2. **Recommend a motion plan made for their site.** Read `references/animation-menu.md` and propose three options at different intensities (Calm, Signature, Showpiece). Tie each animation to a real section of *their* page and say what it shows, for example "A5 in the hero: a mock-up of a customer asking ChatGPT for a plumber and your name appearing in the answer". Every option includes at least one always-running loop, one scroll-driven moment and the hover polish, because a page with only fade-ins reads as a template.
3. **Then ask** which option they want, or which codes they would add or drop, and whether they have seen an animation anywhere else that they want. If they name another site, probe it and tell them how you will build that effect.

Offer ideas of your own beyond the menu when the product suggests one. The menu is a floor. The best animation on a page is usually one that acts out what the business does, and that is always custom.

## 3. Plan

Send one short message, then start building in the same turn (do not wait for sign-off unless they asked to approve the plan):

- the pages
- the homepage sections in order, each with its animation code
- the one big moment (the single scroll scene or hero the visitor will remember)
- the colours, fonts and direction you settled on
- anything you are still missing, as placeholders

## 4. Build

Work inside the folder `new_site.py` created.

1. **Brand and tokens.** Fill `site.json`. Any fact used in more than one place (phone number, address, booking link) belongs there too: add a key and write `{{key}}` in pages and partials. For a business people ring, the main button is a `tel:` link. Set the `:root` tokens in `public/assets/css/site.css` and the font link in `src/partials/layout.html` from `references/design-directions.md`. Whole-site restyling happens in that one tokens block.
2. **Pages.** Write `src/pages/*.html` (content only; the layout, header and footer are partials). `src/pages/index.html` is a skeleton to replace, not a form to fill in: choose the sections this business needs from `references/copywriting.md`. Update the nav in `src/partials/header.html` and `footer.html` to the real pages. Add contact, privacy, terms and any service or case study pages the plan calls for.
3. **Motion.** Add each chosen animation from `references/animation-recipes.md`. Read its "smooth motion" rules before writing any custom scene; they are short and each one cost a debugging session to learn. `motion.css` only moves things; how a section or mock-up looks is yours to write, in `site.css` under a comment heading for that section. The gallery's own `<style>` block and the mock-up kit in `site.css` (`.ui-win`, `.ui-row`, `.ui-tag`, `.ui-bubble`, `.tabs`) are there to copy from.
4. **Show the product, do not describe it.** Where a section explains what the business does, build a small mock-up of it in HTML and CSS (a chat answer, a search result, a booking, a dashboard row) and bring it to life with a `data-story`. This was the most praised part of both original sites. Use real photos only when the person supplies them; otherwise a labelled placeholder box. Do not hotlink images from other websites.
5. **Build** with `python3 build.py` after every round of edits. It prints broken links and remaining placeholders.

Stay with the starter's plain HTML, CSS and vanilla JS unless the person asks for a framework. It has no dependencies, deploys anywhere by uploading `dist/`, and someone non-technical can still edit a page. If they need React or Next.js, the tokens and `motion.css` / `motion.js` drop in unchanged.

## 5. Verify in the browser

A site is not done because it built. Open `<slug>-site` with `preview_start` and check, fixing as you go:

- **No errors** in the console.
- **Every animation, seen running.** Scroll to each one and look. For pinned scenes, check the start, middle and end of the scroll, then scroll back up; they must reverse cleanly.
- **Phone width** (375px): no sideways scroll, pinned scenes fall back to their simple layout, text is readable, buttons are big enough to tap.
- **Desktop width** (1440px) and a short laptop screen (1280 x 720): the pinned hero still fits.
- **Motion off still reads.** Open the homepage with `?motion=off` added to the address (the reduced-motion version: every finished state, no movement) and again with `?motion=none` (the page as if the animation script had failed to load). In both, every word must be visible and in order: FAQ answers open, step panels stacked, typed text present. The toolkit's own pieces pass; what breaks this is your own CSS hiding or clipping something without `.motion` in front of the selector.
- **Contrast**: body text at least 4.5:1, including text on the accent colour and on dark bands.
- **The build output**: no broken links; every remaining placeholder is one you mean to report.

Take a screenshot of the hero and of the big moment to show the person.

## 6. Hand over

Tell the person, plainly:

- where the site is and how to preview it
- what each page contains and which animations run where
- every placeholder they need to fill, page by page (the build prints them that way)
- what to do before launch: set the live URL in `site.json`, connect the form (`data-endpoint`), add a share image, have legal pages reviewed
- that `dist/` is the folder to upload to any static host

Then ask what they want changed. Motion always takes a second pass once someone sees it move: speed, intensity and which section gets the big moment are the usual requests.

## What makes this skill's sites good

Keep these in mind while making choices; they are why the originals worked.

- **One big moment per page.** A pinned hero or a sticky step scene, not three competing ones. Everything else supports it.
- **Motion explains.** The best animations act out the product: a question typed, an answer arriving, a number climbing. Decoration is second.
- **Always something alive, never everything.** A visitor who lands anywhere on the page should see movement within a second, and should never see more than two things looping in view at once. Space the loops out down the page.
- **It must feel smooth, or it is worse than still.** Only opacity and transform animate. Soft, quick-then-slow easing. Nothing longer than about a second except ambient loops. If a scene stutters, simplify the scene.
- **The visitor stays in control.** Native scrolling (no scroll hijacking), a pause control for loops, a full reduced-motion version, and content that never depends on an animation finishing.
- **Honest copy, specific numbers, real mock-ups.** No stock photos of handshakes, no invented proof.
