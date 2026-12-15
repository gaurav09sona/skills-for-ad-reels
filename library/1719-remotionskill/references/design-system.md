# Design System Reference

Use this reference when defining the visual language of a Remotion video.

## 1. Start with communication

Before selecting fonts or colors, define:

- What is the single most important message?
- What should the viewer feel?
- What should the viewer remember?
- What action should follow?

The design system must amplify those answers.

## 2. Frame margins

Starting points:

### 1920×1080

- Conservative frame margin: 120 px horizontal, 90 px vertical
- Bold editorial frame margin: 150–200 px
- Full-bleed imagery may extend to the edge, but essential content should not.

### 1080×1920

- Horizontal safe margin: 72–96 px
- Top safe margin: 140–220 px depending on platform
- Bottom safe margin: 220–320 px depending on captions and platform controls

### 1080×1080

- Safe margin: 80–110 px

Adapt these based on platform overlays and the composition.

## 3. Grid systems

Useful grids:

- 12-column grid for interface and editorial layouts
- 6-column grid for vertical video
- 4-column grid for simple social scenes
- Baseline grid of 8 or 12 px
- Modular spacing scale based on 8 px, 10 px, or 12 px

Do not display a visible grid. Use it to create relationships.

## 4. Type scale

A type scale should create obvious hierarchy.

Example for 1920×1080:

```ts
export const typeScale = {
  micro: 22,
  label: 28,
  body: 42,
  bodyLarge: 54,
  h3: 72,
  h2: 104,
  h1: 148,
  display: 196,
};
```

Example for 1080×1920:

```ts
export const typeScale = {
  micro: 24,
  label: 30,
  body: 42,
  bodyLarge: 52,
  h3: 68,
  h2: 92,
  h1: 126,
  display: 158,
};
```

Use fewer sizes in an actual video. A compact system is stronger.

## 5. Line length

- Display headlines: often 8–25 characters per line
- Supporting copy: often 25–45 characters per line
- Captions: often 20–38 characters per line
- Avoid narrow columns that create awkward one-word lines.
- Avoid wide paragraphs that resemble a slide deck.

## 6. Type pairing

Pair by contrast, not similarity.

Examples:

- expressive grotesk display + neutral sans body;
- editorial serif display + precise sans body;
- geometric sans display + mono labels;
- one family with strong weight contrast when brand restraint matters.

Avoid:

- two similar sans-serif families;
- more than one highly expressive family;
- novelty fonts for body copy;
- fake bold or fake italic.

## 7. Optical typography

Check:

- cap-height alignment;
- punctuation hanging;
- visual centering of asymmetric words;
- numeral width;
- logo-to-type alignment;
- line-height after font loading;
- large type near frame edges;
- text masks that crop descenders or accents.

## 8. Color roles

Define roles, not a bag of swatches:

```ts
export const color = {
  canvas: "#...",
  surface: "#...",
  surfaceRaised: "#...",
  text: "#...",
  textMuted: "#...",
  border: "#...",
  accent: "#...",
  accentText: "#...",
  success: "#...",
  warning: "#...",
  danger: "#...",
};
```

Not every role must appear in every video.

## 9. Contrast

- Primary copy must remain readable during motion.
- Text over video should use a deliberate treatment: gradient scrim, blur panel, shadow, stroke, or
  re-framing.
- Avoid low-contrast gray-on-gray interfaces.
- Fine lines need greater contrast than large shapes.
- Motion blur and scaling can reduce perceived contrast.

## 10. Shape language

Define:

- corner radius;
- border weight;
- shadow softness;
- icon stroke;
- card proportions;
- line cap style;
- mask geometry.

Avoid mixing sharp editorial frames, pill-shaped UI, bubbly illustration, and industrial line art
without a concept connecting them.

## 11. Shadow and light

Use shadows to communicate hierarchy or depth, not decoration.

A cohesive system may have:

- one ambient shadow;
- one elevated shadow;
- one inset or highlight style.

Keep light direction consistent.

For premium cinematic work, use fewer but larger, softer lighting effects. For crisp editorial work,
use little or no shadow.

## 12. Texture

Texture can prevent sterile digital surfaces, but it should be subtle.

Possible roles:

- grain to unify footage and graphics;
- paper texture for collage;
- scanlines for a technical world;
- noise to soften gradients;
- halftone to support editorial energy.

Do not add texture that competes with text or causes compression artifacts.

## 13. Interface framing

For UI videos:

- show enough context to understand the workflow;
- crop irrelevant navigation;
- keep the important action near the visual center;
- use a device frame only when device context matters;
- avoid extreme perspective;
- preserve crisp text;
- use cursor motion sparingly and realistically;
- do not highlight several interface regions at once.

## 14. Aspect-ratio recomposition

### Landscape to vertical

Do not merely scale down.

Instead:

- stack horizontal groups;
- shorten copy;
- enlarge type;
- crop screenshots to the active area;
- simplify side-by-side comparisons;
- turn wide charts into progressive reveals;
- move secondary information to a later beat;
- reduce the number of simultaneous elements.

### Landscape to square

- center the narrative, not necessarily every object;
- reduce wide edge-to-edge movement;
- use a stronger central grid;
- watch top and bottom crowding.

## 15. Design-frame checklist

Before animation, inspect a still and ask:

- Is the focal point immediate?
- Is the message readable at 25% scale?
- Does the palette have a clear hierarchy?
- Are alignments intentional?
- Are margins confident?
- Does the frame look specific to the brand?
- Is anything included only to fill space?
- Could the frame work as a poster?

A weak still will not become a strong scene through animation.
