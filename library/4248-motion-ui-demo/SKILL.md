---
name: motion-ui-demo
description: Build or refine UI motion, product demo animations, app flows, dashboard animations, sliders, cards, feature walkthroughs, and interface-driven motion in Mome Flow and After Effects.
---

# Motion UI Demo

Use this for interface-centered motion. The goal is to make the product behavior clear, not just decorative.

## Understand The UI

Before animating, identify:

- primary user action
- UI hierarchy
- state before and after the action
- important labels, values, and affordances
- what must stay readable during motion

If using screenshots, preserve aspect ratio and avoid fake UI details unless the user asks for placeholders.

## Motion Model

Pick the core motion logic:

- **State transition**: one screen becomes another
- **Focus path**: camera or highlight guides attention
- **Card/slider system**: repeated items move through a controlled rig
- **Data resolves**: messy or loading state becomes clear output
- **Feature callout**: UI remains mostly stable while annotations animate

## Editable Layer Structure

Recommended AE structure:

```text
COMP_ProductDemo
  AI_Controls
  BG
  UI_Precomp
  Highlights_Precomp
  Callouts_Precomp
  Camera_or_Null
```

Expose controls for:

- global progress
- selected item / active card
- highlight opacity
- card spacing
- camera push
- label visibility

## UI Motion Rules

- Keep typography readable during movement.
- Prefer position, scale, opacity, mask, and highlight changes over noisy effects.
- Use stable anchors so UI elements feel attached to the interface.
- Preserve visual hierarchy: the active element moves first or has strongest contrast.
- Avoid over-animating every UI element; choose the user's attention path.

## Repeated Components

For cards, rows, chips, messages, or sliders:

- use a pool or repeated precomp
- keep item data editable
- expose spacing and phase controls
- avoid hardcoding one-off positions when the pattern will repeat

Load `motion-ae-rig` for controller architecture.

## QA

Load `motion-qa` and check:

- labels are not clipped
- active state is clear
- no UI element drifts away from its intended parent
- transition endpoints match expected UI states
- motion can be understood from a silent preview
