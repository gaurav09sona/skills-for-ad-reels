---
name: media-lab
description: Use whenever you make social or video content - YouTube Shorts, Instagram Reels, TikToks, carousels, LinkedIn documents, X or LinkedIn posts, stories, launch or promo videos, thumbnails, end screens, audiograms, captions, scripts, hooks, event posters - or redesign or critique an existing post or video, or edit, caption, reframe or render video with ffmpeg, MoviePy or Remotion. A gated workflow (brief card, three concepts, render, frame-by-frame review, automated checks, critique, handoff) with composition rules, format specs, a hook library, 12 style worlds, and a CLI that renders JSON specs to PNG/PDF/MP4 and checks them. Not for website UI (use ui-lab).
---

# Media Lab: content with judgement, gated

Media Lab is a reference library and toolkit for content creation (GitHub `HarshSalunkhe2005/Media-Lab`). Paths below
are relative to this skill folder. `ML` means `python scripts/medialab`.

**The workflow has gates. Each step produces an artifact file. Do not start a step until the previous step's artifact
exists, and do not hand off with any gate open.** If you skip a step, say which one and why in the handoff.

## Pick the mode first

| Mode | When | Steps |
|---|---|---|
| **Make** | A new piece from a brief | 1 → 2 → 3 → 4 → 5 → 6 → 7 |
| **Redesign** | Improve an existing post or video | 0 (diagnose) → 1 → 2 → 3 → 4 → 5 → 6 → 7 |
| **Critique** | Score something, change nothing | 0 → 4 → 5 → 6 (the report is the deliverable) |

Put all artifacts in a `work/` folder next to the output (`work/brief-card.md`, `work/concepts.md`, `work/review/`, ...).

## Step 0 (Redesign / Critique): diagnose → `work/diagnosis.md`

Run `ML review <input> -o work/review-before` and `ML check <input> -p <platform>`. Write down what the original
gets right, every fact it contains (a redesign must keep all of them), and its three biggest problems against
`playbook/composition.md` and `playbook/taste.md`.

## Step 1: brief card → `work/brief-card.md`

Copy `templates/brief-card.md`. List **every requirement in the brief verbatim** and where each one will appear on
screen (slide, frame, position). Name the world (see "Worlds" below) and the goal metric. Numbers need a source, or
must be labelled on screen as demo data. Read `playbook/01-brief.md` if the brief is thin.
**Gate:** every requirement has a planned on-screen location.

## Step 2: three concepts → `work/concepts.md`

Copy `templates/concepts.md`. Write **three different visual ideas**, not three layouts. A visual idea is what the
picture is: "rain and an umbrella for a monsoon gig", "a battery shivering under snow", "16 of 20 portfolio cards
crossed out". Choose illustrate / photo / type-only / mock UI per `playbook/composition.md`. Write the hook line for
slide 1 or frame 1 (pick from `hooks/hooks.md`; packaging rules in `playbook/02-package.md`). For video, also write
the script now (`playbook/03-script.md`). Pick one, and say why it fits the audience and goal better than the others.
**Gate:** three genuinely different ideas; the pick has a hero element and a hook line.

For a thumbnail or cover, score the three concepts as `formats/thumbnail.md` ("Story rule") says: story at 160 px,
before → after or person + stakes, every word from the title or brief (no invented claims), cliché test. The pick must
pass all four.

Defaults that lost in blind evals, so don't pick them unless the concept table says why: a stock photo with
left-aligned text when the subject is abstract; type-only for an offer, product or event; a half-empty slide sold as
"restraint"; a thumbnail word that needs the title to make sense.

## Step 3: render → the deliverable files

Pick the tool with `recipes/choose-a-tool.md`:
- **CLI** (fastest, stills/carousels/PDF/simple video): `ML example <kind> > spec.json`, edit it, `ML make spec.json -o out/`.
  Reference: `recipes/medialab-cli.md`. For a brand, `recipes/brand-kit.md` and `--brand brand.json`.
- **Custom Pillow / ffmpeg script** when the concept needs drawing the CLI can't do: start from `recipes/carousel.md`,
  `recipes/ffmpeg.md`, `scripts/photo_slide.py` or `scripts/make_short.py` (`recipes/end-to-end-short.md`). Keep the script next to the output.
- **Captions:** `scripts/captions.py words.json captions.ass --script script.txt` (chunks break at sentence ends).
- **Photos:** only your own or CC0/public domain (`recipes/stock-photos.md`), with a `credits.txt`.

Follow `playbook/composition.md`: a hero on every slide or frame, no empty half, the product visible, density targets
per format. Formats and safe zones: `formats/specs.md` plus the format file (`formats/carousel.md`, `short-video.md`,
`thumbnail.md`, `stories.md`, `launch-video.md`, `text-posts.md`).

## Step 4: review every slide and frame → `work/review/review.md`

Run `ML review <output file or slide folder> -o work/review`. It writes `sheet.jpg` (every slide, or a frame every
1.5 s), `small-NN.png` (160 px wide) and a `review.md` table. **Open sheet.jpg and every small image, then fill every
row by looking.** Checking one frame and assuming the rest is the most common failure.
**Gates (all must hold):**
- Hook visible on slide 1 / frame 1 (quote it).
- Topic readable at 160 px from `small-01.png` alone (write down which words survive).
- No slide or frame with an empty half; a hero on every one.
- Every brief-card requirement is visible (tick each row).
- Thumbnail: every word on it is in the title or brief (quote the source of each); it shows the payoff, not only the problem.
- Video: captions present on every spoken frame, and the end frame shows the name or the payoff.

## Step 5: automated checks → paste the output into review.md

- `ML check <file> -p <platform>` on every deliverable (each slide of a carousel). Platforms: carousel, ig-feed,
  linkedin, story, reels, shorts, tiktok, x, yt-thumb, youtube.
- Video with captions: `ML captions script.txt captions.ass`. It must PASS (right words, right order, no chunk
  crossing a sentence end).

`edge crop` WARN means content runs off a frame edge (a mockup cut by the footer): fix it unless the crop is deliberate.

**Any FAIL blocks the handoff.** Fix and re-run. Do not argue a FAIL away. If a check is truly wrong for this piece,
say so in the handoff with the measured value, and still treat it as open. A WARN needs one line saying why it's acceptable.

## Step 6: critique → `work/critique.md`

Copy `templates/critique-report.md`. Score each axis from what you saw in Step 4, then run the AI-look smell test
in `playbook/taste.md`. **Verdict ship** needs every axis ≥ 7 and the smell test passed. Otherwise revise (back to
Step 3, at most two rounds), and if it still fails, go back to Step 2 with a new concept. `playbook/critique.md` has the rubric.

## Step 7: handoff → `work/handoff.md`

Copy `templates/handoff.md`. Files, check results, the requirement map ticked, disclosures (synthetic voice, AI
visuals, demo data), credits and known limits. Post copy that goes out under a person's name goes through the
`humanize` skill. **Never publish, post or upload without the owner's explicit go-ahead for that piece.**

## Worlds and patterns

Twelve style worlds set type, colour, imagery and motion: Quiet Poetry, Tech Launch, Campus Event, Explainer, Data
Story, Build Log, Warm Local, Faceless Story, Editorial, Retro Print, Brutalist Mono, Soft Pastel. `ML themes` lists
them (one CLI theme per world). Choose one in Step 1. The rule in `playbook/composition.md` wins over a world's love
of empty space.

## Read this when

| Situation | Read |
|---|---|
| Choosing the concept (every Make or Redesign) | `playbook/composition.md`, `playbook/taste.md` |
| Thin or vague brief | `playbook/01-brief.md` |
| Title, hook line, cover or thumbnail idea | `playbook/02-package.md`, `hooks/hooks.md`, `formats/thumbnail.md` |
| Writing a script for video | `playbook/03-script.md`, `formats/short-video.md` |
| Editing real footage (cut, loudness, reframe) | `playbook/04-edit.md`, `recipes/ffmpeg.md` |
| Carousel or LinkedIn document | `formats/carousel.md`, `recipes/carousel.md`, `hooks/templates.md` |
| Story frames (poll, countdown, link) | `formats/stories.md` |
| Launch or promo video | `formats/launch-video.md` |
| Event posters, results, schedules | `playbook/06-event-coverage.md` |
| Quote or poetry card | `recipes/stock-photos.md` → `scripts/photo_slide.py` |
| Text posts (LinkedIn, X, threads) | `formats/text-posts.md`, `playbook/voice.md` |
| Python-driven video edit | `recipes/moviepy.md` → `scripts/moviepy_demo.py` |
| Animated type or UI mockups | `recipes/remotion.md` |
| Not sure where to start | `recipes/by-goal.md` |
| A check fails and you don't know why | `playbook/05-verify.md` (solved-bugs list) |

## Hard rules

- Original content only. Never clip, re-upload or recreate another creator's video, script, thumbnail or art.
- Demos use fictional names and brands. No real people's faces or names without permission. Never imply an endorsement.
- Never state a number as fact without a source. Demo numbers are labelled as demo data on screen.
- Disclose synthetic or AI media where the platform asks (YouTube's altered/synthetic flag, TTS voices).
- Anything posted under a person's name goes through `humanize`. No AI tells.
- Do not publish, post or upload without explicit go-ahead.
