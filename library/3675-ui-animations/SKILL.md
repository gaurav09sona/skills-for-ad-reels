# Animations & Microinteractions Skill

## Description
Generates polished, performant animations and microinteractions for professional UIs. From subtle hover effects to complex page transitions and loading states.

## Capabilities
- Generate CSS keyframe animations and transitions
- Create Framer Motion animation variants and gestures
- Build GSAP timeline animations
- Generate scroll-triggered animations (Intersection Observer)
- Create loading skeletons, spinners, and progress indicators
- Build page transition effects for SPAs
- Generate particle effects and background animations
- Always respects `prefers-reduced-motion`

## Animation Libraries Supported
- **Framer Motion** — React spring physics, gestures, layout animations
- **GSAP** — Complex timelines, ScrollTrigger, morphing
- **CSS Animations** — Keyframes, transitions, transforms
- **Auto Animate** — Drop-in list/layout animations
- **React Spring** — Physics-based animations
- **Lottie** — After Effects animation playback
- **Three.js / R3F** — 3D scenes and animations

## Animation Categories
- **Entrance/Exit:** fade, slide, scale, flip, bounce
- **Hover:** lift, glow, color shift, underline draw, magnetic
- **Loading:** skeleton screens, spinners, progress bars, shimmer
- **Page Transitions:** crossfade, slide, morph, shared element
- **Scroll:** parallax, reveal on scroll, sticky effects
- **Data:** chart animations, counter increments, bar fills
- **Micro:** button press, toggle switch, checkbox check, like animation

## Performance Rules Applied
- Use `transform` and `opacity` only (GPU-accelerated)
- `will-change` applied sparingly and correctly
- `prefers-reduced-motion` media query always respected
- Animation duration: 150ms–400ms for UI, up to 1s for hero animations

## Usage
- "Add a smooth fade-in animation to this card on page load"
- "Create a skeleton loading screen for this dashboard"
- "Animate this navigation menu with Framer Motion"
- "Add hover microinteractions to these buttons"
- "Build a scroll-triggered reveal animation for this section"
- "Create a page transition effect for Next.js routes"
- "Generate a staggered list animation for these items"

## License
MIT
