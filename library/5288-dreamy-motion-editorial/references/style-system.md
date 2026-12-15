# Style System

## Core Principle

Create a distilled editorial composition with controlled optical imperfection. Preserve one readable semantic anchor, not the entire source scene. Simplify or remove nonessential detail before adding motion, diffusion, reflection, or halation.

## Diagnostic Checklist

Before choosing a route, state:

- **Hero:** the face, gesture, silhouette, object, flower, or relationship that must remain recognizable
- **Truth to preserve:** identity, clothing, pose, setting, product geometry, text, or emotional interaction
- **Existing light:** flat, window, hard sun, backlit, mixed, night
- **Depth assets:** near foreground, middle-ground hero, distant background, glass, mirror, foliage, crowd
- **Motion assets:** walking, turning, reaching, wind, traffic, fabric, hair, hands, leaves, paper
- **Color assets:** dominant cool/warm hue and one plausible counter-accent
- **Risks:** face drift, anatomy, labels, architecture, repeated people, or excessive blur

## Kinetic Negative-Space Engine

Keep one hero and no more than two context cues. Everything else must be assigned to Motion-Fade or Remove. Negative space is an active field of movement, not a blank minimalist background.

### Keep

- one face, relationship, gesture, product, flower, or silhouette
- one essential object or action cue
- one native accent color
- zero to two context cues that explain location, scale, or emotion

### Motion-Fade

Transform selected secondary signage, architecture, furniture, crowds, vehicles, texture, and foliage into large motion-bearing forms:

- near-lens directional body, flower, fabric, paper, vehicle, or foliage veils
- stretched translucent secondary silhouettes
- midground directional smears
- background light and color trails
- elongated architectural ghosts
- broad blurred shapes crossing frame edges

Motion-faded elements must lose readable faces, text, and object-level detail while gaining obvious directional length, speed, and flow. Preserve 2–4 large blurred forms instead of deleting every secondary element.

### Remove

Delete small high-contrast objects, duplicate people, extra vehicles, cluttered signs, unrelated props, and secondary color accents that compete with the hero.

### Composition Targets

- Default `dream-haze`: **35–55%** kinetic motion atmosphere, **15–30%** quiet tonal space, and the remainder as the stable hero.
- Restrained premium: 25–40% kinetic motion atmosphere and 20–35% quiet tonal space.
- Experimental abstraction: 50–70% kinetic motion atmosphere and only 10–20% quiet tonal space.
- Default hero scale: 25–40% of the frame.
- Prefer off-center placement, edge cropping, large quiet fields, and one directional visual flow.
- Allow reconstruction of the background when the source is cluttered.
- Preserve documentary geometry only when the user explicitly requests identity-lock or scene fidelity.

A scene is not “preserved” merely because it remains recognizable. The skill should compress the source into a hero, a gesture, a color relationship, and a trace of context.
### Required Motion Depth

Every default dream-haze composition should contain:

1. **Foreground sweep:** a broad near-lens blur crossing an edge or partially framing the hero.
2. **Midground drag:** one to three stretched secondary figures or objects with readable direction but no facial detail.
3. **Background flow:** elongated light, color, foliage, traffic, or architecture trails that continue the same visual rhythm.

The blur masses should be large enough to shape the composition. Tiny motion streaks around an otherwise static subject do not qualify.
## Mechanism Matrix

### Crowd Drift

Use for streets, stations, corridors, groups, walking portraits, traffic, or public interiors.

Visual grammar:

- Keep one subject or one face plane relatively sharp.
- Drag passersby, sleeves, shoulders, vehicles, or foreground shapes directionally.
- Let motion converge toward or sweep around the hero.
- Preserve a believable slow-shutter event rather than radial software blur.

Avoid when:

- The source is a product still life or isolated selfie with no plausible movement.
- Every person must remain equally sharp.

Prompt atoms:

- selective slow-shutter drag
- directional passing-body smear
- panning-inspired motion separation
- readable central anchor
- urban light streaks without sci-fi neon

### Floral Diffusion

Use when flowers, plants, petals, gardens, or botanical color already exist or are explicitly requested.

Visual grammar:

- Use blurred near-lens flowers as color veils.
- Keep at least one petal edge, face, hand, or central blossom readable.
- Let dark green or blue-black shadows hold saturated amber, coral, yellow, or pink light.
- Prefer optical softness and shallow depth over painted fantasy blooms.

Avoid when:

- Flowers would be unrelated decoration.
- Product labels or architecture require a clean perimeter.

### Glass Memory

Use for windows, transit, cafés, mirrors, night streets, reflective interiors, or emotionally introspective portraits.

Visual grammar:

- Create one controlled reflection layer, not many random duplicates.
- Offset the reflected face or silhouette subtly.
- Let reflected lights and environmental color cross the subject.
- Preserve the real scene's perspective and window geometry.

Avoid when:

- Reflection would conceal the only readable face.
- The generator tends to duplicate limbs or people.

### Backlit Halation

Use when the source already has sun, window light, rim light, or a plausible bright opening.

Visual grammar:

- Bloom only around bright edges and light sources.
- Use honey-gold or pale cream leakage against cool shadows.
- Keep skin dimensional and avoid flattening the frame into white fog.
- Add narrow shafts, flare fragments, or illuminated dust only when physically plausible.

Avoid when:

- There is no credible light direction and strict realism is required.
- Product colors must remain colorimetrically exact.

### Low-Angle Color Field

Use for solitary portraits, fashion, architecture, objects, flowers, or a clear open sky/wall.

Visual grammar:

- Place the camera below eye or object level.
- Use a broad cobalt, cyan, green, or charcoal field as negative space.
- Let one warm accent or foreground plant break the field.
- Keep the composition graphic but photographic.

Avoid when:

- The original pose cannot support a low viewpoint without anatomy distortion.
- The setting is essential and would be lost.

### Passing Gesture

Use for flat interiors, selfies, desks, portraits, products, fabric, hair, paper, hands, or foliage.

Visual grammar:

- Introduce movement through an existing nearby element.
- Smear fabric, hair, a hand edge, reflected light, paper, or foliage across one part of the frame.
- Keep the face, object label, or main silhouette stable.
- Use this as the safest route when the photo lacks natural depth.

Avoid when:

- The invented moving element changes the story.
- Hands are already difficult or visually ambiguous.

## Sharpness Hierarchy

Use three levels:

1. **Anchor sharpness:** recognizable face plane, eye line, hand gesture, label, or flower center
2. **Atmospheric softness:** clothing edges, hair, background, reflected light
3. **Directional motion:** foreground passersby, fabric, petals, traffic, or nearby objects

Never apply equal blur everywhere. “Dreamy” depends on contrast between readable and disappearing information.

## Color Direction

Default palette logic:

- Pick one cool field: cobalt, deep cyan, ink green, blue-black, charcoal.
- Pick one warm light family: honey, amber, coral, muted orange, flower pink.
- Preserve one native source color as an identity cue.
- Reduce miscellaneous colors rather than increasing saturation globally.
- Keep black levels chromatic, not crushed neutral black.

## Analog Texture

Use:

- fine or medium film grain
- lowered micro-contrast
- softened digital edge acuity
- highlight halation
- mild chromatic aberration near high-contrast edges
- slight imperfect color registration
- restrained vignette
- subtle scan texture

Do not use:

- heavy dust and scratches
- grunge overlays
- universal orange cast
- large fake light leaks
- crushed blacks plus over-sharpened details
- plastic skin under a blur layer

## Strength Translation

### Restrained Premium

Use one primary mechanism at low intensity. Preserve the hero and essential action while using 25–40% of the frame for subtle kinetic motion and 20–35% for quiet tonal space.

### Dream Haze

Use one primary plus an optional support mechanism. Preserve semantic identity rather than full-scene detail. Use 35–55% of the frame for visible kinetic motion veils, 15–30% for quiet space, and keep no more than two readable contextual cues.

### Experimental Memory

Use strong abstraction, movement, reflection, or doubling. Use 50–70% of the frame for large kinetic motion masses and only 10–20% for quiet tonal space while keeping one face plane, silhouette, object edge, or gesture identifiable.

## Poster Treatment

Only add when requested:

- one title of 1–6 words
- optional date, location, or one short poetic line
- small typography occupying under 12% of the frame
- edge alignment or asymmetric placement
- restrained serif, neo-grotesk, or narrow sans
- no dense magazine furniture by default

Typography should sit in existing low-information space and never cover the face, key gesture, or product recognition area.
