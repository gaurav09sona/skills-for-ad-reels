---
name: skill-video
description: Turn a supplied SKILL.md, installed skill name, or skill folder into a finished animated workflow explainer video. Use for skill demos in a dark, cinematic, connected-system style, with animated interfaces, flowing connectors, evidence cards, and visible outcomes.
---

# Skill Video

## Your own changes (read first, every time)

Before anything else, read `~/.solnest/skill-video/my-instructions.md` if it exists and
follow it. It holds this user's own changes to how this tool works, and it wins over the
defaults in this file.

When the user asks to change how this tool works for them (wording, tone, topics, steps,
defaults, what to include or leave out), write the change into that file in plain words,
create it if needed, and read it back to them. **Never edit this tool's own files for
that.** This tool updates itself automatically and replaces its own files, so a change
made there is lost on the next update. Their video projects live outside this folder and
are never touched by an update, and neither is any file they added to this folder.

Read the supplied skill and produce an original animated demo of what it does. Deliver an MP4 and editable source, not just a script or storyboard. Default to a silent 1920x1080, 60 fps, roughly 45–65 second video, matching the reference. Adapt duration to content. User requests override defaults.

Default purpose: explain what the skill does and sell the outcome. Lead with the buyer's problem, demonstrate the useful transformation, then land on the tangible result. This is a product demo, not installation training. Show enough workflow to make the outcome credible; omit setup steps and code unless requested. Sell with specificity, never invented performance claims.

## Understand the source

Resolve the provided name/path/text. Read its entire SKILL.md and relevant referenced workflows, examples, and script interfaces. If multiple installed skills share the name, resolve the intended one before writing claims. If none was supplied, ask for it. Do not run the subject skill: explaining a finance or messaging skill does not authorize transactions, sends, or accessing private records.

Extract audience, trigger, required inputs, actual tools, ordered actions, outputs, human gates, limits, and supported repeat behavior. Create `source-map.md` with each depicted capability and its source path/section. Distinguish implemented behavior from aspirations. Label fabricated demo records as illustrative. Never invent integrations, measured savings, recurring schedules, automatic learning, or autonomous sends to make the story better.

Use public-safe synthetic examples by default. Do not put credentials, account identifiers, private client records, internal paths, or private biography into rendered content. Read the relevant business/voice context when creating branded content. No em dashes in copy.

## Design the story

Read [references/reference-style.md](references/reference-style.md) and [references/seven-agent-patterns.md](references/seven-agent-patterns.md). The latter distills seven studied reference demos into reusable story patterns. The core pattern is a causal demonstration: request → inputs → work → concrete result → next action. Every scene changes the viewer's understanding; it must visibly show the skill working. Avoid a slideshow of feature bullets or generic stock footage.

Choose scenes by the skill, not by forcing every reference scene into every video:

- Prompt: a short request types into a phone or chat interface.
- Inputs: verified sources feed a central skill identity through curved animated connections.
- Process: steps activate in order; show a meaningful transformation.
- Result: an artifact or diagnosis appears with a clear recommendation or deliverable.
- Conversation/review: only when collaboration or a human gate is supported. Show approval before any represented send or live change.
- Repeat: only when recurrence is actually supported. Otherwise show a finite handoff or delivery.
- End: skill name and one accurate outcome. No invented CTA or promise.

Write a compact storyboard and `video.json`, retaining source traceability separately. If the user asks for review before rendering, show the concrete storyboard and wait. Otherwise continue through rendering without inserting an approval ritual. Ask only material questions not answered by the source or reference.

## Build

Read [references/production.md](references/production.md). Use the bundled generator as a starting point:

```bash
SKILL_DIR/bin/py SKILL_DIR/scripts/build.py video.json /absolute/new/project
```

Replace `SKILL_DIR` with this skill's actual directory (normally `~/.claude/skills/skill-video`). `bin/py` is the Python launcher that setup wrote; if it is missing, use `python3` (Mac, Linux) or `py` (Windows). If the build says `gsap.min.js` is missing, run `SKILL_DIR/bin/py SKILL_DIR/scripts/ready.py` once and build again. The generator refuses an existing destination. It creates a standalone HTML/GSAP project with local fonts and animation code. Read [references/manifest.md](references/manifest.md) for its input. Customize the generated HTML for distinctive artifacts, real screen layouts, denser workflows, alternate ratios, or brand requirements. The starter is a vocabulary of scenes, not a substitute for art direction.

Render with HyperFrames, using the exact pinned version in the commands in references/production.md (`npx --yes hyperframes@0.9.12 ...`), not the newest release and not another installed copy. All motion must be deterministic and seekable on `window.__timelines.main`. No CSS animations, wall-clock timers, live network data, or unseeded randomness. Keep generated projects outside the skill folder; never patch installed plugins. Silent is intentional: the reference has no audio stream. Add narration/music only if requested, using available tools and licensed assets.

## Verify and deliver

Run runtime validation, render, then decode the entire MP4. Check dimensions, frame rate, duration and expected audio with ffprobe. Inspect every scene, scene boundaries, moving connectors, staged reveals, readable dwell, long text, and the final frame. Look at frames during motion as well as settled frames. Confirm that claimed integrations and actions still match source-map.md. Fix clipping and generic empty scenes before delivery.

Record checks and limits in `qa.md`. Automated validity is not aesthetic approval. State if full-speed playback was not reviewed. A failed provider or renderer must remain a visible failure, not a placeholder labeled complete. On render failure, preserve the project/log, diagnose, and retry at most twice before reporting the concrete blocker. Stop only this job to cancel; do not kill unrelated renderers.

Deliver the local MP4 inline, link the editable project and source map, and briefly state what was verified. Do not publish, upload, schedule, or send the result unless the user explicitly requests it.
