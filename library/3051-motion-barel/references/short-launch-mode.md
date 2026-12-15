# "Short launch" mode (15 to 25 s)

A variant of the "ad" type: a short, punchy video that introduces a piece of software, an app, a website or a service, built from its code or its website. Written specifically for Motion-Barel (10/10/2026). For a 30 s to 2 min ad, follow `method-ad-motion.md`.

When to choose it: release of a new software version, an announcement on LinkedIn or WhatsApp, a lightning demo, "show what you built".

## 1. Options (to set in the work plan)

| Option | Values | Default |
|---|---|---|
| Tone | the 7 tones in `tones-and-laws.md`, or a free direction | showcase (software), sober (institution) |
| Format | landscape 1920 x 1080, vertical 1080 x 1920, square 1080 x 1080 | landscape |
| Length | 15 to 25 s | 20 s |
| Voice-over | no by default; yes if requested (tool chosen at step 5) | no |
| Music and sound effects | yes | yes |
| Title | taken from the product | (none) |

Without a voice, the screen carries the whole message: short, readable texts, with reading times respected.

## 2. The steps

### Step 1. Read the product

Possible sources: the code folder (the current folder or the one the user points to), a website (URL), an installed application (real screenshots; see the app-capture skill if available).
- Code: home page, stylesheets (exact colors and fonts), README, routes, key components, interface text. The best material is the product **in use**: an input, a key action, a result.
- Website: the whole sitemap as text, then HyperFrames `capture` for the brand guidelines and the images.

**Pass criterion**: being able to answer these 9 questions.
1. What is it, in one sentence?
2. Who is it for?
3. What real problem does it solve?
4. What is its strongest promise, word for word from the source?
5. What is the "wow" moment to show (the key action and its result)?
6. Which real texts, figures or names must appear exactly as they are?
7. What is its visual identity (background, text, accent, fonts)?
8. Which tone suits it, and why?
9. What punchline or final sign-off?

### Step 2. Angle and storyboard

- An **angle** in one paragraph: the idea that makes this video specific to this product.
- The **hook** for the first 2 seconds, written first.
- The **storyboard** in 4 to 7 shots (shape: hook → reveal → 2 or 3 strengths → punchline), with, for each shot: length, what we see, exact on-screen text, movement, transition, sound effect.
- The chosen **music** and its sync cues (the track's cue sheet in `assets/music/`): the music's peak moment lands on the reveal.
- Total length between 15 and 25 s.

### Step 3. Build with HyperFrames

- HyperFrames project, `frame.md` based on the brand guidelines, one subagent per shot (`subagent-template.md`); for a video of 4 to 7 short shots, a single agent can build the whole film if it gets the full storyboard.
- Prefer reusing the product's real components, styles, fonts and images over redrawing them.
- Checks: `lint` and `check` at 0 errors, contact sheet at the cuts.

### Step 4. Render and sharing

- Render, -16 LUFS loudness and true peak ≤ -1.5 dBTP, WhatsApp version if needed (`livraison.py`).
- **Poster frame**: the most readable moment (title and logo settled), embedded as frame 0 for the web.
- **Share text** (see `tones-and-laws.md`).
- Deliverables in `<project>/launch-YYYY-MM-DD-HHMMSS/`: `plan.md`, `brief-composition.md`, the video, the poster frame, `share.txt`.

## 3. Rules specific to the short format

- **Not one second more without a reason**: 25 s is a ceiling, even with a voice.
- **Readability**: one text per shot, 7 words at most; comfortable reading time of at least 0.8 s for a one- or two-word label, 0.3 s per word for a sentence (7 words: 2.1 s).
- **Specific**: at least one shot shows the real product.
- **Sound**: subtle sound effects tied to the on-screen actions (click, element appearing), music that starts strong (no slow 15 s intro: start from the peak moment or the liveliest section of the track).
