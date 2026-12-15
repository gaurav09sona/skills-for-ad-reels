# /reanimate <seconds> [product or brief]

Use when: the user supplies images, screenshots, a slide deck (PPTX or PDF), a GIF or clip, or a document, and wants a motion-graphics video of an **exact length**. Example: `/reanimate 15 "launch video for our folding bike"` with a folder of images or a deck. Unlike [polish](polish.md) (faithful to the source), reanimate may reorder, cut, merge and re-stage to serve the claim.

## 1. Ingest
`node tools/ingest.mjs <file or folder> --out ingest`. It numbers the items, renders slides or pages to images, extracts text and speaker notes, and for decks reads the theme colours and fonts. **Open every image.** Classify each: hero, evidence (a real screenshot or photo), detail, background, or decoration. Warnings (a deck that did not render) mean ask for a PDF export; do not guess slides.

## 2. Research the product and the brand
**No product or brand in the source** (a plain deck, notes, placeholder text): do not invent one. Skip the kit, say so, and find the centrepiece in the **structure** instead: what repeats, splits, counts down or answers something else across the items. Use a plain ink-and-paper palette from the source and a chosen typeface. If the copy is placeholder text, tell the user before building; the result can only show craft.
Otherwise: Follow [brand kit](../references/brand-kit.md): product facts, then authentic brand sources, then `brand.json`. A deck's theme colours and fonts are **evidence of the deck's look**, not proof of the brand; the default Office theme (Calibri, blue and orange accents) is not a brand and must not become the palette. Keep the user's wording; do not invent claims, numbers or customers.

## 3. Budget the time
Start with `node tools/plan-time.mjs --from ingest/ingest.json --seconds <n>`. Then rewrite it as `plan.json` with one entry per **shot**, not per slide: a slide held for 6 s or more usually holds two shots, and repeated text needs one. Set weights (hero high, detail low) and run `node tools/plan-time.mjs plan.json`. It returns exact frames per item (summing to seconds x fps), gives text items their reading floor, and **names what to cut** when there are too many items for the time. Cut or merge instead of rushing; a shot under about 12 frames is a flash, not a shot.

## 4. Storyboard (images are assets, not slides)
Follow [storyboard](../references/storyboard.md) and [transitions](../references/transitions.md). Each image becomes a shot with a `mode`, a `productLink` and a `payoff`. A still is **never** a fade-in, hold and fade-out.
- **Screenshots are evidence:** keep their content unaltered; zoom into a sub-frame, highlight a region, lift layers into depth for parallax (2.5D), or place the screen on a 3D surface.
- **Photos:** full-bleed hero, crop to detail, or cut out and layer; match crop to the 9:16 or 16:9 frame without blurred letterbox fills.
- **Slide text** becomes the script or the key line; one idea per shot; long slides are split or reduced to the claim. **Speaker notes** become the voice-over script when voice is wanted ([voice](../references/voice.md)).
- Resolution: do not enlarge a small image past about 1.5x; use it small, in a frame, or as a detail.
- **Shape:** choose the frame from where it will play, not from the slide; a 4:3 deck becomes 16:9 or 9:16 by re-laying out, never by bars.
- **No audio supplied:** deliver silent and say so, or ask; do not add music without rights.
- Rights: record where every image came from in `assets.md`; ask when unknown.

## 5. Build, verify, deliver
As [create](create.md) steps 4 to 6. The contract is **exactly the requested length** (`minDurationSec` and `maxDurationSec` within 0.1 s of seconds). Run `tools/report.mjs` (`--draft` for a scaled low-fi file); open the squint sheet; list what was not verified.

## Final message
The length delivered, which images were hero, cut or merged and why, the brand sources used, and what is unverified.
