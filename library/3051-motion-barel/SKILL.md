---
name: motion-barel
description: "Full motion design studio for Claude Code: ads and explainer videos (30 s to 2 min), short launch videos, music videos, jingles, TV openers and idents. Layered build: HyperFrames engine (untouched) + its own method, tones and music library + 101 themes and 24 transitions from saas-motion-kit + cinema techniques from claude-motion-design + production-proven recipes (calm voice-over, 3D cards, ducking under the voice, WhatsApp export) + an optional final review by three built-in experts (cinematographer, sound engineer, director). Kickoff: project type, reference video analyzed by the skill itself, brand guidelines, brand or client, tools (voice, images, music), then a costed work plan to approve; after that it works on its own, with three stops for the choices that matter (text and shots, voice and music, final video). Use when the user asks to make an ad, a promo, a motion graphics piece, a product or launch video, a music video, a jingle, a TV opener, title sequence or ident, a video of their website, or types /motion-barel."
---

# motion-barel

Motion design studio created by Arthur Barel. HyperFrames is the engine; this skill brings the method, the taste, the sound, the reading of references and the checks. It works in the user's language: questions, voice-over and on-screen text follow the language of the user and of the audience.

At kickoff, read `profile/README.md`: the user's settings (brand guidelines, preferred voice, SFX library, music credit) override the skill's defaults. An empty profile blocks nothing: the questions are then asked at kickoff.

## Kickoff: steps 1 to 5 in a single message, then the plan (step 6)

The kickoff takes two exchanges. Nothing is generated before the plan is approved (step 6). Ask in the user's language (translate if the user writes in another language).

**The question message.** The skill asks, all at once and numbered, the questions of steps 1 to 5 that the opening request does not already settle, each with its default answer in brackets. The user replies in one message: "defaults", or only the numbers to change. Example:

> 1. Project type, length, format, destination? (60 s ad, 16:9, web)
> 2. A reference video, images or website? (none: the style will come from the themes)
> 3. Brand guidelines or anything specific? (none: the brand's or the profile's guidelines)
> 4. Which brand or client? (the one in the guidelines or the profile)
> 5. Tools: voice-over, generated visuals, music, sound effects? (ElevenLabs voice via fal; no generated visuals, official logo as is; the skill's music library; synthesized sounds; costs in `references/generation-tools.md`)

Then the skill processes the answers without further questions (reference and guidelines analysis, reading the method) and presents the plan. Anything still unclear goes into the plan's "points to confirm", never into a new round of questions.

What each step covers and what the skill does with the answer:

**1. Project type.** "What are we making: 1. an ad or motion design piece, 2. a music video, 3. a jingle, 4. a TV opener? What length, format and destination?"
- It sets the method: ad → `references/method-ad-motion.md` (8 stages), or `references/short-launch-mode.md` for a 15 to 25 s launch video; music video → `references/method-music-video.md` (3 phases); jingle or opener → `references/method-jingle-opener.md` (4 phases). Read the method as soon as you have the answer.

**2. Reference.** "Do you have a video or a reference to show me? Share the link or the file."
- Yes, a video: analyze it with `scripts/analyse_reference.py` (the skill's own code, no other skill required), then write `REFERENCE.md` following `references/reference-and-brand.md` (structure, hook, visual grammar, signature effects, sound, music sync). Reuse the grammar, never the content (logo, images, music, text).
- Yes, images or a website: read them and write the same sheet, without video analysis.
- No: move on; the moodboard will come from the themes (`references/themes.md`).

**3. Specifics and brand guidelines.** "Is there anything specific, or brand guidelines, for what we are creating? Please share them."
- Yes: analyze them (PDF, images, logo, website) and write `BRAND.md` following `references/reference-and-brand.md`: colors with codes, fonts (and a free equivalent if one is paid), logo and its rules, tone, restrictions, specific requests. The brand guidelines always win over the theme and the reference.
- No: the brand's guidelines apply (step 4).

**4. Brand or client.** Only if the guidelines do not say it: "Which brand or client is this video for?"
- The answer sets the default guidelines (the profile's, if the brand is described there), what may be mentioned and what is off-limits.
- A video never mentions another brand or client of the user without their consent: brands described in the profile never mix.

**5. Tools.** Before any work, ask the user which tools to use, offering the options of `references/generation-tools.md` with their cost (choices recorded in the profile are offered first):
- **voice-over** (if any): ElevenLabs via fal (recommended), MiniMax via fal, OpenAI, HeyGen, Kokoro locally, or a real recording supplied by the user;
- **visuals to produce or rework** (logo to redraw, background removal, image, generated video shot): GPT Image (OpenAI), fal (Flux, background removal, video), Gemini, local HyperFrames background removal, or nothing generated;
- **music**: the skill's library (`assets/music/`), music supplied by the user, a synthesized bed, or AI generation (paid);
- **sound effects**: SFX synthesized by the skill's scripts, or the user's SFX library (path recorded in the profile).

**6. Work plan.** Present a structured plan, then wait for approval:
- type, method followed and its stages;
- length, format, number of shots and how they chain, one line each;
- what is taken from the reference and from the brand guidelines;
- visual theme and palette, tone, voice, music, chosen tools (not asked again later);
- spot breathing: non-airy, airy without intro, or airy with intro, with the recommendation for the destination (`references/spot-breathing.md`);
- estimated cost (dollars) and estimated time per stage (minutes);
- deliverables;
- points still to confirm (countries, clients, unsourced figures).

**After approval: the skill works on its own, with three stops.** Between stops it chains the stages without waiting for an answer and reports progress in one line ("Stage 4 of 8 done: storyboard. Next: graphic design"). It stops only for the choices that shape the result:
1. **the voice-over text and the shot order**, in a single message, before generating the voice and animating;
2. **the voice and the music**: 2 or 3 voice takes and 2 or 3 tracks to listen to, before animating (shot lengths come from the chosen voice);
3. **the final video**, with the offer of an expert review.

At each stop: the result in brief (3 to 5 lines, the file, an image or an excerpt to listen to), its recommendation first, one or two other options, then "approve as is". Theme, palette, format and spot breathing are decided in the work plan: they are not asked again. Outside the stops, the skill only interrupts for an unplanned expense, an unsourced fact or a blocker. If the user says "carry on", it skips the remaining stops too. A jingle or a music video follows the same logic (stops marked **Stop** in its method).

**Never go round in circles.**
- The plan gives a time per stage; a stage that runs past twice its estimate stops: say why and ask.
- Two attempts at most on the same defect; on the third, stop, name the likely cause and ask instead of tweaking again.
- Checks along the way use still frames (`snapshot`): one full render to approve the video, a last one after the requested fixes.
- The three-expert review is not automatic: it is offered at the final stop ("Expert review before release?"). Recommendation: no for a test or a mock-up, yes before a public release.

## The 5 main phases (the common thread of the methods)

| Phase | Content | Deliverable |
|---|---|---|
| 1. The prompt | Kickoff (one question message, then the plan), brief | `BRIEF.md`, `REFERENCE.md`, `BRAND.md`, approved plan |
| 2. The storyboard | Research and moodboard, timed script, shot breakdown | `MOODBOARD.md`, `SCRIPT.md`, `STORYBOARD.md`, `02-STORYBOARD.md` |
| 3. The animation | Graphic design, one HyperFrames subagent per shot, checks | `compositions/frames/*.html`, contact sheet |
| 4. The sound | Voice, music, sound effects, ducking under the voice | `assets/voice/`, `assets/bgm/`, measured levels |
| 5. Delivery | Render, **review by the three built-in experts** on request (director of photography, sound engineer, director) and fixes, finishing, standards, versions | MP4 master + versions, `EXPERT-NOTES.md`, delivery notes |

## The engine: HyperFrames (layer 0)

- Required skills, installed in the Claude Code skills folder (usually `~/.claude/skills/`): `hyperframes`, `hyperframes-core`, `-animation`, `-creative`, `-keyframes`, `-cli`, `-registry`, `-audio`, `media-use`, `product-launch-video`. Never modify them.
- Pinned CLI: `npx -y hyperframes@0.8.143`. Always put `HYPERFRAMES_SKIP_SKILLS=1` before `init`.
- Build: the `product-launch-video` pipeline (read its `SKILL.md` before phase 3). Music video: also read `hyperframes` → `music-to-video` route.
- Known pitfalls and workarounds: `references/hyperframes-pitfalls.md`, to read before `init`.
- Reference analysis: `scripts/analyse_reference.py`, part of this skill. If the `watch` skill is installed, it can add to the analysis, without being modified; it is never required.

## Knowledge layers

| Layer | File | Purpose |
|---|---|---|
| Kickoff | `references/reference-and-brand.md` | Analyze a reference video and brand guidelines |
| Kickoff | `references/generation-tools.md` | Tool options (voice, images, video, music), commands, costs |
| Motion-Barel | `references/tones-and-laws.md` | 7 tones, creative laws, reading time, story shapes, poster frame, share text |
| Motion-Barel | `references/short-launch-mode.md` | 15 to 25 s launch video from a product's code or website |
| Motion-Barel | `references/spot-breathing.md` | Spot breathing: non-airy, airy without intro, or airy with intro (intro, breaths, musical ending, text budget, mix) |
| Motion-Barel | `references/sound-library.md` | Original music shipped with the skill and its cue sheets, synthesized sounds, your SFX library |
| saas-motion-kit | `references/themes.md` | 101 visual themes (moodboard), picks by use case |
| saas-motion-kit | `references/transitions.md` | 24 narrative transitions and their effect on pacing |
| saas-motion-kit | `references/direction-and-variety.md` | Anti-repetition, tone → visual matrix, inventing a component |
| claude-motion-design | `references/cinema-techniques.md` | Motion blur, syncing to the peak moment, critique scored out of 10 |
| Production-proven recipes | `references/visual-recipes.md` | 3D cards, step timeline, photo cards, counters, 3D carousel |
| Production-proven recipes | `references/sound-voice-music.md` | Voice chain, music bed, ducking under the voice, levels |
| Build | `references/subagent-template.md` | The exact text to give each shot agent |
| Checks | `references/checks-and-review.md` | Technical checks, accuracy and language proofreading, critique out of 10 |
| Review | `references/expert-review.md` | The three built-in experts: review pack, notes, cross-check, final call, fixes |
| Experts | `experts/cinematographer.md`, `experts/sound-engineer.md`, `experts/director.md` | Posture, review grid, reference values and note format of each expert |
| Delivery | `references/delivery-and-standards.md` | Web, social, WhatsApp, vertical, broadcast standards |

## Rules for every project

1. **Nothing made up.** Every figure, client, country and product name comes from a source that was read (website, brand guidelines, supplied document, the user's answer). Otherwise it does not appear. A map points to no specific country until the user has confirmed it.
2. **Every voice line and every title is checked against the image shown at the same moment.** An unproven claim is flagged to the user, never settled on their behalf.
3. **Clean copy in the audience's language**: correct spelling and accents, typographic apostrophes in titles, no em dash; for French copy, a non-breaking space before ":".
4. **The voice follows the profile.** Default: a calm, natural voice in the audience's language, without a strong foreign accent. The preferred voice (timbre, gender, voice name, rejected voices) is set in `profile/README.md`.
5. **Sound never masks the voice, and the music is heard**: during speech, the bed stays at least 10 dB under the voice; the rest depends on the breathing chosen in the plan (`references/spot-breathing.md`): in the airy modes, music about 12 dB under the voice during speech and at full level in the intro, the breaths and the ending; in non-airy mode, about 9 dB under the voice at rest and a further 10 dB during speech. Sound effects ducked by 8 dB during speech.
6. **Spending**: tools chosen by the user at step 5, cost announced in the plan; any overrun is announced first.
7. **Files**: the project lives in the folder the user names (by default `YYYY-MM-DD <project>/` in the working folder). Never delete or move a file without consent, even a file created during the session; a new version goes into a new folder or under a new name.
8. **Scripts**: run only this skill's scripts and the HyperFrames CLI (plus the `watch` skill, if installed, as an add-on).

## Bundled tools (`scripts/`)

Script names and flags are kept from the original (French) build; their messages and help are in English.

| Script | Role |
|---|---|
| `carte_svg.py` | Local SVG map of a region (Natural Earth 50m), one path per country, optional city marker |
| `polices_locales.py` | Downloads Google fonts as `woff2` into `assets/fonts/` + `fonts.css` |
| `voix_traitement.py` | Trims silences, voice processing (low end, presence, compression), tempo, margins → `assets/voice/NN.wav` + `voices.json` |
| `verif_voix.py` | Whisper transcription to check that a voice is understood |
| `hauteur_voix.py` | Median pitch (Hz) and duration of voice files, to compare takes |
| `fond_sonore.py` | Synthesized music + sound effects synced to the voice, ducked under the voice, premixed |
| `storyboard_lisible.py` | Readable `02-STORYBOARD.md` (timings, voice, shots) from `STORYBOARD.md` |
| `livraison.py` | Loudness (web or broadcast), WhatsApp version (under 30 MB), poster frame |
| `analyse_reference.py` | Analysis of a reference video (link or file): one frame per shot, the first 10 seconds at 2 frames per second, contact sheets, cuts per minute, motion, loudness, tempo and cut-to-beat sync, voice (Whisper only with `--whisper`), `REFERENCE-brut.md` |
| `calage_musique.py` | Cue sheet for a piece of music: tempo, bars, sections, peak moment, ending, edit points, loudness (writes `<name>.calage.md` and `<name>.calage.json`) |
| `catalogue_sons.py`, `extrait_son.py` | Catalog of your SFX library (family, duration, peak, use) without extracting anything; extraction of a chosen sound into the project's `assets/sfx/` |
| `dossier_revue.py` | Expert review pack: one frame per shot, color and loudness per shot, voice-to-bed gap |
| `variety_audit.py`, `warm_sfx.py` | From saas-motion-kit: anti-repetition check; royalty-free synthesized sound effects |
| `analyse_musique.py`, `detecte_sauts.py` | From claude-motion-design: tempo and energy of a piece of music; jumps and flashes of a frame in an MP4 |

## The profile (`profile/`)

What belongs to the user: their brand guidelines (one per brand or client), their preferred voice, the path to their SFX library and the music credit to display. Everything is set in `profile/README.md`, shipped empty with instructions for each section.

- Read `profile/README.md` at kickoff; its settings take precedence over the skill's defaults, and the brand guidelines supplied at step 3 take precedence over the profile.
- The SFX library catalog is built with `scripts/catalogue_sons.py` and stored in `profile/`; the sounds stay where they are, never copied into the skill.
- The profile holds private information: it is not published with the skill. Before sharing the skill, reset `profile/README.md` to empty.

## What the skill does not do

- **It does not shoot footage.** A music video is cut from footage supplied by the user, or from generated shots (tool chosen at step 5).
- **It does not compose like a composer**: synthesized signature, library, supplied or generated music.
- **It publishes nothing online** without explicit consent (no `hyperframes publish`).

## Origin, inspirations and licenses

Motion-Barel was created on 10/10/2026 by Arthur Barel with Claude. Engine: HyperFrames (Apache-2.0, heygen-com, used unmodified). Reference analysis: the skill's own code (`analyse_reference.py`), inspired by the `watch` skill (MIT, Bradley Bonanno), which can still be used as an add-on. Content reused with attribution: saas-motion-kit (MIT, contributors) and claude-motion-design (MIT, Raphaël Aubry, Howseen AI), licenses in `LICENSES/` (with the OFL notices for the saas-motion-kit fonts, none of which is copied here). Inspirations, fully rewritten: the `brag` skill (short launch video), the author's directing methods and trade notes (cinematography, sound, directing), of which the `experts/` sheets are summaries refocused on reviewing a motion design piece. Music: a library of original compositions by Arthur Barel (34 tracks and 14 short cuts, including "Proud Groove"), shipped in `assets/music/` under CC BY 4.0; credit to keep: "Original music: composition, arrangement and orchestration by Arthur Barel".
