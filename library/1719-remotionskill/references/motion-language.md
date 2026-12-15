# Motion Language Reference

Use this reference to define coherent, art-directed movement.

## 1. Motion vocabulary

Select a small vocabulary and repeat it consistently.

Possible vocabularies:

### Editorial precision

- fast linear setup;
- smooth deceleration;
- masks and crops;
- little overshoot;
- clean cuts;
- restrained scale.

### Soft physicality

- gentle spring settling;
- rounded paths;
- subtle squash;
- soft opacity;
- layered parallax.

### Mechanical system

- stepped movement;
- snapping alignment;
- grid-based translation;
- rotational locks;
- synchronized ticks.

### Cinematic restraint

- slow camera;
- long holds;
- depth and focus;
- selective reveal;
- minimal object motion.

### Playful elasticity

- anticipation;
- overshoot;
- follow-through;
- short stagger;
- shape morphing.

Do not mix all vocabularies.

## 2. Motion tokens

Example:

```ts
export const motion = {
  duration: {
    micro: 5,
    quick: 9,
    standard: 15,
    deliberate: 24,
    cinematic: 45,
  },
  stagger: {
    tight: 2,
    standard: 4,
    loose: 7,
  },
  distance: {
    small: 16,
    medium: 48,
    large: 120,
  },
};
```

## 3. Entry patterns

Use entry patterns based on meaning:

- Reveal from mask: discovery, unveiling, editorial
- Slide: spatial continuation
- Scale from shared origin: emergence, focus
- Blur to sharp: attention or memory
- Draw-on line: construction or process
- Wipe by existing object: transition motivated by content
- Character stagger: expressive typography
- Clip expansion: interface panel opening

Avoid default opacity-plus-upward-translation for every element.

## 4. Exit patterns

An exit should either:

- clear space;
- transfer attention;
- transform into the next scene;
- accelerate the edit;
- conclude a thought.

Useful exits:

- continue in the current direction;
- collapse into the next focal object;
- mask away;
- fade only after movement completes;
- cut at peak motion;
- dissolve for emotional softness.

## 5. Shared-element transitions

A shared element can preserve continuity:

- a dot becomes a chart point;
- a card becomes a product window;
- a word becomes a button label;
- a line becomes an axis;
- a logo shape becomes a transition mask;
- a screenshot crop expands into full UI.

Plan shared elements in the storyboard. Do not improvise them after scenes are complete.

## 6. Easing strategy

Map easing to intent:

- precise UI: controlled cubic bezier;
- natural settling: damped spring;
- energetic reveal: fast acceleration and strong deceleration;
- cinematic camera: long ease-in-out;
- mechanical: near-linear or stepped;
- exit: accelerated curve;
- attention pulse: low-amplitude ease-in-out.

Avoid exaggerated overshoot on text and logos.

## 7. Multiple properties

Do not animate all properties on the same curve.

Example:

- opacity may finish early;
- translation may continue;
- scale may settle last;
- blur may clear quickly;
- shadow may arrive after the object establishes.

This creates dimensionality without adding extra effects.

## 8. Choreography

Order movement by importance:

1. context or stage;
2. primary subject;
3. supporting information;
4. micro-detail.

Or reverse the order deliberately to create a reveal.

Avoid simultaneous entrance of all elements unless the scene is meant to hit as one graphic statement.

## 9. Rhythm

A good sequence alternates:

- action and hold;
- density and simplicity;
- large movement and micro movement;
- loud and quiet audio;
- full frame and close detail.

Continuous motion causes fatigue and weakens emphasis.

## 10. Camera

### Camera moves should have a reason

- push in: increased importance or intimacy;
- pull out: reveal context;
- pan: follow a process or relationship;
- orbit: examine a dimensional object;
- rack focus: transfer attention;
- handheld movement: urgency or human texture.

### Camera rules

- keep a stable horizon unless disruption is intentional;
- do not animate camera and every object at once;
- use lower-frequency motion than object animation;
- give the camera time to settle;
- avoid motion sickness in vertical content;
- preserve text readability.

## 11. Motion blur

Motion blur can add polish but can also reduce clarity.

Use it when:

- movement is fast enough to justify it;
- text remains legible;
- rendering is stable;
- the visual style benefits from softness.

Do not use it to hide rough timing.

## 12. Looping

For loops:

- make the first and last states compatible;
- hide the seam during fast movement, occlusion, or a repeated rhythm;
- avoid a pause at the loop point unless designed;
- ensure audio loops cleanly;
- test several repetitions.

## 13. Motion critique

Watch only the silhouette of the scene mentally:

- Is the focal movement obvious?
- Is anything moving without purpose?
- Does the eye know where to go?
- Does the scene settle?
- Is the next scene connected?
- Are heavy objects moving too lightly?
- Are small objects moving too slowly?
- Is there enough rest?

Remove motion before adding more.

## 14. Human craft — anti-AI motion

For the full anti-AI checklist, timing variation rules, split property curves, hold durations,
editorial cut guidance, and revision priority, load `references/human-animation.md`.

Quick veto: if every element uses the same entrance, spring, and duration, the motion is not ready.
