# "Ad or motion design" method (Arthur Barel's 8 steps, expanded)

For: ads, presentation videos for a website or a piece of software, explainer motion design. Usual length: 30 s to 2 min (sweet spot 60 to 100 s). The original method is the skill author's own ("the production steps of a motion design piece"); each step keeps its name and gets concrete actions, a deliverable and a pass criterion.

Mapping to the 5 phases: step 1 = phase 1 (prompt); steps 2 to 4 = phase 2 (storyboard); steps 5 and 6 = phase 3 (animation); step 7 = phase 4 (sound); step 8 = phase 5 (delivery).


> **Stops.** The launch (the 6 steps in SKILL.md) ends with approval of the work plan. After that the skill moves on its own and only stops at the lines marked **Stop**: there it shows the result, offers its recommended choice plus one or two alternatives, and waits for the user's answer. "Pass" lines are criteria it checks for itself, without stopping (details: SKILL.md, "After approval").

---

## Step 1. The creative brief

**Covers**: the goals of the motion design piece, the target audience, the key messages, tone and style, inspirations and references, schedule and deadlines.

**Actions**
1. Ask the missing questions, one at a time, with a suggested answer first: goal (sell, present, recruit, inform), audience, single message in one sentence, tone (see `tones-and-laws.md`: polished and cinematic for an institution), length, format (16:9 for website and YouTube, 9:16 for social, 1:1 for feeds), destination (website, WhatsApp, trade show, TV), deadline.
2. If a source exists (website, software, brochure): read all of it before writing anything. Website: the whole sitemap (plain text saved in `site\`), then `npx -y hyperframes@0.8.143 capture <url> -o ./capture --json`. Note the figures, approved client names, taglines and brand guidelines (colors, fonts, logo).
3. Write `BRIEF.md` in HyperFrames format (frontmatter: workflow, message, audience, length, aspect, language, angle) + an "Approved facts" section (each figure with its source page) + "Off-limits" (the user's other brands, unconfirmed countries, etc.).
4. Log the inconsistencies found in the source in `01-SOURCE-READING.md`: they matter to the user regardless of the video.

**Deliverable**: `BRIEF.md` summarized in 10 lines. **Pass**: message, tone, length and format are those of the approved plan (no stop).

## Step 2. Research and inspiration

**Goal**: feed creativity, understand trends, avoid the already-seen. Put together a moodboard.

**Actions**
1. Suggest 3 themes from `themes.md` that fit the tone and the industry, each with its 4 key images and its motion techniques. Recommend one.
2. If the user provides a reference video (TikTok, YouTube): analyze it with `scripts/analyse_reference.py` (one frame per shot, pacing, sound, voice), then write down the visual grammar to reuse (e.g. for a payment app ad: dark card with markers, giant words, white flash then logo, 3D carousel, numbered features "0N / 08", blurred counters on a light background, end screen with light rays).
3. Search the HyperFrames catalog for blocks that already exist for the effects you named: `npx -y hyperframes@0.8.143 catalog --query "<effect>" --json`. Check that a block loads nothing from the Internet at render time (see `hyperframes-pitfalls.md`).
4. Moodboard = a short `MOODBOARD.md` file: chosen theme, palette (color codes), typefaces, 3 to 6 references (images from the source or theme boards), 3 signature effects.

**Deliverable**: `MOODBOARD.md`. **Pass**: the theme chosen in the plan (no stop).

## Step 3. Script and scenario

**Two phases**: writing the script (dialogue, voice-over, planned sound effects, key information) and fitting it to the timing.

**Actions**
1. Default structure (a story that starts from the stakes): Hook (the stakes in 2 to 8 s) → Breakdown or problem → Reveal (logo and promise) → Scope (lines of business, figures) → Demo (the core: user journey, integration, product) → Proof → Trust → Sign-off. Adapt it to the subject; see `tones-and-laws.md` for the hook.
2. Write the voice in short sentences that land like punches. No generic language ("optimize your workflows" is banned). Each sentence carries a fact from the source.
3. Time budget: about 2.3 words per second for a measured ad voice; add 0.3 to 0.5 s of breathing room per shot. 100 s ≈ 200 to 220 words (breathing room deducted). This budget is for non-airy mode; in the airy modes, the voice fits in 80% of the duration at most: 60 s ≈ 115 French words (`spot-breathing.md`).
4. For each line, note the planned sound effects and the intended image.
5. Write `SCRIPT.md` (HyperFrames format: one `## Line N : <title> (Frame N)` section per line, spoken text indented by 4 spaces).

**Deliverable**: `05-VOICE-SCRIPT.md` (shot → voice table). **Pass**: the skill's criteria; the text is shown at stop 1, with the storyboard.

## Step 4. Storyboard

**Phases**: transcribing the script, breaking it down into sequences, rough sketches, placing the elements, movements and transitions, sound effects, length of each scene.

**Actions**
1. Write `STORYBOARD.md` in HyperFrames format: frontmatter, a `## Video direction` block (palette, typography, motion grammar, breathing room, off-limits), then one `## Frame N : Title` per shot with `scene`, `duration`, `transition_in`, `voiceover`, `src`, `blueprint` (id only + a separate `blueprint_note`), `rules` (3 at most, otherwise the packet goes over 48 KB), `asset_candidates` (a single name per line, or `none`), and the `Scene` entries timed to the words.
2. Transitions: pick from `transitions.md` based on the effect you want; vary them (rules in `direction-and-variety.md`).
3. Rough sketches: only if the user asked for them in the plan: the sketch pass from `product-launch-video` (the `storyboard.html` board).
4. Build a readable `02-STORYBOARD.md`: `python -I scripts/storyboard_lisible.py <project> <folder>/02-STORYBOARD.md`.

**Deliverable**: `02-STORYBOARD.md`. **Stop 1**: the user approves, in a single message, the voice-over text and the shot order (before generating the voice and animating).

## Step 5. Graphic design

**Goal**: create the visual elements that will be animated, lock in the look.

**Actions**
1. `HYPERFRAMES_SKIP_SKILLS=1 npx -y hyperframes@0.8.143 init "videos/<project>" --non-interactive --example=blank --skill=product-launch-video --resolution=landscape`.
2. `node <product-launch-video>/scripts/build-frame.mjs --preset <preset> --hyperframes .` then **reread `frame.md`** and fix the palette by hand against the brand guidelines (the automatic remapping can make the accent color unreadable).
3. Local fonts: `python -I scripts/polices_locales.py assets/fonts` (Montserrat, Inter, JetBrains Mono by default). Official logo in `assets/` as is.
4. Special elements prepared before the agents start: map (`scripts/carte_svg.py`), photos from the source in `assets/` (types of venues, never presented as a client's own installation), real screenshots of the software.

**Deliverable**: `frame.md` + the list of graphic elements. **Pass**: the palette from the plan or the brand guidelines (no stop).

## Step 6. Animation

**Goal**: bring the elements to life, in sync with the narration.

**Actions**
1. Voice first (step 7, voice part): stop 2 (voice and music) happens here, before animation; shot lengths are those of the chosen voice (`audio.mjs sync-durations`).
2. `node <product-launch-video>/scripts/frame-packets.mjs --project <dir> --storyboard <dir>/STORYBOARD.md`, then **one subagent per shot**, all in parallel, using the text in `subagent-template.md`. Each agent times its reveals to the pauses in its voice track (`silencedetect`).
3. Ready-made recipes: `visual-recipes.md` (3D cards, timeline, photo cards, counters, 3D carousel); techniques from `cinema-techniques.md` (motion blur, reflection, springs).
4. Assembly: `assemble-index.mjs`, `transitions.mjs inject` then `verify`.
5. Checks: `npx -y hyperframes@0.8.143 lint` (0 errors), `check` (0 errors, WCAG AA contrast), `snapshot` at the midpoints and around the cuts, then a read of the contact sheet. Details: `checks-and-review.md`.

**Deliverable**: contact sheet. **Pass**: `lint` and `check` at 0 errors; the skill reviews the contact sheet itself (no stop).

## Step 7. Sound and music

**This is where you** select or compose the music, sync the sound to the animation, create or bring in the sound effects, fine-tune the sound design, create or bring in the voice-over.

**Actions** (details: `sound-voice-music.md`)
1. Voice: 2 to 4 takes of the same sentence, the user chooses; default voice: the one in the profile, otherwise ElevenLabs via fal; voice processing; Whisper check.
2. Music: the skill's library (`sound-library.md`, cue sheets), music supplied by the user, or a music bed synthesized by `fond_sonore.py`. Time the music's peak moment to the reveal (`analyse_musique.py`).
3. Sound effects: whooshes on each new push, pops on punchy words, interface clicks, a chime on confirmations; timed to the start of sentences; synthesized (`fond_sonore.py`, `warm_sfx.py`) or taken from your own SFX library (catalog, see `sound-library.md`).
4. Mix according to the chosen breathing (`spot-breathing.md`): in the airy modes, music about 12 dB under the voice during speech and at full level in the intro, the breaths and the ending; in non-airy mode, about 9 dB under the voice at rest and a further 10 dB during speech. Sound effects ducked by 8 dB during speech, everything premixed into a single "host" file.

**Deliverable**: the voice takes, then the measured levels. **Stop 2**: the user chooses the voice and the music (2 or 3 tracks offered, with the passage to listen to); the mix respects the level gaps.

## Step 8. Finishing

**Consists of**: overall review, fixes and adjustments, file optimization, export, client approval.

**Actions** (details: `delivery-and-standards.md`)
1. Render: `npx -y hyperframes@0.8.143 render --skill=product-launch-video --quality high --output renders/video.mp4`.
2. Review: proofreads for accuracy and for language (spelling, grammar and, for French copy, French typography), frame-jump detection; fixes, a single new render. The **review by the three built-in experts** (`expert-review.md`) happens only if the user asks for it (offer it at the final stop).
3. Loudness: -16 LUFS and true peak -1.5 dBTP for the web (`livraison.py`).
4. Versions: WhatsApp (under 30 MB), vertical if requested, poster frame as frame 0.
5. Deliver: MP4, contact sheet, storyboard, voice script, reusable prompt, and the list of points to clear before release (consent of the organizations named, "AI-generated voice" notice, pronunciation). The readable storyboard (`storyboard_lisible.py`) and the voice script are regenerated for the delivered version, never carried over from an earlier one.
6. Record any new recipe that worked in the project notes (or in Claude Code's memory).

**Stop 3**: the user approves the video (an expert review is offered). A fix is made shot by shot (by shot number), without redoing everything.
