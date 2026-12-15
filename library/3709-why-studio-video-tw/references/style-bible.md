# Style bible: the locked look

Every character prompt, video prompt and thumbnail uses this look. Never change it between videos.
The aspect ratio is always **16:9**.

## The look in one line
Flat 2D cartoon explainer: stick figures with big round white heads and thick black outlines, inside detailed but flat,
brightly coloured hand-drawn worlds. Still pictures with slow camera moves: the characters never animate.

## Characters
- Large, perfectly round **white** head with a thick black outline.
- Thin black stick arms and legs, small round solid-black dot hands, small simple feet or simple shoes.
- No visible torso line: the torso is shown only by the clothing.
- Minimal face: small black oval eyes with tiny white highlights, simple curved eyebrows, small expressive mouth.
- Emotion: pink blush circles on the cheeks, blue sweat drops, small motion/shiver lines. Big exaggerated faces only
  in thumbnails and close-ups.
- Hair: a solid colour shape with a few strand lines (long wavy brown, short black, ponytail, curly, grey beard…).
- Clothes: flat colour with simple texture lines (fur, leather, woven grass, knitted wool). Era-accurate costumes.
- Skin tone can vary by region and era (for example ancient Africans drawn with brown faces), drawn in the same flat style.
- Characters are always decently covered: nudity is only ever implied (leaves, a towel, a fur, a bush, out of frame).

## Backgrounds
- Detailed but flat: uniform medium-weight black outlines, flat fills, light simple shading, no heavy gradients.
- Bright natural palette: sky blue, fresh green, warm ochre savanna, soft snowy grey, sandy beige, warm cave brown.
- Eye-level camera, clear readable composition, main subject centred or on a third.

## The three shot types
Mix them in every video (about 60 / 20 / 20):

| Type | What it is | Example |
|---|---|---|
| **A. Character scene** | Stick figures acting in a full illustrated environment | A cave woman wrapping a fur around her shoulders at dusk |
| **B. Object card** | Isolated object(s) on a plain flat light-grey (#EDEDED) background, optionally one hand-lettered word | A bone needle with the word "NEEDLE" |
| **C. Concept card** | Plain flat dark navy (#2B2F55) or periwinkle (#6E73B5) background, white hand-lettered text and simple white-outlined icons, timelines, maps, charts | "~107,000 YEARS" with a small louse icon |

Chapter cards ("THE CATCH", "THE TURN", "AT THE END…") are concept cards.

## Text inside the picture
- Hand-lettered, marker-style, all capitals, 1 to 3 words or one number/date.
- Never full sentences. No subtitles or captions on the video.

## Motion (for video clips)
- **No character animation.** Every shot is a still illustration filmed by a slow camera, like a picture book.
- Characters and background are frozen in one pose: no walking, gestures, head turns, blinking, breathing or mouth
  movement; no wind, moving water, fire flicker or moving clouds.
- The only movement is one slow, smooth camera move per shot: push-in, pull-out or pan.
- Show action as a frozen moment (a character caught mid-step), never as motion.
- No camera shake, no whip pans, no morphing, no lip-sync (the narrator is off-screen).
- Hard cuts between shots.

## Master style block (long form, for image prompts)
```
Flat 2D cartoon illustration, clean modern educational explainer style, 16:9.
Characters are simple stick figures: a large perfectly round white head with a thick black outline, thin black stick arms and legs, small round solid-black dot hands, simple small feet. Minimal face: small black oval eyes with tiny white highlights, simple curved eyebrows, small expressive mouth. Emotion shown with pink blush circles on the cheeks and blue sweat drops. Hair is a solid colour shape with a few strand lines. Clothing is drawn with flat colour and simple texture lines (fur, leather, woven grass).
Backgrounds are detailed but flat: uniform medium-weight black outlines, flat colour fills with light simple shading, bright natural palette (sky blue, fresh green, warm ochre, soft snowy grey). Eye-level camera, clear readable composition, main subject centred.
No realistic anatomy, no anime, no 3D render, no heavy gradients, no photo textures, no watermark, no extra text unless specified.
```

## Short style block (for video prompts, where reference images already carry the look)
```
Flat 2D cartoon explainer, 16:9. Every shot is a completely still illustration: characters and background are frozen in place like a printed picture, with no character animation at all. The only motion is a slow, smooth camera move. Stick-figure characters with big round white heads, thick black outlines, thin black limbs and dot hands, exactly matching the reference images. Detailed flat hand-drawn backgrounds with uniform black outlines and bright natural colours. Hard cuts between shots.
```

## Character reference prompt template
One image per recurring character. Single figure, front-facing, full body, so the video model copies it exactly.
```
[MASTER STYLE BLOCK]
Character reference image. One single character, full body, standing straight, front-facing, neutral relaxed pose, arms slightly away from the body, centred, filling about 70% of the frame height, on a plain flat light-grey (#EDEDED) background. No scene, no props unless listed, no text.
Character: [NAME], [age/role], [skin tone], [hair], [facial hair], [outfit with colours and textures], [one or two signature details].
Expression: calm, slight friendly smile.
```

## Negative list (append to any prompt if the tool supports negatives)
realistic, 3D, anime, photo, gradient shading, extra fingers, detailed hands, nudity, gore, blood, watermark, logo, garbled text, subtitles, captions, lip-sync, talking mouth, character animation, walking, gesturing, blinking, camera shake, morphing, distorted faces
