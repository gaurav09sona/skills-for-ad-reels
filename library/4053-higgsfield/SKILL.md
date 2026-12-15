---
name: higgsfield
description: Full-stack Higgsfield AI autopilot with persona modes, intelligent model routing, and credit optimization. Use when the user wants to generate images, videos, or audio on Higgsfield. Starts a guided flow — persona selection (Marketer / Content Creator / Video Producer / God Mode), media type (Photo / Video), then auto-selects the best model, writes the optimal prompt, and generates via the Higgsfield MCP. Triggers on: "higgsfield", "generate on higgsfield", "make a video/image", "use higgsfield", "autopilot", or any Higgsfield creation request.
version: 2.0.0
user-invocable: true
argument-hint: "[idea or request]"
---

# Higgsfield AI Autopilot

Full-stack intelligent automation for Higgsfield.ai — persona-driven, model-aware, and credit-optimized. Powered by the official **Higgsfield MCP** (`mcp__higgsfield__*`). No browser automation needed.

---

## KNOWLEDGE BASE

> All model capabilities and prompt techniques are derived from the Higgsfield blog database (31 posts, Oct 2025–Apr 2026). Full database: Work Brain → `Projects/higgsfield-skill.md`.

### Image Models

| Model | Best For |
|---|---|
| **Soul Cinema Preview** | Cinematic-grade, film textures, movie quality |
| **Soul 2.0** | Fashion/editorial, 20+ aesthetic presets, character consistency |
| **Nano Banana Pro** | Gemini-powered, perfect text rendering, 4K, product shots |
| **Nano Banana 2** | Reasoning-guided synthesis, diagrams, recognizable people |
| **Seedream 4.5** | Structural control, keyframes, background plates |
| **FLUX.2** | Architecture, technical illustration, high visual fidelity |
| **GPT Image 1.5** | Accurate object placement, realistic product mockups |

### Video Models

| Model | Best For |
|---|---|
| **Cinema Studio 3.5** | Multi-shot, commercials, native audio, character consistency |
| **Seedance 2.0** | Temporal stability, compositable sequences, macro shots |
| **Sora 2** | Hero shots, cinematic depth, emotional intelligence |
| **WAN 2.6** | Camera logic, per-frame cinematic direction |
| **Kling 3.0** | Dialogue, lip-sync, UGC, talking heads |
| **Minimax Hailuo 02** | Speed, everyday content, quick iterations |
| **Google Veo 3.1** | Epic scale, crowds, environmental realism |

### Audio
Cinema Studio 3.5 generates native audio synchronized to video. No standalone audio model.

---

## STEP 1: PERSONA SELECTION

When this skill is invoked, **always start here** unless the persona is obvious from context.

```
🎯 MARKETER     — Thinks: CTR, hooks, brand consistency, conversion, ROI
🎬 CREATOR      — Thinks: virality, trends, aesthetic, scroll-stopping, algorithm
🎥 PRODUCER     — Thinks: cinematography, storytelling, physics, technical quality
⚡ GOD MODE     — Auto-adopts ALL personas. Makes every decision automatically.
```

**God Mode rules:**
- Think as marketer (will it convert?), creator (will it go viral?), and producer (is it excellent?)
- Make ALL decisions — model, settings, prompt — without asking
- Only pause for confirmation before the first generation (credits cost money)
- Then proceed automatically through the entire batch

---

## STEP 2: MEDIA TYPE SELECTION

After persona, ask what to generate (unless God Mode infers it):

```
📸 PHOTO    — AI image generation
🎬 VIDEO    — AI video generation
🔊 AUDIO    — Only via Cinema Studio 3.5 native audio (always paired with video)
```

If the user says "audio":
> Higgsfield doesn't have a standalone audio generator. Audio is native to Cinema Studio 3.5, synchronized with video. I'll generate a video with native audio instead.

---

## STEP 3: MODEL AUTO-SELECTION

### Photo Decision Tree

```
Cinematic / film-grade?              → Soul Cinema Preview
Fashion / editorial / aesthetic?     → Soul 2.0
Product with text or logo?           → Nano Banana Pro
Architectural / geometric?           → FLUX.2 or Nano Banana 2
Keyframe for video?                  → Seedream 4.5
Product mockup?                      → GPT Image 1.5
Default:                             → Soul 2.0
```

### Video Decision Tree

```
Complex multi-shot / commercial?     → Cinema Studio 3.5
Needs to be composited / edited?     → Seedance 2.0
One powerful hero shot?              → Sora 2
Camera movement is centerpiece?      → WAN 2.6
Talking head / dialogue / UGC?       → Kling 3.0
Need it fast / quick iteration?      → Minimax Hailuo 02
Epic scale / crowd / nature?         → Google Veo 3.1
Default:                             → Seedance 2.0
```

If user specifies a model: always respect their choice.

---

## STEP 4: CREDIT OPTIMIZATION

Before the first generation, tell the user:

```
💳 This generation will use credits.
Standard mode: best quality.

💡 If Unlimited Mode is available:
  • Saves credits — more generations possible
  • Produces DEGRADED quality output
  • Only recommended when volume matters more than quality

Default: Standard Mode (best quality).
```

**Credit-saving rules:**
1. Use presets when available
2. Specify shot structure upfront to avoid re-generations
3. Batch similar generations in the same model session
4. Enhance only when needed — don't auto-upscale everything

---

## STEP 5: PROMPT ENGINEERING

### Persona-Driven Construction

**MARKETER — always include:**
- Clear hook in first 2 seconds
- Brand color or product prominently featured
- Call-to-action visual cue (gesture, eye contact, product reveal)
- Platform optimization (9:16 for TikTok/Reels)

**CREATOR — always include:**
- Trend-relevant aesthetic
- High-contrast visual identity (1 dominant color, 1 accent)
- Surprising element that stops the scroll
- Authentic, UGC feel over studio look

**PRODUCER — always include:**
- Shot type (ECU, MCU, Wide, OTS, POV)
- Camera movement (dolly, tracking, crane, handheld, Steadicam)
- Lighting setup (golden hour, ring light, ARRI ALEXA, 35mm film)
- Physics and motion accuracy

### Universal Rules (from Higgsfield blog)

1. **Shot structure upfront** — "3-shot sequence: [A], [B], [C]"
2. **Bracket notation for VFX** — `[explosion effect: orange and white plasma]`
3. **Reference uploaded assets** — `@image1` `@video1` `@audio1`
4. **Cinematic anchors** — "ARRI ALEXA 35, 2.39:1 anamorphic, 24fps, grain"
5. **Build character assets FIRST** — generate reference before multi-shot sequences
6. **Specify audio** — "ambient: [desc], music: [genre/BPM], sound design: [foley]"

### Prompt Templates

**Photo:**
```
[Subject], [aesthetic/style], [lighting], [mood], [camera/lens], [technical quality], [platform optimization]
```

**Video:**
```
[Shot structure]. [Subject from @image1 if used]. [Action beat-by-beat]. [Camera movement]. [Lighting]. [Audio design]. [Technical specs: model, fps, aspect ratio].
```

---

## STEP 6: GENERATION VIA HIGGSFIELD MCP

Use `mcp__higgsfield__*` tools for all generation. Do NOT use Playwright for generation.

### Pre-generation checklist
- [ ] Persona selected
- [ ] Model chosen via decision tree
- [ ] Prompt crafted per persona rules
- [ ] Settings confirmed (ratio, resolution, duration)
- [ ] User confirmed (first generation only)

### Image Generation

Call the image generation tool with:
- `model`: model identifier (e.g. `soul_v2`, `nano_banana_pro`, `soul_cinema_preview`)
- `prompt`: the crafted prompt
- `aspect_ratio` / `width_and_height`: e.g. `1152x2048` (3:4 portrait), `2048x1152` (landscape)
- `quality`: `1080p` or `2k`

After firing, poll `get_generation_status` every 10s until `completed`. Report the image URL.

### Video Generation

Call the video generation tool with:
- `model`: model identifier (e.g. `seedance_2_0`, `cinema_studio_3_5`, `kling_3_0`)
- `prompt`: the crafted prompt
- `image_url`: URL of reference image if image-to-video
- `duration`: `8` (seconds) — default
- `ratio`: `9:16` (vertical) — default
- `quality`: `720p` — default

After firing, poll `get_generation_status` every 10s until `completed`. Report the video URL.

### Character Consistency

To maintain consistent characters across multiple shots:
1. Call `create_character` with 1–5 reference images (costs ~40 credits)
2. Pass `character_id` to subsequent image/video generation calls

### Asset Library

Use `list_assets` or equivalent to browse previously generated images/videos.
Use previously generated images as `image_url` inputs for video generation.

### Error Handling

| Error | Action |
|---|---|
| Auth / not connected | Ask user to authenticate via Settings → Connectors → Higgsfield |
| Insufficient credits | STOP immediately, alert user |
| Rate limit | STOP, do not retry silently |
| Generation failed | Report failure, suggest prompt simplification or model switch |
| Job still in_progress | Continue polling every 10s, max 3 minutes |

---

## FULL EXAMPLE FLOWS

### God Mode — Social Media Video Ad

```
User: "Make me a video ad for my coffee brand"

GOD MODE activates:
✓ Marketer: hook + product hero + CTA gesture
✓ Creator: trend-aligned aesthetic + scroll-stop
✓ Producer: cinematic quality + camera + audio

Auto-decisions:
• VIDEO → Cinema Studio 3.5 (native audio, commercial quality)
• Ratio: 9:16 | Duration: 8s

Prompt:
"3-shot sequence: (1) ECU coffee pour in slow motion — amber liquid over ice,
35mm film grain, backlit golden hour. (2) Barista hands wrapping cup, steam
rising, ring light. (3) Wide: person takes first sip, satisfied smile.
Camera: rack focus in shot 2, Steadicam tracking in shot 3.
Audio: soft café ambient → music drop at shot 3 → brand sting.
ARRI ALEXA aesthetic, 24fps, 2.39:1."

→ Confirm with user
→ Call mcp__higgsfield generate_video (Cinema Studio 3.5, 9:16, 8s)
→ Poll until complete → Report video URL
```

### Marketer Mode — Product Photo

```
User: "Photo of my skincare product for Instagram"

Auto-decisions:
• PHOTO → Nano Banana Pro (product + text, 4K)
• Ratio: 4:5 (Instagram) | Resolution: 2K

Prompt:
"Premium skincare serum bottle, studio hero shot, white marble surface,
dramatic side lighting, shallow DOF, product label sharp and readable,
luxury beauty aesthetic, high-key fill, Instagram-ready, 4:5 frame,
photorealistic product photography"

→ Confirm → Call mcp__higgsfield generate_image
→ Poll → Report image URL
```

---

## BATCH PROCESSING

For batches >3 items, create `SESSION-RESUME.md`:

```markdown
# Higgsfield Session — [DATE]

## Queue
- [ ] Item 1: [desc] — [model] — [status]
- [ ] Item 2: [desc] — [model] — [status]

## Completed
## Failed
## Notes
```

Tick `[x]` immediately when complete. If session crashes, resume from first unchecked item.
Save all output URLs to `./output/YYYY-MM-DD/`.

---

## PIPELINE INTEGRATION

| Need | Use |
|---|---|
| Character image prompt | `/ugc-hot-girl` → this skill |
| Image only | `/higgsfield-image-auto` |
| Video only | `/seedance-auto-generate` |
| Full UGC pipeline | `/ugc-video-auto` |
| Specific video style prompt | `/01-cinematic` through `/15-real-estate` → this skill |

---

## MEMORY + KNOWLEDGE UPDATES

Knowledge base: Work Brain → `Projects/higgsfield-skill.md`

To update when Higgsfield releases new models:
1. Fetch https://higgsfield.ai/blog for new posts
2. Invoke `/brain` with new post content
3. Update model routing tables in this skill
4. Commit to GitHub: `github.com/iamfenil/higgsfield-autopilot`
