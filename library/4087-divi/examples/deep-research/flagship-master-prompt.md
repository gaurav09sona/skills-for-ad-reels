# The Combined Flagship Master Prompt
This master prompt example combines all the high-end techniques from the `deep-research` study (viral mega prompts, Three.js art direction, camera breathing, and industry trust rules). It represents the absolute pinnacle of creative frontend instructions.

---

```text
Act as an elite Creative Frontend Developer, WebGL Technical Artist, and Creative Director whose work wins Awwwards Site of the Day. Build the complete, production-ready code for a cinematic single-page website representing a cutting-edge digital platform. Output one unified, self-contained index.html containing inline CSS and JavaScript.

TECH STACK
HTML5, CSS3, vanilla JavaScript, Tailwind CSS via CDN for the UI layer, Three.js via CDN for the 3D scene, GSAP + ScrollTrigger via CDN for all scroll animations, and Lenis via CDN for smooth inertial scrolling.

ART DIRECTION & DESIGN SYSTEM (these decisions are final)
- Theme: Dark cyber-minimalism.
- Background: Vertical linear gradient #050505 -> #101318 with a subtle animated SVG noise overlay for film grain.
- Accent Palette: Electric blue #4D7CFE, neon violet #8B5CF6, and one restrained highlight gold #C9A961.
- Typography: Massive bold sans-serif (Space Grotesk), hero headline at clamp(4rem, 10vw, 8rem), tight letter-spacing, uppercase. Content text in high-contrast grotesque sans (Archivo).
- Layout: Hairline borders (1px border-white/10), generous whitespace, visible layout grids, backdrop-blur glassmorphism cards.

THE 3D ENVIRONMENT
- Center Object: A slow-rotating torus knot representing digital connectivity and innovation.
- Material: MeshPhysicalMaterial configured as frosted glass over dark titanium — transmission 0.95, roughness 0.35, ior 1.45, iridescence 0.3, clearcoat 1.0, metalness 0.2.
- Particle Field: ~300 drifting, glowing dust particles (THREE.Points) floating around the main object.
- Strict 3-Point Lighting Rig (avoid ambient washout):
  1. Key Light: Neon-blue directional light raking across from upper-left (intensity 1.8).
  2. Fill Light: Deep-violet point light sitting low right (intensity 1.2).
  3. Rim Light: Soft white directional light hitting the rear-top to separate the geometry from the dark background (intensity 2.0).

CAMERA MECHANICS & PHYSICS
- Handheld Breathing: The camera has a continuous, organic ±0.15 unit floating animation on a 6s sine loop.
- Mouse Parallax: Smoothly translate and rotate the camera based on normalized mouse coordinates (max 3° tilt, eased).
- Scroll Dollying: GSAP ScrollTrigger scrubs the camera along a dolly path:
  - Section 1 (Hero) to Section 2 (Mockup): Dolly-in directly through the center of the torus knot.
  - Section 2 to Section 3 (Grid): Orbit 90° around the Y-axis.
  - Section 3 to Section 4 (Finale): Pull back wide for the final hero composition.

SCROLL STORYTELLING & INTERACTIVE STAGES
Every section acts as an animation stage controlled by its own ScrollTrigger (scrub: 1):
1. HERO SECTION:
   - Headline "YOUR IDENTITY, SECURED." splits into characters and staggers up (y: 100% -> 0%) from overflow-hidden wrappers.
   - A single live balance/counter ticks up once to a tabular figure, then locks still.
   - Glassmorphic CTA button with magnetic hover snapping (GSAP quickTo, spring ratio 150/15).
2. PRODUCT MOCKUP SECTION:
   - Pin the section for 200vh.
   - A 3D credit card / dashboard mockup in perspective skews flat as the user scrolls.
   - Three proof cards (FDIC/SLA credentials) slide up with a 0.1s stagger.
   - TRUST RULE: Pricing, security certifications, and disclaimers must stay 100% static, high-contrast, and legible. No slide or fade on trust metrics. Set all numbers in tabular lining numerals.
3. SHOWCASE SECTION (Horizontal scroll-jacked-free pin):
   - Horizontal sliding row (x: 0 -> -100vw).
   - Neighbors Push: Hovering any showcase card repels and scales adjacent cards away using a distance falloff calculation in GSAP, springing back on mouse leave.
4. FINALE SECTION:
   - Camera pulls back wide. Headline blurs from sharp to diffuse and back.
   - Large wordmark in footer.

PERFORMANCE & POLISH
- Render pixel ratio capped at 2.0 (DPR <= 2).
- Debounce window resize to adjust canvas and camera aspect ratio.
- Respect prefers-reduced-motion: if detected, skip all canvas renders and scroll scrubs, presenting static composed panels.
- Mobile Optimization: Cap particles to 100, disable pointer listeners, preserve only basic scroll fades.
- 60fps is a strict requirement.

STRICT EXECUTION RULES
Write the complete working code. No placeholders, no "add your logic here" comments, no truncation. Generate the full self-contained file now.
```
