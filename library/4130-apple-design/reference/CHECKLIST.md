# Pre-Ship Checklist

← [SKILL.md](../SKILL.md)

Run before declaring anything "Apple-style." Anything unchecked is a defect, not a preference.

---

## Typography
- [ ] SF Pro (or the closest neo-grotesque fallback) with correct optical sizing — Display above 20pt, Text below
- [ ] Tracking is size-specific: negative for large, positive for small, +0.05–0.08em for all-caps
- [ ] Leading is tight for headings (1.04–1.10), loose for body (1.35–1.45)
- [ ] Hierarchy built from weight + size + leading as a set, not size alone
- [ ] No weight below Regular 400 at 11–13pt
- [ ] Secondary/tertiary text derived from foreground opacity, not fixed grays
- [ ] One typeface family (two maximum)
- [ ] Line length ≤ 75 characters
- [ ] Tested at minimum and maximum Dynamic Type sizes — reflows, never clips

## Color
- [ ] All colors from the system palette
- [ ] Semantic colors used only for their fixed meaning (red = destructive, never emphasis)
- [ ] One accent color for interactive elements per view
- [ ] Dark mode uses the dark gray ramp, not pure black for content surfaces
- [ ] Backgrounds carry the slight cool tint, not pure neutral gray
- [ ] Gradients are analogous or monochromatic, minimum 3 stops
- [ ] Contrast: 7:1 primary text, 4.5:1 secondary, 3:1 large text and interactive boundaries
- [ ] Color is never the sole signal for any state
- [ ] Verified against protanopia / deuteranopia / tritanopia

## Layout & spacing
- [ ] Every spacing value is on the 4/8pt rhythm
- [ ] 16pt default padding; content never touches the viewport edge
- [ ] All touch targets ≥ 44 × 44pt
- [ ] Section gaps ≥ 1.5× item gaps
- [ ] List separators inset to the content edge, not the screen edge
- [ ] Body text left-aligned; centering only for dialogs, empty states, and button labels
- [ ] Bottom scroll padding clears floating chrome
- [ ] Controls positioned so their function is obvious without a label

## Shape & depth
- [ ] Corner radii from the scale (4/8/12/16/24/capsule)
- [ ] Continuous curvature, not circular arcs
- [ ] Nested radii computed as `inner = outer − padding`
- [ ] Consistent radius within each hierarchy level
- [ ] No sharp corners mixed into a rounded group
- [ ] Radius, material, and shadow all agree on the same depth level

## Materials & shadows
- [ ] Materials translucent with backdrop blur where they sit over real content
- [ ] Heavier material never sits beneath a lighter one
- [ ] Liquid Glass surfaces have edge lightening, a top specular highlight, and color bleed
- [ ] Text over glass uses full opacity + one weight heavier + extra tracking
- [ ] Glass stays neutral; color lives on solid backing surfaces
- [ ] Shadows soft, large-blurred, low-opacity, falling downward from one overhead light
- [ ] No shadow darker than the element casting it
- [ ] No shadows on text, separators, or in-flow content
- [ ] Top edges of elevated surfaces catch light
- [ ] No more than 2–3 large blurred surfaces simultaneously

## Iconography
- [ ] Uniform stroke weight matched to adjacent text weight
- [ ] Rounded caps and joins, consistent grid construction
- [ ] Optically aligned, not merely mathematically centered
- [ ] Icons scale with Dynamic Type
- [ ] Active/inactive states differ by color **and** fill variant
- [ ] App icon reads at 40pt and has light/dark/tinted variants

## Motion — UI
- [ ] Springs used for all interactive motion (damping 1.0 default, 0.8 for momentum)
- [ ] Overshoot exists only where a gesture provided momentum
- [ ] Feedback fires on press-down, not release
- [ ] All animations interruptible; interrupt reads the live on-screen value
- [ ] Velocity carried through re-targets, never hard-cut to zero
- [ ] 2D motion decomposed into independent X and Y springs
- [ ] Enter/exit paths symmetric
- [ ] Overlays anchor `transform-origin` to their trigger
- [ ] Rubber-banding at all scroll and drag boundaries
- [ ] Momentum projection before snapping, not nearest-boundary snapping
- [ ] Only `transform`, `opacity`, `filter` animated
- [ ] No `linear` easing on entrances or exits
- [ ] List entrances staggered 30–50ms
- [ ] Skeleton loaders match final dimensions — zero layout shift
- [ ] No loading indicator for operations under 300ms
- [ ] 60fps sustained (120fps on ProMotion)

## Motion — graphics / film
- [ ] Every keyframe lands on the beat grid
- [ ] 80/20 deceleration bias on primary moves
- [ ] Related elements offset 2–6 frames
- [ ] One idea per frame; one camera move per shot
- [ ] Hold of 14–30 frames after each beat lands
- [ ] Motion blur at 180° shutter
- [ ] 1–3% animated grain; no visible banding
- [ ] Shallow depth of field present
- [ ] Type held for reading time measured from when motion stops
- [ ] Shadows animate with their objects and soften with elevation
- [ ] Final logo frame pixel-identical to the static brand asset
- [ ] Loops seamless in value **and** velocity
- [ ] Reviewed at 25% speed — no jolts, pops, or velocity kinks
- [ ] Meaning survives muted
- [ ] Reduced-motion or static alternative exists

## Accessibility
- [ ] `prefers-reduced-motion` → cross-fades, no bounce, no parallax
- [ ] `prefers-reduced-transparency` → near-solid surfaces, blur removed
- [ ] `prefers-contrast: more` → defined borders, raised secondary opacity
- [ ] Focus indicators visible everywhere, never removed
- [ ] Tab order follows visual reading order
- [ ] Every gesture has a non-gesture equivalent
- [ ] Accessible labels describe actions, not appearances
- [ ] No flashing above 3Hz
- [ ] Every interactive element usable at maximum text scaling

## Final
- [ ] No anti-patterns from [docs/15](../docs/15-anti-patterns.md) present
- [ ] Every element earns its place (subtraction test applied)
- [ ] Every number is defensible — you can name why it's that value
- [ ] Tested against real content: long strings, messy photos, dense data
- [ ] It doesn't feel like a computer. It feels like an object.
