# Research: capture the site, read it, keep to its own words

## 1. Capture

```bash
npm run hf -- capture https://example.com -o capture --skip-vision
```

HyperFrames' own capture loads the page in headless Chrome and saves: scroll screenshots and contact sheets
(`capture/screenshots/`), the visible text in DOM order (`capture/extracted/visible-text.txt`), design tokens
(`capture/extracted/tokens.json`: CSS variables, colours with how much area and text each has, fonts, headings, calls
to action, sections), images, SVGs and videos it could fetch (`capture/assets/`). `--skip-vision` skips the optional
AI image captions (they need a Gemini or OpenRouter key). It takes about a minute. Dynamic or protected pages give
partial results: read the `Dropped` counts and the contact sheets before you trust it. It also writes
`capture/CLAUDE.md` and `capture/AGENTS.md` for another HyperFrames workflow: ignore them.

```bash
node tools/capture.mjs https://example.com              # hero + up to 4 sections, desktop and phone
node tools/capture.mjs https://example.com --sections 6 --hide ".chat-widget"
```

The project's own capture tool makes the stills the `screen` scenes use: desktop at 1440 x 900 (2x) and phone at
390 x 844 (3x), one per section heading, with the rectangle of every heading, call to action and large image
measured (`captures/shots.json`). Cookie and consent banners and chat widgets are hidden, never accepted. It never
clicks, types or submits. Another page of the site: run it again with that URL and its shots are added to
shots.json (a shot with the same name is replaced).

## 2. Read it (as images, not guesses)

- `capture/screenshots/contact-sheet-*.jpg`: the whole page at a glance.
- `captures/phone/*.png` and `captures/desktop/*.png`: the stills your screens will show. Pick shots that read at a
  glance on a phone: a hero with the promise and a button, a feature section with a clear heading, a pricing card.
- `node tools/brand.mjs` then `brand.json`: the colour roles (background, ink, accent, a red), the fonts and whether
  each is on Google Fonts, logo candidates, the h1, section headings, calls to action and every sentence with a number.

## 3. Pull the story out of the site's words

| what | where it usually is | goes into |
|---|---|---|
| product name | the logo, the title | lockup `name`, the answer headline |
| the promise | the h1 | the answer headline, lockup `tagline` |
| the problem | a "sound familiar?" block, the h1's opposite, FAQs | the problem headline (with `strike`) |
| 3 or 4 features or steps | section headings, feature cards, how-it-works | beat-cuts, screen titles, morph words |
| proof | published numbers, prices, "used by", ratings | `stat` (with `source`), `versus` |
| call to action | the main button, verbatim | `cta` `button` |
| URL | the domain | CTA and lockup |

Shorten, never embellish: "Send. Remind. Get paid." is fine from a page that says it; "The #1 invoicing app in
Australia" is not, unless the page says it. Numbers: copy them exactly, name where they appear in `source`, and list every one in
the SIGN-OFF you hand back. Testimonials: only with the user's OK, and never with a person's full name.

## 4. The logo

Look in `capture/assets/svgs/contact-sheet.jpg` and `capture/assets/` (logo, icon, favicon, apple-touch-icon files)
and at the top-left of the hero screenshot. Copy the best one to `assets/brand/logo.svg` (or `.png`, at least 180px)
and set `"brand": { "logo": "assets/brand/logo.svg" }`. A square mark works best (it lands in the lockup's mark slot).
No usable file: leave `logo` out and the lockup keeps its starburst glyph. Never draw or trace a logo you do not have,
and never use another company's logo unless the product really integrates with it.

## 5. No website?

A product description works: write the promise, the problem, the features and the CTA with the user (ask for their
exact words), skip `screen` scenes (or use their own screenshots with `img`), and skip the stat unless they give you a
number they can stand behind.
