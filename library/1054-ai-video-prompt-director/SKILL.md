---
name: ai-video-prompt-director
description: Create, rewrite, compress, and diagnose director-grade prompts for AI video generation from a concept, script, image, character, product, UI, existing prompt, or reference video. Use for MiniMax/Hailuo, Kling, Runway, Veo, Sora, or model-agnostic text-to-video, image-to-video, reference-to-video, video-editing prompts; especially when users need timecoded shots, camera motion, visual effects, art direction, UI or typography, music and sound cues, identity/product fidelity, negative prompts, or a reusable prompt structure for MV, game-character, product-launch, automotive, fashion, cinematic, or branded videos.
---

# AI Video Prompt Director

Turn the user's idea and references into a coherent, executable video direction. Preserve the user's strongest intent; do not merely add adjectives.

## Workflow

1. Identify the delivery context:
   - target model if stated;
   - generation mode: text-to-video, image-to-video, reference-to-video, or video edit;
   - duration, aspect ratio, subject, goal, and desired intensity;
   - reference roles: subject/identity, composition, UI, typography, motion, or mood.
2. Infer reasonable defaults when details are missing. Ask only when a missing choice would substantially change the result. Default to Chinese prose with concise English technical labels.
3. Diagnose the concept before writing:
   - define the actual hero of the video;
   - extract 3–6 immutable visual anchors from the reference;
   - form one clear style equation: `format × genre/world × finish`;
   - identify what the result must not become.
4. Build the prompt in this priority order:
   - subject/reference fidelity;
   - one-sentence creative intent;
   - global visual direction;
   - timecoded shot sequence;
   - camera and edit rhythm;
   - effects/UI/typography;
   - music and sound;
   - final look and targeted negative constraints.
5. Make every shot causal. Describe:
   `subject + action + camera + environment response + light/effect + transition/audio cue`.
6. Budget complexity to the duration. Prefer a few readable beats over many simultaneous transformations. Give the first 2–3 seconds a strong hook, the middle an escalation, and the ending a payoff or iconic final frame.
7. Run the continuity and feasibility checks in [references/prompt-blueprint.md](references/prompt-blueprint.md).
8. Deliver a ready-to-paste prompt. When helpful, also provide a compact version that preserves the highest-weight constraints.

## Reference handling

- Declare the role of every reference explicitly. Never let a UI/style reference override the subject reference.
- For image-to-video, lock identity and geometry before adding motion:
  `Use the provided image as the sole subject reference. Preserve [anchors]. Do not redesign or replace the subject.`
- Adapt effects to the subject's world. Convert incompatible ideas instead of copying them literally: mechanical reconfiguration may become armor awakening; futuristic HUD may become ink-and-gold RPG UI.
- In video editing, preserve existing structure unless the user asks for regeneration. State what remains fixed and what is upgraded.

## Direction principles

- Put the hero first. UI, VFX, graphics, and scenery support the hero.
- Use concrete nouns and verbs: “yellow scan line crosses the hood; low camera pushes toward the grille,” not “cool futuristic feeling.”
- Tie visual accents to real anchors from the subject: color, material, silhouette, emblem, texture, costume, or era.
- Contrast is more valuable than constant intensity: dark reveal → full hero view; frantic performance → editorial pause; UI configuration → world load.
- Match camera grammar to the format:
  - product: macro details, low-angle tracking, 45° hero, controlled orbit;
  - performance/MV: handheld proximity, fisheye, Dutch angle, flash freeze, hard cuts;
  - character/game: high-angle introduction, smooth push-in, orbit, medium reveal, third-person follow.
- Keep typography short and intentional. AI video models often corrupt long text; use 1–4 short labels or reserve exact copy for post-production.
- Describe audio as rhythm and hierarchy, not only genre. Specify what drives cuts, what stays subtle, and what must not dominate.

## Output contract

Unless the user asks for another format, return:

1. `创意定位` — one short paragraph with the hero, style equation, and intended emotional arc.
2. `视频生成提示词` — self-contained, ready to paste, with global direction followed by timecoded scenes.
3. `负面约束` — short, subject-specific, and non-contradictory.
4. `精简版` — only when the main prompt is long, the model favors concise input, or the user asks to simplify.

Do not pad the answer with a generic keyword dump. Do not include all available styles. Select only elements that reinforce the concept.

## Reference routing

- Read [references/prompt-blueprint.md](references/prompt-blueprint.md) when drafting or auditing the prompt structure, timing, continuity, fidelity, audio, or negative constraints.
- Read [references/shot-and-effects-library.md](references/shot-and-effects-library.md) when selecting camera movements, transitions, effects, UI, texture, typography, lighting, or sound cues.
- Read [references/style-recipes-and-templates.md](references/style-recipes-and-templates.md) when the task resembles a game-character reveal, fashion/MV, product or automotive launch, UI-driven video, or when a fillable template is useful.

