---
name: "peppermint-video-production"
description: "Use when producing any Peppermint video, commercial, social spot or director-style treatment end to end (script, stills, motion, VO, music, edit, logos, case study, socials)."
---

# Peppermint video production pipeline (v2, 24 Oct 2026)

End-to-end chain: kickoff → research → stills → motion → voice/music → edit → exact logos and card art → QA → v1 to Austin → notes → case study page + 9:16 + socials.

Proven on Very Particular Printing (Oct 2026), then Jay Kos, Fandom, doublet AIR, Jemm, Jodorowsky, RiFF RAFF, Gmund hemp and "A Cut Above". Series bible for chapter work: `peppermint-team-brain: docs/video/director-treatments/00-status.md`.

## Start of every video chat (do this first)
1. **One chat per video.** If this chat already holds another film or is very long, say so and suggest a fresh chat. Long chats get compressed and drop rules.
2. Read these:
   - `peppermint-team-brain: docs/video/KICKOFF.md` (brief template);
   - `peppermint-team-brain: docs/agent-ops/standing-overrides.md`;
   - every override named in §0;
   - the last two finished rounds' `peppermint-team-brain: docs/case-studies/<slug>/00-status.md` for current house patterns.
3. Check ACTIVE-BOARD and the inbox so that no other chat already owns this film.
4. Create the round's `peppermint-team-brain: docs/case-studies/<slug>/00-status.md` with the brief, plus the Mac folder `~/Desktop/AI EXPERIMENTS/video reshoot/Pressroom samples/round-NN-<slug>/`.
5. Check the Higgsfield `balance` (and ElevenLabs if used) and state the planned spend. The default ceiling before v1 is about $25 unless Austin says otherwise.

## Staged build with Austin's sign-off (Austin, 17 Nov 2026, after NBPA v1 came out generic)
Never one-shot a film. Each stage ends with a delivery to Austin and stops until he picks. If he's silent, follow the default stated in the delivery.
1. **Treatment + sound** (cheap): a critique of the reference or previous cut; one organizing idea; an energy and genre call (e.g. arena hype vs moody); 2–3 contrasting music takes; 2 VO voices reading the final script. Austin picks the music, the voice and the direction.
2. **Keyframes** (about 2 credits each): a numbered contact sheet of every shot, labelled. Austin approves, swaps or kills each shot. Check true card scale and true thickness here, not after motion.
3. **Motion** (most of the money): only approved stills get animated. Show a 5-frame QA strip per clip and reroll the misses before editing.
4. **Edit**: cut to the chosen music's hits, run QA (contact sheet, transcript, LUFS/true peak, card text on first and last frames), then send v1.
State the spend at every stage. A new film starts at stage 1 even when a v1 already exists.

## 0. Rules that never bend (current overrides win over anything below)
- **No "made with AI" lines anywhere** (`override-2026-10-24-no-made-with-ai-lines.md`). That covers supers, end cards, footers, captions, descriptions, first comments, alt text and page copy.
  - Platform AI toggles stay on where the platform requires them (TikTok AI-generated, YouTube altered content, Meta AI info, Pinterest AI-modified).
  - Honesty lines that aren't about AI stay: "Design exploration · not a client" and "Unofficial homage · not affiliated with X".
  - Never deny AI if asked.
- **Real logo and real card art only.** Never let a model draw the Peppermint pinwheel or wordmark, or a client's readable card, into a final. Generate the surface blank and composite the real vector or scan (§6; `override-2026-10-22-real-art-and-true-physics.md`).
- **True physics and scale:**
  - thickness: 16pt ≈ 0.4 mm, 32pt ≈ 0.76 mm, 48pt ≈ 1.2 mm;
  - duplex shows two visible layers;
  - a card is 3.5 × 2 in in the hand, never tablet-sized;
  - counts are real (a 2 in strip wraps 2–4 times).
  - Presses are heavy and bolted down; operators work levers.
  - If a model keeps failing, do the shot procedurally.
- **IP-safe homage.** Study reference stills first, then describe the look in craft words: symmetry, palette lock, film stock, lensing, set design.
  - Never name a director, film, character or brand in a generation prompt.
  - Don't copy signature shots, lines, music or likenesses.
  - Sources: `override-2026-10-22-lens-reference-stills-first.md`, `override-2026-10-21-case-study-director-lens.md`, `peppermint-team-brain: docs/video/director-treatments/lens-rotation.md`.
- **Copy rules.**
  - The company is "Peppermint" in VO and copy, never "Print Peppermint".
  - Never promise delivery dates.
  - No competitor brand names or logos on screen.
  - Firewall: no vendor, cost, factory or location in anything public.
- **Tag the maker and the subject** (paper mill, designer, client) on socials and link them from the page (`override-2026-10-22-tag-the-maker-ego-bait.md`, `override-2026-10-17-tag-the-subject.md`).
- **Never delete published or scheduled posts on our own.** If one must change (Facebook won't edit scheduled posts), ask Austin first.
- **Graphic violence.** Hosted models (Kling, Seedance, Veo, GPT Image) refuse gore; don't try to trick them.
  - Shoot the action clean and add blood in post, using licensed practical blood elements composited and tracked.
  - For gore inserts, the fallback is open-weight models on a rented GPU.
  - Warn Austin that platforms may age-restrict or limit reach.
- Vertical (9:16) gets its own framing pass. Never crop blindly.

## 1. Treatment, research, script
- **Match the energy to the subject's world.** Sports and arena clients get hype: stomp-clap/arena anthem music, announcer-style VO, cuts on the beat, action keyframes (things flying, slamming, spinning). Static product-on-a-table stills with moody beds read generic (Austin on NBPA v1).
- **One organizing idea.** Research the subject, paper and reference look before any generation, and write the facts into the status doc.
- **Case-study and homage films** (16:9 v1, about 35–50 s):
  - hook in the first 2 s;
  - supers plan (kicker, headline, spec);
  - end card with the real wordmark: `/tmp/vid/edit/wm_end_16x9.mp4` and `wm_end_9x16.mp4`, recreated from favicon.svg if the container was reset.
- **Chapter or series spots** (house style "A"):
  - four shots of about 5 s, plus title and end card, 20–26 s;
  - VO first (45–60 words with pauses), then time the shots to the words;
  - pink chapter card: "CHAPTER N" letterspaced in coral above an italic title in ink, Fraunces;
  - deadpan narrator;
  - end card with the real logo on cream #F0EBE0.
- **Brand voice:** plain, warm and specific (peppermint-brand-voice). Cannabis-adjacent pieces: no health claims, never show smoking.

## 2. Stills first (keyframes)
- Every shot starts as an approved still; motion models only animate approved stills.
- **Default model:** Higgsfield `nano_banana_pro`, 16:9, 2k, about 2 credits. Higgsfield's job log may report `nano_banana_2`; that's normal. Soul / Soul Cinema are worth testing for photoreal beauty stills.
- **Card flats:** design them in PIL first and pass them as `image_references` so the type stays exact.
  - Fonts that work: @fontsource Cormorant, Cinzel and Bebas Neue via cdn.jsdelivr; convert woff2 to ttf with fontTools.
  - GitHub raw is blocked by the proxy.
- **Prompt pattern:**
  - organizing idea
  - framing and lens
  - set and props
  - wardrobe
  - palette lock
  - film stock
  - forbidden list (no stray text, watermarks, date stamps, logos, gradients or glow)
- **Continuity:** pass prior job IDs as references and say "same room and camera angle as the reference".
- **Edits:** "Edit this image: remove X, keep everything else exactly the same."
- **References from Austin:** one clear exemplar per role beats a collage. Give each reference one job.
- **QA every batch on a contact sheet.** Common misses:
  - invented text, watermarks or date stamps;
  - the wrong number of people;
  - gloves;
  - oversized cards.

## 3. Motion
- **Kling 4.0** (`kling4_0`, image-to-video, 5 s, 1080p, about 5 credits) is the default.
  - Best at title and text motion graphics. Ask for the exact spelling, e.g. "perfectly spelled: A CUT ABOVE".
  - It runs only about 2–3 jobs at once (429 rate_limit_reached), so queue small batches and poll.
- **Seedance 2.5** (`seedance_2_5`, `mode: omni_reference`, start_image, 1080p, `generate_audio: false`) is for mechanics and complex camera moves.
  - It costs more (check `get_cost`) and is stricter on content.
  - Austin's verdict: spend it only where a shot sells the spot.
- **Kling 3.0** (`kling3_0`, pro, sound passed as the string "off") is the cheap fallback. Start and end images work well for transitions.
- Always pass `declined_preset_id: 24bae836-2c4a-48e0-89b6-49fcc0b21612`, or a batch can get hijacked by the "IN THE DARK" preset.
- **Prompt like a director:** camera move, what moves, what must NOT move, and "text stays perfectly sharp and unchanged".
- **QA each clip** with five frames. Clips often drift late (a black card turns white, extra people appear), so trim to the good part.
- Kling invents lettering on blank cards: cover it with the tracked patch (§6).
- **Uploading local files:** `media_upload`, then curl PUT the returned `upload_url` with `Content-Type` and `If-None-Match: *`, then `media_confirm`. The `/tmp/rr/hput.py` helper only reads the parent chat's transcript.

## 4. Voice and music
- **Voice:** ElevenLabs `eleven_v3` with direction tags ([deadpan, dry, unhurried], [pause]); make two takes and pick one.
  - Lorcan `kQRP4cTJWFNHTrboLTx7` (series narrator)
  - OTIS `qE598pWTKNVcF4JNLrNs` (whimsical)
  - Wyatt `YXpFCvM1S3JbWEJhoskW` (cowboy)
  - Austin's clone "Austin Mellow" is for founder pieces only.
  - Get word timestamps locally (faster-whisper small, int8; pass numpy audio via soundfile because the PyAV version clashes).
  - **Never cut VO phrases on Whisper word-end times.** They clip trailing consonants (NBPA v1: "reorders" became "reorder"). Cut at the next silence (find the energy dip below -45 dB after the word) and add at least 120 ms of tail before the fade. Listen-check plural endings in the final mix.
- **Music:** `eleven_music_v2_5`, three takes at about 900 credits each.
  - Describe the structure with timestamps (e.g. "18–19 s everything stops") and cut the film to the hits.
  - Say "original melody, do not imitate any existing theme". Never name artists or upload other artists' songs.
  - The node may report Instrumental False, so always whisper-check for vocals and mis-hearable words.
  - Replace a bad lyric with matching beat from the same bar position (RiFF RAFF "three-ply thick" fix). Never cut mid-phrase.
  - Download from the content URLs in `creative_get_flow_run_status`; they expire after 2 h.

## 5. Edit, grade, mix, QA (ffmpeg + PIL)
- One edit script per round (`<slug>edit.py`) with a `seg()` helper: trim, retime, scale-crop, grade, then the supers overlay with fades. Keep the script in the round folder and in the project.
- **Format and grade:**
  - 1920×1080 at 24 fps.
  - Grade per lens. Grade A is `curves 0/0.06 0.5/0.52 1/0.96, saturation 0.92, fine grain`.
  - Halation via `format=gbrp`; a blend in YUV goes magenta.
- **Supers:** PIL RGBA PNGs with a soft shadow, never covering the product.
- **Mix:**
  - VO at −16 LUFS;
  - music sidechain-ducked under the VO;
  - pre-pad the VO before the sidechain;
  - master at −14 LUFS, true peak −1.5, limiter 0.84.
- **Delivery:**
  - master at about 8 Mbps;
  - web copy at 4–5 Mbps for storage and the Mac (device commits are capped at 30 MB per file);
  - chat via SendUserFile.
- **QA before sending:**
  - a contact sheet of every shot;
  - a transcript of the mix;
  - LUFS and true peak;
  - card text and logo checked on the first and last frames.

## 6. Exact logos and card art in AI footage
1. Remove the AI mark or art from the keyframe (nano_banana edit or OpenCV inpaint) and upload the blank plate.
2. Animate the plate, preferably with a locked-off camera.
3. Track the surface and warp the overlay onto every frame.
   - `track_overlay.py`: LK optical flow, RANSAC partial-affine.
   - `peppermint-team-brain: docs/case-studies/gmund-hemp-filter/track_card.py`: full homography with LAB colour match, shading and grain, for real card scans on a table.
4. Add camera pushes digitally afterwards (zoompan) so the art can't drift.
5. For complex physical actions (tears, rolls), animate procedurally in the card plane with a clean plate (`tear_anim.py`).

Assets:
- `gilt_logo.png` and `cardface_overlay.png`.
- Rose-gold, gold and coral treatments come from `printpeppermint.com/favicon.svg` and `pp-logo-2025-dark`.

## 7. After Austin approves
1. **Case study page and 9:16 go together, never socials first.**
   - **9:16:** hook-first. Image panel 1080×880 at y=560 over a blurred fill of the same shot, supers above, a footer, then the 9:16 end card. Patterns: `rr916.py`, `gm916.py`, `dbl916.py`.
   - **Page media:** upload to Higgsfield, then send a STORAGE-ONLY Lovable job (project `29d6005c-819c-4a6e-8805-422ccd239572`) to `ai-visualizer/portfolio/case-studies/<slug>/`. Verify the SHA-256 yourself.
   - **Page row:** insert into `case_studies` via `query_database`, splitting big SQL.
     - Video and poster must be on our storage, or the page 404s (`isOwnAssetUrl`).
     - `technique_ids` must be FINISH_TAGS slugs.
     - Publish, then curl the page for a 200 and the schema.
2. **Socials:** pick a free slot by checking `publish_queue`.
   - **IG, Pinterest and YouTube:** rows for the social poster.
   - **TikTok:** through Buffer. `create_post` with customScheduled and the `isAiGenerated` toggle; Buffer allows 10 scheduled posts. Edits must resend the assets.
   - **Facebook:** native scheduled video via Composio `FACEBOOK_CREATE_VIDEO_POST` (published=false + scheduled_publish_time).
   - **YouTube:** Composio's shared Google app keeps hitting the daily upload quota.
     - Shorts go through Buffer once the channel is connected there.
     - 16:9 films need a manual upload in YouTube Studio (copy ready in `social-copy.md`) until we have our own approved Google app.
3. **Lovable sends:** log every one in `peppermint-team-brain: docs/command-center/lovable-send-log-YYYY-MM-DD.md`. Re-read the log, append, write the whole file back, and never drop rows.
4. **Close the chat:** update the round's `00-status.md` (shipped, pending, next, job IDs, spend) and post an inbox note for the board. Write Austin's verdicts there in the same session.

## 8. Budget reference (Oct 2026)
- Nano Banana Pro still: about 2 credits.
- Kling 4.0, 5 s at 1080p: about 5 credits.
- Kling 3.0 pro: about 7.5 credits.
- Seedance 2.5: higher; check with `get_cost`.
- ElevenLabs: music about 900 credits per take (about $0.15); VO about 700 credits per spot.
- A full v1 has run about 300–400 Higgsfield credits plus music. State the spend in every reply that delivers a cut.
- **Daily-volume mode**: template the series bible and vary only script and stills. Move repetitive assembly to a Creatomate template once a look is locked.