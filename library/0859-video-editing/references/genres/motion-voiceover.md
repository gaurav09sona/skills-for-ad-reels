# Voice-over motion design (ad, product explainer, news; 16:9 or 9:16, 15-60 s, no speaker on screen)

Profile: `assets/style-profiles/motion-voiceover.json`. Ranges are still wide: treat them as a guide, not a rule.

## Goal
Carry a product idea, an offer or a news story entirely through the picture: one scene per group of words, the voice-over carries the meaning, and the visual shows what it says the moment it says it.

## Ad structure (15-45 s)
| time | role | content |
|---|---|---|
| 0-4 s | hook | a question or a number that sets up the problem ("Do you really know what's inside?", "2,000,000,000 children") |
| 4-8 s | the product | the name, shown in its world (logo, interface, character) |
| body | how it works | 3 or 4 benefits, one per scene, each shown in action (the scan lands on the word "scan") |
| before the end | proof | one big number (users, customers, rating) |
| end | call to action | the offer and the action to take ("Download it, it's free", "7 days to try it") on an end card in the brand's look |

## Pacing
- Two families:
  - **fast** (news or app Reel, 36-42 cuts or transitions per minute, median shot 1.2-1.5 s, 4-5 words per shot);
  - **measured** (brand-world ad, about 17-20 cuts per minute, median shot 2.6-3.2 s, voice at 130-150 words per minute with real pauses).

- Hide the cuts inside the motion: zoom through a screen into its detail, match movement, camera glide. See `craft/transitions.md`.
- **The visual lands on the word**: the action shown (scan, stamp, number) arrives exactly when the voice names it.

## Format variants
- **3D product ad with no footage**: object reveal, X-ray view, exploded view in layers labeled with thin leader lines, big technical specs (thin sans-serif), white logo on black. Black background and a single light accent under the object. Speed ramps on the camera rather than one slow uniform move; aim short (about 18 s rather than 30).
- **Launch video** (20 s): first ask for the client's brand kit (logo, colors, two or three videos they like); wide, extra-bold caps, pills, a gallery of visuals around the logo; one interface element grows until it fills the screen to bring in the title.
- **2D character explainer**: illustrations signed off before animation, flat characters in bright colors, bold handwritten titles.

## Design
- The most common type system: extra-bold sans-serif for the sentence, **one word in italic serif** for the emotion, often underlined with a hand-drawn red stroke. See `craft/captions.md`.
- One strong brand color that comes back in every scene (yellow #f9d626 on cream #efecdf, green #37b268, gold #fcd626 on midnight blue); pill labels in that color that pop on one after another, about 0.4 s apart.

## Voice
Generated voice-over directed for emotion and tone (recent text-to-speech), never the default robotic voice of a render tool.

## Styles
- Minimal white, monochrome: `styles/minimal-white.md`.
- Apple-style interface and product: `styles/apple-ui.md`.

## Final checklist
- [ ] one scene per group of 3-5 words, or per benefit
- [ ] every action shown lands on the word that names it
- [ ] no text cut off by the frame edge, no text stacked on other text
- [ ] no frozen image (rotation or slow zoom)
- [ ] one family of entrances and one family of transitions
- [ ] end on the offer and the action to take, in the brand colors
