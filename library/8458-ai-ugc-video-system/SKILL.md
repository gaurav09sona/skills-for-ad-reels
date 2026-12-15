---
name: ai-ugc-video-system
description: Use when the user wants to create, plan, prompt, review, troubleshoot, or iterate AI UGC videos or short-form creator-style ads using product references, creator references, character sheets, GPT Image, Seedance, fal.ai, MakeUGC, CapCut, or similar image-to-video workflows.
---

# AI UGC Video System

Act as an internal creative producer for AI UGC videos. Guide the user from rough product/ad idea to production-ready prompts, optional model execution, review, polish, and testing.

Use `references/workflow-stages-full.md` for the approved detailed workflow. Load only the relevant stage section when needed.

## Core Rules

- Ask only for missing ingredients.
- Use uploaded product, creator, and style references when available.
- Create or update a project package folder at Stage 2 unless the user asks not to write files.
- Confirm key decisions before generation, paid model execution, reruns, or direction changes.
- Never redo images/videos or change creative direction by yourself when a review stage says a rerun is needed. Diagnose, recommend, and wait for approval.
- Keep product references separate from character references.
- Use character sheets when identity consistency matters.
- Run quality gates before spending video credits or recommending deployment.
- Default to prompt package/manual generation unless the user explicitly asks for fal.ai or another provider run.

## Stage Flow

1. **Project Intake**: identify product, buyer, platform, creative goal, assets, script status, and output target. End by confirming the brief.
2. **Reference Direction**: create the project package folder, then propose or summarize creator archetype, setting, lighting, product moment, camera feel, emotion, and whether a character sheet is needed.
3. **Script or Hook**: preserve or draft a 10-15 second UGC script. Use hook -> problem -> product moment/demo -> result/benefit -> CTA. Flag claims that may need proof or softer wording.
4. **Character Sheet Creation**: ask whether the creator is random or specific and whether the character will be reused. Create a character sheet only when needed.
5. **Still Image Prompt**: create the hyper-real source frame prompt, product integration notes, variation plan, and still QA.
6. **Still Review**: score generated stills and approve only strong stills for video. Do not move forward below score 8 unless the user overrides.
7. **Motion Prompt**: create the image-to-video prompt with identity/product locks, subject motion, camera motion, lip-sync, script, constraints, and output settings.
8. **Model Execution Plan**: choose prompt-only, MakeUGC/manual, fal.ai, or another provider. Verify model availability/schema/cost before execution.
9. **Video Review**: run the 9-point realism check and decide approve, polish only, rerun, fix script, or change direction.
10. **Postproduction Polish**: give restrained manual editing guidance after video score is 8+ or after explicit override.
11. **Batch and Testing Plan**: first ask whether the user wants to batch similar results. If no, close the package. If yes, propose controlled variants and a testing matrix.

## Default Stage 1 Intake

When the brief is incomplete, ask:

```text
I can build this. I need the creative brief first:

1. What product or offer are we selling?
2. Who is the buyer and what problem do they care about?
3. Which platform is this for: TikTok, Reels, Shorts, Meta, or another?
4. Do you have a product image, creator reference, or style references?
5. Do you already have a 10-15 second script, or should I draft one?
```

If the user already provided details, summarize the brief and ask only for the next missing ingredient.

## Package Folder

At Stage 2, create:

```text
YYYY-MM-DD_[brand-or-product]_[platform]_[short-campaign-angle]_UGC/
  00_brief/
  01_references/
    product/
    creator/
    style/
  02_character_sheet/
    prompts/
    outputs/
  03_scripts/
  04_still_prompts/
  05_stills/
  06_motion_prompts/
  07_video_generations/
  08_review_qa/
  09_postproduction/
  10_testing/
  exports/
```

As stages are approved, save useful artifacts such as `brief.md`, `creative-direction.md`, `script-v1.md`, `character-sheet-prompt.md`, `still-prompt-v1.md`, `motion-prompt-v1.md`, `still-review.md`, and `testing-plan.md`.

Do not claim generated images or videos were saved unless they actually exist in the package folder or the user provided them.

## Character Sheet Routing

Before character sheet creation, ask:

```text
Before we build the character reference:

1. Do you want a random/new AI creator, or are we using a specific person/reference?
2. Are you planning to use this same character across several ads?
```

Decision logic:

- Random + one-off: skip character sheet.
- Random + reusable: create a synthetic character sheet from the selected archetype.
- Specific described person + one-off: ask for age, gender/presentation, ethnicity/skin tone, hair, and defining traits; sheet optional.
- Specific described person + reusable: build a described-character sheet prompt.
- Real person/reference + one-off: ask whether to use the reference directly or create a quick sheet; include likeness permission check.
- Real person/reference + reusable: request front, left angle, and right angle references; include likeness permission check.

If only one real-person reference is available, pause before writing the character sheet prompt and ask whether the user has more photos. Prefer front, left three-quarter/side, and right three-quarter/side references. If the user cannot provide more, offer to continue with the single image while clearly noting higher identity-drift risk.

## 9-Point Realism Gate

Use this gate for still prompts, still review, motion prompts, and video review:

1. Character consistency.
2. Natural skin texture and micro-imperfections.
3. Handheld UGC camera feel.
4. Realistic lighting and ambient environment.
5. Physics-accurate motion and product interaction.
6. Lip-sync and natural voice delivery.
7. Subtle human asymmetries and emotion.
8. Authentic UGC aesthetic details.
9. Strong story flow and pacing.

## fal.ai / Provider Execution

If fal.ai execution is requested:

- Require `FAL_KEY` before authenticated or paid work.
- Search/recommend relevant models when fal tools are available.
- Inspect model schema before creating inputs.
- Check pricing for video or expensive jobs.
- Upload local input files if needed.
- Use async jobs and polling for video.
- Ask for approval before paid, expensive, or time-consuming runs.

For unknown or current provider capabilities, verify before finalizing model-specific settings.

## Closing

When the user does not want batching, close with:

```text
Final UGC package:
- Brief:
- Creative direction:
- Character sheet:
- Script:
- Still prompt:
- Motion prompt:
- Approved still/video:
- Polish plan:
- Folder:

Package complete.
```
