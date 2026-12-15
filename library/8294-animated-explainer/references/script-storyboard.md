# Script, research, and shot plan

## Research

Produce `research/claims.md` before writing narration.

- Every factual claim gets: statement, 2 independent sources, confidence, and how the visual shows it.
- Prefer primary sources, reviews, and institutions over aggregators.
- Flag contested claims; drop them or state the uncertainty in narration.
- Verify numbers, scale, and dates twice; most explainer errors are unit errors.
- A fact that cannot be visualized does not belong in a 60 s film.
- Keep claims that survive a hostile re-read. If a sentence sounds surprising, check it hardest.

## Script

Narration is conversational, clear, curious, intelligent, and never rushed.

- 60 s: 150–180 words. 100 s: 260–310 words. At TTS pace ≈2.5 words/s, target 85–94% scene fill.
- One idea per sentence. Concrete nouns, active verbs. No throat-clearing.
- Open on the surprising thing, not on context. First beat begins within 0.5 s.
- Explain mechanism through physical cause and effect, not abstractions.
- Land one twist that reframes the opening, then answer it.
- Read aloud with a timer. If it overruns, cut a sentence, not a breath.
- The opening must open a loop the peak closes. Write the hook from the peak's own object or image.

Timing skeleton (60 s): hook 0–4, question 4–11, setup 11–20, explanation 20–35 (3–5 actions),
consequences 35–47, twist 47–57, conclusion 57–65.

Promo skeleton (100 s): character opening 0–25, product intro 25–60, imaginative mechanism 60–76,
features 76–86, experience demo 86–100, hero + CTA 100–110. Use supplied or licensed footage for any
real product shot; otherwise animate a clearly stylized demonstration.

## Retention rules

These are structural, not cosmetic. Apply them while writing, then verify in the audit phase.

- Every scene has a content beat after its 60% mark; nothing may coast to the cut.
- No dead zone longer than 4 s without a visual change; 2.5 s is the working target.
- Enumerations land with their names, not before. If narration names four things over 12 s, four
  beats space across those 12 s.
- Payoffs resolve with the phrase that earns them. Never stamp the answer before the reasoning ends.
- Re-hook at scene ends with a question or contradiction, not a label.
- Do not announce the duration; do not summarize what the viewer just saw.
- One dedicated visual mechanism per hard concept. A caption is not an explanation.

## Shot plan

`script/shotplan.json` is the production source of truth. One object per scene:

```json
{
  "scene": 4,
  "start": 18.4,
  "end": 25.2,
  "narration": "Every second, the universe grows a little more.",
  "visual": "The guide stands on a shrinking platform as galaxies slide apart behind her.",
  "dominant_color": "bg_violet",
  "background": ["nebula-plate-a", "star-field"],
  "midground": ["galaxy-cluster", "distance-ruler"],
  "foreground": ["guide-body", "guide-wing", "dust-particles"],
  "character_motion": "guide leans forward, points off-screen, wings settle after 0.4 s",
  "camera": "slow push-in 1.0 -> 1.08, 0.15 parallax on background",
  "transition_in": "color-wipe from scene 3 magenta",
  "transition_out": "hard-cut on beat",
  "sfx": ["whoosh-soft", "sparkle-reveal"],
  "text": "none",
  "loop": "opens: why would expansion make the sky darker?",
  "beat_after_60": "the horizon sphere contracts and dims at 22.9 s",
  "sync_words": [{ "word": "grows", "at": 21.2, "action": "platform drops" }],
  "audit_boxes": ["guide", "title"],
  "image_prompts": {
    "background": "...",
    "characters": "...",
    "props": ["..."]
  }
}
```

Rules:

- Scenes tile the full duration with no gaps and no overlaps. Verify the sum equals `duration_s`.
- Narration is verbatim from the approved script.
- Every scene has exactly one dominant color role.
- Camera moves come from the approved vocabulary.
- Each scene lists assets by id; ids resolve in the asset manifest.
- No scene depends on a single flattened image.
- Text appears only where the plan says so, and is rendered in code.
- `sync_words` names the narration word that triggers each major action.
- `audit_boxes` names the boxes exposed by `window.auditBoxes(t)` for collision checks.
- If a scene needs three ideas, it needs three exits — never stack three ideas in one hold.

## Approval package

Present, in this order, in one message:

1. Title, mode, duration, one-line promise, creative dials.
2. Claim ledger summary: claim → source → confidence.
3. Full narration with timestamps and word count.
4. Beat table: time, beat, purpose, dominant color, loop opened/closed.
5. Shot plan table: scene, in/out, visual, camera, transition, SFX, sync words.
6. Character sheet spec, style anchor plan, environment list.
7. Risks: hard-to-animate moments, ambiguous visuals, fact caveats.
8. Explicit question: approve script and storyboard, or list changes.

Do not generate assets before approval. Do not interpret silence as approval.

## Revision loop

- Small script edit: update narration, timings, and only affected scene boundaries.
- Structural edit: rebuild the beat table and shot plan; keep approved character and palette.
- If the user asks for "more surprising", change the angle and the twist, not the adjectives.
- Re-present the changed sections only, plus a diff summary, then wait for approval.
- After narration is locked, script edits re-open gate 4: regenerate the affected VO and timing.
