# Animated documentary explainer (Vox-style, 16:9, 1-15 min, voice-over + paper collage)

Profile: `assets/style-profiles/documentary-explainer.json`. Ranges are still wide: treat them as a guide, not a rule.

## Goal
Make a problem told in numbers understandable through a story, with one image per idea. The voice-over sets things up, the animation shows the proof. The tone is a narrator's, not a host's.

## Structure
| time | role | content |
|---|---|---|
| 0-10 s | hook | a shocking number, shown large (year counter, duration), then the contrast with today |
| body | successive sets | one subject covered from several angles: numbers, map, chart, archetypal character, short story |
| end | question | a quote or a question that flips the problem ("who benefits") |

## Pacing
- Slow, measured voice-over: 120-130 words/min, 23-27 pauses per minute (up to 1.4 s). The silence lets viewers read the image.
- 12 cuts/min plus 6 transitions/min; 10 words per shot; longest shot 7.7 s. A scene lasts one sentence and moves to the next through a drawn transition (zoom into a detail, crumpled paper, closing circle), or through a clean hard cut (common in real Vox), never through a soft dissolve.
- **Animate drawn elements on twos** (strokes, highlighters, annotations: about 12-15 real fps, each frame held for 2), **camera and map moves at full frame rate**. It looks handmade without becoming hard to read. In a real Vox, an ellipse draws on over 0.67 s on twos (frames held for 2) while the map glides smoothly. In After Effects: Posterize Time (12-15) on the drawn layers only. **Exception**: the "cinematic" archive documentary renders smooth (0-4% repeated frames); animating on twos belongs to the drawn and collage styles.

## The five layers of a scene
1. **Text**: minimal entrance (simple pop).
2. **Main object**: paper unfold or position pop.
3. **Background**: static.
4. **Secondary objects**: set dressing, constant slight slow animation.
5. **Camera**: slow push-in or pan across the scene.

## Illustrations: what the script calls for
| line | scene |
|---|---|
| a year, a number | boxed year counter, giant number with a typewriter caption |
| a duration | cut-out clock under the number |
| a place | paper map of the city, area highlighted in the accent; then zoom out to the world map with red circles |
| a trend | hand-drawn chart, red circle on the key year, then a very tight zoom on that point |
| an archetypal person | black-and-white cut-out character on an accent-color disc, title above |
| a proportion | drawn pie chart filling up, key slice in the accent |
| a conclusion | serif quote, key word highlighted in the accent, cut-out hand entering from the bottom |

## Design
Two variants. **Real Vox** (measured on real Vox excerpts) is the reference; the **paper collage** variant is a busier interpretation, to pick only if the brief wants that handmade look.

**Real Vox**
- **Flat cream** background (#f5f4e9 to #f7f5ec) or white, no stains or creases.
- **Palette that changes from one video to the next**, often two or three bold colors: for example red-orange #fa4c19, blue #80a1d6, yellow highlighter #faf100, near-black ink #161517.
- **Clean vector** charts, annotated with a hand-drawn black ellipse.
- Places on a **black-and-white satellite map**, hand-drawn cross in an accent color, black box label (name in condensed caps, city in smaller white serif).
- Hard-edged yellow highlighter, on body text only.
- Titles in bold condensed caps, narration in serif. The exact font names are not confirmed.

**Paper collage variant**
- Cream paper background #f2ebd9 to #e6ddcc, with stains, creases and scraps of paper stuck in the corners.
- A single accent color, teal (#316f6c, dark #194a49), plus a red for circling. Ink #2a251f. Low average saturation (0.14).
- Cut-out photos of people, black and white, with a white sticker outline; halftone dots and paper texture on the objects.
- Titles in bold condensed caps, narration in serif, typewriter captions; key word highlighted with a rough-edged flat block.

## Directing attention
- **Only one thing sharp at a time**: the rest of a list, a text or a map fades to 10-20% opacity. The eye has one target.
- **The dimming appears in one frame** (hard cut, no fade), punctuated by a short, dry sound: it needs no animation to get noticed.
- Contrast within a text: the rest drops from 100 to 20% over 0.3 s with a +10% zoom, then the kept words reveal through a 0.3 s eased wipe.
- **Drawn stroke**: irregular line about 5 px wide, revealed over 0.7-1 s, eased at both ends, edges that "boil" 4 times per second, in Multiply mode. A perfectly straight line looks "computer-made".
- Highlighter: near-constant speed, line by line with an offset, because viewers read along.
- Area of influence or signal: white ripples spreading from the point, laid flat in the map's perspective. Move from one place to the next along with the voice through a traveling focus blur.

## Three stock scenes and their settings
- **Map**: HD map, country masked and tinted in the accent with a halftone, revealed through an ink overlay; camera diving in with **animated depth of field** (blur 600, focus following the country); clouds in Screen at 40% on two levels, which the camera flies through.
- **3D parallax**: set + cut-out subjects, blended by hue, temperature and a **flattened shadow** (black copy squashed and blurred); serif title animated by index; a thick stroke drawing on links to the next scene, the camera follows it.
- **Infographic**: white paper, orange highlighter in Multiply stretching left to right with a halftone inside, chart drawing on, dots popping with an echo, macro shot with depth of field (blur 400).
- Textures everywhere: cardboard in Multiply at 30%, halftone at 40%.

## Sound
- Narrator voice-over (audiobook-narrator timbre, medium speed), dark, mysterious synthwave music underneath.
- Around -20 LUFS: lower than Shorts, the voice stays soft.

## "Cinematic archive" variant
- 2.33:1 frame (1920x824), heavy grain and vignette, very dark background (#091414) or cork (#402e1d to #6b523b), **a single red accent** (#b0503f). Serif close to Cormorant Garamond, typewriter close to IBM Plex Mono (not confirmed).
- **No cuts**: a single camera glides from one document to the next (map, corkboard), moves of 1.3-1.9 s, holds of 0.4-3.5 s, the picture never stops. Rendered smooth at 30 fps.
- **The graphic lands on the word**: red circle drawn over 0.3 s starting 0.1 s after the word, "FAILED" stamp on the verb, text typed at about 21 characters per second that finishes on the key word.
- The body text of a document turns into unreadable gray lines: only the circled sentence can be read.
- A state verb is illustrated literally ("plunges into darkness": blackout over 0.3 s before the word, then a spotlight).
- The ending comes back to the opening question, handwritten.

## Final checklist
- [ ] every sentence has its scene, chosen by what it says (number, place, trend, person, proportion)
- [ ] palette held to the chosen variant: two or three bold colors on flat cream (real Vox), or one accent plus an annotation red on paper (collage)
- [ ] animation on twos (each frame held for 2), slow-moving camera
- [ ] scene-to-scene through a drawn transition or a clean hard cut, never a soft dissolve
- [ ] measured voice-over with pauses; music under the voice
