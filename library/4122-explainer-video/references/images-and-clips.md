# Scene images and clips

## Scene design

Each scene is a triple, authored together so they agree:

```python
SEG = [
  ("<one short narration sentence>",
   "<image prompt: the EVENT with a full setting, style-locked>",
   "<motion prompt: the scene's real, modest action>"),
  ...
]
```

- The image must depict exactly what the sentence says (never generic filler; the user rejects "alakasız" scenes).
- Vary composition across the video: wide landscapes, crowds/armies, close-ups, interiors, hero-less establishing shots.
- ~28–32 scenes for a 2-minute video.

## Scene images (krea-2/turbo/lora)

- `image_size {"width":1920,"height":1080}` (matches Veo's 16:9 input requirement), LoRA **scale 1.0**.
- Prompt = `trigger, <rich scene>` + style anchor clause + (for hand-drawn styles) the finished-drawing clause:
  `"a finished drawing filling the frame on plain cream paper, no visible pen, no hand, no notebook, no spiral binding, no page edges"`.
- Exclusions live in the positive prompt (the endpoint has no `negative_prompt` input): keep the finished-drawing clause above in every prompt; extend with "not a photo, not 3d" if realism creeps in.
- Drop realism words (mighty/heroic/bronze armor/cinematic) — they pull the base model through the LoRA.
- Restate your style's character constants in EVERY prompt (whatever signature trait defines your look — a specific eye style, hat, proportion, etc.).
- Audit before animating: brightness scan (grayscale mean < ~38 → regenerate brighter), contact sheet by eye, optional vision check for {blank eyes, full scene, no pen/hand}. Fix by regenerating with a new seed; atmospheric prompts sometimes render near-black.

## Motion prompt

Structure: `"<scene-specific action>. <BOILERPLATE>"`. The scene action is real but modest ("The goddess slowly lowers the baby toward the glowing river; ripples spread"). Then append this boilerplate (battle-tested):

```
Animate with a choppy, stepped, jittery STOP-MOTION look (deliberately low frame rate, NOT smooth).
Only the characters and scene elements themselves move, with a small modest amount of real movement.
ABSOLUTELY NO pen, pencil, marker, crayon, paintbrush, hand, fingers or arm anywhere in the frame at any
moment - nothing is drawing the picture. <If your style has fixed facial features, lock them here, e.g.
"the eyes stay exactly as drawn - no blinking, no eye movement".>
```

(Adapt the last clause to your style's character constants; drop it if not relevant.)

Forbidden phrases in motion prompts — each one summons a literal pencil/hand into the video:
- "hand-drawn", "frame-by-frame", "flipbook", "a sketch coming to life", "being drawn"

Also forbidden: pure camera language only ("slow zoom in" alone) — the user rejects zoom-only clips; every scene needs subject motion.

## Veo primary / grok fallback strategy

```python
def gen(scene):
    try:    return veo(scene)     # duration "4s"/"6s"/"8s" >= scene dur; generate_audio False; auto_fix True
    except: return grok(scene)    # duration = ceil(scene dur), integer (schema 1-15; use 2-15 in practice)
```

- Veo refusals cluster on realistic babies (esp. near water) + violence; cute doodle-style images mostly pass (31/31 in production). grok accepts what Veo refuses.
- Always request clip duration >= scene duration — assembly trims down, never stretches.
- Retry each backend 2–3× with backoff before falling back; record which backend produced each clip.
- After generation, scan the END frame of every clip for pen/hand artifacts (they tend to appear late in the clip).
