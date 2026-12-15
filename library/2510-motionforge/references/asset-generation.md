# Asset generation — GPT image, transparent cutouts

MotionForge animates cutouts: transparent-background PNGs that the camera moves
across and the timeline animates. This file is the pipeline for producing them
with GPT image, so the user pastes prompts, drops in PNGs, and the build binds
them by `id`.

The rule of the pipeline: **you write the prompts, the user runs them in GPT,
the config binds the results.** You never claim an image exists until the user
confirms the file is in `assets/`.

## Step 1 — Decide how many assets, and confirm the count

Derive the asset list from the scenes, then state the count to the user before
generating anything.

- **One recurring hero** carried across most scenes (Law: a visual through-line).
- **A few props per scene** that the scene actually needs (a tool, a chart, a
  device, a character prop). Aim for 2–4 reusable props, not one new image per
  scene.
- **Backdrops** only if a style needs a full-bleed image (usually not — the
  background comes from the CSS/WebGL surface, not a generated image).

Then say it plainly, for example:

> I'll generate **10 assets**: 1 hero robot, 3 tools (wrench, gear, terminal),
> 2 charts (bar, line), 2 UI cards, 2 decorative shapes. Confirm the count, or
> tell me to add/remove.

Wait for confirmation (or an adjusted number) before emitting prompts. Record
each planned asset as an entry in the config `assets` manifest (id, file, empty
prompt to fill in Step 2).

## Step 2 — Write an `ASSET-PROMPT.md` file (do not dump prompts in chat)

Always create a real file at the project root, `ASSET-PROMPT.md`, not a chat
message the user has to scrape. The file's header states the rules once so they
are not repeated per block:

- **Save path stated once**, e.g. "Save each result as a transparent PNG at
  `assets/gen/<id>.png` — the file name is the block title, so no renaming
  needed." You choose the id and set the config `file` path to match; never make
  the user rename anything.
- **One GPT chat** for the whole set so style, palette, and lighting stay
  consistent.
- **Shared art direction and palette** stated once in the header.
- **Transparency fallback** stated once (see the clause below).

Then one `## <id>` heading per asset, each followed by a single fenced block the
user copies straight into GPT. Structure inside every block:

```
Create a <art-direction> illustration of <subject with explicit palette hexes>.
Style: <the shared style words>, no gradients, no outlines, no texture, no 3D.
Palette limited to <the hexes>.
Subject centred with generous empty margin, transparent background (PNG with
alpha), no background shapes, no floor, no shadow, no text, no watermark. <SIZE>.
```

**Always include a size**, chosen per role (this is required, not optional):

| Role | Size |
|---|---|
| Hero, device, big object shown large / in close-up | `Square 2048 x 2048` |
| Small ornament (spark, dot, icon reused small) | `Square 1024 x 1024` |
| A portrait/vertical subject (phone, standee) | `Portrait 1080 x 1920` |

Keep at least the stated pixels so close-ups stay sharp (resolution ≥ display
size × the max camera zoom). Do not add scene context, captions, or lighting
that implies a floor.

### Reference-first for recurring characters

If several assets share a character, make the `-ref` asset first, then in the
later blocks say "using the attached character as reference (same face, hair,
outfit)" and have the user attach the ref image in the same message. Independent
objects (devices, icons, props) need no ref — one consistent chat is enough.

### The mandatory transparent-background clause

Append this (or an equivalent) to every image prompt:

```
Transparent background, no background, isolated subject, PNG with alpha,
no drop shadow on the ground, no scene, no text, no watermark.
```

GPT image honors "transparent background / PNG with alpha" for isolated
subjects. If a returned image still has a background (Step 4 catches it),
re-run with "cut out on a pure transparent canvas, subject only" emphasized, or
remove the background locally.

## Step 3 — Style-matched prompt templates

Match the prompt's art direction to the project's `brief.objectStyle` and
`style` so all assets read as one set (mixing styles looks like stock clip-art).
Replace `<subject>` and keep the transparent clause.

| Style direction | Prompt art-direction stem |
|---|---|
| Flat solid | `flat vector illustration of <subject>, solid fills, no gradients, bold clean geometry, <palette>` |
| Soft 3D / clay | `soft 3D clay render of <subject>, matte pastel, rounded thick edges, gentle soft shadows, <palette>` |
| Glossy 3D | `glossy 3D render of <subject>, shiny plastic, rim light, subtle reflections, <palette>` |
| Cutout collage (cartoon) | `flat cartoon cutout of <subject>, warm illustration, thin texture, slight hand-drawn edge, <palette>` |
| Visual journalism (photo) | `realistic photo of <subject>, neutral studio look, sharp focus` (real people: use licensed stock, never generate a real person) |
| Vintage sketch | `vintage engraving / etching of <subject>, sepia ink, fine crosshatch lines, antique print look` |
| Line neon | `thin glowing neon outline of <subject>, single stroke, dark-friendly, <palette>` |

`<palette>` = the brief palette hexes in words ("deep blue #0B0E14 with mint
#7CF0C6 accents"). Keep the same stem across every asset in the project.

### Characters and faces

- Generated **fictional** characters are fine. Do not generate a real, named
  person's face — use licensed stock for real people.
- For expressive characters, generate a neutral head, then vary expression
  locally if needed (the bang-motion `kepala-ekspresi` approach); or generate a
  few expression variants as separate assets.

## Step 4 — Bind, check, and post-process

When the user says the PNGs are in `assets/`:

1. **Check transparency and framing.** Open each and confirm: real alpha (no
   white/checkerboard baked in), subject centered with margin, resolution high
   enough for close-ups (≥ the display size × the max camera zoom; aim ≥ 1024 px
   on the long edge, larger for hero close-ups).
2. **Remove a stray background** if one slipped through: re-prompt, or cut it
   locally. Do not ship a cutout with a visible box around it.
3. **Bind by id.** Fill each manifest entry's `file` and `prompt`. Scenes
   already reference the `id`, so nothing in `scenes` changes.
4. **Animate as a layer, not a static photo.** A cutout enters as an object
   (rise, pop, parallax), the camera moves across it, and it keeps a subtle
   float — never Ken Burns alone (that reads as a slide, structural ban #4).

## Notes

- Prefer generating **stills**, then animating them in the timeline. Video clips
  are heavier and only worth it for real motion as evidence (see techniques §9b).
- Keep the whole set in one art direction. If the user wants a mixed look, make
  the switch a deliberate moment, not an accident.
- Store every prompt in the config so the asset set is reproducible and a future
  edit ("make the robot orange") is a one-line prompt change plus a re-run.
- Never send the user's private data or brand secrets into a prompt beyond what
  the asset needs.
