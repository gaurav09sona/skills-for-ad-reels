# Kickoff: questions before anything is made

Ask before the brief, in two rounds, with the AskUserQuestion tool when the harness has it (multiple choice, the recommended option first with "(Recommended)"), otherwise as a numbered list with lettered options. At most 4 questions per call of the tool (split Round 1 into two calls if needed); skip any question the user already answered or the brand file answers, and say what you assumed. Record the answers at the top of `brief.md`.

## Round 1: always

1. **Type of video (family).** Which kind of video is it? Show the types inside each option.
   - Brand: who we are, a manifesto (60–120 s)
   - Product: explain, launch or demo one product or feature (30–90 s)
   - News: an AI or tech news explainer for YouTube (3–12 min)
   - Short social: a Reel, TikTok, Short or LinkedIn clip (15–60 s, 9:16)
   - Loop: a site hero or opener, no voice (6–15 s)
2. **References.** Do you have videos you like for this one (links, files, or names of channels or brands)? Say what you like in each (pace, look, voice, music, humour).
   - Yes: I'll paste links or files (Recommended)
   - No: you pick 2–3 from the family guide's measured table and show them first
   - Only a look or a mood (describe it)

   For each reference given: fetch it (`yt-dlp --skip-download --write-info-json --write-auto-subs`, then ≤ 480p), measure length, shot count and mean shot length, words per minute, where the turn falls, when the brand first appears, and look at a contact sheet. Write in `brief.md` what to borrow (grammar, pace, structure) and what not to copy (their footage, music, characters, script). Never copy a reference shot for shot.
3. **Audience and the one sentence.** Who watches, and what should they repeat afterwards? (Free text; offer two drafts from the brand file.)
4. **Language(s).** One version, or one script per language (pt, fr, en)? Each language is its own script, not a translation (`story.md`).
5. **Quality target (the review loop).** The independent reviewer scores every cut from 0 to 10 (`reviewer.md`); we fix and re-review until the average reaches the target. Which target?
   - **6, clean:** correct, legible, on brand, no errors; reads as a good template. 1 review round, ~1–2 h. For internal use, tests, drafts.
   - **7, professional** (Recommended): a clear story with a visible turn, a mix with an arc, varied seams, every platform rule met; what a good agency delivers. 2 rounds, ~half a day.
   - **8, studio:** someone feels something; the pictures show the fall and the reaction, music and cuts on the beat, nothing to fix at a glance. 3 rounds, ~1 day; usually needs new pictures (generated or recorded).
   - **9, award level:** an original idea carried by every shot, flawless craft; could enter a Motion Awards or D&AD shortlist. 4+ rounds, several days, custom illustration or footage and a human voice; not reachable with reused plates and TTS.
6. **Pictures.** What do we have?
   - Rebuilt UI and type only, in code (fastest, no images needed) (Recommended for product, loop, news)
   - Existing images or a video to rebuild from (`plates.md`)
   - New illustrations generated in the cloud (cost per image, `plates.md` § 6)
   - Screen recordings of the real app (the user records, or gives access)

## Round 2: per family

### Brand (`families/brand.md`)
1. **Structure.** Manifesto: a list of concrete moments, then the turn (Recommended for a mission) · One person's day: each product is a moment in her week (Recommended for several products) · Told through the product: no VO, the story in typed text or the UI.
2. **Voice.** A narrator · Only on-screen text and music · The people in the film speak.
3. **Tone.** Warm and quiet · Bold and confident · Playful.
4. **Length.** 60 s · 90 s · 120 s.

### Product (`families/product.md`)
1. **Type.** Explainer: a problem, then the solution (Recommended for an unknown product) · Launch: a reveal with energy · Feature demo: one feature, one moment · Tutorial: numbered steps.
2. **Which product and which single feature?** List the apps from the brand file; one feature per film.
3. **How the product is shown.** Rebuilt UI in code (Recommended: sharp, editable) · A screen recording with zooms · Device mockups · Illustration with UI overlays.
4. **Narration.** None, on-screen text only (as six of seven measured launch films do) · A narrator · Our own voice.

### News (`families/news.md`)
1. **Format.** "X in 100 seconds" (Recommended to start a series) · A single-story explainer (3–5 min) · A roundup of the week (8–12 min) · A paper explainer.
2. **Story and sources.** Which release, paper or event? Primary sources (model card, paper, official post) are required before the script.
3. **Voice.** Our own voice (Recommended: trust; no AI disclosure question) · An AI narrator (label rules in `youtube.md`).
4. **Series.** A one-off · The first episode of a series (build the reusable components first).

### Short social (`families/short.md`)
1. **Format.** A product clip · A tip or how-to · A mini-lesson or quiz (Recommended for language learners) · A cut-down of an existing film.
2. **Platform first.** Reels · TikTok · YouTube Shorts · LinkedIn. The others get variants from the same master.
3. **Face.** A person on camera (the user records) · No face: UI, type and illustration.
4. **Length.** 15 s · 30 s (Recommended) · 60 s.

### Loop (`families/loop.md`)
1. **Where.** A site hero behind a headline (Recommended) · A video opener or sting · A social background.
2. **Motion idea.** Subtitles in several languages drifting (Recommended for ucast.me) · An abstract brand gradient · Rebuilt UI moving · A logo build.
3. **Headline position and text.** Left half (Recommended: the motion lives on the right) · Centred (motion only at the edges, ≤ 20 % opacity) · Top third; paste the headline so the clear zone is sized to it. Text in HTML over the video (Recommended: accessible, editable) · Text burned into the video.
4. **Length.** 6 s · 8 s (Recommended) · 15 s.

Brand or product films with no photos, footage or generated people: say before starting that emotion usually tops out around 5–6/10 without faces, and offer the substitutes: people drawn as a brand shape (one accent-coloured figure for the protagonist), a sound for the reaction (a laugh, a breath), a close-up of a hand or an object that changes state. Ask whether the user can supply a photo, footage or a voice to lift the ceiling.

## After the answers

Write `brief.md` with the answers and every assumption, then go to the pipeline's step 1 gate. If an answer changes the family, run its Round 2 again.
