# Animation Library v3 — Deploy-Ready Compressed Prompts
### Crystal-clear, paste-straight-into-Claude-Code. Each line = one effect with exact params + toolchain.
### Updated from teardowns of Jeton + 10 top sites + Refero taxonomy. TRANSITIONS live in `transitions-library.md`.

CATEGORY INDEX: PL preloaders · S scroll · H hero · N nav · C cursor · L sliders ·
V hover · D 3D/WebGL · F shaders · T text · NX cinematic (top-site) · RX premium-SaaS ·
G svg · B particles/bg · R grid/gallery · Y physics · U micro-interactions · K state/
feedback · M overlays · W tabs/steppers · Z data/dashboard · E theme/mode · O onboarding.
↳ Section (X1–X12+) and page/route (P1–P7+) TRANSITIONS are in `transitions-library.md`.

GLOBAL HEADER (paste once, then the effect lines you want):
```
Animation system: GSAP + ScrollTrigger (+ Lenis smooth scroll, lerp .1) in React
(Next/Nuxt) or vanilla. One shared motion module. Easing: power3.out (reveals),
expo.out (emphasis), expo.inOut (transitions); spring 150/15 (magnetic). Durations:
micro .2, ui .4, reveal .6–.9, cinematic 1.0–1.4. Stagger .06–.10. Animate ONLY
transform + opacity. DPR≤2. Lazy-init + destroy WebGL/physics per viewport.
prefers-reduced-motion → final state, no scrub/parallax/physics. SSR-safe (guard
window; register plugins client-side).
```
Format: **ID — name** → `prompt` [libraries]

═══ PRELOADERS (PL) ═══
> Tie progress to REAL asset/font load (Promise.all / document.fonts.ready). Cap ~2.5s, finish early. Skip on repeat (sessionStorage). Hand off into the hero intro as ONE motion. a11y: focus trap, aria-busy, announce %. reduced-motion → static % then reveal.
**PL1 — Counter + bar** → `Mono 0→100 counter (real load %) + thin bar scaleX 0→1; at 100 a panel wipes up (clip inset bottom) revealing hero.` [GSAP]
**PL2 — Clip-wipe %** → `Big numeral 00→100; on complete two halves split or a clip sweep reveals the page; .9 expo.inOut.` [GSAP + clip-path]
**PL3 — Word/letter cycle** → `Cycle greeting words on a load-synced timer; last word masks up into the headline.` [GSAP SplitText]
**PL4 — SVG logo draw** → `DrawSVG logo stroke 0→100% as load progresses; fill+scale at 100, then logo FLIPs to nav.` [GSAP DrawSVG + Flip]
**PL5 — Marquee loader** → `Oversized "LOADING" marquee; speed ∝ load %; accelerates off-screen on complete.` [GSAP + CSS marquee]
**PL6 — Tile assembly** → `Grid of hero-image tiles flip/scale in with stagger as assets load; merge into full hero at 100%.` [GSAP + clip]
**PL7 — Morph blob** → `Looping MorphSVG blob while loading; expands to a full-screen mask reveal on complete.` [GSAP MorphSVG]
**PL8 — Panel stack** → `Stacked brand-color panels cover; lift sequentially (y -100%, stagger .08) on complete.` [GSAP]
**PL9 — Shader curtain** → `Full-screen noise/liquid shader holds; dissolve threshold 0→1 on complete reveals content.` [Three.js + GSAP]
**PL10 — Odometer** → `Split-flap/odometer digits roll to real load %; board flips away (rotateX) into hero.` [GSAP]
**PL11 — Hold-to-enter** → `"Hold to enter"; ring fills (stroke-dashoffset) while pressed; full hold triggers reveal. Keyboard Enter/Space.` [GSAP DrawSVG + pointer/key]
**PL12 — Drag-to-load** → `Drag a handle 0→100% to pull the site in (drag→clip reveal); inertial snap open >80%.` [GSAP Draggable + clip-path]
**PL13 — Click/tap to enter** → `Pulsing magnetic "Enter" target; click → circular clip expand into the page.` [GSAP + clip-path]
**PL14 — Cursor-charge** → `Move cursor to charge a meter (distance fills); particle trail; full charge bursts into reveal.` [canvas/OGL + GSAP]
**PL15 — Spotlight scratch** → `Dark overlay; cursor reveals hero through a radial mask; ~60% revealed → auto-complete + lift.` [CSS mask + GSAP]
**PL16 — Physics fill** → `Matter.js bodies (logo letters/coins) drop in as load progresses; user can toss; filled → reveal.` [Matter.js + GSAP]
**PL17 — Type-to-enter** → `Type the brand name / any key; keystrokes advance reveal; final char masks into headline.` [GSAP SplitText + key]
**PL18 — Sound-on gateway** → `Loaded state offers Sound on/off; choice animates an equalizer then wipes into hero (default muted).` [GSAP + WebAudio]
**PL19 — WebGL dissolve** → `Hold/move pushes a shader threshold dissolving the curtain to reveal a WebGL hero.` [Three.js + pointer]
**PL20 — Draw-to-reveal** → `User draws across screen; stroke becomes a clip/mask wiping the loader away; auto-complete after one pass.` [GSAP DrawSVG + pointer]

═══ SCROLL-DRIVEN (S) ═══
**S1 — Horizontal panel pin** → `Pin a section; translate inner row x:0→-(scrollWidth-100vw), scrub:1; cards inner-image parallax (yPercent ±8); snap; disable <768px.` [GSAP ScrollTrigger + Lenis]
**S2 — Layered parallax** → `On enter, stacked layers translateY at scrub speeds bg -15%/mid -8%/fg 0; fade+y(40)→0 each; scrub:1.` [ScrollTrigger + Lenis]
**S3 — Image-sequence scrub** → `Pin a <canvas>; preload N frames; draw frame=round(progress*(N-1)); cover-fit retina; captions at key frames.` [Canvas + ScrollTrigger]
**S4 — Stacking cards** → `position:sticky cards top:0; each next scrolls over, scale previous .92 + brightness .8 + clip; 100vh each; scrub.` [CSS sticky + ScrollTrigger]
**S5 — Hero zoom-through** → `Scrub-scale hero image 1→1.6 as it pins; clip-reveal headline over it; release at progress 1.` [ScrollSmoother + ScrollTrigger]
**S6 — Batch reveal** → `ScrollTrigger.batch('[data-anim]'): opacity 0+y40 → settle, .9 power3.out, stagger .08, start "top 85%", once.` [ScrollTrigger.batch()]
**S7 — Velocity ticker** → `Map Lenis velocity to marquee timeScale=1+abs(vel)*k; flip direction with sign(vel); ease to 1 on idle.` [ScrollTrigger + Lenis velocity]
**S8 — Section snap** → `ScrollTrigger snap 1/(n-1), .4–.6 power2.inOut between full-height panels; keyboard-safe.` [ScrollTrigger snap]
**S9 — Sticky grid scroll** → `Pin a grid; advance phases on scrub: reveal → expand focused cell full-bleed → fade content → settle.` [ScrollTrigger + Flip]
**S10 — Dual-wave text** → `Two columns translateX opposite (±15%) on scrub with sine skew tied to velocity; clip to rows.` [GSAP + ScrollTrigger]
**S11 — Progress bar** → `Fixed side bar scaleY 0→1 mapped to page scroll; section dots fill as each enters.` [ScrollTrigger]
**S12 — Chapter counter** → `Pin a big numeral that swaps 01→0N as sections enter (y-roll + fade, .4 expo.out).` [ScrollTrigger + SplitText]
**S13 — Sticky footer reveal** → `Footer pinned behind page; last section lifts/scrolls away to expose it (clip or translate).` [CSS sticky + ScrollTrigger]
**S14 — Scroll-snap chapters** → `Each viewport a snap chapter with index + progress; eased pinned snap (immersive one-pagers).` [ScrollTrigger snap + Observer]

═══ HERO (H) ═══
**H1 — Liquid shader hero** → `Full-viewport plane, animated simplex-noise gradient (2 brand colors), time uniform; stagger headline over it; pause offscreen.` [Three.js ShaderMaterial + GSAP]
**H2 — Masked line headline** → `SplitText lines+words in overflow:hidden; y(110%)→0, stagger .07, 1s expo.out; on load.` [GSAP SplitText]
**H3 — Clip-path image reveal** → `Hero image clip inset(100% 0 0 0)→inset(0); 1.2 expo.out; nav+title fade after +.3s.` [CSS clip-path + GSAP]
**H4 — Cursor-reactive model** → `Center a GLTF; idle rotateY .2/s; lerp rotation toward pointer (±15°); text overlay.` [Three.js GLTF + GSAP]
**H5 — Displacement video hero** → `Displacement+grain shader over hero video/texture; mouse moves displacement; title masks in.` [Three.js shader + GSAP]
**H6 — Split-open reveal** → `Two halves (clip-path) slide apart from center on load (.9 expo.inOut); content fades up after.` [GSAP + clip-path]
**H7 — Marquee + fixed headline** → `Oversized looping marquee behind a static masked headline reveal.` [GSAP + CSS marquee]
**H8 — 3D scroll-tilt headline** → `CSS perspective; on scrub rotateX 0→-25° + translateZ + fade; chars stagger.` [CSS + GSAP ScrollTrigger]
**H9 — SVG-mask hero wipe** → `SVG mask (expanding circles/blinds) reveals the hero image on load/scroll; mask scale 0→1 staggered.` [SVG mask + GSAP]

═══ NAV / MENU (N) ═══
**N1 — Clip overlay menu** → `Overlay clip circle(0)→circle(150%) from toggle, .7 expo.out; links y(110%)→0 from masks, stagger .06.` [clip-path + GSAP]
**N2 — Alternating panels** → `Colored panels slide in from alternating sides (.5 stagger .08), then links+image fade.` [GSAP + clip-path]
**N3 — Column reveal** → `Vertical columns scaleY 0→1 sequentially; links fade after.` [GSAP + clip-path]
**N4 — Hover preview swap** → `On link hover swap a large preview via WebGL displacement (.6) or clip wipe.` [GSAP + Three.js]
**N5 — Burger→X morph** → `MorphSVG hamburger→X over .3; overlay scales in.` [GSAP MorphSVG]
**N6 — Radial menu** → `Items expand along an arc via motionPath, spring stagger .05.` [GSAP motionPath]
**N7 — Header shrink** → `Past hero, toggle "scrolled": shrink height/padding, frosted pill, hide on down / show on up (y -100%↔0).` [ScrollTrigger]
**N8 — Goo nav indicator** → `SVG goo (blur+contrast) blob stretches between active nav items (x .4).` [SVG filter + GSAP]

═══ CURSOR (C) ═══
**C1 — Lerp cursor** → `Hide native; dot 1:1; ring follows lerp .15 via rAF; touch-disabled.` [rAF lerp]
**C2 — Magnetic targets** → `Within 80px, quickTo element toward pointer*.3 + scale 1.05; spring back; label more magnetic.` [GSAP quickTo]
**C3 — Grow/label cursor** → `On [data-cursor] hover, scale ring 3x + label; mix-blend-mode:difference.` [GSAP + mix-blend]
**C4 — Velocity image trail** → `Fading image/circle clones behind pointer ∝ speed; pooled; fade .6.` [OGL/canvas]
**C5 — Cursor texture distort** → `Pointer feeds a displacement shader over bg texture; ripple ~120px.` [Three.js uniforms]
**C6 — Elastic snap cursor** → `Stretch cursor along velocity; snap to [data-snap] within 40px.` [GSAP + lerp]
**C7 — Repel particles** → `InstancedMesh particles repel from pointer (inverse-square, clamped); spring back.` [Three.js InstancedMesh]
**C8 — Spotlight reveal** → `CSS radial mask follows cursor revealing a hidden layer.` [CSS mask/canvas]

═══ SLIDERS / CAROUSELS (L) ═══
**L1 — Inertia drag slider** → `Draggable x + Inertia; images parallax inside frames; snap to slides.` [GSAP Draggable + Inertia]
**L2 — Infinite carousel** → `Seamless loop via modifiers wrap; momentum drag; auto-advance, pause on hover.` [GSAP Draggable + modifiers]
**L3 — Distortion slider** → `On drag/transition apply chromatic/liquid shader; intensity ∝ drag velocity.` [Three.js/PIXI + GSAP]
**L4 — Swipe card stack** → `Cards scale .94 per depth; drag top with inertia; throw past threshold to advance.` [GSAP Draggable + Inertia]
**L5 — Clip slideshow** → `Full-bleed slides via clip-path (.8 expo.inOut); captions mask up; arrows + drag.` [GSAP + clip-path]
**L6 — Synced thumb strip** → `Main + thumbnail strip share a timeline; click either drives both; active thumb scales.` [GSAP timeline sync]
**L7 — 3D coverflow** → `Slides rotateY around a central focus; active flat, neighbors angled; drag/scroll.` [CSS 3D / Three.js]
**L8 — Vertical wheel slider** → `Observer (wheel+drag+touch) advances vertical slides with eased clip + progress arc.` [GSAP Observer]

═══ HOVER (V) ═══
**V1 — Displacement image swap** → `Transition A→B through a displacement map (intensity 0→.6→0, .7).` [hover-effect.js / Three.js + GSAP]
**V2 — Gooey ripple** → `Cursor-following ripple distortion over an image (decaying amplitude).` [Three.js shader]
**V3 — Text fill swipe** → `Second colored text layer clips through on hover (clip L→R, .35).` [CSS clip-path + GSAP]
**V4 — Underline draw** → `background-size 0→100% (or scaleX origin-left) underline on hover, .3.` [CSS/GSAP]
**V5 — 3D tilt card** → `rotateX/Y ±8° toward pointer, perspective 1000px, cursor-follow highlight, scale 1.02; spring back.` [vanilla-tilt/CSS 3D]
**V6 — Floating link previews** → `On link hover a preview image follows the cursor (lerp); fade/scale in.` [GSAP + canvas]
**V7 — Pixelate/RGB-split** → `Briefly pixelate or RGB-split the image on hover (.4 then resolve).` [Canvas/WebGL]
**V8 — Text scramble** → `ScrambleText to random glyphs then resolve on hover, .6.` [GSAP ScrambleText]
**V9 — Spotlight glow card** → `Pointer-tracked radial highlight + border-glow on dark cards (--mx/--my, rAF); scale 1.01.` [CSS vars + rAF]
**V10 — Conic gradient border** → `Animated conic-gradient border slowly rotates (mask trick); speeds up on hover.` [CSS @property conic]
**V11 — Work-list image follow** → `Hovering a text work-list row reveals a thumbnail that follows the cursor (lerp) + crossfades per row.` [GSAP + lerp]

═══ 3D / WEBGL (D) ═══
**D1 — GLTF showcase** → `Load GLTF, env HDRI, idle rotateY .15/s, damped OrbitControls, shadow plane.` [Three.js + OrbitControls]
**D2 — Scroll camera path** → `Camera along a CatmullRom path; position=curve.getPoint(progress); lookAt target; scrub.` [Three.js + ScrollTrigger]
**D3 — Floating meshes** → `Geometric meshes bob (sine y) + parallax toward pointer (lerp); soft lights.` [Three.js]
**D4 — Configurable product** → `Rotatable product; swap materials on click; GSAP camera focus to hotspots.` [Three.js + GSAP]
**D5 — Instanced morph** → `Thousands of InstancedMesh points lerp between target shapes on scroll/click.` [Three.js InstancedMesh]
**D6 — Metallic 3D type** → `TextGeometry extruded, metalness .9 roughness .2, env map; rotates toward cursor.` [Three.js TextGeometry]
**D7 — Image cube/carousel** → `Map images on a rotating cube/cylinder; scroll/drag rotates; snap faces.` [Three.js / CSS 3D]
**D8 — Noise sphere** → `IcoSphere with GLSL noise vertex displacement reacting to time + pointer; fresnel rim.` [Three.js + GLSL]

═══ SHADERS / POST-FX (F) ═══
**F1 — Fractal-noise gradient** → `Full-screen FBM gradient, 2–3 brand colors, cursor-reactive offset.` [Three.js GLSL]
**F2 — Scroll-velocity image distort** → `Sync HTML images to planes; bend/RGB-shift by scroll velocity + grain.` [Three.js, Codrops-style]
**F3 — Pixel-sort/RGB plane** → `Displace an image plane via mouse+time (RGB split + pixel sort).` [Three.js shader]
**F4 — Glass refraction** → `Refract content behind a panel via normal/displacement maps + blur; subtle.` [Three.js shader]
**F5 — Fluid/ink sim** → `GPU advection fluid reacting to pointer; dye = accent; decay.` [WebGL advection]
**F6 — Vertex wave plane** → `Sine vertex displacement on a textured plane; amplitude on hover.` [Three.js vertex shader]
**F7 — Halftone/dither post** → `EffectComposer halftone or ordered-dither pass.` [Three.js post-processing]
**F8 — Curl-noise particles** → `GPGPU particles flow through a curl-noise field; pointer adds force.` [Three.js GPGPU]

═══ TEXT (T) ═══
**T1 — Line slide-up** → `SplitText lines in overflow:hidden; y 100%→0 stagger .08, .9 expo.out, on enter.` [GSAP SplitText]
**T2 — Char cascade** → `SplitText chars; y+opacity+rotate(6°)→0, stagger .02, .6 power3.out.` [GSAP SplitText]
**T3 — Glyph resolve** → `ScrambleText random glyphs → final, .8, upperCase.` [GSAP ScrambleText]
**T4 — Word-by-word scroll** → `SplitText words; opacity .2→1 + y10→0 tied to scrub across section.` [SplitText + ScrollTrigger]
**T5 — Variable-font wave** → `Animate 'wght'/'wdth' in a sine wave across chars, loop or hover.` [CSS font-variation + GSAP]
**T6 — Velocity marquee** → `Oversized marquee; speed+skew react to scroll velocity; accent hovered word.` [GSAP + ScrollTrigger]
**T7 — Text-to-texture distort** → `Render text to a texture; GLSL displace on hover/scroll.` [Three.js + GLSL]
**T8 — Char bounce hover** → `Each char y -10 elastic.out(1,.4) on hover, stagger .02.` [GSAP elastic]
**T9 — Terminal type-out** → `Type code/CLI char-by-char with caret; syntax tokens fade in; loop or once; mono.` [GSAP + typer]
**T10 — AI streaming text** → `Stream tokens (variable speed, caret); markdown/code materializes; "thinking" shimmer first.` [JS stream + GSAP]
**T11 — Nav letter wave** → `Nav/link letters lift in a wave on hover (SplitText, stagger .02, elastic).` [GSAP SplitText]

═══ NX — CINEMATIC / FROM TOP-SITE TEARDOWNS ═══
**NX1 — Scroll-scrubbed video** → `Map a muted inline <video> currentTime to scroll (scrub); plays/reverses; seek-throttle (requestVideoFrameCallback); poster fallback; pause offscreen; reduced-motion → still. (Joby/aerospace).` [<video> + ScrollTrigger]
**NX2 — Ambient illustration loop** → `Crafted vector/Lottie scenes loop subtly (parallax + idle motions), react gently to scroll/hover. (Mercury).` [Lottie/SVG + GSAP]
**NX3 — 3D card motif** → `A glossy 3D card recurs across sections: rotates/flips/scales and hands off on scroll (scrub); reacts to cursor at rest. (Revolut).` [R3F/CSS3D + ScrollTrigger]
**NX4 — Particle cosmos hero** → `Full-viewport GPGPU/instanced particle field; drifts on time, parts/attracts around cursor; settles behind a prompt/headline. (Dala/nvg8).` [Three.js GPGPU]
**NX5 — Route/flight path** → `Draw a travel/network path (DrawSVG) between map points on scroll; pins drop spring; dot traces route. (HYER/Joby).` [GSAP DrawSVG + ScrollTrigger]
**NX6 — Multilingual word preloader** → `Cycle a greeting through languages synced to real load; last word masks up into the hero headline. (monopo). aria-live polite.` [GSAP SplitText]

═══ RX — PREMIUM-SAAS (Refero-featured signatures) ═══
**RX1 — Bento grid reveal+hover** → `Asymmetric bento cells reveal scale .94→1 + opacity stagger (row+col)*.05; on hover the cell lifts (y-4, glow) and inline media plays.` [GSAP + batch]
**RX2 — Spotlight glow card** → `Pointer-tracked radial highlight + border-glow follows cursor (CSS vars, rAF); scale 1.01 (Linear/Vercel).` [CSS vars + rAF]
**RX3 — Terminal/code type-out** → `Type code/CLI with caret; syntax tokens fade as typed; loop or once (Raycast/Cursor).` [GSAP + typer]
**RX4 — AI streaming text** → `Stream a response token-by-token with caret; "thinking" shimmer; markdown/code blocks materialize (AI SaaS).` [JS stream + GSAP]
**RX5 — Logo/integration orbit** → `Logos orbit a central mark on concentric rings (opposite directions); hover pauses + highlights; connectors draw.` [GSAP + DrawSVG]
**RX6 — Two-direction marquee wall** → `Rows scroll alternating directions (xPercent ±100, linear); center rows faster; pause/accent on hover.` [GSAP + CSS marquee]
**RX7 — Section cursor-spotlight** → `Over a dark section a soft radial light follows cursor revealing texture/grid; content legible.` [CSS mask + rAF]
**RX8 — Live activity feed** → `Streaming rows append top, push others down (FLIP); newest flashes accent then settles; tail fades.` [GSAP Flip]
**RX9 — Interactive product demo** → `Embedded app screenshot with clickable hotspots; click reveals a captioned panel + highlights region; arrow cycle.` [GSAP + mask]
**RX10 — Hover-play media tile** → `Poster image crossfades to autoplaying muted loop on hover + scale 1.03 + caption slide-up; pause off-hover.` [CSS/GSAP]
**RX11 — Scroll-synced UI scrollytelling** → `Pin a product UI mock; text steps swap states/highlights regions in sync (scrub) — guided walkthrough (Stripe/Mercury).` [ScrollTrigger pin + scrub]
**RX12 — Conic gradient border** → `Animated conic-gradient border slowly rotates around cards/CTAs (mask); speeds up on hover.` [CSS @property]

═══ SVG (G) ═══
**G1 — Logo draw-on** → `DrawSVG stroke 100%→0 on load, 1.2 power1.inOut; optional fill after.` [GSAP DrawSVG]
**G2 — Shape morph** → `MorphSVG between two paths (play/pause, menu/close), .4 power2.inOut.` [GSAP MorphSVG]
**G3 — Line-art on scroll** → `DrawSVG multi-path sequentially tied to scrub (stagger .1).` [DrawSVG + ScrollTrigger]
**G4 — Goo blob** → `Goo filter; blob stretches between active items.` [SVG filter + GSAP]
**G5 — Morph loader** → `Loop MorphSVG between 3 organic blobs, 1.2 each.` [GSAP MorphSVG]
**G6 — Signature stroke** → `DrawSVG a handwritten path with variable-speed ease.` [GSAP DrawSVG]
**G7 — Arc + count-up** → `DrawSVG an arc/chart stroke + number count-up in sync on enter.` [DrawSVG + ScrollTrigger]

═══ PARTICLES / BACKGROUNDS (B) ═══
**B1 — Linked particles** → `tsParticles links; nodes connect to nearest neighbors; cursor repulse.` [tsParticles]
**B2 — Mesh gradient** → `Full-screen flowing noise-shader gradient, slow, 2–3 brand colors.` [Three.js noise]
**B3 — Drifting blobs** → `Soft blurred color blobs drift + blend (mix-blend), 20s loops.` [CSS blur / canvas]
**B4 — Parallax starfield** → `Points drift toward viewer; cursor steers; depth fog.` [canvas / Three.js points]
**B5 — Grain overlay** → `Animated film-grain/noise overlay ~6% opacity.` [canvas / WebGL]
**B6 — Confetti burst** → `tsParticles confetti/fireworks on success.` [tsParticles]
**B7 — Reactive dot grid** → `Dot grid ripples/repels around cursor (inverse distance).` [canvas]
**B8 — SVG waves** → `Layered SVG waves oscillate with offset timing (yoyo).` [SVG + GSAP]

═══ GRID / GALLERY (R) ═══
**R1 — Batch grid reveal** → `ScrollTrigger.batch items: clip/scale .92→1 + opacity, stagger .06, once.` [ScrollTrigger.batch()]
**R2 — Filter reflow (FLIP)** → `On filter change, Flip animates items between layouts, .6 power2.inOut.` [GSAP Flip]
**R3 — Draggable parallax grid** → `Infinite tiling draggable grid; tiles inner-image parallax by drag delta.` [GSAP + drag]
**R4 — Cell→detail FLIP** → `Expand clicked cell to detail via Flip (shared element); ESC reverses.` [GSAP Flip]
**R5 — Masonry pop-in** → `Masonry items scale .9→1 + fade, randomized stagger (.03–.12), once.` [GSAP + masonry]
**R6 — Hover neighbors push** → `Neighbors translate/scale away from hovered item (falloff), spring back.` [GSAP]
**R7 — Velocity skew columns** → `Alternate columns translateY/skew by scroll velocity; settle on idle.` [ScrollTrigger velocity]
**R8 — Draggable explore canvas** → `Infinite draggable 2D canvas of projects; throw with inertia; items parallax + scale toward center; click → detail (Zajno/We Go Again).` [GSAP Draggable + Inertia]

═══ PHYSICS (Y) ═══
**Y1 — Gravity stack** → `Matter.js bodies fall + stack on a ground body; walls clamp.` [Matter.js]
**Y2 — Throwable bodies** → `MouseConstraint grab/throw with inertia.` [Matter.js]
**Y3 — Bouncing balls** → `Balls restitution .8 bounce off walls + each other.` [Matter.js]
**Y4 — Word physics** → `Words as bodies tumble, settle, draggable; sync DOM to bodies.` [Matter.js]
**Y5 — Pendulum/cradle** → `Constraint Newton's cradle reacts to clicks.` [Matter.js constraints]
**Y6 — Cursor chain** → `Spring-connected bodies form a wobbly chain following the cursor.` [Matter.js springs]
**Y7 — Plinko** → `Pegs + falling bodies, collisions + gravity.` [Matter.js]

═══ UI / MICRO-INTERACTIONS (U) ═══  (keep .15–.35s; never block input)
**U1 — Button press** → `Hover scale 1.03 + bg shift; active .97; sheen sweep on click; focus-visible ring.` [CSS/GSAP]
**U2 — Toggle/switch** → `Thumb slides spring (400/30); track color crossfades; check morphs in.` [GSAP/Framer]
**U3 — Input focus** → `Label floats up+shrinks; border scaleX 0→1 origin-left; soft glow; .25.` [CSS/GSAP]
**U4 — Checkbox/radio draw** → `Tick DrawSVG 0→1 + box scale pop; uncheck reverses.` [GSAP DrawSVG]
**U5 — Dropdown/select** → `Panel clip/scale from origin top; items stagger .03; arrow rotates 180°.` [GSAP]
**U6 — Tooltip/popover** → `Fade+scale .92→1 from anchor + 6px offset, .18; flip on edge.` [Floating UI + GSAP]
**U7 — Segmented control** → `Active pill slides between segments (x spring); label crossfade.` [GSAP]
**U8 — Like/save pop** → `Heart/star scale 1→1.4→1 elastic + burst particles; fill sweep.` [GSAP + canvas]
**U9 — Copy-to-clipboard** → `Icon morphs to check (MorphSVG), "Copied" fades up, reverts 1.5s.` [GSAP MorphSVG]
**U10 — Range slider** → `Thumb scales on grab; track fill follows; value bubble pops.` [GSAP Draggable]
**U11 — FAB/speed-dial** → `FAB expands to radial/vertical actions (spring stagger); backdrop dims.` [GSAP motionPath]
**U12 — Password strength** → `Meter grows + ramps red→amber→green as criteria pass; ticks draw.` [GSAP]

═══ STATE / FEEDBACK (K) ═══
**K1 — Skeleton shimmer** → `Gray blocks with diagonal gradient sweep (translateX loop 1.2s) until content crossfades in.` [CSS keyframes]
**K2 — Spinner** → `SVG arc rotate + dash pulse; replace with content on resolve, no layout shift.` [CSS/GSAP]
**K3 — Toast/snackbar** → `Slide+fade in from edge (.3 power3.out), auto-dismiss progress bar; stack offset.` [GSAP/Framer]
**K4 — Success check** → `Circle DrawSVG then check path draw (.5), scale pop; green flash.` [GSAP DrawSVG]
**K5 — Error shake** → `Field translate ±6px 3×, .3; red border + icon; inline message fades.` [GSAP]
**K6 — Empty state** → `Illustration draws/floats in (DrawSVG + sine), CTA fades up.` [GSAP]
**K7 — Optimistic update** → `Item appears instantly with a pulse; reconcile/rollback with color flash on error.` [Framer/GSAP]
**K8 — Badge bump** → `Number flips (y-roll) + dot scale pop on change.` [GSAP]
**K9 — Inline validation** → `Per-field tick/x morphs as user types (debounced); border tween.` [GSAP MorphSVG]
**K10 — Pull-to-refresh** → `Drag past threshold spins a loader (Observer); release snaps + reloads with stagger.` [GSAP Observer]

═══ OVERLAYS / MODALS (M) ═══
**M1 — Dialog open** → `Backdrop fade + blur(0→8px); panel scale .96→1 + y8→0, .28 expo.out; focus trap; ESC reverses.` [GSAP/Framer]
**M2 — Bottom sheet** → `Slide up spring; drag handle to dismiss (Draggable + inertia snap).` [GSAP Draggable]
**M3 — Side drawer** → `Panel slides in x with backdrop; content stagger; swipe-to-close on touch.` [GSAP]
**M4 — Command palette (⌘K)** → `Centered panel scale+fade; list FLIP reorder on filter; arrow-key highlight slides.` [GSAP Flip]
**M5 — Lightbox** → `Thumbnail FLIPs to full-screen (shared element); backdrop dims; swipe/arrow next.` [GSAP Flip]
**M6 — Consent/cookie** → `Slide up unobtrusively; decline = privacy default; remember choice; no layout shift.` [GSAP]
**M7 — Notification center** → `Panel drops; items stagger; mark-read fades + collapses height (FLIP).` [GSAP Flip]
**M8 — Megamenu** → `Panel clip-reveals down; columns stagger; preview crossfades on category hover.` [GSAP + clip-path]

═══ TABS / DISCLOSURE / STEPPERS (W) ═══
**W1 — Sliding tab indicator** → `Underline/pill slides to active (x+width spring); panels crossfade + slight x.` [GSAP/Framer]
**W2 — Accordion** → `Height via FLIP or measured; chevron rotates; content fades; one-open option.` [GSAP Flip]
**W3 — Stepper/wizard** → `Steps slide horizontally; progress bar fills; validate per step.` [GSAP/Framer]
**W4 — Vertical disclosure** → `Reveal nested content height + opacity, stagger children .04.` [GSAP]
**W5 — Carousel dots** → `Active dot widens to a pill; auto-advance fills a ring; click jumps + crossfade.` [GSAP]
**W6 — Filter/sort reflow** → `On filter change grid items FLIP to new positions (.5); counts count-up.` [GSAP Flip]

═══ DATA / DASHBOARD (Z) ═══
**Z1 — Line chart draw** → `Path DrawSVG L→R on enter (1.2 power1.inOut); dots pop; area fades up.` [GSAP DrawSVG + ScrollTrigger]
**Z2 — Bar grow** → `Bars scaleY 0→1 origin-bottom, stagger .06; labels count-up in sync.` [GSAP]
**Z3 — KPI count-up** → `Numbers 0→value, 1.6 power2.out, locale-formatted; delta arrow + color.` [GSAP]
**Z4 — Odometer/flip** → `Digits roll (y) on change like a split-flap; for live metrics.` [GSAP]
**Z5 — Gauge/ring fill** → `Ring stroke-dashoffset to value + center count-up; color by threshold.` [GSAP DrawSVG]
**Z6 — Live ticker** → `Streaming values fade-swap; row flashes accent on update.` [GSAP]
**Z7 — Sparkline** → `Mini line draws + last point pulses; tooltip on hover.` [GSAP DrawSVG]
**Z8 — Table row reveal** → `Rows fade+y8 stagger on load/scroll; sort re-orders via FLIP.` [GSAP Flip]
**Z9 — Map pins** → `Pins drop with spring + shadow; cluster counts scale; route line draws.` [GSAP DrawSVG]

═══ THEME / MODE (E) ═══
**E1 — Dark/light (View Transitions)** → `View Transitions API: a circular clip expands from the toggle to swap themes; fallback crossfade; persist + respect system.` [View Transitions API + GSAP]
**E2 — Theme color morph** → `Tween all --color vars between palettes (.5); icon morphs sun↔moon (MorphSVG).` [GSAP MorphSVG]
**E3 — Accent picker** → `Live-preview accent swatch; selecting tweens tokens; ring marks active.` [GSAP]

═══ ONBOARDING / FLOW (O) ═══
**O1 — Multi-step slide** → `Screens slide horizontally (x ±100%, .5 expo.inOut); progress dots fill; direction-aware.` [GSAP/Framer]
**O2 — Spotlight tour** → `Dim overlay with a moving cutout highlighting each target (mask tween); tooltip follows.` [CSS mask + GSAP]
**O3 — Success celebration** → `Confetti burst (tsParticles) + checkmark draw + CTA fade on finish.` [tsParticles + GSAP]
**O4 — Progress stepper** → `Connector lines fill between completed steps; active pulses; checks draw.` [GSAP DrawSVG]
**O5 — Plan/paywall toggle** → `Monthly↔yearly switch; prices roll (odometer) + "save %" badge pops; recommended card lifts.` [GSAP]

---
## Deploy recipes (combine IDs)
- Minimal premium: GLOBAL + S6 + T1 + C1 + C2 + N7 (+ X4 from transitions).
- Editorial agency: + S1 + V1 + T6 (+ X1 + P3 from transitions).
- Product/landing: + S4 + S5 + R5 + G7 (+ X9 from transitions).
- WebGL showcase: + H1 + D2 + F2 (one heavy WebGL only).
- Crypto/data: + H1/NX4 + D8 + S7 + Z3 (no purple gradients).
- AI product: + NX4/H1 + RX4 + RX1 + RX2 + C7.
- Premium fintech: + RX11 + S4 + Z2/Z3 + NX2 + V5 (no heavy WebGL).
- Bold fintech: + NX3 + S3 + Z3 + D7.
- Creative agency: + NX6 preloader + F2 + S1 + V1 + C4 + R8.
- Aerospace/auto: + NX1 + H3 + S2 + Z3.
- VC/editorial: + H2 + T4 + S6 + R1/R6.
- Web3/data: + NX4 + D2 + S7 + Z3.

═══ MOVIE VISUAL EFFECTS (FX) ═══
**FX1 — Matrix code rain** → `Canvas matrix-style code rain with falling vertical green glyph columns, random speeds, fading, and code bursts.` [Canvas]
**FX2 — Warp speed starfield** → `Space warp flythrough; stars radiate from center, stretching into glowing streaks on drag/replay.` [Canvas]
**FX3 — Retro VHS glitch** → `Vintage tape simulator with tracking lines, CRT scanlines, RGB shift displacement, and static noise.` [CSS + JS]
**FX4 — Hologram HUD & telemetry** → `Glowing cyan HUD layout with circular radar rings, target reticle following pointer, and telemetry readouts.` [SVG + CSS + JS]
**FX5 — Celluloid film burn** → `Warm radial gradient color leaks with simulated projector grain, dust particles, and film line scratches.` [Canvas + CSS]
**FX6 — CRT screen collapse** → `Retro CRT monitor screen collapsing into a horizontal line then a central dot and fading out on replay.` [CSS + JS]
**FX7 — Spark portal circle** → `Swirling ring portal of glowing orange sparks flying outwards, reacting to cursor attraction.` [Canvas]
**FX8 — Laser scan glitch wipe** → `Laser swipe scanning from left to right, applying horizontal glitch offsets and RGB splits to content.` [Canvas + CSS]

Rule: ONE preloader (PL*) handing off to the hero + ONE signature scrubbed centerpiece
(S1/S3/S4/S5/D2/NX*) + ONE section-transition + ONE page-transition (from
transitions-library.md) + at most ONE heavy WebGL/physics. Restraint wins.