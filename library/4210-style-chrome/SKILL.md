---
name: style-chrome
description: Iridescent chrome 3D style for video and motion design: liquid metal and holographic thin-film surfaces
  in a pale product-photography studio, softbox reflections, oil-slick colour shifts, mercury-like motion. Good for
  tech launches, premium products, fashion, music and "future" brands. Use when someone wants a video, shot, animation,
  title or ad in chrome style, or asks for liquid chrome, liquid metal, holographic, iridescent, oil-slick, Y2K chrome,
  mirror metal, mercury, thin-film or "chrome 3D" looks.
---

# 24 Iridescent chrome

> Chrome has no colour of its own: it is a portrait of the room, and the room is what you design.

## 1. What defines it
- A perfect mirror metal (polished chrome, mercury, liquid metal) shows only its surroundings. Iridescence comes from a
  thin transparent film on top (oil on water, soap, anodised titanium, heat-tinted steel): light reflecting from the top
  and bottom of the film interferes, so the colour shifts with viewing angle and film thickness. Product photographers
  shoot such objects in a "tent" of softboxes, flags and reflector cards, designing the reflections stroke by stroke.
- **The signature trick:** long clean softbox highlights that bend over the form, with a thin-film colour shift
  (magenta → gold → cyan) sliding across the surface as it turns.
- **It is NOT:** neon or synthwave on black (glow, grid floors; chrome reflects light, it does not emit); a gold or
  copper metallic with diffuse colour (that is a tinted rough metal); a rainbow gradient on a matte shape (no
  reflections, so it reads as plastic).

## 2. The master's details
1. ★ **Designed reflections.** Two or three long, sharp-edged softbox strips plus a broad overhead, black flags
   between them so the form has dark "lines" that describe its curvature.
2. ★ **Thin-film iridescence by angle.** Hue depends on view angle and film thickness (380–650 nm range): grazing angles
   go one colour, facing angles another; the shift moves as the object or camera moves.
3. ★ **Contact and ground.** A soft contact shadow and a sharp reflection in a glossy floor, the reflection fading with
   distance (a gradient-roughness floor).
4. Fresnel: edges reflect more and brighter than the centre, even for metal with a tint.
5. Horizon line: the seam where the cyclorama meets the floor appears as a line across the lower part of the object.
6. Clean, unbroken specular highlights: no noise, no fireflies, edges crisp on the polished parts.
7. A tint for identity: chrome can carry a colour (copper, rose, the brand's hue) in its reflectance, not in diffuse.
8. Secondary reflections: the object reflects its own parts (an arm reflected in the body) and nearby props.
9. Micro-imperfections at close range: very faint polish swirls or a fingerprint smudge that roughens one area.
10. Liquid behaviour (for liquid metal): surface tension rounding every edge, ripples carrying reflections, blobs
    necking before they separate.
11. Pale studio: a light grey or pastel cyclorama, so the chrome reads by its darks (flags) and its colour shifts.
12. Pastel gels on some cards (peach, lilac, mint) that appear only in the reflections.
13. Edge bevels: even hard objects have a rounded edge (r ≥ 1–2 mm scale) to catch a hairline highlight.

## 3. Materials, light and palette
- **Materials:** metal with metalness 1, roughness 0.03–0.08 for polished, 0.15–0.3 for satin parts; a thin-film coat
  (IOR ~1.3–1.4, thickness 380–640 nm); a glossy ceramic or acrylic plinth (roughness 0.15–0.25); a floor with roughness
  rising from 0.05 near the subject to 0.4 far away.
- **Light:** the environment *is* the light. Build a studio HDRI: an overhead softbox (bright, large), two vertical
  strips left and right (one warm 3800 K, one cool 6500 K), black flags, a pale backdrop, a few gel cards. A small
  key spotlight for the contact shadow.
- **Palette (starting points):** cyc `#EDEBEA` → `#D9D9DC`; tint copper-orange `#F2A270` (or the subject's hue); gel
  peach `#FFB26A`, lilac `#C9B6E8`, mint `#BFE8D8`; flag black `#0E0906`; floor reflection darkening to `#3B2717` in
  warm setups.
- **Value:** chrome's value range is the room's: from flag black to softbox white, within one object. Plan where the
  darks fall.
- **Type:** chrome lettering works as extruded, bevelled letters; one short invented or given word.

## 4. How to build it
### 4.1 The world
- Plane 1: the cyclorama sweep (pale, a soft gradient to the top), with softbox and flag stands just off frame
  (visible only in reflections, or one stand edge at frame edge).
- Plane 2: the turntable/plinth with a polished metal rim; the subject.
- Plane 3: foreground blur of a reflector card or a glass object edge; dust motes in the key beam.

### 4.2 The subject made of the medium
- Rebuild the subject as smooth, bevelled volumes (subdivided, all edges rounded), so reflections flow continuously.
  Blocky subjects: round every edge and use slight pillowing on faces.
- Identity colour → metal tint (reflectance colour), not paint. Eyes or details in a contrasting glossy black dielectric
  (clearcoat) so they read.
- Liquid moments: a landing ripple travels up the body; reflections bend with it (perturb normals with a travelling
  radial wave, amplitude 0.02–0.05 of the size, decaying over 0.6 s).

### 4.3 Texture and surface
- Bake the environment to a prefiltered map once (PMREM or equivalent).
- Normal perturbation for ripples and polish swirl (very low amplitude), animated only during motion.
- Thin-film: use a physical iridescence parameter if the engine has one; otherwise compute hue from
  `cos(theta)` × thickness through an interference ramp and multiply the reflection.

### 4.4 Light and finish
- Tone mapping: ACES or AgX with exposure set so the softboxes clip only in their cores.
- Very subtle bloom only on the softbox cores (threshold high), chromatic aberration ≤0.5 px at the edges.
- Fine grain (2%) to avoid banding in the cyc gradient.
- Depth of field: f/4-ish; the plinth front edge slightly soft.

### 4.5 Engine notes
- **Canvas 2D:** fake it with a pre-rendered environment strip mapped by normal: for each pixel of a 2.5D normal map of
  the subject, look up a horizontal band image (softbox/flag stripes) by `nx, ny`, add a hue shift by `nz`. Works for
  logos and flat-ish forms.
- **three.js / WebGL:** `MeshPhysicalMaterial({ metalness: 1, roughness: 0.06, iridescence: 0.55,
  iridescenceIOR: 1.35, iridescenceThicknessRange: [380, 640] })`; build the studio as emissive planes in a scene,
  bake with `PMREMGenerator.fromScene`; floor with `MeshStandardMaterial` roughness 0.2 and a reflector or SSR.
- **After Effects:** Element 3D or Cinema 4D Lite with a studio HDRI; or 2D: CC Glass + a reflection map layer and a
  "Colorama" thin-film ramp driven by a normal pass.
- **Blender:** Principled BSDF metallic 1, roughness 0.05, add a "Thin Film" (4.2+) layer, thickness 400–600 nm; a
  world built from emission planes; Cycles with clamp indirect ~10 to avoid fireflies.
- **Generative prompt:** "iridescent liquid chrome sculpture on a white ceramic turntable in a pale product photography
  studio, long softbox reflections, black flags, thin-film oil-slick colour shift, glossy floor reflection, soft
  contact shadow, clean premium render".

## 5. When to use which part
| Moment | Element | How |
|---|---|---|
| Establishing | the studio with turntable | pull back; reflections of the softboxes visible |
| Hero | the subject turning | iridescence sliding as it rotates 30–90° |
| Macro | an edge highlight | crisp hairline highlight, polish swirls at 8x |
| Data / text | extruded numbers on plinths | each number a chrome object with a floor reflection |
| A product | the product on the turntable | classic; design the reflection lines to its form |
| A logo reveal | molten metal pours and settles into the mark | surface tension, one ripple |
| Transition | lights down, reflection swap | |
| 3 s | one action (a pirouette, a mercury landing) | |
| 30 s | turntable, macro passes, a liquid moment, the hero turn | |
| 9:16 | a tall softbox strip running the full height of the subject | |
- Suits: tech, audio, fashion, cosmetics, launches. Fights: handmade warmth, heritage, rustic, anything textual.

## 6. Motion and camera
- Hard chrome moves slow and heavy; liquid chrome moves fast then wobbles with high-frequency damped ripples
  (frequency ~6–9 Hz, decay 0.4–0.7 s).
- The turntable eases in and out (never constant spin in a hero shot); rotation reveals the iridescence.
- Camera: a slow push or a crane with the subject's jump, a log pull-back to reveal the studio, then a ramp back in.
  The camera's motion makes reflections slide; that is half the beauty.
- **Hero action:** a pirouette or a landing "like mercury": ripples run up the metal and bend the softbox reflections.
- **Breaks it:** reflections that do not move with the camera (a baked texture), noise in highlights, a black void
  environment that makes the chrome read grey.

**A 3 s beat map (a starting point; retime to the music):**

| Time (s) | What happens |
|---|---|
| 0.0–1.1 | turntable eases a quarter-turn; iridescence slides |
| 1.1–1.7 | crouch and spring; reflections stretch with the motion |
| 1.7–2.4 | landing: ripples run up the metal (6–9 Hz, decaying) |
| 2.4–3.0 | the out: lights dim to silhouette, the next world flies in |

## 7. Transitions
- **Lights go down:** the studio dims, the backdrop warms and the subject falls into silhouette (the film's out).
- **Reflection becomes the world:** push into a reflection on the surface until the reflected room is the next scene.
- **Melt and pour:** the subject melts into a pool whose reflection is the next scene.
- **Burnish in:** arriving from a burnished surface (the film's in from graphite).

## 8. Sound
- **Music:** glossy half-time synthwave/outrun (~80 bpm): detuned supersaw pads, a rolling 16th octave bass, an FM bell
  as the "chrome" voice, gated-reverb snare, dotted-8th echo arps.
- **Foley:** turntable motor easing, an inharmonic FM "ping" (metal), a liquid morph for a landing, sparkles for
  ripples, a heavy switch for studio lights.

## 9. The epitome check
- Are there long, sharp softbox highlights with black flag lines between them?
- Does the iridescence change with angle as it turns?
- Is there a soft contact shadow and a fading floor reflection?
- Do edges brighten (fresnel)?
- Is the studio pale (not black), with stands or gels hinted in reflections?
- Are highlights clean (no fireflies, no banding)?
- Is the subject smooth and bevelled so reflections flow?
- Does the camera move so reflections slide?
- At a 480×270 crop: a crafted reflection, a seam, a swirl or the floor gradient?
- **Failure modes:**
  - *Grey plastic:* chrome in an empty environment. Fix: build the studio environment with contrast (flags).
  - *Rainbow gradient:* hue painted on, not by angle. Fix: a thin-film term driven by view angle and thickness.
  - *Neon on black:* glow, grid floor. Fix: a pale studio, reflected light only.
  - *Turntable product render with no life:* Fix: one physical action (a jump, a liquid landing) with ripples.
- **Level-up moves:** ripples that bend reflections; a self-reflection; a gel card only seen in reflection; a
  roughness gradient on the floor; an identity tint that shifts toward gold at grazing angles.

## 10. Reference implementation
- Film: style 24, scene time 70.5–73.5 s (`TL.chrome`; film-1 time 69–72).
- Code: `scenes/chrome.js` (three.js; studio built from emissive cards baked to PMREM; copper chrome with iridescence
  0.55, IOR 1.35, thickness 380–640). Frames: `frames/chrome/`, `frames/chrome-tr/`.
- Worked example: the turntable eases Clawd to three-quarter; he crouches, springs into a pirouette and lands like
  mercury; ripples run up the metal and bend the softbox reflections.
- Transitions: in from graphite (burnished to a mirror); out to puppet, house lights down and a cloth flown in on a
  batten (`CONTRACT-NOTES.md`).
- Sound: `music/NOTES.md` § 24 chrome; `music/styles/chrome.mjs`, `music/sfxgen/chrome.mjs`, `cues/chrome.json`.
