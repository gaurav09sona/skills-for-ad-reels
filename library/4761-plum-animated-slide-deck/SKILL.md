---
name: plum-animated-slide-deck
description: Build Karen Strouse's animated web slide decks in her plum style - p5.js decks with a lively animated world (telephone poles and a climbing lineman, wires turning into fiber with data flowing, switchboards, towers, charts that grow and sway, a lineman who walks between slides) behind calm, readable slides, deployable as a static site on GitHub Pages. Input is a slide script (a text file with slide text, speaker notes, image placements and design notes) or a source document to turn into one. Use this whenever Karen asks for slides, a deck, a presentation, a talk, lecture slides or an animated or interactive presentation, especially web-based or for GitHub Pages, or says "plum deck" - even if she does not mention p5.js or animation. Not for PowerPoint files.
---

# Plum animated slide deck

Decks for talks and class presentations that feel alive without losing seriousness: the words sit still and readable on the slide while a small, purposeful world moves beside or behind them. Visual language is shared with the `plum-publication-style` skill: Libre Franklin titles, Literata sentences, slate ink, deep plum, light plum tints, white or deep-plum grounds.

The design goal, in Karen's words: modern, professional, with gravitas, easy to read, generous with color and motion, and never looking like a stock "AI" design.

## What gets built

A folder that runs as a static website:

```
deck/
  index.html      the page
  style.css       plum style for slides
  deck.js         engine: slides, navigation, notes, motion switch, transitions
  scenes.js       the built-in animated scenes (refreshed on every build)
  custom-scenes.js  scenes written for this deck (kept across rebuilds)
  slides.js       this deck's content, generated from the slide script
  lib/p5.min.js   p5.js 1.11.13, bundled so the deck needs no outside servers
  images/         any images the script places
  .nojekyll       lets GitHub Pages serve the files as they are
```

Viewers move with arrow keys, space, click (right half forward, left half back) or swipe. `N` shows speaker notes, `M` turns motion off and on, `F` is full screen, and the address shows the slide number (`#7`) so any slide can be linked. Motion is off automatically for people whose system asks for reduced motion. Text is real HTML, so screen readers read it; charts carry a hidden data table.

## Workflow

### 1. Get or write the slide script

The input is a slide script: see `references/slide-script.md` for the format, and `assets/sample-script.txt` for a working example of every layout.

- If Karen gives a finished script, use it as written.
- If she gives a source (a paper, notes, an outline), draft the script yourself, then **show it to her before building** - the story is hers. A good talk deck: 12-20 slides; one idea per slide; titles that state the point; at most five short points; sections every 4-6 slides; numbers as charts, sequences as timelines, before-and-after as compare slides; speaker notes that carry the detail the slide leaves out.
- Facts that go beyond the source (later events, current figures) must be checked against reliable sources before they go on a slide, with the source named in the notes.

The `design:` notes in the script decide the world on screen. Read them, pick built-in scenes that fit, and write custom scenes for what they ask that the library lacks.

### 2. Build

```bash
python3 scripts/build_deck.py script.txt --out deck [--images path/to/images] --check
```

The script copies the template, writes `slides.js`, copies images (alt text is required), and reports scenes that do not exist yet. `--check` serves the deck locally, opens every slide in headless Chromium, saves screenshots to `deck/_check/`, and reports console errors and any text that runs off the slide. It needs Python `playwright` with Chromium (`pip install playwright --break-system-packages && playwright install chromium`).

Rebuilding refreshes the library files and keeps `custom-scenes.js`, so custom scenes survive edits to the script.

### 3. Custom scenes

When the design notes ask for something new (a cable-laying ship, a 1980s office, a stock ticker), add it to `deck/custom-scenes.js`, inside the block:

```js
S.cableShip = (p, R, t, s, C, motion) => {
  // R = {x,y,w,h, dark}: the area to draw in. t = seconds on this slide (fixed at 4 when motion is off).
  // C = palette: C.ink, C.ink2, C.ink3, C.plum, C.plumDeep, C.wash, C.tint, C.rule, C.lilac (light accent on dark).
};
```

Then use `scene: cableShip` in the script and rebuild. Principles that keep scenes in the style:

- Flat shapes, palette colors only; on dark slides draw in `C.lilac` and white, on light slides in ink and plum. No gradients, glows, pixel art or neon.
- Motion with a purpose: something grows, flows, connects, or a person does work. Loops should be slow (8-15 seconds) and calm; one focal movement per scene.
- Stay inside `R`: the layouts reserve that area so the scene never sits under the words.
- Reuse `S._walker(p, x, y, scale, phase, C, dark, climbing)` for the lineman.
- Check with motion off: the frame at t = 4 should read as a finished picture.

### 4. Look at every slide

Open the screenshots in `deck/_check/` (a contact sheet helps: `montage deck/_check/slide-*.png -tile 3x -geometry 640x360+4+4 sheet.png`). Check that text and scene never collide, charts are labeled, nothing runs off the slide, and every slide reads in under five seconds. Fix and rebuild. To see motion, open `deck/index.html` through a local server (`python3 -m http.server -d deck`), not as a file.

### 5. Deliver and publish

- Zip the folder (without `_check/`) and send it, along with a contact-sheet image of the slides.
- **GitHub Pages:** put the deck folder in a repository (as the whole repo, or a subfolder such as `slides/`), then on GitHub: Settings, Pages, "Deploy from a branch", branch `main`, folder `/ (root)`. The deck appears at `https://USER.github.io/REPO/` (plus the subfolder, if any). If a GitHub connection is available in the session and Karen asks, push it for her; otherwise give these steps.
- An Artifact tool that publishes multiple files can host it too (all files, same paths).

## Not for

PowerPoint or Google Slides files (use those tools' own skills), or decks in someone else's visual identity.
