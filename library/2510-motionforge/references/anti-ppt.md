# Anti-PPT — the scene design laws

This document is why the skill exists: a result that is "technically correct"
still fails if it feels like a PowerPoint presentation.

## Why models always fall into the slide pattern

Models are trained to arrange INFORMATION: title → explanation → supporting
evidence. That structure is good for documents and fatal for motion graphics. A
promo video does not explain — it **states**, one punch per shot, and lets the
motion and music carry the emotion. If a scene feels "under-informative", that
is a sign it is right.

## Violations → fixes

| Violation | Fix |
|---|---|
| Kicker "02 — FEATURE" + 2-line title + 2-line body + 4 chips, left/right columns | One sentence ≤ 5 words top-center + one product object rising to center |
| Three big lines with three "WITHOUT …" claims | 2-word headline + one way from the feature menu (one feature demoed, words change, object transforms, cards shuffle, tile grid…) chosen per project |
| Product B's opener uses product A's skin (palette, glow, nebula, same font) because taken from the starter/old project | Style derived from brand B via the style brief: palette from B's logo, a different character font, a different background language, a different signature motion (Law #3) |
| Every title ALL-CAPS, wide font weight 800, always centered, same letter stagger | Sentence case weight 500, emphasis on the key word (word emphasis optional — also word-by-word, size, pause, object beside the word), no automatic periods, size/direction/position alternate |
| Every claim ends with a period, even a two-word phrase | Default no period; `?` for a real question, period only for a deliberate two-short-sentence style |
| A field of 96 white bloomed bars behind the title — busy background, low contrast | Dark pocket under text, particles in dark-side palette colors and dim, ≤ 40 bright elements, bloom only on objects |
| Every opener dark with nebula/particles, background never considered per segment | Background from the theme (bright gradient, soft color, color block, paper, photo, or dark); changes decided per segment and happen behind a cut/wipe |
| Word emphasis (underline/pill) on every sentence, or the same pill+star as another project | Emphasis optional and decided in the brief; if used, one form per video, not every sentence, ornament only from brand shapes |
| App/SaaS opener shows a static zoomed/panned screenshot | UI reassembled from product components, used (cursor, finger, or self-reacting UI), data fills, transitions carried by the UI |
| A video pasted full-screen with `autoplay loop`, running on its own clock while other animation stops | Clip mounted via `clip()` as timeline-bound footage, wrapped in an animated container, with text and annotations alive over it |
| Two openers for different products both use light bars streaking sideways ("lane"/"range") — from "an object crosses every second" | Background motion chosen from the §7c menu and different from the previous project; horizontal flow only for a speed/flow theme |
| Transitions: a giant flat color block sweeping diagonally on every cut, or a thin line sweeping | Transition menu §4c: push-through 3D, card rotating from depth, thick object through the lens, brand-shape mask, light sweep; at least two kinds, one with depth, wipes ≤ 2 |
| Flat single-color background start to finish | Background surface ≥ 2 layers from §7d: horizon glow, diagonal duotone, mesh blobs, spotlight + tint, layered sky, texture — colors from the palette |
| Static background, or background color never changes even when the segment/energy changes | Background always moves (§7c); color may change when needed with a visible trigger: object covering the lens, UI action, push into a color field, sweeping field, cut on a beat |
| Copying a supplied reference's palette, font, and layout | Take its rhythm and energy only; skin is born from the product theme — say so in one sentence |
| Showing `com.example.app` (a package name) in the CTA scene | Delete it. Users don't care; a store search row is enough if needed |
| Text in/out with a static camera | Shot size changes to the storytelling element (§3b) + interleaved element choreography (§4b); camera breathing as a base layer; push-through only when motivated, ±1 per video |
| "Zoom in-out" done as a few-percent camera breath — invisible, the video still feels static | A clear shot-size change: camera moves in to the element (medium close-up / close-up) then pulls back to wide; labels on the screen layer so they aren't clipped (§3b) |
| Thick 4-layer glow on every title | Clean white title + a thin drop shadow; keep glow for OBJECTS (product objects, ornaments) |
| Warp background of 520 long white lines | 300 short dark particles in a matching palette color — the background must not compete with the subject |
| Flat even blue background | A firm vertical gradient: near-black at top, lit at the bottom horizon |
| A UI element (status badge) appears before its own sentence | Attention order: sentence → main object → supporting detail |
| Push-through zoom used on ALL transitions | A motion library: spin, 3D yaw, roll, elements flying past the lens; zoom only when motivated. "One transition type on every cut" = a PPT transition template, just an expensive one |
| Translation whip-pan — the stage edge is revealed as a black gap | Reads as "turning the page". Never move the world until its edge shows |
| Shock spin/yaw/roll (sudden zoom+rotate with blur on every cut) | That is the language of a video-editor PRESET, not motion design. Replace with breathing camera + interleaved element choreography + object wipe |
| UI demo feels static: full UI in frame, camera still, only the cursor moves, click too small to read | Camera follows the interaction when needed: move in to the area about to be clicked (scale 1.4–2.2, 0.6–0.9 s ease in-out), the click is readable, then pull back/pan to the result; not on every click |
| Different products' openers ship with the same skeleton: text zoom then exit left, three feature tiles, typed input box, hook → feature → feature → promise → logo → CTA | Three candidate concepts from the concept menu, one chosen from the product's nature; the structure fingerprint differs from the previous opener; at most two canonical components, each demanded by the concept |

## Common explainer failure

A 30 s, 6-scene explainer that feels like PPT:

| What was built | Why it's PPT | What it should be |
|---|---|---|
| 6 × `<section class="scene">` with full-bleed photos, toggled by `autoAlpha` | Changing a section = changing a slide, whatever the transition | One flowing world; scenes change because the camera/world moves or whips to another corner |
| Each section: eyebrow (kicker) + 2-line title + credit | Three text tiers = a slide layout | One big number/sentence + one label living in the world |
| Motion only Ken Burns 1.08 → 1.015 and a `#world` scale bump per cut | The same motion on every cut = a template | Parallax, objects crossing, whip, instruments (map/profile/speedometer), camera breathing differently per moment |
| Light leak on every cut | A video-editor preset | Save it for one special moment |
| No subject persists across scenes | Nothing is "carried" for the viewer | A hero present > 60% of the duration |

Lesson: narrative laws alone are not enough; you need structural bans checkable
from the code (SKILL.md → "Structural bans") and a starter that forces the right
rig.

## Principles portable to any project

1. **One shot = one statement.** A ≤ 5-word sentence is stronger than a full
   sentence. "Two words. One punch." beats "This app can do X, Y and Z for you".
2. **Attention hierarchy per scene:** sentence first, main object next, detail
   last — never reversed.
3. **Long text is a bug.** If a claim needs > 6 words, split it into two scenes
   or turn it into a visual (icon, number, mockup).
4. **Metadata is not content.** Package names, long URLs, versions, footnotes —
   drop them.
5. **A UI mockup is the exception to "little text"** — an app screen may be full
   of small text because it reads as an IMAGE, not as text. So it must be
   faithful to the real app (font, colors, layout).
6. **Motion is a sentence too.** Zoom in = emphasis; a pan = gradual reveal;
   pull-back = reveal; a small bounce = playful. Pick motion that means what the
   sentence means, never random.
7. **Transitions like a motion designer, not an editor preset.** The right ones:
   (a) the camera BREATHES — slow drift zoom, never a snap; (b) moves are done by
   ELEMENT CHOREOGRAPHY overlapping in time; (c) OBJECT WIPE — an element sweeps
   near the lens and closes the frame, the scene changes behind it; (d) a fast
   zoom only when MOTIVATED (diving into a mockup screen).
8. **The camera is the unifier.** Once a camera rig moves the whole world,
   separate scenes feel like one film. Without it, any per-scene polish still
   yields an autoplayed deck.
9. **Asymmetric in/out rhythm.** Enter slow-firm (0.7–1.3 s, `power4.out`),
   exit fast (0.35–0.55 s, `power2.in`). Symmetric feels mechanical.
10. **Pick 1–2 special moments.** The most expensive effect (3D pan per word,
    logo build-on) is used once or twice. Used everywhere, it stops being
    special.
11. **When in doubt, darken the background and enlarge the text.** Contrast is
    the cheapest production most often forgotten.

## Taste calibration (quick heuristics)

Screenshot a frame and ask:

- Could this frame be a corporate slide unchanged? → fail, rework.
- Do my eyes know where to look within 0.2 s? → if not, remove elements.
- With all text hidden, is the background still interesting but not noisy? →
  both must be yes.
- Is something moving because of the CAMERA, not because an element animates
  itself? → must be yes on every transition.
