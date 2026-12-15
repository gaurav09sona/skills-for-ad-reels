---
name: gallery-style
description: Edit the creator's talking-head reels in the "Gallery" style (documentary object staging) — the look from Inspirations/ (The Scream reel). Trigger when he asks for "gallery style", "inspiration style", "the Scream style", "museum style", or to edit a reel "like the inspiration video". Builds a Remotion composition from his cutout + voice using src/kits/GalleryKit.tsx.
---

# Gallery style — documentary object staging

Reference: `Inspirations/` (mp4 + insp1.png). Example build: `remotion/src/EmailRoiV2.tsx` (composition `EmailRoi-V2-Gallery`).

## The idea
Pick ONE **hero object** that stands for the topic (the reference uses a painting; for email it's an email printed on paper in a frame). Then stage that object on different **physical sets** beat by beat, the way a museum doc would. the creator appears as a **vintage-print cutout** (sepia, contrast, halftone) on the same sets — opening hook and CTA at minimum.

## Sets (all in GalleryKit)
| Set | Mood | Use for |
|---|---|---|
| `LampWall` | warm brown wainscot, wall lamp flickers on | hook, intro of the hero object, "the big claim" |
| `WhiteWall` | bright gallery, many frames | variants / comparisons / "there are many versions" |
| `GridSpot` | deep orange grid + drifting spotlight | one-word-at-a-time beats, tension, "strange fact" |
| `CuttingMat` | green maker's mat | "how it's made", the craft, money result |
| `DarkTexture` | near-black stone | word constellations, swing-word title, CTA |

Change set every idea (≈1.5–2.5 s). Never two consecutive beats on the same set unless the camera move changes.

## Type system
- **Editorial serif** (Playfair Display, italic 600–800): small white line + giant **red** italic word (`SerifHeadline`), single words centred (`WordByWord`), callouts (`Callout serif`).
- **Heavy sans** (Poppins ExtraBold): object titles ("THE INBOX"), 3D swing words (`SwingWord`).
- **Torn yellow tag, red caps** (`TornTag`): name super, price/number sticker, "NEXT VIDEO".
- **Small sans callouts** (`Callout`) pointing at the object; use `strikeAt` to kill the alternative ("Paid ads").
- **Constellation** of the spoken words scattered on dark texture for a contrast line.
- No subtitles. Words on screen are design elements timed to the voice.

## Motion
- `Camera` on every scene: slow push, optional drift/tilt, whip-blur + flash entrance (this is the cut).
- Frames swing onto the wall from a hinge (`HangingFrame`), overshoot, settle.
- Typewriter reveals for small serif lines; blur-in for callouts.
- `PrintTexture` over everything (halftone + grain) — this glues sets + cutout into one printed world.

## Workflow
1. Transcribe (faster-whisper `small.en`, word timestamps) → `remotion/src/data/<slug>-words.ts`.
2. Cutout: MODNet via onnxruntime → transparent `speaker.webm` (rembg is blocked on this PC by Application Control). If the source has burned captions, `PrintSpeaker` masks below `maskStop`%.
3. Pick the hero object. Beat map: one set + one type move per idea, times from the word list.
4. Build `src/<Name>V2.tsx` with a `SCENES` array (`from`, `to`, `render(at, dur)`); `at(sec)` converts absolute seconds to scene-local frames.
5. Draft at `--scale=0.5`, pull a frame sheet with ffmpeg, fix overlaps, then full render to `out/`.

## Known gaps vs the reference
- The reference uses AI-generated photoreal sets, characters and hands. Here sets are built in CSS — cleaner, less photographic. Add AI stills to `imgs/` if available and use them as set backgrounds.
- No SFX library yet (the reference uses whooshes, clicks, light hums). Add `public/sfx/` and drop them on every `Camera` entrance.
