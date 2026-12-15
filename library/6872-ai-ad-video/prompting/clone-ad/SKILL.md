---
name: clone-ad
description: >
  Clone an existing video ad for a different product or offer. Analyzes the source
  video's style, pacing, camera work, dialogue, and tone, then adapts and generates
  a new Seedance 2.0 video customized for the user's product. End-to-end workflow:
  input video → analysis → adapted prompt → generation → delivery. Use when someone
  says "clone this ad", "make this ad but for my product", "recreate this video for
  my brand", or provides a video ad and a product image asking for a similar video.
---

# Clone ad — Seedance 2.0

Clone an existing video ad for a different product or offer. The agent analyzes the
source video frame-by-frame, transcribes dialogue, extracts the visual style and
beat structure, then generates a new Seedance 2.0 video adapted for the user's product.

**How this differs from analyze-video:**
- **analyze-video** → output is a **reusable markdown template** saved to `prompt-library/`
- **clone-ad** → output is a **generated Seedance 2.0 video** delivered to the user

## Prerequisites

Before starting, verify:

```bash
which ffmpeg || echo "MISSING — run: brew install ffmpeg"
python3 -c "import whisper; print('whisper OK')" 2>/dev/null || echo "MISSING — run: pip3 install openai-whisper"
```

Both `extract-frames.sh` and whisper depend on ffmpeg. If missing, install via `brew install ffmpeg` before proceeding.

## Workflow

### Step 0: Gather inputs

Collect from the user:

| Input | Required | Notes |
|-------|----------|-------|
| **Source video** | yes | The video ad to clone. File path to `.mp4`, `.mov`, `.webm` |
| **Product image** | recommended | Reference photo of the user's product. Becomes `reference_images` (or `start_frame`) / `@(img1)` in the prompt. Without this, Seedance invents its own product design. |
| **Product/offer description** | if no image | Text description of the product, its features, target audience, and key selling points. Used to rewrite dialogue and product references. |
| **Brand voice** | optional | Check `MASTER_CONTEXT.md` for brand blocks. If empty, ask the user for tone/audience preferences. |

If the user only provides a video and says "clone this for my product," ask them for
at least a product image or a text description before proceeding.

### Step 1: Extract frames and audio

Reuse the analyze-video extraction script — do NOT duplicate it.

```bash
bash "skills/ai-ad-video/prompting/analyze-video/scripts/extract-frames.sh" \
  "<source_video_path>" "/tmp/clone-ad-analysis" <num_frames>
```

**Frame count by duration:**

| Source duration | Frames |
|-----------------|--------|
| Under 10s | 8 |
| 10–20s | 12 |
| 20–30s | 16 |
| Over 30s | 20 |

**Outputs:**
- `frame_001.jpg` through `frame_NNN.jpg`
- `audio.wav` (16 kHz mono, whisper-ready)
- `metadata.txt` (duration, resolution, fps, frame count)

Read `metadata.txt` to get the source video duration — you'll need it for step 6.

### Step 2: Transcribe audio

Use whisper to get the exact dialogue. This is critical — the dialogue pattern is what
gets adapted for the user's product.

```python
import whisper
model = whisper.load_model("base")
result = model.transcribe("/tmp/clone-ad-analysis/audio.wav")
```

Record:
- Full transcript text
- Per-segment timestamps and text (`result["segments"]`)
- Total word count
- Language detected

If the video is **silent** (no speech detected), note that and skip the dialogue
adaptation in step 7. The clone will be a visual-style clone only.

### Step 3: Compressed analysis

Read **ALL** extracted frames visually. For each frame, note:

**Structure and pacing:**
- How many distinct beats/shots are there?
- What's the narrative arc? (hook → demo → verdict? reveal → detail → CTA?)
- How long does each beat last? (map to segment timestamps)

**Camera and framing:**
- POV style: selfie/handheld, tripod, propped phone, over-the-shoulder?
- Framing per beat: wide, medium, close-up, macro?
- Camera movement: static, pan, dolly, handheld shake?
- Signature framing moves (e.g., "leans into camera," "tilts product toward lens")

**Edit style:**
- Transition type: jump cuts, dissolves, match cuts?
- Visual rhythm: fast cuts vs held shots?
- Any recurring motif (e.g., "every other beat is an extreme close-up")?

**Dialogue and script structure:**
- Hook format: question, statement, exclamation, reaction?
- Speech pattern: casual/formal, filler words, trailing thoughts, mid-sentence cuts?
- How many spoken lines? How many silent beats?
- CTA style: direct ("link in bio"), soft ("you need to try this"), none?

**Tone and energy:**
- Emotion words that describe the speaker/mood
- Energy arc: starts calm → builds excitement? Flat? Burst then settle?
- Speaker's relationship to viewer: friend, expert, skeptic, fan?

**Lighting and technical quality:**
- Light source: natural/artificial, direction, quality
- Camera quality: phone/DSLR/cinema, intentional flaws?
- Audio quality: phone mic, studio, car, outdoor?

**Product references:**
- How is the product physically shown? (held up, worn, applied, on a surface)
- What specific claims or features are called out?
- Brand mentions, labels visible, text overlays?

**What makes this ad distinctive (2–3 defining traits):**
- The unique combination of elements that makes this ad recognizable
- These are the traits that MUST transfer to the clone

Store this analysis internally — it does NOT get saved as a template file.

### Step 4: Present analysis summary

Show the user a structured breakdown before proceeding:

```
📋 Source video analysis

Duration: Xs | Beats: N | Dialogue: Y words | Style: [style name]

Beat map:
  [00:00–00:03]  HOOK — close-up, excited expression, "opening line"
  [00:03–00:07]  SHOW — tilts product to camera, "feature call-out"
  [00:07–00:10]  DEMO — (silent) applies/uses product, close-up on texture
  [00:10–00:15]  VERDICT — back to camera, "closing line + CTA"

Defining traits:
  1. [trait 1]
  2. [trait 2]
  3. [trait 3]

What transfers to your product:
  ✅ Beat structure, pacing, camera angles, edit style, tone, energy
  ✅ Dialogue pattern (adapted for your product)
  ✅ Lighting and technical quality cues

What gets swapped:
  🔄 Product references → your product
  🔄 Specific claims → your product's features
  🔄 Brand mentions → your brand (if provided)

Proceed with adaptation? (yes / adjust)
```

Wait for user confirmation before continuing.

### Step 5: Decide generation mode

Walk through this decision tree:

```
┌─ Source video ≤ 15s?
│   YES → Single-clip generation
│   NO  → Multi-clip split at natural beat boundaries
│         Each clip ≤ 15s (Seedance max)
│         Identify best split points from beat map
│         Use the CHAINED MULTI-CLIP PIPELINE below
│
├─ User provided a product IMAGE?
│   YES → Image-to-video mode (reference_images with @(img1) in prompt,
│         or start_frame if the first shot should match the photo exactly)
│         For multi-clip: use i2v for clip 1 ONLY, then chain v2v for clips 2+
│   NO  → Text-only mode (describe product in prompt text only)
│         OR v2v if:
│           - Source video has NO human faces
│           - AND user wants to preserve exact visual style
│           - (on some providers v2v with faces is rejected and still billed)
│
├─ Source video has person SPEAKING?
│   YES → audio on (confirm with user)
│         Dialogue confirmation gate REQUIRED (step 7)
│   NO  → audio off (or ask user preference)
│         Skip dialogue gate
│
└─ User wants voice clone from source audio?
    YES → Upload source audio as reference_audios
          (needs at least one image or video reference on Higgsfield)
    NO  → Seedance generates its own voice from text
```

### Chained multi-clip pipeline (confirmed 2026-04-10)

When the source ad is longer than 15s, use this i2v→v2v chaining pattern for visual continuity (or one Seedance 2.5 clip up to 30 s if that covers it):

```
Clip 1: i2v mode
  - reference_images: [product image]  ← establishes brand fidelity
  - audio on (if speech)
  - Generate → wait → download output

Clip 2: v2v mode
  - reference_videos: [clip 1 output]  ← inherits hands, surface, lighting, product
  - audio on (if speech)
  - Generate → wait → download output

Clip 3: v2v mode
  - reference_videos: [clip 2 output]  ← chain from MOST RECENT clip, not clip 1
  - Generate → wait → download output

...continue for clips 4+
```

On Higgsfield a finished clip's **job id** can be passed straight in as the next clip's `video_references` value, so there is nothing to re-upload. On providers that need a file, upload the downloaded clip right before using it.

Higgsfield also offers **Seedance 2.5 `video_extension`**, which continues a clip forward. Try it when chaining shows seams.

**Critical rules for chaining:**
1. **Always chain from the most recent clip.**
2. **Wait for each clip to finish** before using it as the next reference. Clips are sequential, not parallel.
3. **Clip 1 uses i2v** for brand fidelity (product image as reference). Later clips use **v2v** (previous clip as reference) for continuity.
4. After all clips finish, **stitch with ffmpeg**: `ffmpeg -f concat -safe 0 -i list.txt -c copy output.mp4` (absolute paths in the list file).

**Why chaining works:** Seedance v2v inherits the visual style, hands, surface, lighting and product appearance from the reference video. Chaining clip N → clip N+1 keeps each clip continuous with the one before. Clip 1's reference image sets the product identity; v2v carries it through.

**Cost:** v2v usually costs more per second than i2v. Quote each clip with the provider before starting (PROVIDERS.md step 5) and show the series total.

**Limits observed on the original Arcads backend (re-check on yours with the provider's model lookup):**
- Image and video references could not be combined in one call. Higgsfield's Seedance accepts both together, but keep one clear job per input.
- v2v with faces in the reference video was rejected (and billed). Hands-only clips passed. Prefer product-only, abstract or hands-only videos as v2v references until you've confirmed your provider allows faces.
- Only one reference video worked. Higgsfield lists up to 3 for Seedance 2.0.

Tell the user which mode you're using and why.

### Step 6: Adapt for user's product

This is the creative core. Using the analysis from step 3:

**Dialogue adaptation (if source has speech):**
- Keep the **same conversational pattern**: if the source uses a question hook, use a question hook. If it uses filler words ("like," "okay so"), keep filler words.
- Keep the **same number of spoken lines** and **same silent beat placement**
- Keep the **same energy arc** (excited → calm, or flat, or building)
- Replace **product-specific references** with the user's product name, features, and claims
- Match the **word count** of each line closely (±3 words per beat) to preserve pacing
- Read the adapted dialogue out loud at natural pace — it must fit the target duration

**Visual adaptation:**
- Keep the analyzed camera work, framing per beat, and edit style
- Replace the product description with the user's product (physical appearance, colors, materials, label details)
- Keep the setting, lighting, and atmosphere
- Keep the person description (or adapt if user specifies a different persona)
- Keep the technical flaw cues (phone quality, mic type, lighting imperfections)

**Prompt composition:**
- Read [seedance-2.md](../prompt-library/seedance-2.md) for platform rules before composing
- Read the closest matching style template (e.g., [seedance-2-ugc.md](../prompt-library/seedance-2-ugc.md) for UGC-style sources) for structural guidance
- Follow the **Subject + Action + Camera + Style + Constraints** order
- Stay within **100–260 words** (Seedance sweet spot)
- Include `@(img1)` token if user provided a product image
- Add consistency anchors: "The product from @(img1) must remain visually unchanged in every shot"
- Add pacing cues in the tone direction paragraph
- Use timestamps `[00:00]`, `[00:04]`, etc. for multi-beat sequences
- **No forbidden words:** cinematic, professional, stunning, 8k, studio, perfect

**Duration selection:**
- If source ≤ 15s: match source duration (or round to nearest second in 4–15 range)
- If source > 15s: split into clips, each ≤ 15s
- Use dialogue word count to validate (see main SKILL.md duration table: ~2.5 words/sec)

### Step 7: Dialogue confirmation gate

**MANDATORY** for any clone with spoken dialogue. Follow the exact format from the
main SKILL.md:

```
📝 Dialogue script (please confirm before I generate)

  1. [HOOK]    "adapted line matching original pattern"
  2. [SHOW]    "adapted feature call-out for user's product"
  3. [DEMO]    (silent beat — physical demonstration, no dialogue)
  4. [VERDICT] "adapted closing line / CTA"

Total spoken words: ~N  |  Target duration: Xs  |  Fits at natural pace: ✅/❌

Approve this dialogue? (yes / edit / rewrite)
```

**Rules:**
- This gate is **separate** from the credit cost confirmation — both must be satisfied
- Never assume approval from earlier confirmations (tone, analysis, credit cost)
- If user says "edit" or proposes changes, revise and re-present until approved
- Skip ONLY if the source video is entirely silent (no speech detected in step 2)

### Step 8: Audio decision

Ask the user:

1. **Enable audio output?** (audio on / off)
   - Default to `true` if source video has speech
   - Default to `false` if source video is silent
2. **Supply reference audio for voice cloning?**
   - Offer to extract the source video's audio and use it as `reference_audios`
   - Or user can provide their own voice clip
   - Upload it with the other references in Step 10
### Step 9: Cost estimate

Follow the main SKILL.md's mandatory cost flow:

1. Quote each clip with the provider (Higgsfield `estimate_video_cost`, same params as the real call)
2. No quote tool: matching entries in `logs/generations.jsonl`, then the `MASTER_CONTEXT.md` rate table
3. For multi-clip: show per-clip and total
4. Present with the source of each number:

```
Estimated cost:
  Seedance 2.0 (15s i2v, 720p) × 1 clip × 1 variation = <quote>   (Higgsfield quote)
  ─────────────────────────────────────
  Total: <sum> credits
  Proceed? (yes/no)
```

**Do NOT generate until the user confirms.**

### Step 10: Session setup and upload

1. Output folder `outputs/<date>-clone-ad/` (+ optional provider project, see main SKILL.md)
2. Upload references (PROVIDERS.md step 1):
   - Product image → upscale first if longest side < 1024 px
   - Source video (if v2v mode)
   - Reference audio (if voice clone)
3. Keep the returned media ids for the generation call

### Step 11: Generate

1. Build the request (field names translated per PROVIDERS.md):
   - `model`: Seedance 2.0 (Seedance 2.5 if one clip must run 16–30 s)
   - `prompt` (from step 6)
   - `aspect_ratio`: match the source video (`9:16` or `16:9`)
   - `duration`: from step 6
   - `resolution`: `720p` (default)
   - `audio`: from step 8
   - `reference_images`: product image (if i2v mode)
   - `reference_videos`: source video or previous clip (if v2v mode)
   - `reference_audios`: voice clip (if voice clone)

2. Ask generation count (how many variations? default 1)

3. **Single-clip:** generate N variations in one call (Higgsfield `count`) or in parallel.
   **Multi-clip (chained):** generate clips **sequentially** per the chaining pipeline in step 5.
   Each clip depends on the previous clip's output — do not fire in parallel.

4. **Log** each generation to `logs/generations.jsonl` (schema in PROVIDERS.md, add `"notes": "clone-ad: ..."`).

5. **Wait** for each job (PROVIDERS.md step 3)
   - Single-clip: wait on all variations together
   - Multi-clip: wait for each clip before starting the next
   - Update the log line with final status, cost and output path

### Step 12: Present results

1. **Save all videos** to the session output folder
2. **Open the output folder** for the user (Windows `explorer`, macOS `open`, Linux `xdg-open`)
3. Present file paths / watch URLs
4. For multiple variations: numbered list for comparison
5. For multi-clip:
   - Present each clip separately
   - Stitch with ffmpeg using **absolute paths**:
     ```bash
     printf "file '%s'\n" "$(pwd)/clip1.mp4" "$(pwd)/clip2.mp4" "$(pwd)/clip3.mp4" > /tmp/stitch-list.txt
     ffmpeg -y -f concat -safe 0 -i /tmp/stitch-list.txt -c copy stitched-output.mp4
     ```
   - Provide both stitched file and individual clips
6. Show the total cost across all clips and variations

## Seedance 2.0 constraints (quick reference)

Check the live limits with the provider's model lookup (PROVIDERS.md). These are the ones most
likely to bite during clone-ad:

| Constraint | Impact |
|-----------|--------|
| v2v with human faces in reference video | Rejected on the original Arcads backend, credits still charged. Confirm on your provider before relying on it. |
| Content check may bill before checking | Don't retry a rejected request unchanged |
| Prompt length | 100–260 words (Seedance sweet spot) |
| Duration | 4–15 s on Seedance 2.0 (whole seconds); 4–30 s on Seedance 2.5 |
| Aspect ratio | `9:16` or `16:9` for ads (Higgsfield also lists `1:1`, `4:3`, `3:4`, `21:9`) |
| Reference slots (Higgsfield Seedance 2.0) | ≤9 images incl. start/end frame, ≤3 videos, ≤3 audios (audio needs an image or video ref) |
| Forbidden words | cinematic, professional, stunning, 8k, studio, perfect |

## Error recovery

| Error | Recovery |
|-------|----------|
| Content checker rejects prompt | Do NOT retry same payload. Remove potentially flagged language. Tighten motion descriptions. Check for forbidden words. |
| Audio + image request fails | Fallbacks: (a) drop audio and add a voiceover track later, (b) drop the image and go text-only, (c) generate silent i2v first, then v2v with audio on top using the i2v output as reference video |
| v2v face rejection | Source video has humans — switch to i2v mode with user's product image |
| Prompt too long (> 260 words) | Trim: cut filler from tone direction, compress setting details, shorten consistency anchors. Prioritize beat structure and dialogue. |
| Source video > 15s | Split into clips at natural beat boundaries. Generate each separately. Offer to stitch. |
| Generation fails | Read the error the provider returns. If content-related, rewrite the prompt. If a server error, wait and retry once. |

## Related files

- [analyze-video/SKILL.md](../analyze-video/SKILL.md) — the template-creation cousin (creates reusable `.md` templates instead of generating)
- [analyze-video/scripts/extract-frames.sh](../analyze-video/scripts/extract-frames.sh) — frame + audio extraction (reused by this skill)
- [seedance-2.md](../prompt-library/seedance-2.md) — Seedance 2.0 platform rules (read before composing any prompt)
- [seedance-2-ugc.md](../prompt-library/seedance-2-ugc.md) — 9-layer UGC formula (use as structural reference for UGC-style source videos)
- [seedance-2-premium-reveal.md](../prompt-library/seedance-2-premium-reveal.md) — premium reveal formula (for dark-void product-only source videos)
- [seedance-2-product-hero.md](../prompt-library/seedance-2-product-hero.md) — product hero formula (for elemental/effects product-only source videos)
- [seedance-2-studio-lookbook.md](../prompt-library/seedance-2-studio-lookbook.md) — studio lookbook formula (for polished voiceover-style source videos)
- [seedance-2-feature-walkthrough.md](../prompt-library/seedance-2-feature-walkthrough.md) — feature walkthrough formula (for fast-paced demo source videos)
- [../../../../PROVIDERS.md](../../../../PROVIDERS.md) — provider map, model ids, upload/generate/wait/cost
- [../../SKILL.md](../../SKILL.md) — main execution checklist (session setup, dialogue gate, cost estimate, logging)
