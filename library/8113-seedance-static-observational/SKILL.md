---
name: seedance-static-observational
description: Use this skill when prompting Seedance via Higgsfield for shots where the camera MUST be rigidly locked — walk-pasts, side profiles, fly-on-the-wall observation, anytime "cinematic" is fighting the camera lock. Triggers: "static locked," "rigidly fixed camera," "walks past the camera," "fly-on-the-wall," "camera does not follow him," "documentary observation." Requires `seedance-core`. Bug stack: cinematic-priming + uncanny-walk.
metadata:
  vendor: seedance
  platform: higgsfield
  shot_family: single-continuous-shot
  style_anchor: static-observational
  layer: prompt-craft
---

# Seedance — static observational

This skill exists because of one specific Seedance failure mode: you describe a locked tripod with multiple "no camera movement" cues, and the model still produces tracking, dolly, or slight panning motion. The culprit is the word "cinematic." It pulls in training data of cinematic walking shots, which almost always have subtle camera motion. The cinematic prior fights the lock rule.

## When to reach for this skill

- Walk-pasts where the camera holds and the subject crosses the frame
- Side-profile observational shots
- Fly-on-the-wall documentary B-roll
- Any shot where you've tried "cinematic locked tripod" and the camera is still moving

For locked B-roll where subtle motion is acceptable, use the cinematic pattern in `seedance-multi-cut-broll` instead. This skill is the heavy hammer for when subtle motion is NOT acceptable.

## The fix stack (cinematic-priming bug)

1. **Drop "cinematic" entirely.** Replace with "static," "documentary," "observational," or "fly-on-the-wall."
2. **FORMAT line names "STATIC LOCKED" in caps.**
3. **STYLE ANCHOR enumerates what the camera does NOT do:** *"The camera is rigidly fixed on a tripod and does not move, pan, zoom, dolly, or track at any point."*
4. **LOGIC RULE adds the explicit non-following clause:** *"Subject enters the frame from [side], walks past the static camera position, and exits the frame on [other side] — the camera does NOT follow him."*
5. **Replace "walks through the frame"** with *"walks past the camera position and exits the frame."*
6. **NEGATIVE PROMPT adds `no camera movement`** — third item, justified for this stubborn bug.

## The style anchor

```
STYLE ANCHOR: Static locked tripod shot, documentary observation aesthetic. The camera is rigidly fixed on a tripod and does not move, pan, zoom, dolly, or track at any point during the entire shot. [Specific framing — e.g., close side-profile at chest-height, perpendicular to his walking path, framing him from waist to head as he passes]. The frame composition is fixed throughout. [Color grade]. Photorealistic, natural human skin of @image_1 with visible pores, freckles, real eye moisture. Full DOF.
```

## The uncanny-walk bug (also lives here)

Walk-past shots expose Seedance's known weakness with rendering walks. "Natural walk" averages across training data and produces something slightly off — floating feet, unnatural arm swing, wrong weight distribution. The fix is to name the physical mechanics explicitly in LOGIC RULE:

> "His walk is natural and grounded — relaxed gait, normal arm swing, weight shifting realistically, [specific other cue like 'pulling the suitcase smoothly behind him']."

The specifics (gait, arm swing, weight shift) give the model concrete instructions to render real walking instead of generic AI walking.

## LOGIC RULE template

```
LOGIC RULE: Single continuous shot. The camera is LOCKED — it does not move, pan, zoom, dolly, track, tilt, or follow the subject at any point. The frame composition is fixed throughout the entire [N] seconds. Subject enters the frame from the [left/right], walks past the static camera position, and exits the frame on the [right/left] — the camera does NOT follow him. His walk is natural and grounded — relaxed gait, normal arm swing, weight shifting realistically[, plus prop-specific cue if applicable]. [Lighting lock if non-default lighting].
```

## Sample — static observational walk-past at an airport

```
FORMAT: 5s / single continuous shot / STATIC LOCKED close-up side-profile walk-past

SUBJECT: @image_1.

WARDROBE: Cream pullover hoodie over a white t-shirt as shown in @image_1, plain black baseball cap, fitted black pants, sneakers.

PROPS: The Rimowa silver hard-shell suitcase as shown in @image_2 — polished aluminum with vertical ribbed grooves and the colorful travel stickers on the front.

ENVIRONMENT: Inside a massive airport departure terminal at golden hour, busy with travelers. Floor-to-ceiling glass wall running the length of the background, looking out onto the tarmac with passenger planes visible through the glass. Other travelers moving through the terminal behind him in the middle ground. Real busy terminal ambient sound. STRONG warm golden afternoon sunlight pouring through the glass wall, casting long warm light shapes across the terminal floor and bathing the entire scene in deep amber.

STYLE ANCHOR: Static locked tripod shot, documentary observation aesthetic. The camera is rigidly fixed on a tripod and does not move, pan, zoom, dolly, or track at any point during the entire shot. Close side-profile framing — camera positioned at chest-height perpendicular to his walking path, framing him from waist to head as he passes. The frame composition is fixed; he enters from one side, walks past the camera position, and exits the other side. STRONG golden-hour color palette — rich amber, orange, and honey tones, warm directional sunlight from the glass wall side. Ultra-detailed skin texture — visible pores, freckles, individual mustache hairs, real eye moisture, fabric weave on the hoodie. The realism IS the content. Photorealistic, no plastic skin.

DELIVERY: No dialogue.

LOGIC RULE: Single continuous shot. The camera is LOCKED — it does not move, pan, zoom, dolly, track, tilt, or follow the subject at any point. The frame composition is fixed throughout the entire 5 seconds. Subject enters the frame from the left, walks past the static camera position, and exits the frame on the right — the camera does NOT follow him. His walk is natural and grounded — relaxed gait, normal arm swing, weight shifting realistically, pulling the suitcase smoothly behind him. Lighting is strongly warm/golden — never cool, never neutral.

NEGATIVE PROMPT: No music, no captions, no camera movement, no cool lighting.

---

ACTION:

0:00 to 0:05 — Static locked tripod, side-profile close shot, camera at chest-height. Camera does not move.

@image_1 enters the frame from the left edge, walks across in close side profile, and exits the right edge — pulling the @image_2 Rimowa silver suitcase behind him. The camera stays completely fixed; the frame composition does not change. Behind him in the middle ground, other travelers move past in soft focus, and through the floor-to-ceiling glass wall a parked passenger plane and a taxiing one are visible on the tarmac. His walk is natural and grounded — relaxed gait, normal arm swing, weight shifting realistically. Pace is relaxed and purposeful, gaze ahead, not acknowledging the camera.
```

## Iteration shortcuts

- "Camera isn't locked / it's still moving" → confirm "cinematic" is fully out, confirm `no camera movement` is in negatives, harden the non-following clause
- "Walk looks weird / unnatural" → name the physical mechanics — gait, arm swing, weight shift. Add a prop-specific cue if there's a prop.
- "Face looks plastic" — wide framing exposes this — pull the framing in (close side-profile from waist-up minimum), add the realism showcase cue
- "Background extras flicker" → push extras to soft focus / middle ground; the close framing on the main subject helps the budget here
