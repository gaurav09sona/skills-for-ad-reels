---
name: ai-ad-video
description: "Plans, prompts and generates AI marketing videos and images on any connected generator (Higgsfield by default; also fal.ai, Kling, ElevenLabs or others listed in PROVIDERS.md). Covers Seedance 2.0/2.5, Kling, Veo 3.1, Grok Video, Nano Banana and ChatGPT Image: UGC selfie ads, product hero, premium reveal, lookbook, feature walkthrough, influencer recreation, product showcase, character sheets, Pixar-style and claymation ads, captions, and cloning an existing ad. Use when the user wants an AI video ad, UGC ad, product video, AI influencer, b-roll, or names Seedance, Kling, Veo, Sora, Nano Banana, Higgsfield."
---

# AI ad video (any provider)

This skill holds the creative process. **How** a request reaches a generator lives in [PROVIDERS.md](../../PROVIDERS.md): read it once per session and use the provider it names (Higgsfield unless the user says otherwise).

## Read order

1. Repo root **`MASTER_CONTEXT.md`** when present (brand voice, decisions, quirks). Template: [prompting/brand-voice-starter.md](prompting/brand-voice-starter.md).
2. **[PROVIDERS.md](../../PROVIDERS.md)**: model ids, upload, generate, wait, cost.
3. **[prompting/guide.md](prompting/guide.md)**, then the right **`prompting/prompt-library/`** file for the model (table below).

## Decision tree: which flow?

| User goal | Model and inputs (see PROVIDERS.md for ids) | Prompt library |
|-----------|------------|----------------|
| **UGC video**: selfie-style product review / testimonial | Seedance 2.0 | [seedance-2.md](prompting/prompt-library/seedance-2.md) + [seedance-2-ugc.md](prompting/prompt-library/seedance-2-ugc.md) (9-layer UGC formula) |
| **Premium product reveal**: dark void, no person, text narrative | Seedance 2.0 | [seedance-2.md](prompting/prompt-library/seedance-2.md) + [seedance-2-premium-reveal.md](prompting/prompt-library/seedance-2-premium-reveal.md) |
| **Product hero**: elemental effects, no person, splash/mist | Seedance 2.0 | [seedance-2.md](prompting/prompt-library/seedance-2.md) + [seedance-2-product-hero.md](prompting/prompt-library/seedance-2-product-hero.md) |
| **Studio lookbook**: polished, voiceover, multi-look | Seedance 2.0 | [seedance-2.md](prompting/prompt-library/seedance-2.md) + [seedance-2-studio-lookbook.md](prompting/prompt-library/seedance-2-studio-lookbook.md) |
| **Feature walkthrough**: fast-paced feature demo | Seedance 2.0 | [seedance-2.md](prompting/prompt-library/seedance-2.md) + [seedance-2-feature-walkthrough.md](prompting/prompt-library/seedance-2-feature-walkthrough.md) |
| **Reverse-engineer a video style** into a reusable template | Follow the analyze-video skill | [prompting/analyze-video/SKILL.md](prompting/analyze-video/SKILL.md) |
| **Clone an existing video ad** for a different product | Follow the clone-ad skill | [prompting/clone-ad/SKILL.md](prompting/clone-ad/SKILL.md) |
| **Longer single clip** (16–30 s) | Seedance 2.5 | Seedance guides above |
| **Photoreal talking person**, short | Veo 3.1 (4/6/8 s) | [veo-3-1.md](prompting/prompt-library/veo-3-1.md) |
| **"Sora 2"** request | Not on Higgsfield: use Veo 3.1 or Seedance 2.5 and say so | [sora-2.md](prompting/prompt-library/sora-2.md) (prompt craft still applies) |
| **Kling** video / **b-roll** / silent scene | Kling 3.0 (or 4.0 with references) | [kling-3.md](prompting/prompt-library/kling-3.md) |
| **Grok Video** | Grok Video | PROVIDERS.md for inputs |
| **Still image** (standalone or as a start frame) | Nano Banana 2 by default; Nano Banana Pro on request | [nano-banana.md](prompting/prompt-library/nano-banana.md) |
| **Recreate an influencer** from a reference photo | **Two-step:** (1) still image with the photo as `reference_images`, get approval; (2) approved still as `start_frame` → Veo 3.1 or Seedance 2.0. **Never skip the approval step.** | [influencer-recreation.md](prompting/prompt-library/influencer-recreation.md) |
| **Product showcase**: AI person holds/uses a product and talks about it | **Two-step:** (1) still with the product photo as `reference_images`; (2) user approves; (3) still as `start_frame` → video | [product-showcase.md](prompting/prompt-library/product-showcase.md) |
| **UGC / selfie-style** on any model | any video model | [ugc-selfie-style.md](prompting/prompt-library/ugc-selfie-style.md). For Seedance use [seedance-2-ugc.md](prompting/prompt-library/seedance-2-ugc.md) instead. |
| **New AI influencer** from text (character sheet, photoreal) | **Two-pass:** (1) hero portrait (Nano Banana 2/Pro, or Soul 2), get approval; (2) 9 angles with the hero as `reference_images`. Save to `references/influencers/`. | [character-sheet.md](prompting/prompt-library/character-sheet.md) |
| **New AI influencer** (stylized / editorial, ChatGPT Image) | Same two-pass flow on ChatGPT Image. If the model caps references at 5, angles 6+ use hero + 4 most recent angles. | [character-sheet-gpt-image-2.md](prompting/prompt-library/character-sheet-gpt-image-2.md) |
| **UGC product selfie** still: influencer holding a product | Character hero + product photo + style refs as `reference_images` | [ugc-product-selfie.md](prompting/prompt-library/ugc-product-selfie.md) |
| **Pixar-style 3D animated ad** | **Multi-step:** (1) lock cast sheet; (2) ChatGPT Image storyboard stills; (3) Seedance 2.0 image-to-video per beat with each still as `start_frame`; (4) ffmpeg stitch + captions | [pixar-style-ad guide](../../shared/skills/pixar-style-ad/prompting/guide.md) → [storyboard](../../shared/skills/pixar-style-ad/prompting/storyboard-gpt-image-2.md) + [animate](../../shared/skills/pixar-style-ad/prompting/animate-seedance-2.md) |
| **Claymation / Aardman-style ad**, narrator-driven 8 beats, 60–115 s | **Multi-step:** (1) cast sheet + narrator voice; (2) ChatGPT Image storyboard stills (Nano Banana Pro for close-ups if clay texture flattens); (3) Seedance 2.0 per beat; (4) ffmpeg stitch (optional `fps=12,fps=24` stop-motion judder) + captions | [claymation-ad guide](../../shared/skills/claymation-ad/prompting/guide.md) → [storyboard](../../shared/skills/claymation-ad/prompting/storyboard-gpt-image-2.md) + [animate](../../shared/skills/claymation-ad/prompting/animate-seedance-2.md) |
| **Add captions to a finished video** | Local only, no generation call. Hyperframes transcribe → captions-only HTML on `#ff00ff` → render → ffmpeg chromakey overlay. **Never put `<video>`/`<audio>` in the captions HTML.** | [caption-video guide](../../shared/skills/caption-video/prompting/guide.md) |
| **Talking avatar from a recorded voice** | Generate the video (Seedance 2.0 / Veo 3.1), then lip-sync it to the audio (`sync_so` on Higgsfield) | [prompting/guide.md](prompting/guide.md) |
| **Make my product/character move like this video** | Motion transfer (`hf_mult_motion_control` on Higgsfield) | PROVIDERS.md |

Prefer the **shortest** path: if the user needs one clip from one model, don't build a multi-step pipeline.

## Creative layer

- **MANDATORY:** Before composing any prompt, **read the relevant `prompting/prompt-library/*.md` file** for the chosen model/workflow. Every prompt must follow that file's formula.
- Build **one** clear prompt paragraph; avoid keyword soup.
- Align with the official vendor guides linked in each prompt-library file (summarize checks; don't paste vendor docs into chat).
- Merge slot values from the user and from **`MASTER_CONTEXT.md`**; the user wins on conflicts.
- Some prompt-library files still show example request bodies from the original API. Treat them as examples of **which inputs to send**, and translate field names with [PROVIDERS.md](../../PROVIDERS.md) ("Mapping from the original Arcads flows").

## Session setup

At the start of a session that will generate assets:

1. Create `outputs/<YYYY-MM-DD>-<short-name>/` for results.
2. Optional: one provider-side project for the session (Higgsfield: `create_project`, then pass its folder id on every call). See PROVIDERS.md.
3. Check `references/` for usable inputs: `references/influencers/` (people), `references/products/` (products), `references/aesthetics/` (style/mood).

## Cost estimate (MANDATORY: show before generating)

Before firing **any** generation, present the total cost and **wait for the user to confirm**.

1. Use the provider's quote tool when it has one (Higgsfield: `estimate_video_cost` / `estimate_image_cost` / `estimate_audio_cost`). Quote each distinct request; multiply by variants.
2. Without a quote tool: use matching past entries in `logs/generations.jsonl`, then a rate table in `MASTER_CONTEXT.md`, then ask the user and save the answer to `MASTER_CONTEXT.md`.

Never invent numbers. Cite the source of each line.

```
Estimated cost:
  Seedance 2.0 (12s, 720p, 9:16, audio) × 2 = 2 × <quote>   (Higgsfield quote)
  Nano Banana 2 start frame              × 1 = <quote>       (Higgsfield quote)
  ─────────────────────────────
  Total: <sum> credits
Proceed? (yes/no)
```

**Exception: QA-fix retries on still images.** After the user confirms a batch, automatic regeneration to fix visible defects (see [Generated image QA](#generated-image-qa-mandatory)) needs no new confirmation. Each retry is still billed: include it in the session summary.

## Variations

Before generating, ask how many variations the user wants (default 1). Same request several times → the provider's variant count (Higgsfield `count: 2–4`). Different requests in one go → the batch tool. Present results as a numbered list for comparison.

## Image model choice

For a Nano Banana still, ask once per workflow: *"Use Nano Banana 2 (default) or Nano Banana Pro?"* No preference → Nano Banana 2. Include the choice in the cost estimate.

## Script and dialogue

For any video with a person speaking, **ask the user for the script** (the exact words). This is separate from the visual prompt.

### MANDATORY: dialogue confirmation gate

Before generating **any** video with spoken dialogue:

1. **Extract the dialogue lines** from the drafted prompt into their own block, separate from the visual description.
2. **Number them** with beat labels (hook / show / demo / verdict) and mark silent beats as `(silent beat — no dialogue)`.
3. **Time them** at a natural pace against the target duration; give the spoken word count and whether it fits.
4. **Ask for dialogue approval** explicitly ("Approve this dialogue? (yes / edit / rewrite)"). Earlier approvals (tone, template, cost) do not count.
5. Only after `yes` move on to the cost estimate and generation. On "edit", revise and show the block again.

```
📝 Dialogue script (please confirm before I generate)

  1. [HOOK]   "Bro. BRO. Look what just showed up."
  2. [SHOW]   "The PAID SOCIAL stripe? Insane. Like, who greenlit this?"
  3. [DEMO]   (silent beat — thumb brushing the suede, small nod)
  4. [VERDICT] "I'm literally wearing these to the gym tomorrow. You guys have to see these in person."

Total spoken words: ~28  |  Target duration: 15s  |  Fits at natural pace: ✅

Approve this dialogue? (yes / edit / rewrite)
```

The gate applies to every model that speaks (Seedance, Veo, Kling with audio, Grok Video). Skip it for silent flows (b-roll, product hero, premium reveal without voiceover, still images).

### Model notes

- Seedance, Veo and other speaking models take dialogue **inside the prompt**: `Dialogue: "..."` or `She speaks: "..."`.
- **Seedance 2.0:** always ask whether to generate audio (`audio` on/off) and whether the user has `reference_audios` (music or a voice clip). Reference audio needs at least one image or video reference on Higgsfield.
- **B-roll:** no speech. If the user wants speech, move to Seedance, Veo or a voiceover track.
- **Still images:** no speech; speech comes in the video step.

## Script length → video duration (auto-select)

Pace: **~2.5 words per second** (~150 WPM). Round **up** to leave breathing room. Check the model's live duration range in PROVIDERS.md.

### Seedance 2.0: 4–15 s (any whole second)

| Script length | Duration |
|---------------|----------|
| 1–8 words | 4–5 s |
| 9–15 words | 6–8 s |
| 16–25 words | 9–12 s |
| 26–35 words | 13–15 s |
| **36+ words** | Split into clips, or use Seedance 2.5 (up to 30 s ≈ 70 words) |

No-dialogue styles (product hero, premium reveal): default **15 s**.

### Veo 3.1: 4, 6 or 8 s

Up to ~20 words fits 8 s. Longer: split, or move to Seedance.

### Kling 3.0 / b-roll: 3–15 s

Usually wordless. If timed to a script: ~2.5 words/s; past ~35 words, move to a speaking model.

**Resolution:** default `720p`; `480p` (or a fast/mini model) for cheap tests; `1080p` for finals on request.
**Aspect ratio:** `9:16` for UGC/social (default), `16:9` landscape. Check the model's list before using `1:1` or `4:5`.

## Splitting long scripts

If the script is longer than the chosen model allows:

1. Tell the user, with the word/duration math.
2. Offer: **split** at sentence boundaries into clips that each fit, or **switch** to a longer model (Seedance 2.5, up to 30 s).
3. When splitting, generate each segment separately (with N variations each if asked).
4. Offer to **stitch**: download the segments, then `ffmpeg -f concat -safe 0 -i list.txt -c copy output.mp4` (re-encode if codecs differ). Give the stitched file and the segments.

## Start frame vs reference images: pick one

| Mode | Input | When |
|------|-------|------|
| **Start frame** | `start_frame` | The video should **start from this exact picture**: influencer recreation, character consistency, "make this image come alive". |
| **Reference images** | `reference_images` | Images that set **style, mood or product look** without appearing as the first frame. |

**Default:** a single photo of a person → `start_frame`, unless the user says it's a style reference. Veo 3.1 takes only a start frame. Seedance accepts both, but keep one clear job per image.

## Image handling: upscale small inputs

Before uploading any reference or start frame:

1. If the longest side is under **1024 px**, upscale with Lanczos so the longest side is **1080 px** (keep the aspect ratio).
2. Convert to RGB JPEG (quality 90–95) to strip alpha and keep the file small.

Many providers reject or degrade tiny inputs; this avoids it.

## Generated image QA (mandatory)

After every **still image** finishes, **look at it** (open the file or URL with your image-reading ability).

**Look for:** extra or missing hands or fingers; wrong limb count; distorted, duplicated or merged faces; melted or fused objects; impossible anatomy; stray limbs; texture or edge artifacts; garbled text where text was requested.

**If something is wrong:** don't hand over the bad frame. **Regenerate with a revised prompt** that names the fix ("exactly two hands, five fingers each", "single face, no duplicate features"). Don't resend the identical request.

**Retry cap:** up to **2 retries per requested image** (3 attempts total). If defects remain, stop, tell the user what's still wrong, show the best attempt (or all), and ask how to proceed.

**Video (optional):** before spending on downstream video, spot-check extracted frames for the same defects.

Checklist details: [prompting/prompt-library/nano-banana.md](prompting/prompt-library/nano-banana.md).

## Execution checklist (agent)

1. **Session setup:** output folder (+ optional provider project). Read PROVIDERS.md.
2. **Script/dialogue:** for speaking videos, get the exact words, count them, pick the duration, offer to split if too long. Then run the **dialogue confirmation gate**.
3. **Image model:** Nano Banana 2 vs Pro (if a still is involved).
4. **Variations:** ask how many (default 1).
5. **References:** check `references/`; offer relevant files; upscale small images; decide start frame vs reference images.
6. **Prompt:** compose from the prompt-library file for the model.
7. **Cost:** quote every request (PROVIDERS.md step 5), show the total, **wait for yes**.
8. **Upload** references, **generate**, **wait** (PROVIDERS.md steps 1–3). Run independent requests in parallel or as one batch.
9. **Log** each generation to `logs/generations.jsonl` (schema in PROVIDERS.md). No keys, no full prompts.
10. **Image QA** on every still; regenerate up to 2 times per image.
11. **Download** results to the session output folder and **open the folder** for the user (Windows `explorer "<dir>"`, macOS `open "<dir>"`, Linux `xdg-open "<dir>"`).
12. **Present:** numbered list of results with file paths/URLs. For stills meant as start frames, **wait for approval** before generating the video.
13. **Stitch** split segments on request; give both the stitched file and the parts.

## Errors (user-facing)

- **Auth / not connected:** the provider connector or key is missing; ask the user to connect it (PROVIDERS.md names what's needed).
- **Validation (bad duration, ratio, too many references):** check the model's live limits with the provider's model lookup and fix the request.
- **Moderation / blocked:** tighten the prompt, remove disallowed content, avoid real public figures and trademarked characters.
- **Out of credits / plan limit:** stop and tell the user; on Higgsfield call `show_plans_and_credits`.
- **Timeout:** the job may still be running. Look it up before resubmitting.

## Supporting files

- [PROVIDERS.md](../../PROVIDERS.md): provider map, model ids, upload/generate/wait/cost, logging.
- [prompting/guide.md](prompting/guide.md): marketing brief → generation plan.
- **Seedance:** [seedance-2.md](prompting/prompt-library/seedance-2.md) (main guide), [UGC](prompting/prompt-library/seedance-2-ugc.md), [premium reveal](prompting/prompt-library/seedance-2-premium-reveal.md), [product hero](prompting/prompt-library/seedance-2-product-hero.md), [studio lookbook](prompting/prompt-library/seedance-2-studio-lookbook.md), [feature walkthrough](prompting/prompt-library/seedance-2-feature-walkthrough.md), [analyze-video](prompting/analyze-video/SKILL.md), [clone-ad](prompting/clone-ad/SKILL.md).
- **Other models:** [influencer recreation](prompting/prompt-library/influencer-recreation.md), [UGC selfie style](prompting/prompt-library/ugc-selfie-style.md), [product showcase](prompting/prompt-library/product-showcase.md), [Nano Banana](prompting/prompt-library/nano-banana.md), [character sheet](prompting/prompt-library/character-sheet.md), [character sheet (ChatGPT Image)](prompting/prompt-library/character-sheet-gpt-image-2.md), [UGC product selfie](prompting/prompt-library/ugc-product-selfie.md), [Veo 3.1](prompting/prompt-library/veo-3-1.md), [Kling](prompting/prompt-library/kling-3.md), [Sora 2](prompting/prompt-library/sora-2.md).
- [prompting/brand-voice-starter.md](prompting/brand-voice-starter.md): template for `MASTER_CONTEXT.md`.
