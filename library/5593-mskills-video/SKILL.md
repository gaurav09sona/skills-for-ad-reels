---
name: mskills-video
description: Use when the user asks to make, script, storyboard, render or review a video, especially an institutional, brand, launch, explainer or promo video ("cria um vídeo", "vídeo institucional", "roteiro de vídeo", "vídeo para o site", "make a video", "promo video", "brand film", "Remotion"). Writes the brief, script and storyboard from film, advertising and multimedia-learning research, builds the video in Remotion, records narration, renders 16:9, 9:16 and 1:1, and reviews it against a studio checklist. Tuned first for ucast.me. Invoke with /mskills-video.
trigger: /mskills-video
---

# Studio-grade video with Remotion

Make a 15–120 s institutional or product video that looks and feels like a top studio made it, then render it with Remotion. Start by saying you are using mskills-video and which video: brand, product, format and length.

The bar is a brand film, not a slideshow: one idea, one person whose life changes, music that carries the arc, motion that eases and settles, nothing on screen that does not earn its second. Every rule below has a source in `references/`.

## When to use

- A new institutional, brand, launch, feature, explainer, hero loop or social cut-down video.
- A script, storyboard or critique of a video, even with no render.

Not for editing filmed footage alone (see `references/tools.md`, video-use), nor for Remotion apps and SaaS (official `remotion-saas` skill).

## Files

| File | Read when |
|---|---|
| `references/brand-ucast.md` | the video is for ucast.me (default brand) |
| `references/story.md` | writing the brief, idea and script |
| `references/craft.md` | storyboard, motion, type, colour, editing, sound |
| `references/remotion.md` | building and rendering |
| `references/review.md` | before showing any render, and at each gate |
| `references/tools.md` | narration, music, captions, generated assets, other skills |
| `references/plates.md` | rebuilding or improving a film from an existing video, deck or stills; generating missing plates; 9:16 reframes |
| `references/youtube.md` | a YouTube video: AI-news or explainer anatomy, what gets a channel demonetized or removed, thumbnail, title, upload checklist |
| `references/social.md` | Reels, TikTok, LinkedIn, Shorts: specs, safe zones, what cuts reach, hooks, AI labels, music |
| `references/kickoff.md` | always, before the brief: the questions per family, with options |
| `references/families/*.md` | the chosen family: structures with timings, a worked ucast.me script, measured reference films, family never-do and checks, the Remotion recipe |
| `references/reviewer.md` | launching or resuming the independent reviewer agent (exact prompt, method, scorecards) |
| `starter/` | a tested Remotion kit: brand and motion tokens, 5 scene kinds (title, point, screen, plate, end), velocity-matched seams, camera rig, per-scene VO with timed captions, music and room automation with a swell into the turn, stems, 3 formats, and the check scripts below |
| `starter/scripts/` | `check-storyboard.ts` (plan, pacing, turn window), `beats.py` (fit the track, cuts on beats), `tts.py` (Kokoro takes from `vo.tsv`), `vo-check.sh` (takes, `vo.json`), `say-check.sh` (brand pronunciation), `check-mp4.sh`, `arc-check.sh` (arc on the music stem), `duck-check.sh` (VO over the music), `edge-check.sh` (OCR for clipped text), `master.sh` (loudness), `deliver.sh` (the delivery gate, rule 10) |

## Video families

Pick the family first; it sets the structure, length and the platform rules to read.

| Family | Types | Length | Where | Read |
|---|---|---|---|---|
| Brand | institutional (who we are), manifesto, brand film | 60–120 s | site, YouTube, LinkedIn | `families/brand.md` |
| Product | product explainer, launch, feature demo, tutorial | 30–90 s | site, YouTube, launch pages | `families/product.md` |
| News and content | AI news, analysis, "X in 100 seconds", ranking | 3–12 min | YouTube | `families/news.md`, `youtube.md` |
| Short social | product clip, tip, news snippet, cut-down, series episode | 15–60 s, 9:16 | Reels, TikTok, Shorts, LinkedIn | `families/short.md`, `social.md` |
| Loop | site hero, opener | 6–15 s, no VO | site, landing page | `families/loop.md` |

One master film yields its cut-downs: render the 16:9 master, then the 9:16 and 1:1 variants and the short social cuts from the same storyboard.

## Pipeline: one-way gates

Run the stages in order. Each stage leaves a file in `video/<slug>/` and ends at a gate. A gate the user closed is not reopened without saying so. Show the user the artifact at the gates marked **ask**; decide the rest yourself and record the decision in the file.

0. **Kickoff questions** → ask Round 1 and the family's Round 2 from `references/kickoff.md` (multiple choice, the recommended option first). Never start writing before the answers, unless the user said to decide alone; then state each assumption.
1. **Brief** → `brief.md`. Start from the user's reference videos (kickoff question 2), measured and noted as what to borrow and what not to copy; without any, pick 1–3 from the family guide and show them to the user (`references/story.md` § Idea). Audience, the one sentence the viewer should repeat, length, formats, platform, three tone words, must-haves, exclusions, language(s), who approves. Fill gaps from the brand file; ask only what changes the film. **ask**
2. **Idea and script** → `script.md`. Follow `references/story.md`: protagonist and change in one sentence, arc (fall then rise), concrete moments, VO within the word budget, the turn at 65–75 %, the closing line. Read it aloud at 2.3 words/s and time it. Score three idea options and recommend one; include the voice direction plan and the spoken form of every brand term, picked with `sh scripts/say-check.sh <term> <form1> <form2> <form3>` (the form Whisper hears as the right words). **ask**
3. **Storyboard and scene list** → `storyboard.md`. One row per shot with the fields in `references/craft.md` § Scene list, including each seam. Pick and measure the music now: `python scripts/beats.py fit <track> <film seconds> public/music.wav` so its ending lands on the end card, then `python scripts/beats.py cuts-from-storyboard public/music.wav` to move each cut onto a beat. Give each scene its `music` and `room` level and flag the turn with `turn: true`. Run `npx tsx scripts/check-storyboard.ts` (word rate, warning under the pace's minimum, seams, pacing of the run-up against the build, turn position, end card ≥ 3.5 s, each VO take inside its scene with 0.5 s to spare, no scene shorter than the 18-frame seam next to it, unique scene ids; it prints the turn window).
4. **Style frames** → render 3 stills in the final pipeline (opening, busiest middle shot, end card) at delivery size, with `npx remotion still`. Lock grid, type scale, palette, grain. A separate reviewer agent checks them first (`references/review.md` § Who reviews). **ask**
5. **Animatic** → the scenes at real length with scratch VO (macOS `say` or Kokoro) and the music, rendered at `--scale=0.5`. Locks timing. Run `sh scripts/edge-check.sh` on it and fix every settled-frame crop now, not at delivery.
6. **Animation** → full build in Remotion following `references/remotion.md` and the official `remotion-best-practices` skill.
7. **Sound** → final VO as `public/vo/<scene id>.wav` (`python scripts/tts.py vo.tsv <voice> <speed>` keeps the exact text beside each take; Kokoro reads about 3.5 words/s at 0.95, so the default is 0.85, with "…" for breaths), measured with `sh scripts/vo-check.sh public/vo/*.wav` and written to `src/vo.json` with `--json`; sound accents; mix to −14 LUFS integrated, −1 dBTP with `scripts/master.sh` (`references/craft.md` § Sound). Render the music stem (`--props` with `"stems":"music"`, `references/remotion.md` § Commands) and run `sh scripts/arc-check.sh out/music.wav <turn start> <turn end>`: the turn must sit ≥ 4 dB above the setup on the music itself, not only in the mix.
8. **Review and delivery** → a separate reviewer agent runs `references/review.md` on the sheets, `scripts/check-mp4.sh`, `scripts/arc-check.sh` (music stem) and `scripts/edge-check.sh` (clipped text, every format) on the renders, and returns the scorecard (/10 per category) and P0/P1/P2 notes. Fix every P0 and P1, re-render, and send the new cut back to the same reviewer; repeat until the average reaches the quality target chosen at kickoff (6 clean, 7 professional, 8 studio, 9 award level). If two rounds in a row gain less than 0.5, stop and change the plan (new pictures, new idea, a human voice) and tell the user what the ceiling is. Report the scores of every round. **ask**

Improving an existing video: the brief and the script are rewritten first (`references/story.md`); keeping the old script and cleaning the pictures gives the same film. Plates from the old video follow `references/plates.md`.

For a short job (a hero loop, a 15 s cut-down, a script only), run only the stages it needs and say which ones you skipped.

## Hard rules

1. **Story before style.** No pixels before the script gate. A film that only lists features fails.
2. **One protagonist, one change, shown as a specific moment.** "Maria reads her son's school letter and laughs", never "AI breaks language barriers".
3. **Honest about AI.** Claim only what the product does today, with its condition; never "revolutionary", "understands you", "like a human". A simulated or sped-up demo says so on screen.
4. **Show the real product or a faithful rebuild of its UI in components.** No glowing brains, particle networks, stock "AI" imagery, or generated faces and hands.
5. **One idea per shot, one focal point per frame, one accent colour, glow on one element at most, two typefaces at most.**
6. **Seams with a cause, never a fade on every cut.** Cut on the move with matched direction and speed (`starter/src/seams.tsx`); one main direction; landed text still while the world moves. Nothing from the Banned list in `references/review.md`.
7. **Every animation is driven by `useCurrentFrame()` with easing or a spring.** No linear moves except constant drift; no CSS transitions; no `Math.random()`.
8. **Music first, measured, cut to its beats or phrases.** The VO is the master track; the music ducks 12–18 dB under it.
9. **Captions on every cut that has VO, and the film works muted.** Burned in for social and the site; for YouTube long-form an uploaded `.srt` (or `.vtt`) counts, made from the VO text and timings, and the Short is burned in. Text contrast ≥ 4.5:1, inside title-safe, and in 9:16 inside y 360–1420 px and x ≤ 960 (the platform limit the scripts check); lay out to y 400–1380 and x ≤ 940 so captions keep 40 px of margin from it.
10. **A FAIL blocks delivery.** Any check script that prints FAIL (edge-check, check-mp4, duck-check, arc-check, check-storyboard, master) stops the render from going to `out/final*`, unless `REVIEW.md` at the project root waives that exact FAIL by name with the reason. Self-grading a known breach below P1 is not a waiver. `sh scripts/deliver.sh out/raw.mp4 out/final.mp4 [--loop] [-- <check-storyboard args>]` enforces it: it masters (a true-peak FAIL in `master.sh` stops it there; master's loudness FAIL goes into the checks like any other), runs check-mp4, edge-check, check-storyboard (with the args after `--`, e.g. `-- --board short --pace short` or `-- --pace news --one-take`; `--json` and unknown args are refused), arc-check on `out/music.wav` when that stem exists (with the turn window check-storyboard prints; `--loop` skips check-storyboard and arc-check, a loop has no arc, turn or end card), duck-check (from the `out/vo.wav` and `out/music.wav` stems), and the audio-track and silent-audio checks; a check that stops with an error and no verdict counts as a FAIL. It writes the final only when each FAIL has a line `WAIVE: <the FAIL text> — <reason>` in `./REVIEW.md`; otherwise it keeps `<final>.candidate.mp4` and the checks in `<final>.checks.txt`. The independent reviewer is not optional, even when the builder decides alone. Each format gets its own layout (rule 9's margins), never the 16:9 layout re-rendered tall.
11. **Look at the frames.** Never call a video done from a successful render; open the stills and the MP4 frames and judge them against `references/review.md`.
12. **Render only when the user asked for the final file.** Stills, animatic and Studio preview are fine at any time.
13. **Licences recorded.** Every music track, voice, font, image and footage clip has its source and licence in `video/<slug>/credits.md`. Remotion is free for individuals and companies up to 3 people; above that a company licence is needed.

## Setting up a project

Outside any git repo (create-video refuses inside one), or in a fresh folder:

```bash
npx create-video@latest --yes --blank --skills <slug>
cd <slug>
npx remotion add @remotion/transitions @remotion/media @remotion/google-fonts
cp -R <this skill>/starter/src/. src/ && cp -R <this skill>/starter/public/. public/ && cp -R <this skill>/starter/scripts .
npx tsc --noEmit && npx tsx scripts/check-storyboard.ts && npx remotion studio
uv venv .venv && uv pip install --python .venv librosa soundfile   # for scripts/beats.py; add kokoro for say-check.sh
```

On macOS, keep the project outside `~/Documents`: Chrome headless cannot read files there (TCC) and every render dies with "icudtl.dat not found"; otherwise pass `--browser-executable=<a chrome-headless-shell outside it>`. `edge-check.sh` uses tesseract (`brew install tesseract`) or, without it, the macOS Vision framework; `say-check.sh` needs `whisper-cli` and a ggml model in `WHISPER_MODEL`.

`--skills` installs Remotion's 14 official agent skills into the project; follow `remotion-best-practices` for API details. Edit `src/storyboard.ts` (scenes, VO, seconds, levels) and `src/brand.ts` for another brand; plates go in `public/plates/` (16:9), their overlays in `src/overlays.tsx`. Compositions: `Landscape` 1920×1080, `Portrait` 1080×1920, `Square` 1080×1080, all 30 fps.

## Report

End with: what was made (file paths, durations, formats), the gates passed and who approved them, the review checklist result, credits and licences, and anything unverified. If a render was not made, say so.
