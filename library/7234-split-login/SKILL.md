---
name: split-login
description: 'Build a polished split-screen login page as a pure-frontend Vite app: left column brand statement (bold static headline, optional character-scramble) plus a shadcn/ui login form, right column a cinematic looping HD video or multi-clip montage matched to the product industry. Triggers on "做一个登录页 / 登录界面 / 落地登录页 / sign-in page / login page / split-screen login / auth page", especially when the user wants a video/showcase panel next to the form.'
---

# split-login

Split-screen login page, reference look: white canvas card, top bar with logo (left) and theme toggle (right), centered two-column body — left is a bold headline (static by default; optional character-scramble effect), a one-line tagline, and a compact login form (username, password with visibility toggle, full-width accent button, helper note); right is a 4:5 rounded panel playing a silent looping HD video (single clip or multi-clip montage). Video column hidden below `lg`.

Stack is fixed: **Vite + React + TypeScript + Tailwind CSS + shadcn/ui**. Pure frontend — the submit handler is a stub the user wires to their auth later.

## Step 1 · Ask the scenario

Use AskUserQuestion. The scenario drives the video search queries, the tagline copy, and the light/dark + footage-mood direction in Step 2. Offer at least:

- Finance / fintech
- Fashion / lifestyle
- E-commerce / retail
- Manufacturing / industrial

(Users can pick "Other" for anything else — gaming, health, dev tools, etc.)

If the user already stated the industry in their request, skip this silently.

## Step 2 · Design system: shadcn official by default, research only on explicit request

**Do NOT do brand-token research by default.** What `shadcn init` generates (neutral palette, near-black primary, `--radius: .625rem`, Geist) is already the look people mean when they say "clean like shadcn's site" — and brand tokens copied 1:1 (Tesla's bright blue `#3e6ae1` + 4px radius, say) reliably look *worse*: harsh, costume-y, and off next to shadcn's neutral grays. Skip the whole "search 3 references → extract tokens → present options" ritual; it wastes a roundtrip and its output gets thrown away anyway.

Instead:

1. Keep the generated theme essentially as-is (swap in `@fontsource-variable/geist` + `geist-mono` if the template picked another font). Tell the user the tokens are the shadcn official theme.
2. Use the scenario only for *direction*, not token transplantation: default light vs dark, tagline copy, and the Step-3 footage mood (dark/moody vs bright/clean).
3. Screenshot and sanity-check against "does this look like ui.shadcn.com" (Step 5) before done.

### Per-industry font (the ONE token worth swapping)

Colors and radius stay on the shadcn neutral theme for every industry. The font is the only token that carries industry personality — and it was verified by fetching each site's production HTML/CSS:

| Scenario | Verified on | Real font found | Personality | Free stand-in (fontsource) |
|---|---|---|---|---|
| Finance / dev tools | linear.app | InterVariable | neutral grotesque | `@fontsource-variable/inter` |
| Fintech / marketing | stripe.com | sohne (proprietary) | soft grotesque | `@fontsource-variable/inter` (closest free) |
| E-commerce / retail | shopify.com | Inter-Variable, NeueHaasGrotesk | helvetica grotesque | `@fontsource-variable/inter` |
| Fashion / luxury | vogue.com | FB Didot, Adobe Garamond Pro | didone display + garalde serif | `@fontsource-variable/playfair-display` (headline) + `@fontsource-variable/eb-garamond` (body) |
| Manufacturing / industrial | tesla.com | Universal Sans, Fira Code | geometric sans + tech mono | `@fontsource-variable/inter` + `@fontsource-variable/fira-code` (mono accents) |
| Industrial / enterprise | siemens.com | Siemens Sans | humanist sans | `@fontsource-variable/inter` |
| Default (dev tools) | ui.shadcn.com | Geist, Geist Mono | clean neutral | `@fontsource-variable/geist` + `@fontsource-variable/geist-mono` |

How to apply:

- **Install + import + set one variable**: `npm i <pkg>`, `@import "<pkg>";` in `index.css`, then `--font-sans: '<Family>', sans-serif;` in `@theme inline`. Nothing else changes.
- **Most industries converge on Inter-like grotesques** — when in doubt, Inter is never wrong; Geist when the product is a dev tool.
- **Fashion/luxury is the exception that transforms the page**: serif display headline in *title case* (`Playfair Display`, `font-normal` — NOT uppercase semibold sans), Garamond body, wider letter-spaced micro-labels. Keep the shadcn neutral colors; the serif alone sells "fashion".
- **Mono is an accent, not a headline**: trading-terminal or industrial-console vibes come from mono used on labels/taglines/helper text (`Geist Mono` / `Fira Code`), never on the main headline.

**Only when the user explicitly says "make it look like X"** (a brand color, a font, a named site) do live research — and then fetch X directly as the imitation target:

- **Bot-blocking workaround (learned the hard way):** big brand sites (tesla.com = Akamai, many others = Cloudflare) return 403 to curl/fetch. What works:
  - Wayback Machine raw snapshot: `curl -sL --compressed "https://web.archive.org/web/<timestamp>id_/<url>"` (the `id_` suffix serves the original bytes; `--compressed` is required — the response is gzipped). Find a snapshot via `http://archive.org/wayback/available?url=<domain>`.
  - Then grep the HTML for linked stylesheets, fetch those too, and extract real tokens: `rg -o -- '--[a-z0-9-]+:[^;}]{0,80}' file.css | sort -u`. Tesla's real tokens live in `--tds-*` vars (`--tds-color--blue30:#3e6ae1`, `--tds-border-radius--pill:4px`, fonts "Universal Sans"/"Fira Code"); ui.shadcn.com's in its `/_next/static/immutable/chunks/*.css` (Geist/Geist Mono, neutral palette, `--radius:.625rem`).
- Even then, extract *personality* over raw values: dark vs light, font feel, ONE accent used sparingly. Tell the user which reference the final tokens came from — and if the raw brand tokens look bad next to shadcn's defaults, say so and offer the official-theme version.

## Step 3 · Source the video (the core step)

The right panel lives or dies on footage quality. Do NOT generate a placeholder or a gradient — find real HD footage.

### Sources, in priority order (all free-license, no attribution required)

1. **Pexels** — `pexels.com/video/<slug>-<id>/`. Direct file URLs look like `https://videos.pexels.com/video-files/<id>/<id>-<quality>_<w>_<h>_<fps>fps.mp4`; also exposed as `og:video` / `twitter:player` meta tags on the page.
2. **Pixabay** — `pixabay.com/videos/...`, CDN links on `cdn.pixabay.com/video/...`.
3. **Mixkit** — `mixkit.co`, direct mp4 assets.
4. **Coverr** — `coverr.co`.

### Extracting direct URLs when sites block bots (battle-tested, in priority order)

Pexels (and search engines) block curl/fetch aggressively — Cloudflare challenges on pexels.com HTML pages, and DuckDuckGo captchas after ~3 queries. What actually works:

1. **Download endpoint (best):** `curl -sIL "https://www.pexels.com/download/video/<id>/"` → 302 redirects straight to the **original-quality** file URL (often 4K). No page scraping needed once you have an ID.
2. **URL-pattern probing:** `videos.pexels.com/video-files/<id>/<id>-<quality>_<w>_<h>_<fps>fps.mp4` — probe `hd_1920_1080_{24,25,30}fps` etc. with `curl -sIL` (HEAD is enough; 403 = variant doesn't exist). Note: newer videos use an internal file-id prefix (≠ video id), so probing only works for older `<id>-hd_...` style names.
3. **Real browser scraping (for finding IDs):** `playwright-core` + system Chrome (`chromium.launch({ executablePath: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" })`) passes Cloudflare where curl fails. Scrape `pexels.com/search/videos/<query>/` for `a[href*='/video/']` IDs and `video source[src]` preview URLs. Expect rate-limiting after the first page or two — make each page load count.

### Procedure

1. Build 3–5 search queries from the scenario, biased toward footage that looks good under a 4:5 center crop and matches the chosen design direction (dark/moody vs bright/clean). Examples:
   - finance → "stock market trading screen dark", "candlestick chart monitor night", "trading desk city night"
   - fashion → "fashion model runway slow motion", "fabric texture macro", "atelier sewing close up"
   - e-commerce → "warehouse parcels conveyor", "unboxing hands close up", "neon shopping street night"
   - manufacturing → "robotic arm factory", "cnc machining sparks", "assembly line macro"
2. WebSearch for `site:pexels.com video <query>` (and pixabay equivalents). Fetch candidate pages with FetchURL and extract the direct mp4 URL from the meta tags or `video-files` links.
3. Pick the best candidate by these criteria, in order:
   - Resolution ≥ 1920×1080 (prefer 2560×1440). Portrait is ideal for the 4:5 panel; landscape is fine — it gets center-cropped by `object-cover`.
   - Duration 5–20 s, visually loop-friendly (slow continuous motion; avoid hard cuts, logos, faces staring into camera, burned-in text/watermarks).
   - Luminance/mood matches the chosen design system.
4. Download: `curl -L -o public/login-loop.mp4 "<direct-url>"`.
5. Verify with `ffprobe -v error -select_streams v:0 -show_entries stream=width,height,duration -of csv=p=0 public/login-loop.mp4`. If resolution < 1080p or the file is corrupt, discard and try the next candidate.
6. If the file is huge (> ~15 MB), transcode: `ffmpeg -i in.mp4 -an -c:v libx264 -crf 26 -preset slow -movflags +faststart -vf "scale='min(1920,iw)':-2" public/login-loop.mp4`. Audio is always stripped — the video is muted anyway.
7. Record the source URL and license in a comment near the video tag or in the project README.
8. Fallback (only after real attempts fail): a high-res photo from the same sources, with a slow 20s scale 1.0→1.08 CSS animation. Tell the user you fell back.

### Multi-clip montage (when the user wants variety, e.g. factory + several car models)

A 4–6 clip montage (3–4 s each, 15–20 s total, hard cuts) reads much richer than one clip. Recipe:

- Mix shot types: wide (factory/street) → product exterior → interior/detail close-up → moody dark closer that loops back cleanly.
- **Don't download full 4K originals** — put `-ss <start> -t <len>` *before* each `-i` and ffmpeg trims via HTTP range requests.
- **Crop to native 4:5 per clip** (1080×1350) with subject-aware x-offsets instead of relying on CSS `object-cover` — off-center subjects (a car on the left third) get decapitated by a blind center crop. From 3840×2160: `crop=1728:2160:<x>:0`; from 1920×1080: `crop=864:1080:<x>:0`; then `scale=1080:1350,fps=30,setsar=1`.
- Concat + encode: `[v0][v1]...[vN]concat=n=N:v=1:a=0,format=yuv420p` → `-an -c:v libx264 -crf 25 -preset medium -movflags +faststart`. 18 s lands around 7 MB.
- Eyeball one extracted frame per segment (`ffmpeg -ss <t> -i out.mp4 -frames:v 1`) before shipping.

## Step 4 · Scaffold

```bash
npm create vite@latest <app-name> -- --template react-ts
cd <app-name>
npm install
npm install tailwindcss @tailwindcss/vite   # Tailwind v4: vite plugin + @import "tailwindcss" in index.css
CI=true npx shadcn@latest init -y -d         # CI=true skips interactive prompts; -b now means component base (radix|base|aria), NOT color
CI=true npx shadcn@latest add -y button input label
```

Environment gotchas seen in the wild:

- **npm cache EACCES** (`sudo chown ... /Users/x/.npm` errors): never sudo — redirect the cache: `npm install --cache /path/to/tmp/npm-cache` and `npm_config_cache=/path/to/tmp/npm-cache npx ...`.
- **TypeScript 6**: `baseUrl` is deprecated — use `"paths": { "@/*": ["./src/*"] }` alone (resolves relative to the tsconfig file).

Then build:

- `src/components/ScrambleText.tsx` — copy from `assets/ScrambleText.tsx` in this skill (monospace-only glyph scramble, respects `prefers-reduced-motion`, aria-safe). **Opt-in only** — see the headline note below.
- `src/components/PasswordInput.tsx` — shadcn `Input` with an Eye/EyeOff (lucide-react) toggle button inside. **The wrapper must be `relative w-full`**: field containers here use `flex-col items-start`, and a width-less wrapper shrinks to content width, leaving the password field visibly shorter than the other controls.
- `src/components/LoginPage.tsx` — the layout below; `onSubmit` is a stub that logs and toggles a busy state.
- Theme tokens in `index.css`: keep the shadcn-generated official theme (Step 2). Only override `--primary`, `--radius`, fonts etc. when the user explicitly asked to imitate a reference — and say which reference the override came from.

### Layout spec (the reference geometry)

- Page: `flex min-h-dvh flex-col`; header `px-6 py-5 sm:px-10` with logo left, theme toggle right.
- Body: centered row, column on mobile. Tune via two constants so users can tweak without touching markup:
  - `COLUMN_GAP = "lg:gap-32"` (lg:gap-12…24 to taste)
  - `VIDEO_WIDTH = "w-[62vh]"` (56–68vh range)
- Left column: `items-center text-center`, tagline in `text-muted-foreground`.
- **Headline: default to static sans** — `text-4xl sm:text-5xl font-semibold uppercase tracking-tight` (fashion/luxury exception: serif, title case, `font-normal` — see the font table in Step 2). A live scramble looks like a rendering bug to most users (`H<TURE IS ELECTRIC` in any static glimpse), and essentially no real product site (Tesla, shadcn, Stripe) animates headlines this way. Offer `<ScrambleText>` only if the user asks for something playful/experimental; if used, it requires a monospace font (`font-pixel` utility, e.g. Geist Mono/Departure Mono) or the layout jitters, and a slow `tickMs` (~400+) so the text is mostly intact.
- Form: `w-full max-w-xs`, label + Input pairs, error banner (`border-destructive/40 bg-destructive/10`), submit `Button` `w-full` with busy label ("Signing in…"), and a one-line helper note in `text-xs text-muted-foreground/70`.
- Right column: `hidden shrink-0 lg:block`; video `aspect-[4/5] w-[62vh] max-w-[42vw] rounded-xl object-cover`, with `autoPlay muted loop playsInline`. If the video file is already native 4:5 (montage recipe above), `object-cover` is lossless.

## Step 5 · Verify

- `npm run dev`, open the page: video autoplays (muted), both columns centered, form submits to the stub without errors.
- Check at `lg` width and mobile width (video hidden, layout still centered).
- If a theme toggle is included, flip it once.
- **Screenshot tooling: `playwright-core` + system Chrome** (`executablePath` to the installed Chrome — no browser download). Bare `chrome --headless --screenshot --virtual-time-budget=N` captures mid-render states and produces false alarms (e.g. phantom horizontal overflow that isn't there at `networkidle`).
- **Measure, don't just eyeball:** assert layout numerically via `page.evaluate` — `document.documentElement.scrollWidth === clientWidth` (no overflow), and equal `getBoundingClientRect().width` for username input / password input / submit button (catches the shrink-to-fit wrapper bug). Test interactions too: theme toggle flips `.dark`, submit shows busy label then error banner, eye toggle switches `type=password→text`, `video.paused === false` with expected `videoWidth/videoHeight`.
- Compare one screenshot against the baseline (ui.shadcn.com's look, or the Step-2 reference if the user requested one) before reporting done.
