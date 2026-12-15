# Continuity and asset review

## Identity layers

Separate four kinds of information:

| Layer | Example | Update rule |
| --- | --- | --- |
| Entity identity | CHR001's proportions, face, distinctive ear | Change the design version when intentionally redesigned |
| Persistent variant | CHR001's raincoat costume | Retain parent character identity and name the variant |
| Scene state | Wet raincoat, missing button, prop in left hand | Carry state through relevant scene and shot boundaries |
| Shot treatment | Backlight, close framing, foreshortening | Change for the shot without redefining identity |

Do not interpret perspective, expression, or lighting as redesign. Conversely, do not excuse a changed face or reversed marking as a camera effect.

## Character coverage

Create only the views and details useful for the planned production, adding coverage when new shots need it.

- Neutral full-body reference for silhouette, proportions, and costume.
- Front, useful three-quarter views, profile, and rear coverage for turns or action.
- Expressions showing the intended range and extreme poses where needed.
- Scale lineup when characters interact.
- Close references for hands, footwear, accessories, and story-critical marks.
- Mouth and facial-system references when the actual animation method uses them.

Treat a generated sheet as a draft until its individual panels agree. Multiple inconsistent panels create ambiguity for subsequent tools.

## Asset status and evidence

| Status | Required evidence |
| --- | --- |
| Planned | Written specification and intended role; no media claim |
| Generated | A returned media asset or actual saved file exists |
| Reviewed | The agent opened or tested the asset and recorded concrete findings |
| Locked | A specific reviewed version is selected for current production |

Track explicit user approval independently. If the agent cannot inspect an image or use a model, retain the asset as generated and state that review remains pending.

## Cross-shot comparison

Compare both shots against the authoritative reference, then against each other.

Check facial structure, body proportions, hairstyle, palette relationships, costume closures, accessories, left/right markings, and recurring props. Check continuity against the story state: a character may legitimately become wet, remove a coat, or hand an object to another character.

For a location, compare structural anchors and light sources. Allow perspective changes while preserving the space's topology. Record a purposeful geography change as a story event or design revision.

Use neutral or comparable lighting to resolve uncertain colors. Avoid repeatedly “correcting” a color difference that is caused by the intended lighting design.

## Reference prompt structure

Adapt this structure to the actual tool; do not assume unsupported negative prompts, seeds, multiple-reference weights, or camera parameters.

```text
Purpose: Character reference / environment design / prop detail / shot reference.
Identity: Stable entity ID, current design version, essential visible features.
Style: Selected observable style attributes and palette/material rules.
View: Required angle, framing, posture, neutral or scene-specific treatment.
Scene state: Relevant costume, damage, possession, weather, and lighting.
Preserve: Features that must remain consistent with supplied references.
Change: The intended edit or variation.
Output: Supported size, background, transparency, and format if controllable.
```

Do not overload one reference with contradictory views, actions, or states. Generate complementary references when each serves a distinct need.

## Production readiness

For cutout 2D, test representative pivots, separations, overlaps, and deformations. For 3D, test scale, silhouette from required angles, material response, rig limits, intersections, and needed expressions. For generative video, test a representative movement and compare identity across the resulting frames.

A concept image is useful even when it is not an animation-ready asset. Name that distinction in the handoff so downstream work budgets the missing modeling, separation, rigging, or generation stage.

## Provenance and supplied assets

Preserve the source and relevant use constraints of provided or licensed assets. Use real-person likeness or voice requests according to the applicable tool and consent requirements. Do not invent ownership or permissions from a filename.

Keep source images and editable assets recoverable. A low-resolution exported contact sheet should not become the only surviving copy of production art.
