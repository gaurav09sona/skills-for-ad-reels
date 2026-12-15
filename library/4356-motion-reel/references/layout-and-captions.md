# Layout, pacing and captions

## The frame (1080x1920)

| Mode | Top | Bottom | Share of the reel |
|---|---|---|---|
| `split` | graphics, 1080x960 | speaker, 1080x960 | 60-70 % |
| `graphics` | full-screen graphics | | 20-30 % (with `broll`) |
| `broll` | full-screen clip (with an overlay if it helps) | | counts with `graphics` |
| `face` | speaker full screen | | about 10 % |

- The speaker is framed once from `video.json` (`faceX`, `faceY`) and stays framed the same way in
  every shot of that mode. **No punch-in or zoom on the face**, ever. Split puts the face about 40 % down
  the bottom half; face mode puts it about 27 % down the frame so the caption clears the chin.
- Fewer cuts beat more cuts. Hold a mode for a whole thought.
- Open on the hook. A `face` shot with a stat chip or one big claim works; so does a `split` that shows
  the result first.
- The call to action gets its own shot, usually `split`, with the thing to do (comment a word, follow)
  shown as UI (a comment bar typing the word, a DM arriving).

## Captions

- Keep a band about 160 px tall around y 960 clear in every mode: graphics go above or below it, never under the caption.
- Inter, bold, ~58 px, in a white pill with a soft shadow, centred on the seam (y 960) in every mode.
- 1-4 words per chunk. A chunk breaks after punctuation, after ~16 characters, or at a pause.
- Words not yet spoken are light grey, the word being spoken is the accent colour, spoken words are ink.
- Fix transcription spellings in `src/words.json` (product names especially) before the storyboard.

## Checklist for every still

- Nothing over the eyes or mouth. Caption clear of the chin in `face` shots.
- No empty edges: footage and backgrounds fill their box.
- Text inside the frame with margin, readable at phone size.
- One accent colour in use, on the thing that matters in that beat.
- The graphic matches the words in that shot.
