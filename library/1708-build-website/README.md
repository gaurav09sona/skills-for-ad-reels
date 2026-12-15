# build-website

A Claude skill that designs and builds complete, animated marketing websites.
It interviews first (the copy, then colours and style, then the animations, shown in a live
gallery), builds a fast static site with no dependencies, checks it in the browser and hands
it over ready to deploy.

<p align="center">
  <img src="docs/showcase/lawseo/hero.gif" width="880" alt="LawSEO hero: the headline's practice-area word rotates while a search mock-up types 'divorce lawyer near me', the client's firm climbs to #1 in the map results and an AI overview names it">
</p>

## Example: LawSEO

A marketing site for an SEO agency that works only with law firms, built in one session from a
one-line brief: *"need website for lawfirm SEO company"*. The skill ran its three interview rounds
(copy, then design, then animations in the live gallery), settled on the **Signature** motion pack,
and built, checked and handed over nine pages.

**Hero** · `I5` `A6` `A5`
The practice-area word in the headline keeps changing (divorce, injury, DUI, criminal, estate) while a
search mock-up acts out what the agency sells: the query types itself, the map results load, the
client's firm climbs from #3 to #1 and an AI overview names it. The loop above is the real page.

**How it works, the page's one big moment** · `S5` `A5`
Five steps scroll on the left while a pinned stage swaps in a live mock-up for each: an audit
scorecard counting up, fixes ticking off, pages publishing, an AI assistant naming the firm, and a
monthly report whose line draws itself.

<p align="center">
  <img src="docs/showcase/lawseo/scene.gif" width="880" alt="Sticky five-step scene: each step scrolls past while the pinned stage on the right plays a matching mock-up">
</p>

**On the way down** · `A1` `S3` `S1` `I4`
A practice-area marquee on a navy band, a statement that lights up word by word as you scroll, and an
editorial services list whose oversized rows open.

<p align="center">
  <img src="docs/showcase/lawseo/scroll.gif" width="800" alt="Scrolling from the hero through the practice-area marquee, the scroll-lit statement and the services list">
</p>

| | |
|---|---|
| ![Hero with the search mock-up at rest, firm at #1](docs/showcase/lawseo/hero.png) | ![Scroll-lit problem statement and the three places clients look](docs/showcase/lawseo/problem.png) |
| ![Editorial services list with the first row open](docs/showcase/lawseo/services.png) | ![Sticky scene, step 1: the audit scorecard mock-up](docs/showcase/lawseo/scene.png) |

**On a phone** the hero stacks, the mock-up fits the screen and the sticky scene pins its stage to
the top half while the steps scroll beneath it.

![Three phone screens: hero, search mock-up, sticky scene](docs/showcase/lawseo/mobile.png)

**What went into it**

- **Design:** the editorial direction from `references/design-directions.md`, with navy ink
  `#0E1B2E`, a gold accent `#C9A24A`, and Fraunces, Manrope and JetBrains Mono.
- **Pages:** home, services, how it works, results, about, free audit (with the lead form), privacy
  and terms, plus a 404.
- **Stack:** the starter as shipped. Plain HTML, CSS and vanilla JS, no dependencies, about 100 KB
  of CSS and JS in total.
- **Checked in the browser:** no console errors, no broken links, no sideways scroll at 375px, every
  word readable with `?motion=off` and `?motion=none`, AA contrast throughout.
- **Honest by default:** the firms and figures inside the mock-ups are fictional and labelled
  "Illustration" or "Example". Real results, quotes and prices were left as `[placeholders]` for
  the client to fill, and the build lists every one.

## Install

Clone into your personal skills folder so every Claude Code project can use it:

```bash
git clone https://github.com/arhm01/build-website.git ~/.claude/skills/build-website
```

Then ask Claude for a website, or type `/build-website`.

To update later:

```bash
git -C ~/.claude/skills/build-website pull
```

For the Claude desktop app's skill list, zip this folder as `build-website.skill` and add it there.

## What is inside

| Path | What it is |
|---|---|
| `SKILL.md` | The workflow: set up, interview, plan, build, verify, hand over |
| `references/animation-menu.md` | 30 animations in plain language, three packs, how to recommend |
| `references/animation-recipes.md` | The HTML for each animation and the rules that keep motion smooth |
| `references/design-directions.md` | Five looks with ready colour and font tokens |
| `references/copywriting.md` | How to write the copy; which pages and sections a site needs |
| `assets/starter/` | The site template: Python build script, partials, `site.css`, `motion.css`, `motion.js` |
| `assets/gallery/index.html` | Live demo of every animation |
| `scripts/new_site.py` | Starts a new site project from the starter |
| `scripts/site-probe.js` | Lists the animations, fonts and colours of any reference site |

## See the animations

```bash
python3 -m http.server 4410 --directory assets
```

Then open http://localhost:4410/gallery/ (add `?accent=E2481F&dark=1` to try a brand colour or a dark theme).
