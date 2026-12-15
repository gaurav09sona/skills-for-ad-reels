# Discovery question bank

Work through the rounds in order. Ask 3-4 questions per round, then read the answers, add the
follow-ups they trigger (table at the bottom), and keep going. Each question carries a "why"
so you can explain it if the user asks why it matters, and so you can drop it when the answer is
already known.

When you use the AskUserQuestion tool, turn each question into 2-4 concrete options and put
the one you would recommend first. Users answer a click far faster than a paragraph, and the
free-text "Other" is always there. Short `header` chips work well: "Purpose", "Audience",
"Devices", "Motion", "3D", "Currency".

---

## Existing product: round 1 replaces the standard opening

When the product already exists, scan it first (`existing-project.md`), then open with this
round. The rest of the bank becomes confirmations: ask only what the scan left open.

| Question | Why it matters | Typical options |
| --- | --- | --- |
| What is this change for, and what counts as success? | The goal of the change, not of the whole product, decides what to reuse and what to fix. | Add a missing page / Fix a page that underperforms / Make it consistent / Prepare for a new market |
| How far should the change go? (the change ladder) | Stops a "new checkout page" from turning into a rebrand nobody asked for. | Match the existing design exactly (recommended for new pages) / Refine: also fix inconsistencies / Refresh layout and motion, keep the brand / Rebrand |
| "Here is the design language I found: <three-line DNA>. Is this the identity to keep?" | An inferred design still needs a yes; the user may know parts are being retired. | Yes, keep it / Keep it, but drop <X> / Partly outdated / Start fresh |
| What feels wrong today? Any evidence? | Spencer: measure where you start if you want to show the redesign helped. | Looks dated / Hard to use / Doesn't convert / Inconsistent between pages |

---

## Round 1: Purpose and audience (always first for a new product)

| Question | Why it matters | Typical options |
| --- | --- | --- |
| What is this for, in one sentence? What should a visitor do or feel when they leave? | Chimero: asking Why sets the objective; How (the craft) has nothing to aim at without it. | Sell products / Book or sign up / Inform or build trust / Show a portfolio |
| What is the single action that counts as success? | It decides the primary CTA, the IA's priorities and which psychology principles apply. | Purchase / Booking / Lead form / Download the app |
| Who uses it? Age, how comfortable with tech, where they are when they use it. | Context of use drives density, type size, motion tolerance and navigation. | Busy shoppers on phones / Professionals at desks / Young, trend-driven / Older or less technical |
| Is it new, or a redesign? If a redesign, what is wrong with the current one? | A redesign starts from a content and motion audit, not a blank page. | New / Redesign: looks dated / Redesign: hard to use / Redesign: doesn't convert |

## Round 2: Platforms and reach

| Question | Why it matters | Typical options |
| --- | --- | --- |
| Mobile, desktop, or both? Which comes first? | Mobile-first changes navigation (bottom bar vs top nav), hit targets and how much motion is affordable. | Mobile first / Desktop first / Both equally / Tablet matters too |
| Website, web app, native app, PWA, or several? | A PWA needs install and offline decisions; a native app needs iOS and Android conventions; a website needs SEO. | Website only / Website + PWA / Native app (iOS + Android) / Website + native app |
| Which languages? Is any right-to-left (Arabic, Hebrew, Urdu, Persian)? | RTL mirrors the whole layout and the direction of motion; the typeface must cover every script. | English only / English + Arabic / Arabic first / Other |
| Does it show prices or take payments? In which currencies, for which country? | Currency formats differ (KWD, BHD and OMR use 3 decimals, JPY none); it decides the checkout, tax display and payment provider. | No money / Prices only / Online payment, one currency / Several currencies |

## Round 3: Look and feel

| Question | Why it matters | Typical options |
| --- | --- | --- |
| Is there an existing brand (logo, colors, fonts, guidelines), or is this a fresh identity? | Head: motion, type and color all carry the brand's point of view; reuse what exists. | Full brand guide / Logo only / Fresh identity / Refresh the current one |
| Three words for how it should feel. | These become the type, color and motion principles (Head's three-attribute method). | Playful, bold, fresh / Calm, premium, minimal / Trustworthy, clear, efficient / Warm, crafted, local |
| Which sites or apps do you love, and which do you hate? What exactly about them? | References turn adjectives into something concrete; "what exactly" stops you copying the wrong part. | (free text: ask for links) |
| Light mode, dark mode, or both? | Doubles the color work; reversed type needs opener tracking and lighter weights (Spiekermann). | Light / Dark / Both, follow the system / Both with a toggle |

## Round 4: Motion and 3D

| Question | Why it matters | Typical options |
| --- | --- | --- |
| How much animation? | Sets the motion budget and whether you need a "productive" and an "expressive" motion set (Carbon, via Head). | None, instant / Subtle UI feedback only / Rich: page transitions, scroll reveals / Showpiece: the motion is the experience |
| Where should motion happen? | Head: motion needs a purpose; this ties each animation to a job. | Hover and press feedback / Page and screen transitions / Scroll storytelling / Loading and success moments |
| Will it have 3D? | 3D brings heavy asset, performance and fallback decisions; decide early. | No 3D / Decorative 3D (a floating object) / Product viewer (rotate, zoom) / Interactive 3D scene |
| Should motion respect "reduce motion" settings, and is anyone in the audience motion-sensitive? | Accessibility: parallax and zoom can trigger vestibular symptoms. The answer is normally yes; asking makes the fallback part of the design. | Yes, full fallback / Yes, tone it down / Not sure |

## Round 5: Content and structure

| Question | Why it matters | Typical options |
| --- | --- | --- |
| What pages or screens do you already know you need? | It is the raw material for the IA and sitemap. | (free text, or offer a typical set for the type of site) |
| How do people look for things: do they know what they want, or browse? | Spencer: known-item seeking needs search or an A-Z list; refining needs filters; exploring needs cross-links. | Search for a known item / Filter a big catalogue / Browse and get inspired / Follow a guided step-by-step flow |
| Who writes the copy, and is there photography, video or illustration? | Brown: absorb the real text before choosing type; design with real content, not lorem ipsum. | We have it / You write it / Partly / Need stock or AI imagery |
| How much content is there, and how often does it change? | It decides between a hand-built page and a CMS, and between a hierarchy and a database pattern. | A few static pages / A blog or news section / A large catalogue / User-generated content |

## Round 6: Build and constraints

| Question | Why it matters | Typical options |
| --- | --- | --- |
| What will it be built with, or should I recommend something? | Motion and 3D tooling differ per stack (CSS/GSAP/Framer Motion/Three.js vs Flutter vs SwiftUI). | React/Next.js / Flutter / Webflow or Framer / Recommend one |
| What do you want from me: a design spec, a clickable prototype, or production code? | Decides the format of the deliverable. | Design direction doc / HTML prototype / Code in my project / All of it |
| Accessibility target? | WCAG AA contrast and focus states change color and component choices. | WCAG AA / AAA / Best effort / Required by law or contract |
| Deadline, budget or performance limits (slow networks, old phones)? | Showpiece motion and 3D cost load time; Doherty threshold: slow feels broken. | Tight / Normal / Generous / Must work on slow 3G |

---

## Follow-up triggers

Add these when an answer calls for them. They are what makes the interview adaptive instead
of a form. A trigger opened in one round is asked in the next round, ahead of the next planned
topic; do not defer it to a later "details" round.

| If they said... | Then also ask... |
| --- | --- |
| Sells online / takes payment | Payment provider (or recommend one for the country)? Guest checkout? Delivery or pickup? Show VAT/tax inside the price? Coupons? |
| Several currencies | Auto-detect by location or a manual switcher? Convert at a live rate or fixed price lists? |
| Arabic or another RTL language | Which language is the default? Mirror the layout fully (navigation, icons, carousels, motion direction)? Western (123) or Arabic-Indic (١٢٣) numerals? Is there an Arabic version of the brand typeface? |
| Other non-Latin script | Does the brand typeface cover it? Who checks the translation? |
| Native app | iOS, Android or both? Follow platform conventions (tab bar, back gesture) or a custom look? Push notifications? Offline? |
| PWA | Install prompt: when? Offline: what must work? Push notifications? iOS home-screen behaviour expectations? |
| Rich or showpiece motion | Any reference animations you love? Scroll-driven (scrubbed) or triggered on enter? Sound? Is a page loader acceptable? |
| 3D | What object or scene? Do 3D models already exist (.glb/.gltf), or do they need making? Interactive (drag to rotate) or ambient? What should phones and slow devices get: a static render, a video, or lighter 3D? |
| Existing brand | Please share the logo, colors and fonts (files or links). Anything in the current brand you dislike? |
| Fresh identity | Name, logo needed? Any colors or symbols to avoid (culturally or competitively)? |
| Loves a reference site | What exactly: the color, the motion, the type, the tone of voice, the layout? |
| Large catalogue | What attributes do people filter by? How do they compare items? |
| User accounts | What can people do without signing in? Social sign-in? |
| Forms or bookings | Which fields are truly required? Date and time pickers? Confirmations by email or SMS? |
| Dashboard or data-heavy | Who reads it, how often, and what decision does each number support? |
| Redesign | Can I see analytics or support complaints? What must not change (URLs, flows people know)? |
| Existing product | Can I run it locally or see it live, to check the pages rendered? Which page shows the brand at its best? Fix the debts the scan found now, or list them for later? |
| Scan found inconsistencies | Which version is right, for example "Sign in" or "Log in", the one-off hex or the token? |
| Kids, elderly or accessibility-sensitive audience | Larger type and hit targets? Less motion? Simpler language? |
| Regulated (health, finance, children) | Any legal copy, consent or data-residency rules? |

## When to stop asking

Stop once every must-ask item in SKILL.md has an answer and no trigger above is still open.
That is usually 4-7 rounds. Then play the brief back. If the user says "enough" earlier, stop
immediately, list the assumptions you will make for each open item, and continue.
