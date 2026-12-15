# Art direction and asset generation

## Style contract

One cohesive illustrated universe. Flat-vector-inspired 2D with layered depth.

Do:

- Smooth geometric shapes, bold silhouettes, minimal or no outlines.
- Solid fills plus one secondary shadow color per material. Soft gradients only for atmosphere.
- Saturated color against darker backgrounds; one dominant color per scene.
- Simplified faces with highly readable emotions; exaggerated body language.
- Props built from simple shapes with a few telling details.
- One light direction and one radius scale for the whole film.
- Population as characters: quantities are little characters, not dots or abstract bars.

Avoid:

- Photorealism, anime faces, glossy 3D renders, AI gloss, lens flare spam.
- Mixed illustration languages between shots.
- Detail in the corners that competes with the focal action.
- Text baked into generated images.
- Flat fills with no shadow tone; they read as stickers.

## Palette roles

| Role | Purpose | Example |
| --- | --- | --- |
| `bg_deep` | mystery, space, night | `#09134B` |
| `bg_violet` | depth, unknown | `#180A59` |
| `primary` | structural midground | `#243CDB` |
| `secondary` | midground variation | `#6535A8` |
| `energy` | discovery, activation, motion trails | `#22D7DA` |
| `energy_alt` | secondary energy | `#33B9D7` |
| `warm` | reveal, heat, importance | `#FF851D` |
| `accent` | character personality, small pops | `#ED4BA4` |
| `highlight` | strongest emphasis, eyes, sparks | `#FFD244` |
| `light` | readable light surfaces | `#8CAAF7` |

Every scene names its dominant role. A character's accent color may not match the scene dominant
color, or the character disappears into the background.

## Style anchor

The anchor is the single most important consistency device. It is one approved frame that fixes
palette, texture, line policy, lighting, and detail level.

1. Generate the anchor first — usually the hook or title frame — at full resolution.
2. Review it against the style preset. Regenerate until it is right; every later frame inherits it.
3. Generate every other frame as an edit/reference of the anchor, with the anchor attached.
4. For character continuity, attach the approved character sheet as a second reference.
5. Store the path in `config.style_anchor`; never replace it silently.

If a later frame drifts, regenerate from the anchor. Do not color-correct a drifted frame into the
film; drift compounds.

## Character system

Original family only. Default: geometric bird-like creatures.

Sheet must contain: front, side, three-quarter, back; happy, confused, surprised, worried; walking;
pointing. Same character, same proportions, same palette, same eye shape in every panel.

Design rules:

- Head and body large, legs short, silhouette readable at 64 px tall.
- Eyes carry emotion; mouth/beak stays minimal.
- 2–4 flat colors per character plus one accent.
- Distinguish characters by silhouette and accent, not by outfit detail.
- Lock the sheet as the image-generation reference for every later frame.
- Give the cast one shared visual grammar: same eye construction, same limb thickness, same shading.

Consistency protocol:

1. Approve the sheet once.
2. Generate every new view as an edit of the sheet, with the sheet attached.
3. Keep `palette.json` and reuse exact HEX values in prompts and code.
4. If a new asset drifts, regenerate it; never redraw the character by hand in a different style.
5. Store the approved sheet path in `config.characters.reference_sheet`.

## Environment design

Each scene is a complete illustrated environment, not a backdrop with floating objects.

Three mandatory layers:

- **Background** — sky, walls, distant structures, atmosphere. Low contrast, large shapes.
- **Midground** — machinery, architecture, terrain, and props that explain the idea.
- **Foreground** — characters, close props, particles, framing elements. Highest contrast.

Density rule: at least 8 distinct props or environmental details in a rich scene, but only 1 primary
focal point and at most 2 secondary ones. Details live at the edges; action lives in the center.

Perspective: choose one per scene (flat-on, 3/4, top-down) and keep every asset aligned to it.
Composites with mixed perspective read as stickers, not a world.

Depth cues: overlap, size falloff, atmospheric tint, and motion parallax. Use at least two.

## Asset generation

Generate separate layers. Never one flattened scene image.

Resolution: 3840×2160 for plates where supported, then crop. Sprites ≥ 2048 px on the long edge.
Keep important content 10–15% inside the frame edges so camera moves never reveal emptiness.

Background plate prompt:

```
Flat vector-inspired 2D illustration, {environment}, {time of day}, dominant {palette role} with
{accent} accents, layered depth, large readable shapes, subtle atmospheric gradient, no characters,
no text, no logos, no outlines, high detail at the edges, empty central stage for action,
{perspective} perspective, cohesive with {style anchor}.
```

Character prompt:

```
Flat vector-inspired 2D character, original {family} creature, {silhouette} body, large head,
expressive eyes, minimal beak, short legs, {body color} body with {accent} accents, {pose},
{expression}, no outline, solid colors with one shadow tone, transparent background,
consistent with the attached character sheet and style anchor.
```

Prop prompt:

```
Flat vector-inspired 2D prop, {object}, simple geometric construction, {dominant color} with
{accent} highlight, isolated on transparent background, no text, no baked shadow,
consistent with {style anchor}, three-quarter view.
```

Negative list on every generation: `photorealistic, 3D render, glossy, anime, text, watermark,
signature, logo, extra limbs, inconsistent proportions, outline, gradient mesh, busy background`.

## Craft pass

After a usable asset exists, spend one pass on craft:

- Add a second tone to every large flat fill: one lighter top, one darker bottom, one light direction.
- Give containers a rim highlight and a darker inner opening; that inner ellipse is what reads as 3D.
- Add contact shadows only where an object meets a surface.
- Keep texture subtle: grain, halftone, or paper fiber at 3–8% opacity, never over faces.
- Reuse props across scenes with color variation instead of inventing a new kit per shot.
- Check the silhouette test: blacken the frame; the focal object must still read.

## Typography

- Family from config; geometric sans for default presets, serif or editorial face for `editorial-flat`.
- Maximum two weights and one accent face per film.
- Titles: large, few words, generous spacing.
- Labels: sentence case, 3–5 words, always inside a real surface (sign, panel, screen).
- Never place type over a face or over the focal prop.

## Text in images

Never generate readable text. Generate a blank panel, sign, screen, or chart frame, then add
typography in code so it stays crisp, editable, and auditable.

## Asset manifest

For each asset record: path, scene, layer, purpose, dimensions, source model, prompt id, seed, and
status (`draft | approved | rigged`). Unapproved assets never enter the timeline.
