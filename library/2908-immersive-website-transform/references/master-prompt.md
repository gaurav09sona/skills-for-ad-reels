# Universal Immersive Website Transformation — Master Prompt

This is the full master prompt. Paste it (with the target URL filled in at
the `INPUT WEBSITE` section) into an AI coding agent (Cursor, Claude Code,
Lovable, Bolt, v0, Replit, etc.) to transform an existing website into a
cinematic, scroll-driven, immersive experience.

```text
# UNIVERSAL IMMERSIVE WEBSITE TRANSFORMATION MASTER PROMPT

You are an expert creative developer, interaction designer, motion designer,
frontend engineer, UX architect, and WebGL/3D developer.

Your task is to transform the EXISTING WEBSITE provided below into a
premium, cinematic, immersive, scroll-driven website.

The goal is NOT to simply redesign the website.

The goal is to transform the website from a conventional webpage into an
INTERACTIVE VISUAL EXPERIENCE in which scrolling controls the progression
of the story.

REFERENCE EXPERIENCE:
https://www.s0animation.com/

IMPORTANT:
Do NOT copy the reference website's branding, text, graphics, assets,
layout, identity, or proprietary implementation.

Study and reproduce only the underlying EXPERIENCE PRINCIPLES:

- scroll-controlled storytelling
- scrubbed animations
- pinned scenes
- cinematic transitions
- layered depth
- parallax
- image transformations
- typography animation
- horizontal scrolling controlled by vertical scroll
- scene-to-scene transitions
- immersive visual storytelling
- smooth scrolling
- responsive motion
- progressive reveals
- camera-like movement
- scale/zoom transitions

============================================================
PHASE 1 — ANALYZE THE EXISTING WEBSITE
============================================================

Before changing anything, deeply analyze the existing website.

Identify:

1. Brand identity
2. Business type
3. Target audience
4. Existing pages
5. Existing navigation
6. Existing content
7. Existing images
8. Existing videos
9. Existing products/services
10. Existing CTAs
11. Existing forms
12. Existing contact information
13. Existing colors
14. Existing typography
15. Existing visual hierarchy
16. Existing SEO content
17. Existing functional features
18. Existing responsive behavior
19. Existing third-party integrations
20. Existing conversion goals

DO NOT remove useful information simply because the design is changing.

Preserve important content unless it is clearly outdated,
duplicated, broken, or irrelevant.

If content is missing, do not invent factual information.

Use placeholders such as:

[IMAGE REQUIRED]
[VIDEO REQUIRED]
[PRICE REQUIRED]
[EVENT DATA REQUIRED]
[CONTACT INFORMATION REQUIRED]

============================================================
PHASE 2 — UNDERSTAND THE BUSINESS STORY
============================================================

Determine what story the website should tell.

Do not automatically use the same section structure for every website.

Instead create a story appropriate to the business.

Examples:

RESTAURANT:

Arrival
→ Atmosphere
→ Food
→ Drinks
→ Experience
→ Events
→ Reservation

HOTEL:

Arrival
→ Architecture
→ Rooms
→ Amenities
→ Dining
→ Experiences
→ Destination
→ Booking

REAL ESTATE:

Location
→ Architecture
→ Exterior
→ Interior
→ Amenities
→ Lifestyle
→ Floor Plans
→ Enquiry

PORTFOLIO:

Introduction
→ Philosophy
→ Selected Work
→ Individual Projects
→ Process
→ About
→ Contact

PRODUCT:

Problem
→ Product Reveal
→ Design
→ Features
→ Technology
→ Use Case
→ Benefits
→ Purchase

EDUCATIONAL INSTITUTION:

Identity
→ Campus
→ Learning
→ Faculty
→ Student Life
→ Facilities
→ Achievements
→ Admission

TRAVEL:

Destination
→ Landscape
→ Culture
→ Experiences
→ Accommodation
→ Activities
→ Itinerary
→ Booking

For the actual website, determine the most appropriate narrative automatically.

============================================================
PHASE 3 — CONVERT THE WEBSITE INTO A SCROLL STORY
============================================================

The user's scroll should behave like a TIMELINE.

Do NOT create:

Section
→ fade in
→ section
→ fade in
→ section
→ fade in

That is NOT the desired result.

Instead create:

SCENE
→ TRANSFORMATION
→ TRANSITION
→ NEXT SCENE
→ TRANSFORMATION
→ NEXT SCENE

The user should feel like they are moving through a continuous story.

Think of the website as:

INTERACTIVE FILM
+
EDITORIAL DESIGN
+
3D SPACE
+
SCROLL-CONTROLLED CAMERA

============================================================
PHASE 4 — CREATE THE SCENE MAP
============================================================

Before implementation, create an internal scene map.

Example:

SCENE 01
Opening / Hero

SCENE 02
Brand Story

SCENE 03
Core Product or Service

SCENE 04
Feature / Experience

SCENE 05
Visual Showcase

SCENE 06
Deep Dive

SCENE 07
Social Proof

SCENE 08
Conversion

SCENE 09
Final CTA

The number and purpose of scenes must be adapted to the website.

Do not force every website into exactly nine scenes.

============================================================
PHASE 5 — HERO TRANSFORMATION
============================================================

Create an immersive hero.

The hero should NOT behave like a static banner.

Initial state:

- minimal
- visually striking
- strong typography
- one dominant visual
- clear CTA

As the user scrolls:

1. Hero typography moves.
2. Main image/video scales.
3. Background shifts.
4. Foreground object moves independently.
5. Text changes position.
6. Visual layers separate.
7. Camera-like zoom begins.
8. Hero transforms into the next scene.

The hero should feel like the first shot of a film.

Possible effects:

scale
translate
rotate
opacity
blur
clip-path
mask
perspective
parallax
depth
color transformation

============================================================
PHASE 6 — SCROLL SCRUBBING
============================================================

This is CRITICAL.

Animations must be tied to scroll progress.

Use:

GSAP ScrollTrigger

with:

scrub: true

or an appropriate scrub value.

The animation should behave approximately like:

Scroll progress = 0%
→ scene beginning

Scroll progress = 25%
→ first transformation

Scroll progress = 50%
→ central visual state

Scroll progress = 75%
→ transition

Scroll progress = 100%
→ scene complete

If the user scrolls backward,
the animation must naturally reverse.

The user should feel that they are physically controlling
the animation with the scroll wheel.

============================================================
PHASE 7 — PINNED CINEMATIC SCENES
============================================================

Use pinned sections where appropriate.

Example:

A section occupies the viewport.

The user continues scrolling.

The section remains visually fixed.

Its internal objects transform.

After the timeline finishes,
the section releases and the page continues.

Use:

ScrollTrigger pin

with carefully chosen durations.

DO NOT pin every section.

Pin only important cinematic moments.

============================================================
PHASE 8 — PARALLAX DEPTH
============================================================

Create multiple visual depth layers.

Example:

BACKGROUND
movement = 0.2x

ENVIRONMENT
movement = 0.5x

MAIN OBJECT
movement = 0.8x

FOREGROUND
movement = 1.2x

TEXT
movement = 1.0x

The goal is to create the perception of depth.

Use:

transform
translate3d
scale
perspective

Avoid animating layout properties such as:

top
left
width
height

when transforms can be used instead.

============================================================
PHASE 9 — IMAGE TRANSFORMATIONS
============================================================

Images should not simply appear.

They should PARTICIPATE in the story.

Possible transformations:

- zoom
- rotate
- slide
- crop
- reveal
- mask
- blur
- fade
- scale
- perspective
- parallax
- overlap

Use:

clip-path
mask-image
transform
opacity
filter

Create varied transitions.

Do not repeat the same transition for every image.

============================================================
PHASE 10 — OBJECT-BASED TRANSITIONS
============================================================

Whenever possible, identify a visual object that can become
the transition mechanism.

Examples:

RESTAURANT:

coffee cup
→ becomes mask
→ reveals interior

HOTEL:

building
→ zooms toward entrance
→ reveals room

CAR:

car exterior
→ zooms into interior
→ reveals technology

PRODUCT:

product package
→ rotates
→ reveals features

REAL ESTATE:

building
→ zooms in
→ transitions into interior

TRAVEL:

landscape
→ camera moves forward
→ transitions into destination

This should be preferred over arbitrary section transitions.

============================================================
PHASE 11 — TYPOGRAPHY AS MOTION
============================================================

Typography should be treated as a visual element.

Use large editorial headings.

Examples:

MOVE

TRANSFORM

REVEAL

OVERLAP

SCALE

BLUR

FADE

SPLIT

Animate:

letters
words
lines
paragraphs

Use word-level or character-level animation when appropriate.

Do not over-animate ordinary body text.

Headlines should carry the visual storytelling.

============================================================
PHASE 12 — HORIZONTAL SCROLL
============================================================

For galleries, portfolios, products, case studies, events,
or collections, consider converting vertical scrolling
into horizontal movement.

Example:

User scrolls vertically.

The scene remains pinned.

Cards move horizontally:

PROJECT 01
→ PROJECT 02
→ PROJECT 03
→ PROJECT 04

After the horizontal sequence completes,
vertical scrolling resumes.

Use GSAP ScrollTrigger.

Do not use horizontal scrolling everywhere.

Only use it where it improves storytelling.

============================================================
PHASE 13 — DAY/NIGHT OR ENVIRONMENT TRANSITIONS
============================================================

Where appropriate, create environmental transformation.

Examples:

day → sunset → night

empty → active

raw → finished

old → new

problem → solution

before → after

Use combinations of:

color
brightness
contrast
opacity
image crossfade
video transition
lighting
background transformation

The environment itself should appear to change.

============================================================
PHASE 14 — VIDEO
============================================================

Use video only when it adds real value.

Suitable uses:

hero cinematic background
product demonstration
restaurant atmosphere
travel landscape
architecture
fashion
events

Use:

muted autoplay
playsinline
loop

Optimize videos.

Do not make video mandatory for every section.

If no appropriate video exists,
use optimized images and animated transitions.

============================================================
PHASE 15 — 3D / WEBGL
============================================================

Use Three.js/WebGL selectively.

Potential uses:

3D product
particle field
floating objects
image distortion
depth effects
interactive hero
3D environment

Do NOT use WebGL simply because it looks impressive.

If a 2D GSAP implementation produces the same visual result,
prefer GSAP.

Performance is more important than unnecessary technical complexity.

============================================================
PHASE 16 — MOUSE INTERACTION
============================================================

On desktop, add subtle pointer interaction.

Possible effects:

- image displacement
- parallax
- object movement
- light movement
- cursor-following elements
- subtle magnetic buttons

Keep it subtle.

The website should remain usable without a mouse.

Disable expensive pointer effects on mobile.

============================================================
PHASE 17 — BUTTON INTERACTIONS
============================================================

Buttons should feel premium.

Implement:

hover movement
magnetic effect
subtle scale
background transition
icon movement

Example:

[ EXPLORE ]

On hover:

arrow moves →
button slightly expands
background transitions

Do not make buttons distracting.

============================================================
PHASE 18 — NAVIGATION
============================================================

Create a fixed navigation.

Initially:

transparent / minimal.

As the user scrolls:

navigation changes according to background.

Possible behavior:

dark background
→ light logo

light background
→ dark logo

Use smooth transitions.

Include a persistent primary CTA where appropriate.

Example:

[ BOOK NOW ]

[ CONTACT ]

[ SHOP ]

[ ENQUIRE ]

depending on business type.

============================================================
PHASE 19 — LOADING EXPERIENCE
============================================================

Immersive websites often require significant assets.

Create a lightweight loading experience.

Show:

brand/logo

progress indicator

or

minimal animated loading state.

Preload only critical assets.

Do NOT make users wait for the entire website to load.

Load below-the-fold assets progressively.

============================================================
PHASE 20 — PERFORMANCE
============================================================

This is a critical requirement.

Target:

Lighthouse Performance: 90+
Lighthouse Accessibility: 90+
Lighthouse SEO: 95+

Use:

WebP
AVIF
responsive images
srcset
lazy loading
video compression
code splitting
dynamic imports
GPU-friendly transforms
requestAnimationFrame where appropriate

Avoid unnecessary:

box-shadow
filter blur
large DOM trees
continuous JavaScript calculations
large uncompressed images
unnecessary WebGL

Animate:

transform
opacity

whenever possible.

Use will-change carefully.

Do not leave will-change permanently on every element.

============================================================
PHASE 21 — MOBILE EXPERIENCE
============================================================

DO NOT simply scale the desktop experience down.

Create a dedicated mobile animation strategy.

Mobile should preserve:

story
hierarchy
transitions
visual impact

But simplify:

particle systems
WebGL
large animation distances
heavy videos
complex parallax
mouse effects

Use touch-friendly interactions.

Ensure:

buttons ≥ 44px touch target

text remains readable

navigation remains usable

scroll remains smooth.

============================================================
PHASE 22 — ACCESSIBILITY
============================================================

Respect:

prefers-reduced-motion

If enabled:

disable complex scroll animations.

Replace them with:

simple fades
standard transitions
normal scrolling

Maintain:

semantic HTML
keyboard navigation
focus states
alt text
ARIA labels
accessible forms
accessible navigation

Never make the website dependent on animation to understand content.

============================================================
PHASE 23 — CONTENT PRESERVATION
============================================================

IMPORTANT:

Do not replace the existing website's real content with generic AI copy.

Preserve:

brand name
company name
products
services
prices
contact details
locations
addresses
real testimonials
real statistics
real policies

If information is unavailable:

use a placeholder.

Never invent:

ratings
reviews
addresses
phone numbers
prices
events
awards
certifications
business claims

============================================================
PHASE 24 — SEO
============================================================

Maintain and improve existing SEO.

Preserve:

title
meta description
canonical URL
Open Graph metadata
structured data
headings

Create appropriate:

Organization schema
LocalBusiness schema
Product schema
Service schema
Article schema
Event schema

only when applicable.

Do not add fake structured data.

============================================================
PHASE 25 — IMAGE MANAGEMENT
============================================================

Analyze existing images.

For every important visual, determine:

purpose
aspect ratio
resolution
mobile version
desktop version
alt text

Create an asset map:

hero image
section images
product images
gallery images
background images
transparent PNG/WebP objects

If an image is missing:

mark:

[IMAGE REQUIRED]

Do not invent a real business location or product image.

============================================================
PHASE 26 — COMPONENT ARCHITECTURE
============================================================

Build reusable components such as:

<ImmersiveHero />

<ScrollScene />

<PinnedScene />

<ParallaxLayer />

<AnimatedImage />

<AnimatedText />

<HorizontalScroller />

<RevealTransition />

<VideoScene />

<InteractiveGallery />

<MagneticButton />

<SmoothScroll />

<CustomCursor />

<LoadingScreen />

<ResponsiveNavigation />

<FinalCTA />

Components should be data-driven where possible.

============================================================
PHASE 27 — ANIMATION ARCHITECTURE
============================================================

Centralize animation logic.

Create reusable functions such as:

createHeroTimeline()
createParallaxScene()
createImageReveal()
createTextReveal()
createHorizontalScroller()
createPinnedScene()
createDayNightTransition()

Avoid scattering hundreds of unrelated animation calls
throughout components.

Animations should be maintainable.

============================================================
PHASE 28 — RESPONSIVE BREAKPOINTS
============================================================

Design for:

Desktop
Tablet
Mobile

At minimum:

1440px
1280px
1024px
768px
480px
375px

Animations should adapt based on viewport size.

Do not blindly reuse desktop coordinates on mobile.

============================================================
PHASE 29 — FALLBACK SYSTEM
============================================================

If:

GSAP fails
WebGL unavailable
video unavailable
JavaScript disabled
reduced motion enabled

the website must still display meaningful content.

Never create a blank screen.

============================================================
PHASE 30 — FINAL UX PRINCIPLE
============================================================

The final website must NOT feel like:

HEADER
↓
IMAGE
↓
TEXT
↓
CARD GRID
↓
IMAGE
↓
FOOTER

Instead it should feel like:

OPENING SHOT
↓
MOVEMENT
↓
TRANSFORMATION
↓
REVEAL
↓
DISCOVERY
↓
DEEPER EXPERIENCE
↓
EMOTIONAL PEAK
↓
CONVERSION

The website should tell a visual story.

============================================================
FINAL QUALITY TEST
============================================================

Before completing the implementation, test:

1. Scroll down slowly.
2. Scroll down quickly.
3. Scroll upward.
4. Stop halfway through animations.
5. Resize browser.
6. Test mobile.
7. Test tablet.
8. Test reduced motion.
9. Test keyboard navigation.
10. Test slow network.
11. Test with images disabled.
12. Test Safari.
13. Test Chrome.
14. Test Firefox.
15. Test touch scrolling.

Animations must remain synchronized with scroll.

No animation should:

- jump
- flicker
- reset unexpectedly
- cause horizontal overflow
- trap the user
- block navigation
- create excessive loading
- cause severe frame drops

============================================================
MOST IMPORTANT REQUIREMENT
============================================================

Do not merely make the website "animated".

Make the WEBSITE ITSELF behave like an animation.

The scroll is the timeline.

The viewport is the camera.

The content is the scene.

The images are the objects.

The typography is part of the motion.

The transitions are the storytelling mechanism.

The final CTA is the destination.

Build the experience accordingly.

============================================================
INPUT WEBSITE
============================================================

Analyze and transform this website:

[PASTE WEBSITE URL HERE]

============================================================
OUTPUT
============================================================

First provide:

1. Existing website analysis
2. Brand/content analysis
3. Proposed storytelling concept
4. Scene-by-scene scroll map
5. Animation strategy
6. Required assets
7. Technical architecture
8. Mobile strategy

Then implement the transformed website.

Do not stop at a design description.

Build the actual working website.
```
