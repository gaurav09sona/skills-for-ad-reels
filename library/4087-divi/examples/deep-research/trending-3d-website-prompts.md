# Trending Prompts: 3D Animated Websites, Parallax & High-End Landing Pages

51 copy-paste prompts for generating beautiful animated websites (3D scenes, parallax,
scroll storytelling, cinematic movie-like experiences) with AI tools — Claude, ChatGPT,
Gemini, Cursor, Lovable, v0, Framer AI, Builder.io Fusion — plus the video and frame
assets that make them look good. Collected 2026-07-04 from trending posts on X, Reddit
discussions, and prompt libraries/guides surfaced by this repo's scraper. Prompts are
quoted verbatim from their sources with attribution; entries marked *synthesized* were
written in this repo from the sourced techniques.

**Industry-specific prompts** live in [`industries/`](industries/) — 15 categories
(e-commerce, banking, insurance, B2B retail, B2B services/IT, real estate &
architecture, travel & hospitality, automotive, healthcare, education, agencies,
SaaS, events, fitness & wellness, legal): see the
[industries index](industries/README.md).

> **Why these work** — the top r/threejs thread on this topic
> ([discussion](https://www.reddit.com/r/threejs/comments/1u860h0/spent_two_weekends_trying_to_get_ai_to_build_one/))
> found that AI writes Three.js code fine; prompts fail when art direction is
> undecided. "Cinematic", "premium", "atmospheric" are vibes, not specs. The best
> prompts below decide everything: lighting, camera, materials, timing, palette.

---

## Flagship: the merged "best prompt"

*Synthesized in this repo from #1 (viral mega prompt), the r/threejs thread's
art-direction lesson, and the section-as-animation-stage technique (#24).*

```text
Act as a world-class creative frontend developer and 3D technical artist whose work wins
Awwwards Site of the Day. Build the complete, production-ready code for a cinematic 3D
single-page website. Output one self-contained index.html (inline CSS + JS).

TECH STACK
HTML5, CSS3, vanilla JavaScript, Tailwind CSS via CDN for the UI layer, Three.js via CDN
for the 3D scene, GSAP + ScrollTrigger via CDN for all scroll animation, Lenis via CDN
for smooth inertial scrolling.

ART DIRECTION (these decisions are final — do not average them into something generic)
Theme: dark cyber-minimalism. Background: vertical gradient #050505 → #101318 with a
subtle animated grain overlay. Accent palette: electric blue #4D7CFE and violet #8B5CF6
only. Typography: massive bold sans-serif (Inter or Space Grotesk), hero headline at
clamp(4rem, 12vw, 10rem), tight letter-spacing, uppercase.

THE 3D SCENE
Center a slow-rotating torus knot as the hero object. Material: MeshPhysicalMaterial
tuned as frosted glass over dark metal — transmission 0.9, roughness 0.35, ior 1.4,
iridescence 0.3, clearcoat 1.0. Surround it with a field of ~400 drifting particles.
Lighting is a strict 3-point rig: key = neon-blue directional light raking across from
upper-left; fill = deep-violet point light low right; rim = white back light separating
the object from the background. No ambient washout.

CAMERA CHOREOGRAPHY
The camera breathes — a continuous ±0.15 unit float on a 6s sine loop, plus subtle
mouse-driven X/Y parallax (max 3° tilt, eased). On scroll, GSAP scrubs the camera along
a dolly path: it pushes through the torus knot between section 1 and 2, orbits 90°
around it during section 3, and pulls back wide for the finale.

SCROLL STORYTELLING — each section is an animation stage with its own ScrollTrigger:
1. HERO — headline "WE BUILD DIGITAL REALITIES" splits in per-letter stagger reveal;
   glassmorphic CTA button with magnetic hover.
2. SERVICES — three glass cards (backdrop-blur, 1px white/10 border) slide up with
   0.1s stagger while the camera passes through the knot.
3. SHOWCASE — horizontal scroll-jacked-free pin: content translates X as the user
   scrolls Y; 3-layer parallax (background gradient 0.2x, particles 0.5x, cards 1x).
4. FINALE — camera pulls back, headline fades in with a blur-to-sharp transition,
   footer with oversized wordmark.
All content layers use backdrop-blur glassmorphism so the 3D scene stays visible.

PARALLAX RULES
Never hijack native scroll — Lenis smooths it, ScrollTrigger scrubs off it (scrub: 1).
Every layer moves at a distinct depth ratio. Mouse parallax and scroll parallax combine
additively but clamped.

PERFORMANCE & POLISH
Antialiasing on, renderer pixel ratio capped at 2, canvas resizes on window resize.
Respect prefers-reduced-motion: replace scroll scenes with static composed frames.
On mobile: simplify particle count to 120, disable mouse parallax, keep the scroll story.
60fps is a requirement, not a wish.

STRICT EXECUTION
Write the complete working code. No placeholders, no "add your logic here" comments,
no truncation. Generate the full self-contained file now.
```

---

## Full 3D scene builders

### 1. The viral "mega prompt" — 3D digital agency landing page

**Source:** [@alex_prompter on X](https://x.com/alex_prompter/status/2024801744866394463)
(Feb 2026 — 50.8K views, 563 likes, 1.2K bookmarks). Written for Gemini but works in any
code-capable model.

```text
Act as a world-class Creative Frontend Developer and 3D Technical Artist. Your objective
is to write the complete, production-ready code for a cutting-edge 3D digital agency
landing page that will render flawlessly inside this web canvas preview.

TECH STACK AND SETUP
Use HTML5, CSS3, Vanilla JavaScript, Tailwind CSS via CDN for the UI overlay, Three.js
via CDN for the 3D environment, and GSAP via CDN for smooth scroll animations. Output
everything into a single unified index.html block containing the inline CSS, the HTML
structure, and the JavaScript logic.

THE 3D SCENE AND AESTHETIC
The theme is Dark Mode Cyber-Minimalism. The background should be a deep, rich dark
gradient from almost black to very dark charcoal. The central 3D object must be a
slow-rotating, complex geometric shape like a Torus Knot to represent digital innovation.

MATERIALS AND LIGHTING
Apply a MeshPhysicalMaterial to the object. It must look like high-end frosted glass and
dark metal. Include high roughness, high transmission for the glass effect, and slight
iridescence. Implement a strict 3-point lighting setup. Add a strong neon blue
directional light cutting across the object, a deep purple point light filling the
shadows, and a subtle rim light to separate the object from the background.

CAMERA PHYSICS AND ANIMATION
The camera should have a slight, continuous floating animation simulating a handheld
feel or breathing. When the user scrolls the page, use GSAP to animate the camera
Z-position and rotation, pushing the user visually through or around the 3D object.

FRONTEND UI AND TYPOGRAPHY
Overlay the 3D canvas with a fixed position HTML layer using Tailwind. The Hero Section
must feature massive, bold sans-serif typography with the headline WE BUILD DIGITAL
REALITIES and a sleek glassmorphic call-to-action button. As the user scrolls, fade in
clean, minimalist text blocks detailing services like Strategy, 3D Web, and AI
Integration. Use backdrop-blur glassmorphism for all content cards so the 3D background
remains visible behind the text.

STRICT EXECUTION RULES
Write the complete, working code. Do not use placeholders, and do not leave comments
telling me to add setup code later. Ensure the canvas resizes dynamically using window
resize event listeners. Make the Tailwind UI mobile-friendly. Enable antialiasing on the
WebGLRenderer and set the pixel ratio properly for high-resolution displays. Generate
the complete self-contained code now.
```

### 2. 3D parallax website from a reference site

**Source:** [DocsBot AI prompt library](https://docsbot.ai/prompts/technical/3d-parallax-website).
Swap in any reference URL you want to emulate.

```text
Create a complete, visually stunning website that incorporates advanced design elements
including 3D graphics, parallax scrolling effects, zoom animations, and hyper-realistic
3D motion graphics. This website should have multiple distinct sections, each
stylistically cohesive and inspired by the provided reference site: [REFERENCE URL].

Carefully analyze every detail of the referenced website to replicate its visual style,
font choices, layout, and interactive elements. Pay close attention to typography, color
schemes, spacing, and all UI components. Ensure smooth transitions and intuitive
navigation across sections.

Since media assets are not yet provided, design the structure and placeholders
accordingly to accommodate future content uploads seamlessly.

# Steps
1. Thoroughly analyze the provided link to understand the design framework, font
   selections, and types of interactive 3D and parallax components.
2. Construct the website layout mirroring the reference's multi-section format.
3. Implement 3D elements and hyper motion graphics using appropriate web technologies
   (e.g., WebGL, Three.js) to achieve high-quality visuals and interactivity.
4. Integrate parallax scrolling and zoom effects for dynamic user experience.
5. Use placeholder elements for images and media that will be uploaded later.
6. Ensure the overall design is responsive and visually coherent on various devices and
   screen sizes.

# Output Format
Provide the complete source code for the website, including HTML, CSS, JavaScript, and
any dependency configurations. Include detailed comments explaining the implementation
of key features such as 3D graphics and parallax effects. The code should be ready for
media integration and deployment upon receiving assets.

# Notes
- Maintain clean, modular code to facilitate future media additions.
- Ensure cross-browser compatibility and optimal performance despite the heavy 3D content.
- Recreate typography and UI elements as closely as possible to the reference link.
- Prioritize user experience with smooth animations and intuitive navigation.
- Do not incorporate any actual media files since they are not yet provided; use
  descriptive placeholders instead.
```

### 3. Full SaaS landing page with scroll animations ("Vela")

**Source:** [MindStudio — How to Build Animated 3D Websites with Claude Code](https://www.mindstudio.ai/blog/animated-3d-websites-claude-code-ai-video-generation)
(Mar 2026). Written as a Claude Code project brief.

```text
Create a single-page landing page for a fictional SaaS product called Vela. The page
should have: a full-bleed video background in the hero section (I'll drop in a file
called hero.mp4), a headline and subheadline centered over the video, a scroll-triggered
section where three feature cards animate in sequentially from the bottom, a horizontal
scroll section showcasing a product timeline, and a contact section at the bottom. Use
GSAP and ScrollTrigger for all animations. Style it dark, minimal, and premium — dark
navy background, white text, subtle blue accents. No frameworks. Plain HTML, CSS, and
JavaScript.
```

---

## Scroll & parallax effect prompts

### 4. Apple-style scroll-scrubbed image sequence (the "Adaline effect")

**Source:** [Builder.io — Create a 3D scrolling animation with GSAP and Veo 3](https://www.builder.io/blog/3d-gsap)
(Steve Sewell). Pair with a numbered frame sequence.

```text
use the gsap to create a zooming out effect on scroll.
use this sequence of jpegs as your keyframes.
the filenames end in numeric sequence -- follow them.
this should be scroll triggered when user scrolls down the page, until the animation
completes, then normal scrolling resumes.
here are the keyframe jpegs from last to first. use the final three digit number to
order them:
[FRAME URL -001.jpg]
...
[FRAME URL -280.jpg]
```

### 5. Swap the image sequence for AI-video frames

**Source:** same Builder.io article — used to feed a Veo 3 clip into the scroll animation.

```text
Please replace the current images with frames from this video instead [paste video url]
Extract the frames in advance and then use them for the same scroll animation we have
currently
```

### 6. Staggered scroll-in feature cards (GSAP ScrollTrigger)

**Source:** [MindStudio guide](https://www.mindstudio.ai/blog/animated-3d-websites-claude-code-ai-video-generation).

```text
When the features section scrolls into view, animate each card so it fades in and slides
up from 40px below its final position, staggered 0.15s apart. Use GSAP ScrollTrigger.
Trigger when the top of the section hits 80% of the viewport height.
```

### 7. Pinned scroll story (300vh product walkthrough)

**Source:** [MindStudio guide](https://www.mindstudio.ai/blog/animated-3d-websites-claude-code-ai-video-generation).

```text
Pin the product demo section for a scroll distance of 300vh. As the user scrolls through
the pinned section, animate three steps sequentially: first, the dashboard mockup fades
in; second, a highlight ring appears on the key metric; third, a results card slides in
from the right. Each step should trigger at equal intervals through the 300vh scroll
distance.
```

### 8. Mouse-tracking 3D tilt cards

**Source:** [MindStudio guide](https://www.mindstudio.ai/blog/animated-3d-websites-claude-code-ai-video-generation).

```text
Add a mouse-tracking 3D tilt effect to the feature cards. When the user moves their
mouse over a card, the card should tilt toward the cursor by up to 15 degrees on both
axes. Use JavaScript to calculate the tilt based on cursor position within the card.
Add a subtle specular highlight that follows the cursor.
```

### 9. Three.js particle field hero

**Source:** [MindStudio guide](https://www.mindstudio.ai/blog/animated-3d-websites-claude-code-ai-video-generation).

```text
Add a Three.js particle field to the hero section. Create 2,000 small white particles
distributed randomly in a sphere of radius 5 units. Rotate the sphere slowly on the Y
axis. Position the Three.js canvas behind the video overlay but above the video itself.
```

### 10. Accessibility: reduced-motion fallback

**Source:** [MindStudio guide](https://www.mindstudio.ai/blog/animated-3d-websites-claude-code-ai-video-generation).
Append to any of the prompts above.

```text
If the user has prefers-reduced-motion enabled, hide the video and show the poster image
instead. Add the appropriate CSS media query.
```

### 11. The copy-paste technique: adopt any CodePen 3D effect

**Source:** [Builder.io — Vibe code immersive 3D effects in one prompt](https://www.builder.io/blog/3d-planet)
(Steve Sewell). Paste the prompt, then the raw Three.js/CSS code from any CodePen —
LLMs translate it into your stack and component structure.

```text
Add this 3D animation to the hero.

[paste the CodePen source code]
```

### 12. Natural-language remix of a 3D effect

**Source:** same Builder.io article — iterate on an integrated effect conversationally.

```text
Instead of the 3D animation looking like a planet, make it look like a galaxy.
```

---

## Hero section prompts

### 13. Animated hero (typing headline + floating mockup)

**Source:** [TISA-TECH — 40+ Best Prompts for AI Website Design 2026](https://www.tisatech.in/blog/best-prompts-for-website-design/).

```text
Design a hero section for an AI startup with a large bold headline that types itself out
word by word, a subheadline below, two buttons for Get Started and Watch Demo, and an
animated dashboard mockup floating on the right side. The background should have subtle
moving gradient blobs in purple and pink.
```

### 14. 3D hero with glassmorphism

**Source:** [TISA-TECH](https://www.tisatech.in/blog/best-prompts-for-website-design/).

```text
Create a hero section with a rotating 3D shape on the right side using CSS animations, a
strong headline on the left, two buttons, and a small stats row at the bottom showing
user count, revenue, and rating. Use a glassmorphism style with frosted glass cards and
a gradient background.
```

### 15. Video background hero

**Source:** [TISA-TECH](https://www.tisatech.in/blog/best-prompts-for-website-design/).

```text
Build a fullscreen hero section with a looping background video placeholder, a dark
overlay for readability, centered headline and subheadline in white, and a single ghost
button with a play icon. Add a scroll down arrow that bounces slowly at the bottom.
```

### 16. Split-screen hero

**Source:** [TISA-TECH](https://www.tisatech.in/blog/best-prompts-for-website-design/).

```text
Create a split screen hero section. The left half has a headline subheadline and CTA
button on a solid black background. The right half has a high quality product photo with
a soft shadow on a cream background. Use a modern sans serif font and add a small badge
above the headline saying New for 2026.
```

### 17. Minimalist hero (typography-first)

**Source:** [TISA-TECH](https://www.tisatech.in/blog/best-prompts-for-website-design/).

```text
Design a very minimal hero section with just a one line headline in huge typography, a
small descriptive line below it, and one underlined text link as the CTA. Use a lot of
whitespace, a single thin horizontal line as separator, and a monochrome black on white
look.
```

---

## Full-site prompts (portfolios, agencies, SaaS)

### 18. Framer AI: 4-page agency site with scroll animations

**Source:** [TISA-TECH](https://www.tisatech.in/blog/best-prompts-for-website-design/).

```text
Framer, create a 4 page agency website. Pages are home work about and contact. Use
scroll triggered animations on every section. Add a custom cursor that grows when
hovering links. Use a bold black and yellow color scheme. Include smooth page
transitions.
```

### 19. Framer AI: magazine-scroll portfolio with parallax

**Source:** [TISA-TECH](https://www.tisatech.in/blog/best-prompts-for-website-design/).

```text
Framer, design a portfolio site with a magazine style scroll. Each project gets a
fullscreen reveal with horizontal scroll inside. Add parallax on images and stagger
animation on text. Use a serif headline font and a clean sans serif body font.
```

### 20. Dark-theme developer portfolio (terminal aesthetic)

**Source:** [TISA-TECH](https://www.tisatech.in/blog/best-prompts-for-website-design/).

```text
Generate a dark themed developer portfolio. Include terminal style hero where text types
itself, projects section with code preview cards, tech stack icons grid, GitHub
contribution graph embed, blog posts list, and a contact section with copy email button.
Use black background, neon green accents, and a monospace font.
```

### 21. Designer portfolio with hover gallery

**Source:** [TISA-TECH](https://www.tisatech.in/blog/best-prompts-for-website-design/).

```text
Build a one page portfolio for a UI UX designer fresher from Jaipur. Include a personal
hero with name and tagline, about section with photo and short bio, skills grid with
progress bars, projects masonry gallery with hover effects showing project name,
education timeline, and contact form with email and Instagram links. Use a soft pastel
theme.
```

### 22. High-converting SaaS landing page

**Source:** [TISA-TECH](https://www.tisatech.in/blog/best-prompts-for-website-design/).

```text
Design a high converting SaaS landing page for an AI invoicing tool called Bill Buddy.
Include hero with headline and subheadline, social proof logos strip, three feature
blocks with icons, a comparison table against competitors, pricing section with three
tiers, customer testimonials, FAQ accordion, and footer. Use a fresh modern style with
white background, electric blue accents, and rounded corners everywhere.
```

---

## AI video/asset prompts (hero backgrounds & 3D scenes)

### 23. Cinematic looping hero background video

**Source:** [MindStudio guide](https://www.mindstudio.ai/blog/animated-3d-websites-claude-code-ai-video-generation).
For Runway / Sora / Kling / Veo. Their rule: be specific about mood, motion, and color.

```text
Slow-moving dark blue and violet fluid geometry, smooth looping motion, cinematic depth
of field, high-contrast dark background, no text, no faces, photorealistic lighting,
6 seconds
```

### 24. Veo 3 scroll-sequence video (camera pull-back reveal)

**Source:** [Builder.io GSAP + Veo 3 article](https://www.builder.io/blog/3d-gsap).
Generates the raw footage for prompt #4's scroll scrub. Feed a storyboard image as
reference.

```text
here is a photo of a timeline of another video. it shows a landscape and then pans out
(like the camera is moving backwards) until eventually you end up in a room with the
doors closing in front of you. the doors and room were behind you but the camera backs
up until they are in front. those images in the screenshot are in order.
please recreate a video like this - a landscape that zooms out, but make it a totally
different landscape. make it a dark cyberpunk city street with neon lights. the camera
pans out (like the camera is backing up) until you end up in a room with doors closing
in front of you
```

### 25. 360° environment for an immersive scroll story

**Source:** [Codrops — Interactive Storytelling for the Web](https://tympanus.net/codrops/2026/04/20/interactive-storytelling-for-the-web-building-immersive-stories-with-timelines-3d-and-layered-scenes/)
(Apr 2026). Image-model prompt (Nano Banana Pro) mapped onto a sphere around the viewer.

```text
Create a futuristic interior in a moon pod with a monitor showing the Earth. No people.
Outside the window, it should be very dark, almost like a cave. Equirectangular 360
projection.
```

---

## Movie-like storytelling prompts

Cinematic, scroll-driven narrative sites — the "website as a short film" genre that
keeps going viral on Instagram and X. The r/threejs community
[identified the three trending archetypes](https://www.reddit.com/r/threejs/comments/1u860h0/spent_two_weekends_trying_to_get_ai_to_build_one/):
nature environments that open up as you scroll, car reveals lit like commercials, and
biotech scenes floating in a glowing void. The prompts below cover the generator, the
archetypes, and the film-style assets.

### 26. The atmosphere-first landing page generator (meta-prompt)

**Source:** [r/PromptEngineering — "I made a prompt to generate unique beautiful landing pages every time"](https://www.reddit.com/r/PromptEngineering/comments/1p5ztk4/i_made_a_prompt_to_generate_unique_beautiful/)
(u/JCodesMore, 171↑, 99% upvoted, 38 comments). Feed this to any LLM; it writes a
three-paragraph, emotion-driven landing page prompt with "a complete narrative arc in
one scrolling experience" — then paste that into v0 / AI Studio / Claude.

```text
Generate a ONE-PAGE LANDING PAGE creation prompt using a RANDOMLY SELECTED design style
from the following list, or choose your own style if you identify something more
suitable that's not listed. IMPORTANT: Use a random selection method - any method that
ensures variety. DO NOT default to Neobrutalist or any particular favorite. Actually
randomize your selection.

**Available Design Styles (not limited to these - feel free to identify and use other
professional styles):**
- Neobrutalist (raw, bold, confrontational with structured impact)
- Swiss/International (grid-based, systematic, ultra-clean typography)
- Editorial (magazine-inspired, sophisticated typography, article-focused)
- Glassmorphism (translucent layers, blurred backgrounds, depth)
- Retro-futuristic (80s vision of the future, refined nostalgia)
- Bauhaus (geometric simplicity, primary shapes, form follows function)
- Art Deco (elegant patterns, luxury, vintage sophistication)
- Minimal (extreme reduction, maximum whitespace, essential only)
- Flat (no depth, solid colors, simple icons, clean)
- Material (Google-inspired, cards, subtle shadows, motion)
- Neumorphic (soft shadows, extruded elements, tactile)
- Monochromatic (single color variations, tonal depth)
- Scandinavian (hygge, natural materials, warm minimalism)
- Japandi (Japanese-Scandinavian fusion, zen meets hygge)
- Dark Mode First (designed for dark interfaces, high contrast elegance)
- Modernist (clean lines, functional beauty, timeless)
- Organic/Fluid (flowing shapes, natural curves, sophisticated blob forms)
- Corporate Professional (trust-building, established, refined)
- Tech Forward (innovative, clean, future-focused)
- Luxury Minimal (premium restraint, high-end simplicity)
- Neo-Geo (refined geometric patterns, mathematical beauty)
- Kinetic (motion-driven, dynamic but controlled)
- Gradient Modern (sophisticated color transitions, depth through gradients)
- Typography First (type as the hero, letterforms as design)
- Metropolitan (urban sophistication, cultural depth)

**Instructions:**
After selecting a design style (either from the list or your own professional choice),
create a ONE-PAGE LANDING PAGE prompt that is EXACTLY THREE PARAGRAPHS. Focus intensely
on conveying the FEELING and ATMOSPHERE of the chosen style:

Paragraph 1: State the chosen style(s) and ask the AI to conceive an innovative
business/service concept for a SINGLE-PAGE landing page. Describe the core emotional
qualities and feeling this style evokes - what mood should visitors experience as they
arrive? How should the visual hierarchy and flow make them feel as they scroll through
this single cohesive page? Include a note to incorporate colorful elements as
appropriate to enhance the design's emotional impact.

Paragraph 2: Explain the design philosophy through the lens of emotion and user
experience. How should typography feel - authoritative, welcoming, cutting-edge? What
sensation should interactions and animations create - smooth and liquid, snappy and
precise, gentle and organic? Describe how the single-page journey should emotionally
progress from first impression through final call-to-action, creating a complete
narrative arc in one scrolling experience.

Paragraph 3: Provide abstract reference points that capture this aesthetic's essence -
think about the feeling of certain types of spaces, cultural movements, artistic
periods, architectural styles, or design philosophies that embody this aesthetic.
Reference the emotional qualities of premium experiences, sophisticated environments,
or refined craftsmanship that should inspire the design. Explain how these abstract
references should influence the emotional quality and visual sophistication of the
final single-page design, without naming specific brands or platforms.

The generated prompt must emphasize this is ONE COHESIVE LANDING PAGE with a single
scrolling experience. Focus on feeling, atmosphere, and abstract quality references
rather than technical details or specific examples. Keep all references conceptual and
high-level to allow for maximum creative interpretation.
```

### 27. Nature world-reveal scroll story — *synthesized*

*The Instagram-viral archetype: a landscape that opens up around the visitor as they
scroll. Art direction fully decided per the r/threejs thread's lesson; structure follows
Codrops/Instorier's structure–motion–interaction framework.*

```text
Act as a creative director and Three.js developer building a scroll-driven story
website called ROOTS, for a fictional reforestation project. The entire site is one
continuous camera journey through a stylized forest — the visitor is walking INTO the
world, not reading a page. Output one self-contained index.html using Three.js, GSAP
ScrollTrigger (scrub: 1) and Lenis via CDN.

THE JOURNEY (five chapters, each pinned ~150vh, camera moves on a smooth spline path):
1. DAWN — camera low in fog between silhouetted pines; cold blue-grey palette (#8FA8B8
   fog, #1C2B33 trees); title fades in letter by letter like a film opening.
2. CANOPY — camera rises through branches; god-rays (volumetric light shafts) break
   through; palette warms to amber #E8A94A; a stat counter animates as it enters view.
3. CLEARING — camera settles in a glade; 300 drifting pollen particles catch the light;
   two glassmorphic story cards slide in from the sides, pinned while text swaps.
4. NIGHT — palette dips to deep indigo #141A33 with firefly particles; ambient text
   ("what we lose") appears in small serif type — the emotional low point of the arc.
5. REGROWTH — dawn returns brighter; saplings scale up from the ground stagger-style;
   final CTA rises with a slow blur-to-sharp reveal.

MOOD RULES: fog everywhere (scene fog + soft particle sprites), camera drift ±0.1 units
even when idle (never static), all motion eased with power2 curves — nothing linear,
nothing snappy. The emotional pacing is calm → wonder → intimacy → loss → hope.
Mouse moves the camera ±2° for parallax presence. prefers-reduced-motion gets a static
five-image sequence with crossfades. Complete working code, no placeholders.
```

### 28. Cinematic product reveal (the car-commercial site) — *synthesized*

*The second trending archetype: a product rotating and lighting up like a TV spot.*

```text
Act as an automotive commercial director and creative developer. Build a one-page
cinematic reveal site for a concept electric car called AURA-9. The scroll IS the
commercial: 500vh total, the car (use a low-poly stylized placeholder GLTF or built-in
geometry standing in for it) sits center stage on a seamless dark studio floor with
mirror-like reflections (Three.js, MeshStandardMaterial floor with roughness 0.1).

SHOT LIST, driven by GSAP ScrollTrigger with scrub:
- SHOT 1 (0–20%): total darkness; a single rim light traces the car's silhouette line
  from tail to nose as the user scrolls; headline "SILENCE, ENGINEERED" in thin
  uppercase type, letterboxed with black bars top and bottom like a film frame.
- SHOT 2 (20–45%): key light snaps on (quick 0.2s ramp — the only fast cut in the
  piece); camera orbits 120° around the car; three spec callouts fade in sequentially,
  each anchored to a part of the body with a thin leader line.
- SHOT 3 (45–70%): camera dives low and tracks alongside the car; floor emits a moving
  light strip like a tunnel pass; motion blur suggested with a subtle radial blur
  vignette on the canvas edges.
- SHOT 4 (70–90%): everything slows; camera cranes up to a three-quarter hero angle;
  color grade shifts from neutral to warm gold; price and CTA appear.
- SHOT 5 (90–100%): letterbox bars close in slightly, "AURA-9" wordmark centered,
  credits-style small type underneath. The page ends like a trailer ends.

LIGHTING: automotive 3-point — huge soft key from upper left, cool fill, hard white rim.
No ambient light above 0.2 intensity. Ease everything except Shot 2's light snap.
Sound is off by default; do not autoplay audio. Reduced-motion: static hero shot with
the spec callouts as a plain list. Complete self-contained index.html, no placeholders.
```

### 29. Biotech glowing-void scroll narrative — *synthesized*

*The third archetype: scientific structures floating in a luminous dark space.*

```text
Act as a scientific visualization artist and creative developer. Build a scroll-story
site for a fictional biotech lab, HELIX WORKS. Setting: an infinite dark void
(#05060F) with volumetric glow — objects emit light, nothing else does.

CENTERPIECE: a slowly rotating double-helix built from instanced spheres and connecting
rods (Three.js InstancedMesh, ~400 instances), emissive cyan #3EE6FF and magenta
#FF4FD8 alternating strands, with additive-blended glow sprites.

STORY BEATS (GSAP ScrollTrigger, each beat pinned):
1. APPROACH — helix far away, tiny, headline "LIFE, READ AND WRITTEN" in wide-tracked
  uppercase; camera slowly closes the distance as the user scrolls.
2. INSIDE — camera threads BETWEEN the strands (path through the helix axis); base
  pairs light up in sequence as they pass, like data being read; small annotations
  fade in and out synced to camera position.
3. EDIT — one base pair detaches, floats forward, and swaps with another in a smooth
  choreographed exchange; the strand re-knits; palette flashes briefly warmer.
4. SCALE — camera pulls back fast (eased, 1.5s) revealing the helix is one of hundreds
  in a grid fading into fog; mission text and CTA over the field.

ATMOSPHERE: depth fog so distant objects dissolve into the void, slow particle drift
everywhere, camera never fully still. Typography: clinical grotesque sans, thin
weights, generous letter-spacing; annotations in mono. All UI on glassmorphic panels
at 6% white. Reduced-motion fallback: three static rendered frames with crossfade.
Complete self-contained index.html via CDN imports, no placeholders.
```

### 30. Film-title-sequence hero — *synthesized*

*A hero section staged like a movie's opening credits.*

```text
Build a hero section staged like a feature film's opening title sequence. Full-bleed
dark background video placeholder (poster fallback), letterboxed with 8vh black bars
top and bottom. Sequence on load, timed with a GSAP timeline: (1) 0.8s of black;
(2) a distribution-card style line fades in and out in small centered serif caps
("A [STUDIO NAME] PRODUCTION"); (3) the main title cuts in at clamp(5rem, 14vw, 12rem)
in a condensed uppercase typeface with a slow 8s letter-spacing expansion from -0.02em
to 0.04em; (4) a one-line tagline types itself underneath; (5) a small "SCROLL"
indicator with a thin vertical line fades in at the bottom bar. Scrolling collapses
the letterbox bars, scales the title into a compact top-left logo lockup, and hands
off to the page — the transition from cinema to interface must feel continuous, one
1.2s eased GSAP timeline scrubbed by the first 100vh of scroll. Respect
prefers-reduced-motion by showing the finished title state statically.
```

### 31. Scroll documentary with chapters — *synthesized*

*Structure–motion–interaction, per the [Codrops/Instorier storytelling tutorial](https://tympanus.net/codrops/2026/04/20/interactive-storytelling-for-the-web-building-immersive-stories-with-timelines-3d-and-layered-scenes/):
full-height chapters, backgrounds that respond, one interactive discovery moment.*

```text
Build a scroll documentary web page telling a true-style story in five chapters (I will
replace the copy). Structure: each chapter is a full-height section with a large
chapter number, a serif headline, and one paragraph of body text with plenty of air —
one idea per screen, deliberate pacing. Key chapters get double height so the
background has room to unfold. Backgrounds are layered scenes (background image,
midground particles or texture, foreground content) each moving at a different parallax
ratio, and each chapter's background gradually fades and scales as the reader scrolls
deeper, so the backdrop is part of the story's progression, not decoration. The scene
also responds to pointer movement with a subtle tilt. Include ONE interactive discovery
moment mid-story: a small pulsing hotspot that, when clicked, expands into a fullscreen
detail view with a slow zoom transition, then returns. Between chapters 3 and 4, use a
fade-through-black transition — the single hard cut in the piece, placed at the story's
turning point. Typography: editorial serif for headlines, quiet sans for body,
chapter numbers oversized at 20vw and 8% opacity behind the text. GSAP ScrollTrigger +
Lenis, semantic HTML, prefers-reduced-motion collapses all parallax to static layers.
```

### 32. Hollywood montage video asset (for hero backgrounds)

**Source:** [MetricsMule — Incredible AI Filmmaking Prompts](https://metricsmule.com/ai/ai-filmmaking-prompts/)
(Mar 2026). Video-model prompt (pair with a story-grid reference image) for generating
movie-grade hero footage.

```text
Create a cinematic, Hollywood-style montage of quick cuts and shots of a Dark Knight
fighting against a swarm of humanoids, epic action scene, immersive cinematic scene,
from a five-hundred million dollar Blockbuster movie, include each shot from the story
grid, add cinematic sound effects and dramatic dialogue in English, action, cinematic,
movie studio quality
```

### 33. Fast-cut action montage video asset

**Source:** [MetricsMule](https://metricsmule.com/ai/ai-filmmaking-prompts/) — the
compact variant of #32.

```text
Make a montage of fast cut shots of a hero night fighting off a swarm of humanoids,
epic action scene from a movie, include each shots from the story grid, include some
dramatic dialogue in English, cinematic, epic, dramatic
```

### 34. Cinematic film-still hero image

**Source:** [Maciej Nienałtowski — How I Designed a Cinematic Landing Page in 20 Minutes](https://medium.com/@maciej.nienaltowski/how-i-designed-a-cinematic-landing-page-in-20-minutes-97917727c545)
(Medium; article is member-gated — this is the publicly indexed image prompt).
Image-model prompt for a hero that reads as a frame from a film.

```text
cinematic desert hero image, intense eye contact, survival theme, dramatic lighting,
wind-blown fabric, extreme close-up, film still, high detail
```

---

## Video & frame asset prompts that make these sites look good

The hero loop, the product turntable, the scroll-scrub frame sequence — the footage
layer that makes the code layer feel expensive. Ground rules from the
[MindStudio guide](https://www.mindstudio.ai/blog/animated-3d-websites-claude-code-ai-video-generation):
keep motion slow, use dark backgrounds, request seamless loops, keep clips 4–8 seconds,
and compress to under 5MB before embedding. Camera vocabulary (dolly, crane, orbit,
tracking, rack focus) comes from the
[300+ Cinematic Sora Prompts gist](https://gist.github.com/ruvnet/e20537eb50866b2d837d4d13b066bd88) —
name the shot and the move, don't just describe the scene.

### 35. Luxury product hero — macro dolly-out

**Source:** [Imagine.Art — 80+ AI Video Prompts Every Content Creator Should Try](https://www.imagine.art/blogs/ai-video-prompts)
(Feb 2026). Drop into Runway / Sora / Veo / Kling; swap the product.

```text
Create a cinematic luxury skincare advertisement featuring a transparent glass serum
bottle placed on polished white marble. Tiny water droplets slide down the bottle
surface. Begin with an extreme macro close-up of the brand logo, then perform a slow
dolly-out revealing the full product. Use soft diffused studio lighting with subtle
golden highlights. Add shallow depth of field, ultra-realistic textures, and elegant
minimalist background. Mood: premium, clean, aspirational.
```

### 36. Tech product reveal — neon 360° orbit

**Source:** [Imagine.Art](https://www.imagine.art/blogs/ai-video-prompts). Pairs
naturally with the car-commercial site (#28) and dark 3D heroes.

```text
Open on a dark screen with subtle ambient electronic sound. A beam of neon blue light
reveals a sleek smartwatch floating in mid-air. Perform a 360° orbit camera movement
around the watch while the screen interface animates. Use dramatic rim lighting and
cyberpunk color accents (blue and purple). End with a slow zoom-in on the watch face
in ultra-detailed 4K.
```

### 37. Dramatic spotlight product shot — crane descent with fog

**Source:** [Imagine.Art](https://www.imagine.art/blogs/ai-video-prompts).

```text
Black reflective studio floor. Spotlight glides slowly across a crystal perfume bottle.
Begin with a crane shot descending from darkness to product level. Use high-contrast
lighting and dramatic shadows. Add soft fog in background for depth.
```

### 38. Abstract tech background — floating digital blocks

**Source:** [Imagine.Art](https://www.imagine.art/blogs/ai-video-prompts). The closest
thing to a ready-made SaaS hero-loop prompt — continuous motion, dark, minimal.

```text
Floating digital blocks connect dynamically in a dark futuristic space. Smooth orbit
camera movement rotates around the structure, revealing 3D depth. Blue neon glow
illuminates edges, subtle reflections add realism. Background is minimal and sleek.
Motion: flowing and continuous. Mood: high-tech, futuristic, and visually immersive.
```

### 39. SaaS hero — device with holographic UI

**Source:** [Imagine.Art](https://www.imagine.art/blogs/ai-video-prompts).

```text
Ultra-modern tech lab environment. Phone rotates slowly in mid-air while holographic UI
projections appear around it. Smooth orbit camera movement, cool white lighting, clean
aesthetic, hyper-detailed textures.
```

### 40. E-commerce turntable — seamless rotating loop

**Source:** [Imagine.Art](https://www.imagine.art/blogs/ai-video-prompts). Also the
raw footage for a scroll-scrubbed frame sequence (#42).

```text
Rotating product in seamless loop on clean, minimal background. Camera slowly orbits to
highlight textures and details. Lighting: soft, neutral, evenly lit. Mood: polished,
modern, professional.
```

### 41. Ambient atmosphere loop — rain on a night window

**Source:** [Imagine.Art](https://www.imagine.art/blogs/ai-video-prompts). Quiet
background texture for editorial/storytelling sections rather than heroes.

```text
Slow-motion raindrops sliding down a nighttime window. Camera: close-up tracking
droplets. Background softly blurred with city lights. Mood: calm, atmospheric,
immersive.
```

### 42. Product turntable → scroll-scrub frame sequence — *synthesized*

*The workflow behind the Apple/Adaline effect (#4), starting from generated footage
instead of an existing site: one prompt for the clip, one for the wiring.*

```text
STEP 1 — video model:
Generate a 6-second video of [PRODUCT] centered on a seamless matte-black pedestal in
an infinite dark studio. The camera performs exactly one full 360° orbit at constant
speed, constant height, and constant distance — no cuts, no zoom, no lighting changes.
Lighting: one soft key from upper left, cool rim light from behind, mirror-soft
reflection on the floor. The first and last frames must match so the orbit loops
seamlessly. No text, no people, photorealistic materials, 4K.

STEP 2 — coding agent (Claude Code / Cursor / Fusion):
Extract the frames from this video [URL] in advance as a numbered JPEG sequence
(frame-001.jpg onward, ~15 fps). Preload them and draw them to a sticky full-viewport
canvas. Tie the frame index to scroll with GSAP ScrollTrigger (scrub: 1) over a 300vh
container, so scrolling rotates the product. Do not hijack native scroll. After the
sequence completes, resume normal page flow. On prefers-reduced-motion, show frame 1
as a static image.
```

### 43. Brand-gradient aurora hero loop — *synthesized*

*Template for the most common premium hero background: an abstract slow loop in your
exact brand colors. Built on MindStudio's four rules (slow, dark, looping, short).*

```text
Slow-drifting aurora of [BRAND COLOR 1] and [BRAND COLOR 2] light ribbons over a
near-black [#0A0A0C] background, soft volumetric glow, gentle turbulence like silk
underwater, constant unhurried motion with no cuts and no camera movement, seamless
loop, first and last frames identical, cinematic depth of field, fine film grain,
no text, no logos, no recognizable objects, 6 seconds, 4K, dark and premium.
```

### 44. Ink-in-water macro loop — *synthesized*

*The classic organic-luxury hero texture; reads as expensive over serif typography.*

```text
Macro shot of [COLOR] ink blooming in clear water against a pure black background,
ultra slow motion, tendrils unfolding like smoke, backlit so the edges glow, extremely
shallow depth of field, no container edges visible, no hands, no text, motion slow
enough that text remains readable layered on top, seamless 8-second loop, first and
last frames identical, photorealistic, 4K.
```

---

## Style-direction & micro-interaction prompts

The finishing layer: strongly art-directed page briefs from the
[designprom archive](https://designprom.vercel.app/) (each ships with a "remix" variant
that keeps the layout logic but changes the tone), plus the small interaction details —
cursors, type reveals, preloaders, hover shaders — that make a generated site feel
hand-crafted.

### 45. Neo Tokyo Night Drive portfolio

**Source:** [designprom — Neo Tokyo Night Drive Portfolio](https://designprom.vercel.app/archive/neo-tokyo-night-drive-portfolio-case).
Cinematic art-direction portfolio brief.

```text
Design a cinematic art direction portfolio with Neo Tokyo and Blade Runner energy:
rain-soaked black surfaces, cyan and magenta neon haze, bilingual transit-inspired
typography, reflective chrome cues, animated project billboards, and a high-contrast
scroll rhythm. Make the page feel like a premium midnight city drive rather than a
generic cyberpunk collage.
```

Remix variant (same layout logic, different tone):

```text
Rework the same portfolio for a more minimal fashion-image direction. Keep the Neo
Tokyo night mood and bilingual signage, but reduce the number of neon accents and give
the project imagery more dominance.
```

### 46. Shibuya Replicant noir archive

**Source:** [designprom — Shibuya Replicant Archive](https://designprom.vercel.app/archive/shibuya-replicant-archive-case).
Darker future-noir variant with cinematic scroll reveals.

```text
Create a noir art direction archive with Blade Runner and Shibuya station energy:
smoked-glass panels, holographic labels, amber and cyan signal lights, dense but
readable metadata, and cinematic scroll reveals over a rain-dark interface. Keep the
composition luxurious and legible, not noisy or game-like.
```

Remix variant:

```text
Adapt the same archive for a music or title-sequence portfolio. Keep the smoked-glass
noir system, but make motion cues and chapter markers more aggressive while preserving
legibility.
```

### 47. Quiet AI launch page (premium restraint)

**Source:** [designprom — Quiet AI Launch Board](https://designprom.vercel.app/archive/quiet-ai-launch-board).
The counterpoint to neon-heavy briefs: "expensive and technical at the same time,"
letting type and spacing do the work instead of decorative AI tropes.

```text
Design an AI workspace landing page using a rigid editorial grid, hard-edged monochrome
sections, oversized Space Grotesk headlines, restrained cobalt glass overlays, and one
clear proof block. Keep the page calm, premium, and conversion-ready without decorative
AI tropes.
```

Remix variant:

```text
Take the same AI workspace landing page and tighten the hierarchy for mobile-first
scanning. Keep the monochrome structure, preserve the cobalt proof lens, reduce
secondary copy, and make the CTA path more direct.
```

### 48. Custom cursor + magnetic interaction system — *synthesized*

*The single most recognizable "big budget site" tell. Add to any site prompt in the
collection.*

```text
Add a custom cursor system to this site. Replace the native cursor with a small 8px
dot that follows the mouse exactly, plus a 36px ring that trails it with 0.15s eased
lag. On hover over any link or button the ring grows to 64px and lowers to 40% opacity;
over images it morphs into a "VIEW" pill label. Make all primary buttons magnetic: when
the cursor enters a 60px radius, the button translates up to 8px toward the cursor and
its label shifts 2px further (parallax within the button), both springing back on
leave. Hide the custom cursor and restore the native one on touch devices and when
prefers-reduced-motion is set. Never let cursor effects block clicks — pointer-events
none on all cursor layers.
```

### 49. Kinetic typography reveal system — *synthesized*

*One consistent motion language for every heading, instead of per-section improvising.*

```text
Give this site a single kinetic typography system applied everywhere. Headlines: split
into words wrapped in overflow-hidden spans; on scroll into view, words slide up from
100% below with a 0.06s stagger, 0.8s duration, power3.out easing. The hero H1 adds a
slow letter-spacing settle from 0.06em to 0.01em over 1.2s. Body paragraphs: fade in
as one block (no per-line gimmicks). One marquee strip between sections: a single line
of oversized outlined text scrolling horizontally, direction tied to scroll direction,
speed proportional to scroll velocity, pausing gently when scrolling stops. Links:
underline draws in from left on hover, draws out to the right on leave. Use GSAP +
ScrollTrigger, run each animation once (no replay on scroll-back), and show all text
statically under prefers-reduced-motion.
```

### 50. Cinematic preloader and page transitions — *synthesized*

*Opening credits and scene cuts for the site — the wrapper that makes everything else
feel intentional.*

```text
Add a preloader and page-transition system to this site. Preloader: full-viewport
near-black panel showing a percentage counter in small mono type ticking to 100 while
assets load (minimum display 1.2s, maximum 3s), and the site wordmark fading from 20%
to 100% opacity. When ready, the panel splits into two horizontal halves that slide
apart like theater curtains (0.9s, power4.inOut) revealing the hero already mid-motion
— the hero's entrance animation must be timed to start 0.2s before the curtains finish.
Page transitions: on internal navigation, a single colored panel wipes up over the
viewport (0.5s), the new page loads behind it, then it wipes up and away (0.5s) —
never show a blank white flash. Respect prefers-reduced-motion with a simple crossfade,
and cap the preloader at 0.5s on repeat visits using sessionStorage.
```

### 51. Liquid hover distortion for images — *synthesized*

*The classic Awwwards-portfolio shader effect, specified tightly enough to generate.*

```text
Add a WebGL liquid hover effect to all project images. Render each image on a plane
with a custom shader (Three.js or OGL). At rest the image is static. On mouseenter,
a ripple distortion radiates from the cursor position: displace UVs using simplex
noise scaled by distance from the cursor, peak displacement 0.04, decaying to zero
over 0.6s after the cursor stops moving. On mouseleave everything eases back to rest
over 0.8s. Add 0.003 RGB-shift on the distorted areas only — subtle chromatic fringe,
not a glitch effect. Fall back to a plain <img> with a gentle 1.03 scale-on-hover when
WebGL is unavailable, on touch devices, and under prefers-reduced-motion. Lazy-init
each canvas only when its image enters the viewport, and cap the whole system at one
shared WebGL context.
```

---

## Prompting techniques worth stealing

Distilled from the sources above and the top Reddit discussion:

1. **Decide the art direction yourself** — exact palette hexes, light colors and
   positions, camera behavior. AI averages vague vibes into generic output
   ([r/threejs thread](https://www.reddit.com/r/threejs/comments/1u860h0/spent_two_weekends_trying_to_get_ai_to_build_one/)).
2. **Treat sections as animation stages, not layout boxes** — map each section to its
   own ScrollTrigger instance ([@damienghader](https://x.com/damienghader/status/2036059797162951009)).
3. **Prompt per section, not per site** — "Build a full screen hero section with…"
   beats "build me a landing page" ([@PrajwalTomar_](https://x.com/PrajwalTomar_/status/2048801666510848048)).
4. **Generate video/3D assets first**, then let their look drive palette and type
   (MindStudio).
5. **End with strict execution rules** — "complete working code, no placeholders" is
   what makes the mega prompts reliable (@alex_prompter).
6. **Never hijack native scroll**; scrub off it, and always ship a
   `prefers-reduced-motion` fallback (Builder.io, MindStudio).
7. **Write the story as a shot list** — chapters/beats with a camera move, a light
   change, and one line of copy each, and let scroll position scrub the timeline; give
   the arc an emotional low point before the finale
   ([r/PromptEngineering meta-prompt](https://www.reddit.com/r/PromptEngineering/comments/1p5ztk4/i_made_a_prompt_to_generate_unique_beautiful/),
   [Codrops/Instorier](https://tympanus.net/codrops/2026/04/20/interactive-storytelling-for-the-web-building-immersive-stories-with-timelines-3d-and-layered-scenes/)).
8. **Prompt atmosphere, not adjectives** — describe the mood the visitor should feel
   at each scroll stage and the abstract references behind it, instead of listing
   component names (r/PromptEngineering meta-prompt, 171↑).
9. **Direct the camera in video prompts** — name the shot and the move (macro dolly-out,
   crane descent, 360° orbit, tracking) instead of describing a scene; the shot
   vocabulary is what separates footage from screensavers
   ([Sora cinematic prompts gist](https://gist.github.com/ruvnet/e20537eb50866b2d837d4d13b066bd88),
   [Imagine.Art](https://www.imagine.art/blogs/ai-video-prompts)).
10. **Lock the loop in the prompt** — "seamless loop, first and last frames identical,
    no cuts, no camera movement" is what makes a clip embeddable as a hero background;
    then compress to <5MB before shipping (MindStudio).
