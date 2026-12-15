---
name: scimotion-scriptwriter
description: |
  Write scripts for animated science explainer videos (1.5–4 min, horizontal 1920×1080).
  Produces multi-scene narration scripts with visual descriptions, timing, and pacing notes.
  
  Use when: (1) writing a script/outline for a science explainer video, (2) choosing topics for
  educational animation, (3) structuring narration with scene-by-scene visual briefs.
  
  Triggers: "write a video script", "科普脚本", "分场脚本", "选题", "写文案", "explainer script",
  "storyboard", "scene breakdown".
---

# SciMotion Scriptwriter

Write narration scripts for animated science explainer videos.

## Output Format

```markdown
# [Title] — Scene Script
# Format: 16:9 horizontal (1920×1080)
# Target duration: X minutes
# Voice: zh-CN-YunjianNeural (mature male, documentary style)

## Topic Brief
- **One-line summary**: What question does this video answer?
- **Core insight**: The most counter-intuitive / interesting point
- **Target audience**: Who watches? What do they already know?

## Scene Script

### Scene XX — [Name] (~Xs)
**Visual**: [Specific description for animator — what to draw, how to animate]
**Narration**:
> [Spoken text, conversational Chinese]

**Pace**: fast/medium/slow | **Mood**: curious/tense/relieved/warm
**Key animation**: [Main visual effect for this scene]
```

## Core Principles

**One video = one insight.** Everything serves a single core message.

**3-second rule**: First 10 characters decide if viewers stay. See [references/copywriting.md](references/copywriting.md) for 5 proven hook patterns.

**Speak, don't write.** Read the narration aloud — if it sounds unnatural, rewrite it.

**Every sentence must have a picture.** If you can't visualize it as simple SVG animation, rewrite the narration or add a visual.

## Narration Specs

- Speech rate: ~3.5 chars/second (Chinese)
- Target: 8–10 scenes, 420–840 chars total → 2–4 min video
- Short sentences > long sentences
- Concrete > abstract ("lost ¥100" not "significant loss")
- Verb-driven, minimal adjectives

## Pacing

Alternate fast and slow. Put the most important info at rhythm transitions:

> (fast examples) ... 但，这些都不是真正的原因。（pause）真正的原因是——

- **Fast**: consecutive short sentences, rapid cuts, enumeration
- **Slow**: long sentence + pause, leave space to think

Info density: ~1 new point per 10 seconds.

## Scene Visual Descriptions

Write for an animator who builds SVG + GSAP animations. Be specific:

✅ Good: "Top-down view of a bomber silhouette. Red bullet-hole dots scattered densely on wings and fuselage, engine area clean. Dots animate inward from edges."

❌ Bad: "A plane with bullet holes"

Include:
- Viewpoint / composition
- Core visual elements
- Animation style (draw-on / fade / slide / bounce)
- Correspondence to narration

## Structure Templates

**A. Peel-the-onion** (recommended): Surface → common explanation → "but actually..." → real cause → deeper insight

**B. Three-act**: Setup (30%) → Confrontation (50%) → Resolution (20%)

**C. Analogy escalation**: Simple analogy → complexify → apply to real world

**D. Contrast**: Alternate opposing views, then unify

## Checklist

- [ ] Single core insight, threaded through all scenes
- [ ] Hook grabs in 3 seconds
- [ ] Every abstract concept has an analogy
- [ ] Examples are relatable to target audience
- [ ] Key facts verified with sources
- [ ] No lecturing tone
- [ ] Every scene has specific visual description
- [ ] Narration sounds natural when read aloud
- [ ] Pacing varies — not monotone
- [ ] Ending has resonance, not abrupt stop
- [ ] Total narration within 1.5–4 min range

## Reference

Read [references/copywriting.md](references/copywriting.md) for the full copywriting methodology: topic evaluation framework, all 5 hook patterns, 4 narrative structures, ending patterns, and quality checklist.
