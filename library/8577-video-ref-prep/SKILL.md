---
name: video-ref-prep
description: Turn a messy photo or phone screenshot into a clean reference / start-frame / character image for AI image-to-video generators (Kling, Veo, Runway, Grok Imagine, Sora-style, Higgsfield, Invideo) using the PhotoCraft editor. Crops away app UI (Instagram/TikTok story chrome, status bars, captions, hashtags), isolates one subject per image, neutralises colour and harsh light, upscales to at least 1080p, and exports either a real-background ref or a cut-out on neutral grey. Use this whenever someone wants to animate a photo, make a "ref"/"reference image"/"first frame"/"character element" for video gen, or asks to "clean up this screenshot for Kling/Veo/Runway" — even if PhotoCraft isn't named.
---

# Video reference prep (PhotoCraft)

Image-to-video models copy what they're given. Their typical failures — "plastic" skin, smeared
hair, drifting colour, two people merging into one — usually start in the reference image. A good ref is:
**≥1080 px on the short side, one subject, clear and preferably front-facing, neutral even light,
no UI or text, and the target generator's aspect ratio**. This skill gets as close to that as the
source allows. Where the source makes it impossible, it says so plainly rather than hiding the
problem with invented detail.

The `photocraft` skill (`~/.claude/skills/photocraft/SKILL.md`) covers app setup and safety rules.
Follow its safety rules. The command recipes and lessons from testing are in
`references/photocraft-recipe.md`. Read it before the first edit.

## Workspace (OneDrive, so results are reachable over SSH and on every device)

Everything this skill produces goes in **`~/OneDrive/Pictures/AI video workspace/`** (rclone mount
of Taner's OneDrive). The user keeps one folder per person or project there, with the source photos
in subfolders (e.g. `Hugo/Sentfromhim/`, `Nathan/photosfromhim/`):

```
AI video workspace/<Person>/<source subfolders…>   ← sources, never modified
AI video workspace/<Person>/refs/                   ← final PNG refs
AI video workspace/<Person>/refs/work/              ← .pcraft files, transparent *-alpha.png cutouts
```
If the source sits elsewhere, still write to `AI video workspace/<Subject>/refs/` (create the
folder). Use the workspace as the headless `--headless` root so sources and outputs share one root.
Keep scratch previews and test renders out of OneDrive (use the session scratchpad).

Source files: `.heic` (iPhone) can't be opened by PhotoCraft, Pillow or ffmpeg here. Decode with
`segment.py heic` (below). Check every file is actually the person: a folder can hold stray photos.

## 1. Look at the source and ask once

Read the image yourself. Note:
- **Source type:** a camera photo, or a screenshot with app UI. For UI, note where the edge bars are
  (status bar, header, reply bar) and where overlays sit inside the frame (icons column,
  username, Follow button, hashtags, avatars).
- **Subjects:** describe each in a few words with a rough pixel box.
- **Problems:** low resolution (pixel size), colour cast, harsh sun or deep shadows, motion blur, and
  overlays sitting *on* a subject.

Then ask the user **one** AskUserQuestion that covers only what they haven't already said:
1. Which subject(s)? Make one ref per chosen subject. A whole-scene ref is an extra option.
2. Which generator? This sets the aspect ratio, see `references/generators.md`. If unknown, use 9:16
   for a person or a phone source, otherwise 16:9.
3. Background: **keep the real background** (best for real-world light and colour), **cutout on
   neutral grey** (cleanest identity ref, e.g. Kling elements), or **both**.
4. Only if the subject crop will be under ~540 px on its short side: may it use the paid
   Higgsfield AI upscale if the free result is too soft? Default is no.

If the prompt already answers everything, skip the question. If the user isn't there to answer (a batch run
or a test), use the defaults above and say which ones you assumed.

## 2. Work on copies

- Pick the mode. **Live app** if the user wants to see it or it's already open:
  `photocraft-agent --status` (start it with `photocraft-agent` if down), then MCP `mcp__photocraft__*` tools or
  `scripts/pcrun.py`. **Headless** for unattended, batch or parallel work:
  `python3 -I scripts/pcrun.py --headless <root> …`. Each headless call is a fresh engine, so open,
  edit and save in one call, and `doc_save` a `.pcraft` to carry state to the next call.
- Never modify the source file. In the live app, `image.duplicate` and work on the duplicate. Never
  close a document you didn't create, and never close a dirty one unsaved.
- Make one working document per subject, cropped from the source.

## 3. Crop first, remove second

Cropping is clean. Removal invents pixels. So remove as much as possible with the crop:
- Crop off the edge UI bars and everything beyond the subject's padded box at the target aspect
  (`image.crop`). Leave about 8–15% headroom above the head and keep the whole subject. Full body is
  best for a character.
- **Overlay on the subject** (e.g. hashtags across the feet, a username across the legs): don't
  inpaint the subject. Move the crop edge above the overlay, even if that drops the feet, and tell the
  user what was cut.
- **Thin overlays on plain background** (text rows, an icon column): `paint.remove` with one long
  stroke per row, brush about 1.2× the text height, then look at the result. Removal can copy the text instead of erasing it.
  Undo and try again with a slightly larger brush and a single stroke.
- **A second person or big object next to the subject:** large removals in PhotoCraft clone the
  subject or smear (see the recipe). First move the crop to keep as little of them as possible. If some of them is still in the frame,
  the kept-background ref will either show part of them or show a visible patch. Show the user, say
  which, and recommend the cutout version for that subject.

## 4. Light, colour, detail

In this order, and gently. Heavy processing causes the waxy "AI skin" look this skill exists to avoid:
1. `filter.noise.reduceNoise` with `removeJpegArtifact:true` (screenshots and social media re-encodes
   are full of JPEG blocks). Use moderate strength (3–5).
2. Colour: `image.autoColor`. If it overshoots or the scene has a real colour (sunset, neon that the user
   wants), use `filter.cameraRaw` temperature/tint nudges instead.
3. Harsh sun: `image.adjustments.shadowsHighlights` (shadows 15–30, highlights 0–15) to open
   faces under hats and in hard shadow. Skip it if the light is already soft.

## 5. Resolution

- Upscale with `image.imageSize` (`resample:"preserveDetails"`) to the target size: 1080×1920 for
  9:16, 1920×1080 for 16:9, 1080×1080 for 1:1. Use 1440 or 2160 on the short side if the crop is large enough.
  Then `filter.sharpen.smartSharpen` (amount 40–80, radius about 1, reduceNoise 20).
- A source crop under ~540 px is more than 2× upscaling and will look soft. Say so. If the user
  allowed it, run Higgsfield `upscale_image` on the exported PNG (upload with `media_upload`, show
  the price or credits first, one image at a time). Otherwise deliver the free version and mention the option.

## 6. Background variants

- **keep:** export the cleaned crop as is.
- **cutout:** the mask is the hard part. Default to the local AI mask, which is free and offline:
  ```
  ~/.local/share/video-ref-prep/venv/bin/python -I scripts/segment.py cut <src> \
      "<Person>/refs/work/<stem>-alpha.png" --crop X Y W H --preview <scratch>/mask.jpg
  ```
  Read the magenta preview. If the body is see-through (dark suit or sweater on a dark background),
  rerun with `--mask solid`. If faint background people, signs or chairs remain, use `--mask clean`.
  Both take `--seed FX FY`, the face position as fractions of the crop. If one mode fixes one problem
  but adds another, patch the alpha with numpy polygons. Zoom into the problem area with a
  coordinate grid first, and follow the real hair or shoulder outline: rectangular cuts leave
  visible square notches in hair. **Dark hair and suit on a dark background** (night or party flash
  photos): every model fails. Brighten the crop 2× with a grid, trace a silhouette polygon (hair →
  ears → neck → shoulders), feather it ~4 px, and take the max with the isnet mask for crisp face
  and shirt edges. This worked well for Anton. Then in PhotoCraft (headless): `doc_open` the alpha PNG → noise/colour on
  that layer → `layer.newFillLayer.solidColor {"color":"#8a8a8a"}` → `layer.arrange.sendToBack` →
  `layer.selectTop` → resize/canvas/sharpen (see the recipe). Leftover background touching the body
  (door frames, poles) can be cleared by zeroing alpha in the PNG with numpy at measured coordinates.
  PhotoCraft's own `select.object`/`select.subject` is the fallback only: on real-world photos with
  busy backgrounds it often grabbed trees and doors or cut off half a head, and it gave different
  results run to run.
  Check the edge for halos and background wedges, for example between an ear and a head. Use
  mid-grey by default. Use off-white `#f2f2f2` only for dark subjects that disappear on grey.
- **cutout at a wider aspect than the subject** (e.g. a portrait selfie for 16:9): crop the subject
  at native resolution to a bust or waist-up box whose *bottom* edge cuts the body, scale it to the
  target height, then `image.canvasSize` to the target size with `extensionColor` grey. Avoid
  crops where the source edge slices through an arm or shoulder at the *side*: on grey that shows as
  a hard vertical cut. Crop higher until only the bottom edge cuts the body.

## 7. Export and QC

- Save PNGs to `~/OneDrive/Pictures/AI video workspace/<Person>/refs/` as
  `<source-stem>-<subject>-<keep|cutout>.png`, short kebab-case, and the `.pcraft` working files to
  `refs/work/`. If a file exists, add `-2` and never overwrite. The user may name another folder.
  (The old `~/Pictures/video-refs/` location is retired.)
- Run `python3 -I scripts/qc.py <files> --aspect <ratio>`. It checks size, aspect, colour cast,
  clipping and sharpness. Then **Read every exported PNG**: qc.py can't see UI leftovers, extra people,
  cloned or melted patches, or a cut-off head. Fix and re-export anything that fails.

## 8. Hand-off

Reply briefly with:
- Each file path (relative to `AI video workspace/`, so it's easy to find over SSH or in OneDrive)
  with its size, and the qc result (PASS, or WARN with the reason).
- What couldn't be fixed and why. For example: feet hidden by hashtags were cropped off. Part of the man's hand remains in the
  kept-background version.
- 2–3 lines for the chosen generator from `references/generators.md`. For example: in Kling, add the cutout as an
  element and use the kept-background version as the start frame.
- An offer to run the paid AI upscale if the ref is soft and the user hasn't already said yes or no.
