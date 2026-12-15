---
name: motion-reference-teardown
description: Turn a reference video into a measured build spec you can hand to an editor or an AI agent. Use when asked to analyse, break down, reverse-engineer or "steal the technique" from a motion-graphics video, ad, promo or explainer. Covers ffprobe/ffmpeg measurement, contact sheets, frame-diff motion series, beat tables with frame ranges, type scale as a percentage of frame height, palette sampling, transition mechanics, audio evidence limits, and converting "keep / drop" findings into a beat sheet and sound plan.
---

# Reference teardown into a build spec

A teardown is not a description. It is a table of measurements taken from decoded frames, plus an honest note about what could not be measured. Every number in the case studies in `references/` came from decoded frames of a real file; beat boundaries are stated to the nearest few frames.

Use this when someone supplies a reference ("make it feel like this", "how did they do this transition", "break this down before we shoot") or when planning a piece whose budget is one reference.

## Global rules

- **Canvas and rate:** read them from the reference. Any build spec this skill produces must state its own canvas and fps explicitly, not assume one.
- **Seams:** if the spec has scenes, it must state the rule — the last frame of a scene is the first frame of the next, verified by pixel-diff. If the piece is one continuous world or one render, say "no seams by construction".
- **Motion:** every move in the spec is named as an easing curve, never left as "smooth" or "fast".
- **The end:** the spec must end bright — no fade, no dim, no dark end.
- **Arabic:** text animates per word, never per letter. Flag any per-letter style as Latin-only.
- **Audio:** nothing loud; sound effects stay clearly audible under the voice.

## 1. What a complete teardown contains

1. **Spec sheet** — container, codec, resolution, fps, frame count, duration, audio format/channels/sample rate.
2. **Corrections** — anything the first verbal description got wrong, stated before the beat table. This is the most valuable section; it stops the build from copying a misreading.
3. **Beat table** — frame ranges, what appears, exact on-screen text, what the driver/character does. One row per beat.
4. **Transition mechanics** — how each colour/scene change is actually built (wipe origin and echo rings, whole-canvas pan, shape morph), not just "a transition happens".
5. **Motion series** — mean frame-to-frame change per beat, so pacing and the quiet parts are numbers.
6. **Type scale** — cap/key-word band height as a percentage of frame height, plus tier count and alignment.
7. **Palette** — sampled hexes with the share of frame pixels, and the accent discipline.
8. **Camera and depth** — real camera moves vs. object/rim movement, light direction, shadow type, depth of field.
9. **Sound** — what the audio evidence proves and what it cannot; speech start/end and pauses; the picture's relationship to the voice.
10. **What makes it work** — 5–8 mechanisms, each stated as a rule, not an adjective.
11. **Build plan** — a `steal` / `do not take` list mapped to your runtime, then a beat sheet in your own format, frame numbers and mechanics.

## 2. Measurement procedure

Work at the reference's native resolution and frame rate. Frame numbers are 1-based unless you explicitly decode with `-start_number 0`; state which convention you used. `seconds = frame / fps`.

```bash
# 1. Spec
ffprobe -v error -show_streams -show_format -of json ref.mp4

# 2. Decode every frame, numbered
mkdir -p dec
ffmpeg -y -i ref.mp4 -vsync 0 -start_number 0 dec/%04d.png
# file NNNN = frame NNNN (0-based)

# 3. Contact sheet, one frame every N (start coarser, then refine boundaries)
ffmpeg -y -i ref.mp4 -vf "select='not(mod(n\,15))',scale=180:-1,tile=8x6" -frames:v 1 sheet.png

# 4. Audio evidence
ffmpeg -v error -i ref.mp4 -af "silencedetect=noise=-40dB:d=0.12,astats=metadata=1:reset=0" -f null -
ffmpeg -y -i ref.mp4 -filter_complex "showspectrumpic=s=1600x600" spec.png
```

Then measure with a small script on the decoded PNGs:

- **Motion series:** mean absolute difference between consecutive frames. Peaks = movement; near-zero runs = holds. Use it to find beat boundaries more precisely than the contact sheet.
- **Colour:** quantise to 4-bit and take the top clusters; report each as hex and the percentage of frame pixels. Report the accent's share — it is usually under 2%.
- **Type bands:** threshold dark/light pixels, find contiguous rows with ink, convert each band's height to a percentage of frame height. Report tier count and whether the block is centred or offset.
- **Element tracking:** for a moving word or object, report the leftmost/rightmost ink column or the bounding box per frame. This is how you prove a collision, an overshoot or a float.
- **Continuity:** frames where nothing changes at all are a defect in a "never still" piece; count frames with change below a threshold and say so.

**Precision rule:** a contact sheet every 15 frames only proves boundaries to ±7 frames. Say "about" until the motion series or a frame dump pins it. Never round a measurement to a nicer number.

## 3. Evidence rules

- **Only claim what the data shows.** A mono mix cannot prove which transient is a voice and which is an effect; if you cannot separate them, write "burst at 3–10 kHz, attribution unknown". Do not invent a sound design from a spectrogram.
- **Separate measured from judged.** "Peak change 56, the busiest part" is measured. "Feels premium" is a judgment; put it in a "why it works" section, labelled as reading.
- **Do not infer a build from an artefact.** A glossy object can be 3D or a rendered 2D sprite; a "camera move" can be a whole-canvas pan. Say what the pixels do, and name the plausible constructions.
- **Name the language and the dialect** if you can, and say if you cannot transcribe. Do not paraphrase copy you cannot read.
- **Never reproduce another brand's assets.** Record palette and type as study values; the build plan uses your own.

## 4. From findings to a build plan

The teardown is only half the deliverable. Convert it:

1. **Steal list** — 3–4 mechanisms that transfer to your runtime and grammar. For each: what it is, where it goes in your beat sheet, and how it is drawn in your tool.
2. **Do-not-take list** — what clashes (field colour, gloss level, cut rate, a price/CTA structure you do not have, a cursor character when you already have one). This prevents a mashup.
3. **Beat sheet in your format** — your frame count and fps, your scene starts, one mechanic per beat, a hold length per beat. Carry the reference's *pacing curve*, not its content.
4. **Sound plan** — one cue per event type, and the level relative to the voice. If the reference is voice-led, say the picture is timed to the voice and build the SFX from scratch.
5. **Open decisions** — the 2–4 choices only the client can make (character style, wording, end line). State them; do not silently choose.

A good plan closes with: "nothing has been built" — a clear boundary between measurement and work.

## 5. Checklist before you hand it over

- [ ] Spec sheet from `ffprobe`, not from the filename.
- [ ] Frame convention stated; every time in the plan matches a frame number.
- [ ] Corrections section written first.
- [ ] Beat table covers 100% of the runtime with no gaps or overlaps.
- [ ] Every transition has a named mechanism and a frame/window length.
- [ ] Type scale as % of frame height, not absolute pixels at one resolution.
- [ ] Palette hexes with pixel share; the accent singled out.
- [ ] Audio claims limited to what the mix can prove.
- [ ] Frame-diff series supports the pacing claims (peaks and holds).
- [ ] Keep / drop lists, then a beat sheet in the target format.
- [ ] Approximate values labelled approximate.

## Case studies

- `references/case-calm-37s-arabic.md` — a 37.6 s, 720×1280, 30 fps Arabic piece. A plug-character with a cable drives every transition; circle wipes from the cursor, whole-canvas eased pans, a kashida stretch with a live pixel counter, a time-saved table, a 100-frame type-on, a whip-zoom to avoid, and a cursor that docks into the logo. Ends with a 30 s remap (keep / drop / beat sheet).
- `references/case-glossy-22s-gulf.md` — a 22.5 s, 720×1280, 30 fps Gulf-Arabic course promo. Twelve fast beats, one glossy object per word, orbit-ring background, a strike-and-replace price beat, a chrome counter, and the rules that make it read premium rather than busy. Includes a steal / clash list against a calmer grammar.

Read the closer match first; both files show the measurement format end to end, including the corrections sections and the "what I cannot prove" notes.
