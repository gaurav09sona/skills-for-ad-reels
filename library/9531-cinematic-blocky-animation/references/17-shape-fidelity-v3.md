# V3 shape fidelity and sample matching
Use this when the user says the object/character shape still does not match the approved sample qualities.

## Core finding from the rejected clip
The updated result improved color but still reads as a generic prototype. The main gap is *shape language*, not just texture or saturation.

## Approved shape language targets
### Hero character
- rounded blocky, not plain cube
- softened head corners with enough radius to read smooth at medium and close shots
- head slightly taller than wide, with subtle front-face fullness
- sculpted hair with directional flow, clumps, and visible highlight planes
- eyes larger and more readable, with stronger brow control
- mouth shapes broader and more graphic
- torso and limbs as softened boxes with consistent chamfer language
- hands/feet should feel designed, not default blocks
- clothing must show construction: collar, placket, cuffs, pocket flaps, seam breaks, or layered panels

### Environment and props
- use a consistent rounded-chamfer vocabulary
- doors/windows/trim should not look like flat primitives only
- dock planks, posts, shoreline rocks, bushes, and tree canopies need designed silhouettes
- water edge and float/bobber props need clear readable shapes and interactions

## Sample-matching process
Do not copy the source character. Instead, match these qualities:
- silhouette readability from 3 meters and 10 meters
- proportion appeal
- curvature softness
- hair massing and layering
- clothing detail density
- face readability in vertical-video framing

## Shape review checklist
Render these mandatory shape review images:
1. front hero turnaround still
2. 3/4 hero turnaround still
3. side hero turnaround still
4. close-up face render
5. full-body pose next to environment props
6. medium shot with the main action prop

Inspect for:
- corner smoothness
- balanced proportions
- pleasing negative space around arms/torso
- no accidental pinching or lumpy bevels
- hair shape readability in silhouette
- no flat toy-like expressionless face

## Modeling notes
### Blender
- Use more bevel segments on hero assets than on background props.
- Apply weighted normals and smooth shading coherently.
- Use support loops or subdivision carefully; preserve the blocky base while softening edges.
- Build hair from grouped masses/clumps, not repeated identical beads.
- Add a tiny asymmetry or purposeful sweep to avoid mannequin stiffness.

### Three.js / GLB
- Prefer authored GLB hero assets over primitive-only assembly when quality matters.
- If using procedural geometry, emulate a hero kit with rounded boxes + grouped sculpted hair forms.
- Keep chamfer radius consistent across related asset families.

## Rejected patterns
- cube head with barely visible bevel
- repeated identical hair droplets
- tiny facial features floating on a large face plane
- limbs with mismatched corner radii
- background props rounder/more polished than the hero
- silhouette that collapses when seen from side or medium distance

## Acceptance rule
If a neutral viewer would describe the model as “still looks like a basic box character,” shape fidelity has not passed, even if the render is colorful and clean.
