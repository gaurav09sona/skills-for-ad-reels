# Techniques — proven effect recipes

All recipes are generic; numbers are proven starting points, not laws. Fonts,
colors, and content always belong to the user's brand. The starter carries
working versions of every helper named here.

## Contents

1. Living typography (per-letter split, optional emphasis, alternating direction) + 1b. Background contrast
2. Directional motion blur (the main differentiator from "web animation")
3. Camera: push-through (optional, motivated)
3b. Shot size: camera to the element (wide ↔ medium close-up ↔ close-up)
4. Camera: 3D pan across a sentence, word by word
4b/4c. Transitions between scenes — the correct hierarchy and menu
5. Light-leak transition
6. Glow done right (and when not to)
7. Three.js background: nebula, dust, grid, 3D ornaments, bloom
7b–7d. Bright backgrounds & switching, background motion, background surface (incl. grainy gradient)
7e. Object render-style menu
8. Icon tiles & UI mockups (incl. camera following UI interaction)
9. Deterministic typing / live numbers
9b. Video as a footage layer

---

## 1. Living typography

Two patterns recur. The stiff one: every title ALL-CAPS, one wide 800 font,
always centered, same letter stagger, no emphasis, no size variation. The alive
one: sentence case weight 500, one key word per sentence emphasized, punctuation
appearing separately after, size and entry direction alternating per scene, some
lines placed near their object (not always centered), dark scenes alternating
with bright ones.

**Emphasis menu** (pick one per video; `none` is valid):

| Variant | Feel | Good for |
|---|---|---|
| `none` — word-by-word dim → full, size, pause, or icon/UI beside the word | calm, product-led | SaaS, AI, minimal brands |
| `pill` — color block expanding from the left | firm, digital | apps, SaaS, tech |
| `under` — thick underline drawing from the left | editorial, calm | finance, productivity |
| `marker` — slanted highlighter, slightly transparent | warm, human | education, community, food |
| `box` — thin outline drawing around | technical, precise | developer tools, hardware |
| `color` — only the word's color changes | luxe, minimal | fashion, property, auto |
| `strike` — a strike then a replacement word | ironic, before/after | "not X, but Y" promos |

**CSS (core)**
```css
.line{font-size:112px;font-weight:500;letter-spacing:-.015em;color:#fff;white-space:nowrap;
  text-shadow:0 4px 28px rgba(0,0,0,.5);line-height:1.1;opacity:0}
.line.sm{font-size:74px}.line.md{font-size:92px}.line.lg{font-size:128px}
.line.xl{font-size:150px;font-weight:600;letter-spacing:-.02em}
.line.ink{color:var(--ink-dark);text-shadow:none}   /* for bright scenes */
.wd{display:inline-block;white-space:nowrap}
.ch{display:inline-block;will-change:transform,opacity,filter;opacity:0}
.txt2{display:inline-block;opacity:0}   /* punctuation, OPTIONAL */
.hl{position:relative;display:inline-block}
.hl i{position:absolute;transform:scaleX(0);transform-origin:0 50%}
.hl-t{position:relative;opacity:0}
.hl.pill{padding:.02em .24em .04em;border-radius:.26em}
.hl.pill i{inset:0;border-radius:inherit;background:linear-gradient(95deg,color-mix(in srgb,var(--accent) 70%,#000),var(--accent) 60%,var(--accent-lit))}
.hl.pill .hl-t{color:#fff}
.hl.under i{left:0;right:0;bottom:-.04em;height:.14em;border-radius:.07em;background:var(--accent)}
.hl.marker i{left:-.1em;right:-.1em;top:.5em;bottom:-.02em;background:var(--accent);opacity:.55;transform:scaleX(0) rotate(-1.5deg)}
.hl.box i{inset:-.06em -.14em;border:.04em solid var(--accent);border-radius:.12em;background:none}
.hl.color .hl-t{color:var(--accent)}
```

**Text doors** — eight entries/exits (only `.txt` is split per letter; emphasis
and punctuation have their own tweens). `ch` = splitChars result, `el` = the line
element:
```js
const inUp  =(ch,el,at,{dur=.8,st=.024}={})=>{tl.fromTo(ch,{opacity:0,yPercent:60,scaleY:1.45},{opacity:1,yPercent:0,scaleY:1,duration:dur,ease:'power4.out',stagger:st,immediateRender:false},at);blurTween(tl,el,at,30,0,dur,VERT);};
const inLeft=(ch,el,at,{dur=.75,st=.02}={})=>{tl.fromTo(ch,{opacity:0,xPercent:-45},{opacity:1,xPercent:0,duration:dur,ease:'power4.out',stagger:st,immediateRender:false},at);blurTween(tl,el,at,50,0,dur,{ease:'power4.out'});};
const outUp =(ch,el,at,{dur=.4,st=.01}={})=>{tl.to(ch,{opacity:0,yPercent:-70,duration:dur,ease:'power2.in',stagger:st},at);blurTween(tl,el,at,0,45,dur+.1,{ease:'power2.in',...VERT});};
// inDown, inRight, inDepth, inMask, inWords, outDown/Left/Right/Depth follow the same shape (see starter)
const mark=(hl,at)=>{const i=hl.querySelector('i');if(i)tl.fromTo(i,{scaleX:0},{scaleX:1,duration:.5,ease:'power3.out',immediateRender:false},at);
  tl.fromTo(hl.querySelector('.hl-t'),{opacity:0,yPercent:60},{opacity:1,yPercent:0,duration:.7,ease:'power4.out',immediateRender:false},at);};
```

**Hard typography rules:**
1. Sentence case, weight 500–600. All-caps + 800 + wide font only for ONE
   emphasis scene.
2. Word emphasis OPTIONAL — decided in the brief. If used: one form per video,
   not every sentence, different from the previous project. If not: emphasis from
   word order, size/weight, dim → full, pause, or an object beside the word.
3. Two consecutive scenes never match in size (sm/md/lg/xl), entry direction, and
   position (center / near object / top-left).
4. A long sentence splits into two lines with different weights, or the second
   line becomes a `.txt2` that pops after.
5. Titles, claims, short phrases DEFAULT WITHOUT a period. Punctuation only when
   it changes meaning or rhythm; if used it is a separate element appearing last.
6. Text stuck to an object sits beside it, not forced to center over it.

## 1b. Contrast: background submits to text

- **Text pocket:** in the text area, background luminance ≤ 25% (dark) for white
  text or ≥ 80% (bright) for ink text. If the background is busy, place a
  `.pocket` (dark radial gradient) under the text and turn it on with the text.
- **Any background element** (particles, shapes, texture, lines): color from the
  DARK side of the palette, opacity ≤ .35 inside the pocket, ≤ 40 visible bright
  elements, small size. Bloom threshold high (≥ .55), objects only.
- **Quick test:** screenshot a full-title frame, convert to grayscale; if any
  background is as bright as the letters, it is too busy.
- **Dark–bright rhythm:** alternate dark and bright scenes — cross-scene contrast
  is stronger than any in-scene effect.

## 2. Directional motion blur — SVG `feGaussianBlur`

CSS `filter: blur()` blurs every direction ("out of focus"). AE motion blur
blurs ALONG the motion. `feGaussianBlur` takes a separated `stdDeviation="x y"`:

```js
// per tween: widen the filter box (default clips the tail)
f.setAttribute('x','-70%'); f.setAttribute('y','-70%');
f.setAttribute('width','240%'); f.setAttribute('height','240%');
blur.setAttribute('stdDeviation', `${v} ${v*0.08}`);   // horizontal motion
```
Attach the filter when the tween starts, RELEASE it when it ends
(`filter:'none'`) — a permanent SVG filter re-rasterizes every frame.

## 3. Camera: push-through (optional, motivated)

One transition from the §4c menu — quota ±1 per video, only with a reason
(diving into a mockup, into a logo hole), not between every segment. Three steps
on the `#world` rig: push IN to the leaving text (`power2.in`), cut, pull BACK
from the new oversized text (`power3.out`). The scale jump at the cut is unseen
because it happens on a covered/empty frame.

## 3b. Shot size — camera to the element (so it isn't static)

"Zoom in-out" in motion graphics means a SHOT-SIZE change: the camera moves in to
the storytelling element, then pulls back. A few-percent breath is the base
layer, not the answer when a video feels static.

- **Wide** — whole composition; when many elements or a wide line must be read.
- **Medium close-up** — the main element with a little context; ~⅓–½ of frame.
- **Close-up** — one element or its detail fills most of the frame; for emphasis.

Focus point = the center of the element currently telling the story. Shots change
on the content beat: in to A → wide → in to B. Vary sizes; two same-size shots in
a row feel flat. At a cut the camera may already be in close-up (the scene is
born close, then pulls back).

```js
const CAM = {s:1, fx:W/2, fy:H/2};
const shot  = (at, dur, s, fx, fy, ease='power2.inOut') => tl.to(CAM, {s, fx, fy, duration:dur, ease}, at);
const cutTo = (at, s, fx, fy) => tl.set(CAM, {s, fx, fy}, at);
function applyCam(t){
  const s = CAM.s * (1 + .01*Math.sin(t*.7));               // subtle breath over the shot
  let tx = W/2 - CAM.fx*s, ty = H/2 - CAM.fy*s;
  tx = Math.min(0, Math.max(W - W*s, tx)); ty = Math.min(0, Math.max(H - H*s, ty)); // don't reveal edges
  world.style.transform = `translate(${tx}px,${ty}px) scale(${s})`;
}
```
Use one scale system per wrapper (don't also tween `#world` scale from a separate
breathe). The world/background must overscan the frame so the edge clamp doesn't
lock the shot. Labels/HUD go on a screen layer outside the rig so they aren't
clipped.

## 4. 3D pan across a sentence

For 1 (max 2) special segments: a sentence WIDER than the frame, the camera
travels it, each word builds as it passes.
```js
tl.set(line, {x:W/2, xPercent:-6, rotateY:10});          // parent: perspective
tl.to (line, {xPercent:-94, duration:2.9, ease:'power1.inOut'});
tl.fromTo(words, {opacity:.2, yPercent:16, scale:.96},
  {opacity:1, yPercent:0, scale:1, duration:.55, ease:'power2.out', stagger: panDur/(n-1)*0.95});
```
The word ahead of the camera stays dim (~20%) waiting; passed words stay bright;
`rotateY` swings so it feels like a curved dolly.

## 4b/4c. Transitions between scenes

Two cheap-looking transitions to avoid: translation whip (reveals a black gap,
"turning the page") and shock spin/yaw (sudden zoom+blur is an editor preset).
Correct order:

1. **Camera breathes** (base, always on): the world rig drifts zoom ±4–5% per
   scene, `sine.inOut`, alternating direction, chained without jumps.
2. **Interleaved element choreography:** old elements exit (fast, `power2.in`,
   directional blur) WHILE new elements enter — the time overlap is what makes it
   feel alive.
3. **Object wipe:** an ornament (brand shape) sweeps NEAR the lens and closes the
   frame at the cut; the scene changes behind it.
4. **Motivated zoom:** push-through as a transition (quota ±1) only when there is
   a reason.

**Transition menu (§4c)** — at least TWO kinds per video, at least ONE with
depth, wipes at most twice:

| # | Transition | How | Feel |
|---|---|---|---|
| 1 | Push-through 3D | `camThrough` + layers at different `translateZ` (perspective 1400px) | diving into the world |
| 2 | Card/object rotating in | next object arrives from depth (`rotateY` −35° → 0), old one leaves opposite | premium, tactile |
| 3 | Object through the lens with THICKNESS | extruded logo / glass card / 3D tile grows 1 → 2.5×, directional blur, frame briefly covered | cinematic |
| 4 | Light sweep (leak / bloom through) | light covers 40–60% of frame at the cut, not 100% | soft |
| 5 | Mask reveal via a brand shape | new scene seen through a growing logo/letter hole (`clip-path`/`mask`) | strong brand |
| 6 | Whip with directional blur | world shifts 120–200 px + 18 px blur, 0.3 s, alternating direction | energetic |
| 7 | Rack focus / depth | old scene blurred & pushed back, new one sharp from the front | narrative |
| 8 | Interleaved, no cut | old exits fast while the new is already in; camera keeps breathing | flowing |
| 9 | Background swap behind #1–#5 | dark↔bright/color-block change happens while the frame is covered | new segment |

Rejected as a default: a flat color block/bar sweeping the full frame, a thin
line sweeping, and one transition type repeated on every cut.

## 5. Light-leak transition

Not a sweeping light line (looks cheap) but a soft light ball bleeding from the
edge, alternating left/right: a round div ±2400px, radial-gradient bright core →
transparent, `blur(64px)`, `mix-blend-mode:screen`, on the TOPMOST layer (above
vignette — it is light in front of the lens). In `sine.in` 40% of duration → out
`sine.out` 60%; slow diagonal drift; tint to the brand accent.

## 6. Glow done right

Glow on every title = dull, tacky text.
- Title: full white + `text-shadow: 0 4px 28px rgba(0,0,0,.5)` only (a readability
  drop shadow, not glow).
- Keep glow for product OBJECTS: tiles/cards (bright rim + inner glow from below),
  mockups, ornaments, spectrum bars.
- Realistic elements (app-store rows, buttons) get NO glow — the more realistic,
  the more wrong glow is.
- WebGL bloom: `threshold ≥ 0.5`. A low threshold makes the whole frame white.

## 7. Three.js background

Layers back to front, all bound to `state`:
- **Nebula:** fbm-noise shader plane, `NormalBlending` (never additive — it
  stacks through bloom → white), vertical gradient lighting the horizon, top
  dimmed ~70%. The antidote to a "flat background".
- **Dust:** 1000–1500 `Points`, size ∝ 1/z, twinkle via per-seed sine.
- **Floor grid:** `fwidth`-antialiased shader, fade FAR before the horizon; per
  scene opacity 0.2–0.6.
- **3D ornaments:** `Shape` + curves → `ExtrudeGeometry` + bevel,
  `MeshStandardMaterial` + a DirectionalLight (Basic material looks flat, and flat
  = PPT). Wobble on the Y axis with a sine ±0.55 rad; never rotate fully (a flat
  object seen edge-on becomes a line).
- **Bloom:** `UnrealBloomPass(strength .75–.95, radius .7, threshold .52)`.
- **WebGL camera:** per-scene `camZ` dolly + slow handheld sway + beat shake via
  high-frequency sine.

## 7b. Bright backgrounds & switching

Dark WebGL is one language. A background may switch per segment (dark for the
problem → bright for the solution → color block for the CTA) — change it BEHIND a
cut/wipe so the jump is unseen. Bright can be a soft two-color gradient, flat
pastel with blobs, a solid color block, textured paper, or a photo with a
gradient. When switching to bright: swap text to `.ink`, turn off the dark pocket,
lighten the vignette (0.3–0.4), turn off WebGL bloom. A background never stays
static (§7c); a color change needs a visible trigger.

## 7c. Background-motion menu — "motion every second" ≠ objects streaking

Choose one language in the brief, different from the previous project:

| # | Background motion | Feel |
|---|---|---|
| 1 | Textured background + camera breathing + one subtle drift (tint/light/grain) | calm, expensive |
| 2 | A large gradient slowly moving/rotating (2–3 palette colors) | soft, modern |
| 3 | Floating color blobs (2–4 blurred circles) | friendly, light |
| 4 | Living paper grain (per-frame offset from `t`) | organic, print |
| 5 | One light sweep per segment | premium |
| 6 | A big geometric shape (circle/line/negative logo) rotating over 20–40 s, 2 parallax layers | brand, strong |
| 7 | Particles rising slowly (dust, bubbles) | warm, alive |
| 8 | A breathing grid/pattern (scale/opacity 1.0↔1.04) | technical, precise |
| 9 | A giant ghost text drifting slowly behind | editorial |
| 10 | Themed photo/illustration with Ken Burns + 2-layer parallax | narrative |
| 11 | Horizontal flow (streak/lane/rain) | speed, data — ONLY for a speed/flow theme |
| 12 | Palette color fields swapping (0.15–0.3 s, triggered by an object, UI action, or beat) | pop, energetic |

One language per opener (two if the background switches between segments). Written
in the brief on the "background motion" line, separate from "signature motion"
(which moves OBJECTS/text, not the background). The background is never static in
any scene.

## 7d. Background-surface menu — gradient, light, texture (not flat)

The "dark ≤ 25% / bright ≥ 80% under text" rule is a TEXT-POCKET rule, not a
command to make the whole background flat. Every background has ≥ 2 layers (base +
light/texture/blob); colors from the palette, not pure black/white.

```css
/* a. horizon glow (dark) */ background:radial-gradient(70% 42% at 50% 108%,color-mix(in srgb,var(--accent) 34%,transparent),color-mix(in srgb,var(--accent) 12%,transparent) 48%,transparent 70%),linear-gradient(180deg,#05060a,var(--base) 60%,#0b1020);
/* b. diagonal duotone */ background:linear-gradient(160deg,color-mix(in srgb,var(--accent) 55%,#000) 0%,var(--base) 45%,color-mix(in srgb,var(--accent-lit) 30%,#000) 100%);
/* c. bright mesh (blobs) */ background:#F7FAFF; + 3–4 radial-gradient blobs 800–1200px drifting ±60px
/* d. spotlight + tint */ background:radial-gradient(55% 60% at 50% 40%,color-mix(in srgb,var(--accent) 18%,var(--base)),var(--base) 75%);
/* g. grainy gradient */ saturated 2–3 color gradient ON shapes + a fine grain layer on top of everything
```

### Grainy gradient

A saturated soft gradient plus fine even grain. The grain reads as print/analog
and doubles as dither preventing banding on compression. Put the gradient ON
shapes (circles, arcs, holes), 2–3 far-apart colors over a deep base; add a
monochrome grain layer over the whole frame:
```css
.grain{position:absolute;inset:-60px;pointer-events:none;filter:url(#grain);opacity:.22;mix-blend-mode:overlay}
```
```js
const grainAt=t=>{const k=Math.floor(t*12);grainEl.style.transform=`translate(${k*37%60-30}px,${k*61%60-30}px)`;}; // deterministic
```
Encode with `-crf 10–12 -tune grain` and check the MP4 — compression can eat the
grain and reveal banding.

## 7e. Object render-style menu — one family per video

| Style | Look | On the web | Good for |
|---|---|---|---|
| Flat solid | even fills, no shadow, geometric | SVG/CSS | consumer apps, education |
| Soft 3D / clay | matte pastel, rounded thick, soft shadow | Three.js Standard roughness .7–.9, or generated image | friendly fintech, education |
| Glossy 3D | shiny plastic, rim light, reflection | Physical clearcoat 1 + envMap | tech, security, gaming |
| Glass / glowing orb | transparent, refraction, glowing core | Physical transmission 1 + small bloom | AI, portals, eye guide |
| Isometric | 30° angle, no perspective | CSS isometric or ortho camera | property, SaaS, process maps |
| Realistic metal/marble | PBR, DOF, cinematic dark | Three PBR + HDRI + DOF, or an imported render | awards, luxury, events |
| Neon line on dark | thin glowing outline | SVG stroke + thin glow | tech, music, portals |
| Flat character illustration | vector figures, warm colors | SVG/PNG layers | community, service, explainer |

Realistic objects (metal, marble, devices) are most efficient as a generated
image/render animated as a layer — don't force Three.js if the result is far
worse. Written in the brief, different from the previous project.

## 8. Icon tiles & UI mockups

**Icon tile** (ONE way to present a feature, not a default): rounded square
~210px, bright accent rim 2px, inner glow from below, white stroke icon 3.5–4.5,
1–2 word label below; enter `back.out(1.9)` stagger 0.15.

**UI mockup:** big-radius bezel + `overflow:hidden` screen; the mockup content
uses the REAL product FONT & COLORS (it is judged as "the app", not decoration).
Live elements inside (spectrum, numbers, sparkline) run from the same data source
as the 3D background. Enters as an OBJECT (rising from the bottom, `rotateY`
±10–24° with a `perspective` parent), not as a layout column.

**Camera following UI interaction** — so a demo isn't static and the click is
readable:
```js
const camTo=(ui,target,at,{s=1.8,dur=.8,fy=.45}={})=>{
  const W=ui.offsetWidth,H=ui.offsetHeight;
  const cx=target.offsetLeft+target.offsetWidth/2, cy=target.offsetTop+target.offsetHeight/2;
  tl.to(ui,{x:W/2-cx*s,y:H*fy-cy*s,scale:s,duration:dur,ease:'power2.inOut'},at);};
const camWide=(ui,at,dur=.9)=>tl.to(ui,{x:0,y:0,scale:1,duration:dur,ease:'power2.inOut'},at);
```
Move in before the click, hold while the button presses, then pull back to the
result. 1–3 important clicks per act get a zoom; the cursor lives INSIDE `ui` so
it scales with the button.

## 9. Deterministic typing & live numbers

- Typing: `tl.fromTo(o,{i:0},{i:n, ease:'none', onUpdate: el.textContent = str.slice(0, Math.round(o.i))})` — not `setInterval`.
- Uptime/counter: `f(t) = base + (t - tStart)`, formatted in the render loop.
- Sparkline/spectrum: a sum of sines at different frequencies over `t` — cheap,
  organic, reproducible.
- Numbers that change per frame use `font-variant-numeric:tabular-nums` +
  `min-width` so the container doesn't jitter.

## 9b. Video as a footage layer

A clip can be a layer like AE footage — cut, positioned, masked, graded, and
animated with other elements. All starters carry `clip()`.
```js
clip($('#v1'), {at:4, in:1.5, out:6, rate:1, hold:false});  // at = timeline second; in/out = source cut
tl.set('#box1', {autoAlpha:1}, 4);
```
Animate the WRAPPER, not the `<video>`. The clip content follows the timeline
clock (synced on play, seeked on scrub/pause). No `autoplay`/`loop` attribute, no
manual `play()`. Format: MP4 H.264 (`yuv420p`, `+faststart`) or WebM VP9, no
audio, 720p–1080p, 3–8 s. At most 2–3 clips visible at once. Verify with
`snap.mjs` at seconds that contain a clip.
