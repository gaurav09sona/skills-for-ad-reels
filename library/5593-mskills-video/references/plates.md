# Plates: rebuilding a film from existing pictures

Use when the user hands over a finished video, a deck or stills and asks for a better version. Learned on the ucast.me event film (2026-12-05): a rebuild that keeps the old script and only cleans the pictures is the same film; the reviewer scored it like the original. Rewrite the story first (`story.md`), then decide which plates serve it.

## 1. Break the reference down

- Cuts: `ffmpeg -i ref.mp4 -vf "select='gt(scene,0.3)',showinfo" -fps_mode vfr cut-%03d.png`, then a 0.5 s contact sheet.
- Transcript: `whisper-cli -m <model> -f ref16k.wav -l auto` (16 kHz mono WAV).
- Per shot write: who, the expression, the action, the framing, the text baked into the picture. The expression matters: a plate whose face contradicts the beat (smiles at "no common language") cannot carry that beat. Replace the plate, or rewrite the line so the face makes sense ("Polite smiles."). Never cover a wrong face with VO.
- Separate music from voice to measure the old track: `python -m demucs --two-stems=vocals -n htdemucs ref.wav` (`uv venv --python 3.12 && uv pip install demucs soundfile`).

## 2. Clean the plates

1. Extract the cleanest frame of each shot at source resolution: `ffmpeg -ss <t> -i ref.mp4 -frames:v 1 A.png`. Overlay a 10 % grid (`drawgrid=w=iw/10:h=ih/10`) to read coordinates.
2. Mask every baked caption, label, logo and fake UI as white rectangles (`drawbox ... color=white:t=fill`, 4 px margin) on a black frame of the same size.
3. Inpaint with LaMa: `uv venv --python 3.12 lama && uv pip install iopaint`, then `iopaint run --model=lama --device=mps --image=raw --mask=mask --output=clean` (12 plates in ~16 s on Apple silicon).
4. Upscale: Real-ESRGAN ncnn (`realesrgan-ncnn-vulkan -n realesrgan-x4plus-anime -s 4 -m <models>`; one file per call, the folder mode failed silently). Use the anime model for flat illustration, `realesrgan-x4plus` for photos. Save as JPEG q2 at 2560 px wide to keep `public/` small.
5. Look for ghosts: open each clean plate at 100 %. LaMa leaves smears and dark boxes where a big overlay was; inpaint again with a bigger mask, then cover the area with the rebuilt UI.

## 3. Put the UI back, in code

- Measure screens in the plate (dark or bright rectangles: threshold the luma and take rows/cols over 50 %), place the UI in % of the plate so it moves with the camera.
- Clip UI to the screen quad; when the screen is in perspective, rotate/skew it to match (corner-pin) or keep it inside the screen edges.
- One honest behaviour for live captions: words appear in chunks, not letter by letter; vary entrances between UI pieces.
- Never re-add the reference's HUD chips ("SCAN THE QR · NO APP") on every shot: they read as a generated-film tell.

## 4. Make stills feel shot

- Per shot a camera move chosen for the beat (push = tension, pull = reveal), plus a slow drift (a few px on sin/cos).
- Grade per act (cold desaturated at the fall, warm after the turn) in one CSS `filter` per plate; never hue-rotate skin.
- A re-framed plate counts as a reaction only if the expression or posture changes from the shot before. A crop of the same smile is not a reaction: mark it "plate limit" in the report and propose a new plate (the listener's face, heads turning). Tested on the ucast.me film: the crop raised motion and editing scores, not emotional impact.
- Continuity sheet: costume colours, skin tones, props; grade-match drifting plates to it.

## 5. What a rebuild cannot fix

Plates without the needed emotion, character drift between generated images, and missing reaction shots. Say so in the report and offer to generate or commission new plates with the same locked character references (§ 6).

## 6. Generating missing plates

Learned on the ucast.me event film (2026-12-05): the reviewer scored it 5.8/10 and named the plates as the ceiling: no shot of the protagonist lost at the start, no real reaction shot, colour and costume drifting between plates. Cleaning cannot fix those; a new plate in the same style can.

### Honesty first

- Generated faces need care (SKILL.md hard rule 4). Only extend a cast that already exists as illustration, in its own style; never photoreal, never a new real-looking person, never a real person's likeness. Ask at the brief gate and record the answer.
- Illustrated characters are labelled illustrative: one line in the end credits or description ("Illustrated characters") and an entry in `credits.md` per generated plate (model, date, prompt, seed, reference crops used).
- Hands are the usual failure: step through every generated plate at 100 % and reject extra fingers, fused cups, melted lanyards.
- Google adds SynthID to every Gemini image; do not try to strip it.

### Expression edit or new plate

Edit the existing plate when all hold [practice]:
- the framing already serves the beat (same shot size, same angle);
- the change is face and head only: mouth, eyes, brows, a head tilt under ~15°;
- the edited area is under ~10 % of the frame and touches no hands.

Make a new plate when any holds:
- the beat needs another shot size or angle (the protagonist small and alone in a crowd; the listener's face, which is off-frame in the source);
- the action or posture changes (turning away, shoulders dropping, reaching for the phone);
- a character must enter or leave the frame;
- the edit would touch hands or more than ~25 % of the frame.

An edit keeps composition, light and continuity for free; a new plate has to earn them back through the continuity sheet.

### Workflow

1. **Lock 1–3 reference crops per character** from the cleaned plates (§ 2): one face 3/4 view, one half-body with the costume, one full figure if it exists. Crop tight, PNG, 1024 px on the long side, no caption ghosts. Name them `refs/<character>-face.png`, `-half.png`, `-full.png`; never change them mid-film.
2. **Write the shot spec** before any prompt, one block per plate:
   ```
   plate: A0 · beat: "Then, the break." (fall, 0:06–0:09)
   who: woman in mustard sweater (refs/woman-*) · emotion: unsure, a polite half-smile that does not reach the eyes
   action: holds a coffee cup, looks past camera at a group laughing in another language
   framing: wide, she is small at frame left third, crowd sharp at right, eye level, 16:9
   style: flat illustration, clean ink line, soft cel shading, same palette as refs; no text, no logos, no UI
   continuity: sweater #DD9F34, teal lanyard, gold hoop earrings, same hair volume
   ```
3. **Generate 4 drafts** with the same prompt and refs (fixed seed where the API takes one, then seed+1…+3). Draft at the cheapest tier.
4. **Pick by the continuity sheet**, not by taste: face shape, hair silhouette, costume hex (± ~8 per channel, sampled as below), props, line weight. Reject any draft that fails one item; regenerate rather than fix more than one thing.
5. **Clean and upscale** as § 2 (LaMa on stray text, Real-ESRGAN anime model, JPEG q2 at 2560 px).
6. **Grade-match** to the plate it cuts against: sample the same costume patch in both and adjust the plate's CSS `filter` (brightness, saturate) until the hex matches; never hue-rotate skin.

Sample a colour (ImageMagick): `magick plate.png -crop 40x40+560+1370 -resize 1x1\! -format "%[hex:u.p{0,0}]\n" info:` (returned `DD9F34` on the mustard sweater of plate E).

Prompt rules that keep the character: say what each reference is ("image 1 is the woman, image 2 is the room"), describe only what changes, end with "keep her face, hair, sweater and drawing style exactly as in image 1". One change per edit call; chain edits instead of stacking three in one prompt.

### Options (prices and terms checked 2026-12-05; re-check before paying)

| Option | References in | Keeps the character | Commercial use | Price per image |
|---|---|---|---|---|
| Google Gemini image (`gemini-nano-banana-2.1`; `gemini-3-pro-image` for hard shots) | up to 14 per call; Nano Banana 2.1: 10 object + 4 character; 3 Pro: 6 object + 5 character + 3 style | good with 2–4 character refs | Google "won't claim ownership"; you are responsible for use; EEA/UK/CH apps must use paid tier; SynthID always on | 2.1: $0.034 (1K), $0.050 (2K); 3 Pro: $0.134 (1–2K), $0.24 (4K); Batch −50 % |
| OpenAI GPT Image (`gpt-image-2.6-flare`, `-sunburst`) | multiple `image[]` files on `/v1/images/edits`; mask is prompt-based, applied to the first image | good; GPT Image 2 reads all inputs at high fidelity | Services Agreement: customer owns Output | token-priced ($8/M image in, $30/M image out); per-image cost of 2.6 not published [unverified]; GPT Image 2 for scale: high 1536×1024 $0.165, medium $0.041 |
| BFL FLUX.1 Kontext (`flux-kontext-pro`, `-max`) | one `input_image` (URL or base64) | strong for in-place edits; BFL: "excels at character consistency, even after multiple edits" | API terms do not state output ownership [unverified]; open `Kontext-dev` weights are non-commercial | pro $0.04, max $0.08 flat |
| BFL FLUX 3 Image (`flux-3-image`), BFL's current editor | up to 10 `images`; bounding boxes on a 0–1000 grid instead of masks | good when the prompt states relations ("the person from image 1…") | as above [unverified] | $0.048 (1K), $0.10 (2K); refs free |
| Ideogram 3.0 with character reference | one `character_reference_images` file (+ optional mask) | built for one character's face and hair | API terms silent on ownership; ban misleading use, encourage AI disclosure [unverified] | $0.10 Turbo, $0.15 Default, $0.20 Quality |
| Local, Apple silicon: `mflux` | Qwen-Image-Edit-2509/2511 (`--image-paths`, several); FLUX.1 Kontext dev (`--image-path`) | Qwen-Image-Edit-2511 improves identity and multi-person consistency | Qwen-Image-Edit: Apache-2.0; Kontext dev: FLUX non-commercial licence | free; Qwen edit ~58 GB download, ~15.5 GB RAM loaded; Kontext ~34 GB download |

Sources: aistudio.google.com/docs/pricing, /docs/image-generation, /docs/terms; developers.openai.com/api/docs/guides/image-generation, /api/docs/pricing; openai.com/policies/services-agreement; help.bfl.ai (Kontext prices), bfl.ai/pricing, docs.bfl.ml/kontext/kontext_image_editing.md, docs.bfl.ml/flux_3/flux3_image_layout.md; ideogram.ai/api-pricing, developer.ideogram.ai/api-reference/api-reference/generate-v3, ideogram.ai/legal/api-tos; github.com/filipstrand/mflux (flux and qwen READMEs); huggingface.co/Qwen/Qwen-Image-Edit-2511. All checked 2026-12-05.

Pick: Gemini Nano Banana 2.1 for new plates (4 character slots, ~$0.03–0.05 an image); FLUX Kontext pro or FLUX 3 Image for expression edits on an existing plate; local Qwen-Image-Edit-2511 when nothing may leave the machine and the Mac has ≥ 32 GB.

### Example calls (keys from env vars, never inline)

Gemini, new plate from two character refs:

```bash
b64() { base64 -i "$1" | tr -d '\n'; }
jq -n --arg p "$(cat spec-A0.txt)" --arg a "$(b64 refs/woman-face.png)" --arg b "$(b64 refs/woman-half.png)" '{
  model: "gemini-nano-banana-2.1",
  input: [{type:"text",text:$p},
          {type:"image",mime_type:"image/png",data:$a},
          {type:"image",mime_type:"image/png",data:$b}],
  response_format: {type:"image", aspect_ratio:"16:9", image_size:"2K"}}' > req.json
curl -s -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" -H "Content-Type: application/json" \
  -H "Api-Revision: 2026-05-20" -d @req.json > out.json
```

The image comes back base64 in the output step; decode with `jq` + `base64 --decode` (field path per the docs page; check one response first).

OpenAI, edit with refs:

```bash
curl -s https://api.openai.com/v1/images/edits -H "Authorization: Bearer $OPENAI_API_KEY" \
  -F model=gpt-image-2.6-flare -F size=1536x864 \
  -F "image[]=@plates/E.png" -F "image[]=@refs/woman-face.png" \
  -F prompt="$(cat spec-E2.txt)" | jq -r '.data[0].b64_json' | base64 --decode > E2.png
```

FLUX Kontext, expression edit in place:

```bash
curl -s -X POST https://api.bfl.ai/v1/flux-kontext-pro -H "x-key: $BFL_API_KEY" -H "Content-Type: application/json" \
  -d "{\"prompt\":\"The woman on the left now has a polite, tight-lipped smile that does not reach her eyes; brows slightly raised. Keep everything else unchanged.\",\"input_image\":\"$(base64 -i plates/E.png | tr -d '\n')\",\"seed\":7,\"output_format\":\"png\"}" \
  | jq -r .polling_url > poll.txt
curl -s -H "x-key: $BFL_API_KEY" "$(cat poll.txt)" | jq -r '.status, .result.sample'   # repeat every ~0.5 s until Ready; URL valid 10 min
```

FLUX 3 Image takes `{"prompt":…,"images":[url1,url2],"aspect_ratio":"auto","resolution":"match_input"}` on `https://api.bfl.ai/v1/flux-3-image`, same polling.

Ideogram, one character ref:

```bash
curl -s -X POST https://api.ideogram.ai/v1/ideogram-v3/generate -H "Api-Key: $IDEOGRAM_API_KEY" \
  -F prompt="$(cat spec-A0.txt)" -F rendering_speed=TURBO -F style_type=FICTION -F aspect_ratio=16x9 \
  -F character_reference_images=@refs/woman-face.png | jq -r '.data[0].url'
```

(`aspect_ratio` value format and `FICTION` for illustration [unverified]; the docs mark this endpoint legacy in favour of `/v2/image/generate/ideogram-3`.)

Local, mflux (`uv tool install --upgrade mflux`):

```bash
mflux-generate-qwen-edit --model qwen-image-edit-2511 --image-paths refs/woman-half.png plates/E.png \
  --prompt "$(cat spec-E2.txt)" --steps 30 --guidance 2.5 --width 1344 --height 768
mflux-generate-kontext --image-path plates/E.png --prompt "…" --steps 20 --guidance 2.5 --seed 7 -q 8   # non-commercial weights
```

### Change of state without a generator

Cheap moves that make a still feel like it reacts. None replaces a missing reaction shot; they make an existing shot breathe.

- **Parallax split (tested 2026-12-05 on plate E, 3392×1920):** depth with Depth Anything V2 Small (Apache-2.0; Base/Large are CC-BY-NC), `transformers` `pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="mps")`, 10.5 s including load. On flat illustration the map separates figures from the room cleanly. Threshold the map (> 90 of 255) for the foreground alpha, dilate it 20 px (`MaxFilter(41)`) as the LaMa mask, inpaint the background (§ 2, 29 s). LaMa fills large holes with a grey smear, so the background must move less than the dilation margin: keep the relative shift under ~1 % of the width and slightly blur the background layer. Then two `Img` layers in Remotion, background translating ~0.5× the foreground. Motion not yet rendered and reviewed [untested past the layers].
- **Two-frame expression swap [untested]:** make one expression edit of the same plate (FLUX Kontext above, ~$0.04), stack it over the original and reveal it through a feathered radial mask over the face, opacity 0→1 over 4–6 frames on the VO beat. Only the face region changes, so the cut is invisible. Check the edit did not shift anything outside the mask (difference blend of the two plates).
- **Head nod by layer rotation [untested]:** cut the head with a hand-drawn `clip-path` polygon (or the depth/segmentation mask), LaMa-fill behind it, and rotate the head layer 2–3° around the neck point with a spring (down 8 frames, back 10). Larger angles tear the neck line; stay under 4°.

### Measured locally: Z-Image Turbo on an Apple M5 with 16 GB (2026-12-05)

- `uv venv --python 3.12 mflux && uv pip install mflux` (0.24), `HF_HOME` on an external disk (the download is ~31 GB).
- Quantizing at load time (`-q 4` on every call) peaks at 25 GB and swaps: 16–20 min per image. Save the quantized model once instead: `mflux-save -m z-image-turbo -q 4 --path <dir>` (5.5 GB), then `mflux-generate-z-image-turbo --model <dir> --steps 9 --width 1280 --height 720 --prompt "Flat 2D cartoon illustration, clean line art, soft cel shading. …"`: **51 s per image including load, 8.9 GB peak**.
- Result: clean cartoon, the requested expression comes out (a lost, worried face), but the drawing style and faces do not match an existing cast; use it for new casts, or a reference-image editor (FLUX.2 klein 4B, Qwen-Image-Edit) to extend an existing one. Apache-2.0 licence (Z-Image Turbo).

## 7. 9:16 from 16:9 plates

A 16:9 plate scaled to fill 1080×1920 shows only 31.6 % of its width ((9/16)/(16/9)). Reframe each plate on purpose; a centred crop drops the face half the time.

- **Per shot, write a focal point** in plate % (`focus: [x, y]`), the face for people shots, the screen for UI shots. Take it from the grid overlay (§ 2.1).
- **Crop window:** left edge = clamp(x − 15.8 %, 0, 68.4 %) of the plate width; the face lands on a third (x ± 5 %) when the gaze needs room ahead of it.
- **Recompute the move** for the narrow frame: a horizontal pan in 16:9 covers 3.2× more of the portrait frame, so cut pan distance by ~3×; prefer push and pull (scale on the focal point) over pans; keep total magnification (cover scale × push) under 2× the source pixels (plates at 2560 px wide already sit at ~1.33× in portrait).
- **Two faces farther apart than ~30 % of the plate width** (e.g. plate E, faces at ~27 % and ~70 %) do not fit. Choose by beat: cut between two crops, one per speaker (a reaction cut for free); pan on the line with a cause (the look from one to the other); or letterbox.
- **Letterbox** when the shot's meaning is the relationship or the place (a two-shot, the wide establishing, the lone figure in the crowd): the full 16:9 plate in a 1080×608 band at y 656–1264, over a blurred, darkened copy of the same plate filling the frame; never black bars. **Crop** when there is one focal point.
- **In the starter** this is the plate's `portrait` field (`remotion.md` § Starter kit): `focus`, `move` (in plate %), `scale`, `crop2: { at, focus }` for the cut between two crops, `letterbox: true`.
- **Overlays** (rebuilt UI, labels) are placed in plate % (§ 3), so they ride with the crop; check each one sits inside the portrait window, else move it to a portrait-only anchor or swap in a full-width UI card. Give the overlay a static `box` in plate % and the starter warns when it leaves the window.
- **16:9 panels too wide or too high for 9:16** (a chat window, a Q&A board, a full-width subtitle bar): check each panel's plate box against the crop window (x inside focus ± 15.8 %, after the clamp) and its frame y against the safe zone (y 360–1420, x ≤ 960). Inside both, keep it on the plate. Too wide, too high or over the face, and the panel floats over the picture in the master (a lower-third, a title bar, a callout): drop it from the portrait plate and redraw it as a portrait card in frame coordinates (x 60–940, the same content, larger type), placed between the face and the captions, never over the face of the shot's speaker or reaction. Write each shot's face frame y range in the storyboard so the card's place can be checked.
- **Text on a surface stays on the surface.** Text that sits on a surface in the master (board, projector screen, phone, laptop screen) stays on that surface in every format: reframe (`focus` on the surface, `crop2`) or letterbox so the surface is in the crop; never lift the text off and float it as a card. An empty surface where the master showed the payoff is a P1.
- **Prove the reframe beats the centre crop.** For each reframed shot, put its portrait still side by side with a centre crop of the master at the same frame, and measure the UI text height after the crop (cap height ≥ 28 px at 1080 wide; letterbox shrinks text to 56 % of its landscape size, so check it there first). A reframe no better than the centre crop is noted in REVIEW.md.
- **Captions** at 1080×1920 inside y 360–1420 and clear of the right 120 px (platform buttons); in a letterboxed shot put them just below the band (y ~1290–1420), never over a face.
- Render one still per shot in portrait and look at all of them side by side with the landscape stills (`review.md` § Stills: all formats side by side).
