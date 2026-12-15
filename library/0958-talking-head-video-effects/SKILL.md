---
name: talking-head-video-effects
description: Use when designing, implementing, reviewing, previewing, or rendering information effects for talking-head and knowledge videos, including subtitle timelines, Remotion HUD scenes, keyframes, and 2K/60fps delivery.
---

# Talking-Head Video Effects Workflow

Turn spoken arguments into timed information effects, then review and deliver them through a staged workflow.

## Required references

Before planning effects, read `references/rules.md` completely. When the user requests Zhuzi style, then read `style-assets/zhuzi-ge/README.md` and inspect its referenced images. User instructions override both.

## Workflow

### 1. Inspect inputs

- Read the complete script or SRT.
- Inspect source-video duration, resolution, frame rate, codecs, audio tracks, and supplied Logo, SVG, screenshot, avatar, or screen-recording assets.
- Extract representative frames and identify safe areas around the speaker's face, gestures, and subtitles.
- Correct subtitle text only when context makes the correction unambiguous, and record every correction for the delivery report.

### 2. Prepare the timeline

- Preserve a corrected millisecond-level SRT for displayed captions.
- Generate a word-level or character-level JSON timeline for effect triggers.
- Map the argument into preliminary logical-group spans, then apply `references/rules.md` when assigning effect events inside each span.
- Describe timing in seconds and convert it with the active composition's fps.

### 3. Approve the effect plan

Before implementation, submit a sentence-level or argument-level effect table containing:

- Time range.
- Spoken content or logical purpose.
- Visual expression.
- Accumulation order.
- Whole-group clear time.
- Required user assets.

When the user requests approval before production, pause after submitting the plan. After approval, proceed without asking again about routine implementation details.

### 4. Implement in Remotion

- **REQUIRED SUB-SKILL:** Use remotion:remotion-best-practices and the specific Remotion skills it routes to before implementing the approved plan.
- Use the highest-quality original talking-head source for the final composition.
- Prefer supplied assets over generated substitutes.

### 5. Review keyframes

Inspect representative frames for the opening reveal, each major layout, deletion or transformation moments, the densest information state, picture-in-picture media, state changes, and the final reveal.

Review the selected keyframes against the approved plan and all required references. Revise before rendering a complete preview when a representative frame fails review.

### 6. Deliver preview and final versions

For the preview:

- Render 1280×720 at 30fps with H.264 video and AAC audio.
- Render the complete preview only after keyframe review passes.

For the final:

- Render from the original source rather than upscaling the preview.
- When supported by the source, use a separate 2560×1440, 60fps composition.
- Inspect output parameters with `ffprobe`.
- Decode the complete output with FFmpeg to detect corrupt frames.
- Compare SHA-256 values after copying the delivery file.

### 7. Write the delivery report

Report:

- Subtitle corrections.
- Preview or final file paths.
- Resolution, frame rate, codecs, duration, and file size.
- Validation performed.
- Remaining design decisions that require user input.
