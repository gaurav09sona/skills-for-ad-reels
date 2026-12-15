# Styles — directions, concepts, explainer modes

Style is born from the theme (Law #3). This file is the menu you choose from and
record in the config `brief`. Two consecutive projects must not reuse the same
row.

## Style directions (pick one; combine two deliberately)

| Direction | Background | Typography | Signature motion | Good for |
|---|---|---|---|---|
| Cinematic dark | near-black gradient, WebGL particles/nebula, bloom on objects only | clean bold grotesk | push-through, light in front of the lens | creative tools, gaming, tech |
| Poster color-block | big solid color fields changing per scene, no gradient | very bold display, huge letters clipped by the edge | block wipes, text hitting the frame edge | consumer apps, music, events |
| Editorial bright | white/cream, wide empty space, thin lines | display serif + small grotesk | soft glides, drawing lines, calm camera | productivity, finance, SaaS |
| Paper & print | paper texture, collage cutouts, stamps, tape | handwriting + serif | objects flying then landing, tilted angles | education, community, food |
| Retro / analog | faded colors, grain, scanlines, VHS frame | 70s–90s geometric | controlled glitch, rough zoom, freeze | nostalgia, music, entertainment |
| Brutalist mono | black-and-white, hard grid, ruled boxes | monospace + condensed | hard cuts, shifting blocks, blinking cursor | developer tools, technical |
| Pastel cheerful | stacked pastels, big round shapes | thick rounded sans | elastic bounce, blooming shapes | kids, health, lifestyle |
| Luxury dark | black + gold/bronze, soft shadow, sheen | tall wide-spaced serif | slow motion, sweeping light, depth | fashion, auto, property |
| Flat pop with photos | bright neutral alternating with solid brand color fields; flat shapes and stickers from the logo geometry + soft 3D illustration | rounded geometric sans + huge clipped words | cut-out people popping up, elastic stickers, color fields snapping on the beat | consumer apps, fintech, e-commerce, youth brands |
| Grainy gradient | deep base; saturated 2–3 color gradient shapes glowing from within; fine grain across the frame | clean small grotesk or minimal bold display | shape layers opening/rotating slowly, camera through a shape hole, a guiding light orb | tech, AI, music, fintech, premium launches |
| Snappy loop | bright cream ground, soft brand-tint blobs, light grain; full-frame colour fields at act breaks | big 2-line grotesk headlines per act | everything slams in (`back.out` + 60 ms click), tap ripples, cutouts hover above devices, short camera pushes, the close exits so it loops (`references/snappy-loop.md`) | product loops, feature teasers, launch bumpers, social promos |

Two consecutive openers using the same row is a danger sign; pick another or
combine two rows in a way not used before.

## Concept menu (opener/promo) — choose a skeleton, don't inherit one

Pick three candidates, choose one from the product's nature, and record the
`concept` id + the structure fingerprint in the brief.

| # | Concept | Premise |
|---|---|---|
| 1 | one-continuous-shot | the whole video is one space/object without a cut; text sticks to the world's surface |
| 2 | pure-typography | words are the subject; sentences build, break, reassemble; letters form the logo at the end |
| 3 | problem-vanishes | a messy world is tidied by one product action → clean world → logo |
| 4 | before-after | the difference seen side by side; a moving divider is the transition |
| 5 | journey-inside-ui | the camera flies inside a giant interface; features are places passed |
| 6 | product-macro | extreme close-ups, detail by detail; the whole product only appears at the end |
| 7 | object-metaphor | the product as a real object (key, seed, bridge…) transforming, ending as the logo |
| 8 | living-number | one big number becomes the story; the world behind it changes |
| 9 | one-feature-demo | one best action from input to satisfying result; other features are only a glimpse |
| 10 | question-answer-diegetic | a question written IN the world, the answer is a product action |
| 11 | rhythmic-collage | fast fragments on the beat, returning to one motif |
| 12 | logo-as-stage | the logo shape grows into a room; every scene happens inside the logo geometry |
| 13 | object-relay | one object passes through service acts (need → pick → collect → pack → arrive); each transition carried by that object |
| 14 | brand-system-showcase | the brand itself is the product: logo, symbol, mascot, stickers, type, palette introduced as one family |
| 15 | claim-how-result | a calm feature announcement: short claim → the UI used by a cursor → the result blooming from the UI |
| 16 | living-ui-ecosystem | app/SaaS as a working system: scattered tools tidied by one icon, a persona uses the flow, results live |
| 17 | flat-pop-with-photos | a cheerful lifestyle brand: real cut-out people, flat shapes, brand color fields alternating fast |
| 18 | through-gradient-shapes | one brand shape repeated in glowing layers; the camera/orb passes layer by layer |
| 19 | product-tour-with-claims | the real UI used like a tour, stopping every few seconds at a short claim on a brand color field |

**Concept rules:**
- Don't inherit a fixed rundown (hook → feature → feature → promise → logo → CTA).
  Scene count and kinds follow the concept.
- At most two canonical components (text zoom → exit left, three tiles, typed
  input, push-through, light leak, logo + CTA centered), each demanded by the
  concept.
- The structure fingerprint (`concept · n scenes · main object per scene · opener
  · closer`) must differ from the previous opener.

## Opening menu (first 3 seconds)

Cold open on the subject, a diegetic question, a number already running, a hand
arriving, one letter that becomes the logo, an object crossing the lens — chosen
from the concept, not a fixed "logo then tagline".

## Closer menu

Logo build-on, a color field the logo turns into, the product resting in the real
world, a CTA that grows from the last UI, the object arriving at its receiver —
one special moment, not a generic centered logo + CTA.

## Explainer modes

An explainer tells a picture story with VO; it does not promote. Confirm the mode
in intake with a one-line recommendation (history → 4 or 1; news → 2; product →
3; motion/route → 5; character science/education → 6; light topic → 1).

| # | Mode | Feel | Good for | Assets |
|---|---|---|---|---|
| 1 | Cartoon collage | cream paper, flat cutout illustration, color pills, handwriting | science/kids education, light topics | generated illustrations → background removed |
| 2 | Visual journalism | black, real photos, yellow highlighter, source tags | news, viral issues, geopolitics | freely licensed photos (Wikimedia/NASA) |
| 3 | White catalog | white grid, photo cutouts, mixed type, scribbles | products, brands, company profiles | product/people photos, background removed |
| 4 | Vintage sketch | sepia paper, engraving/etching, classic serif, rust annotations | history, biography, inventions | engraving-style generated illustrations |
| 5 | Continuous action (vector) | a flowing world, one subject, numbers inside the world, changing angles | speed, routes, transport, sport, process | 100% drawn SVG, no generation |
| 6 | Cartoon stage | flat bright, one stage per scene, jointed characters acting, machines/water/plants alive, no captions | character science/social education, process & impact | vector body & world; heads generated → local expressions |

**Two motion modes:**

| Mode | World | Main motion | Modes using it |
|---|---|---|---|
| FLOW | a parallax strip flowing from a speed profile, the subject fixed in frame, world objects crossing | the world moves | continuous action |
| COLLAGE | still paper/photo/white holding cutouts and photos, may be larger than the frame | camera: `into` → `settle` → `look` → `home` then HOLD; assets `fly` and keep floating | cartoon collage, visual journalism, white catalog, vintage sketch |

**Explainer hard rules (beyond the general laws):**
- Every person/company/place/product NAMED must appear (its photo) in that scene.
- No text below 30px on the 1080 stage (body ≥ 44, label ≥ 34, credit ≥ 30) — it
  is watched on phones.
- Viewpoint changes: no three consecutive scenes at the same angle; each fact gets
  its instrument (speedometer, map, elevation profile, interior, front view).
- One scene = 3–5 elements stacking in per phrase, not one image faded in.
- Collage mode has real camera choreography (close-up → glide → zoom out), not
  just elements in/out.
- Closing message includes the full VO script; save it as `vo-script.md`.

## Cartoon-stage laws (mode 6)

1. **One stage per scene, the camera is never wide.** Zoom 1.08–1.95; a
   thumb-sized subject on empty ground = a slide (structural ban #6). Split the
   world into frame-sized stages, not one big map explored from far.
2. **Continuous inside a stage, cut between stages** (cut or a 96px slide).
3. **Each stage has ≥ 10 moving things.**
4. **A jointed rig, not a whole image** — joints rotated via manual transform
   proxies (no GSAP `transformOrigin`/`rotation` on joints, no `x/y` tween on a
   translated group).
5. **Zero captions; text only diegetic.**
6. **Bright flat palette; not paper, not grain.**
7. Heads may be generated raster with blink + expression variants; bodies and the
   world are vector.
