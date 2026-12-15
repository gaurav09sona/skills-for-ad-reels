# Cel anime 80s: QA rubric

Score 0-2 per item from a contact sheet (`fps=1/2`) plus a still from the middle of each shot. Total /20, **ship at >= 15 with no 0**. Fix the three worst first.

1. **Motionmaxxing: no dead holds.** Freezedetect (RENDER.md section 4) has zero hits; no visible element static > 1.2 s; every shot has camera movement plus at least one animating element.
2. **Easing and timing:** camera and builds ease (no linear drift on titles); characters on twos, blinks on threes, light and rain on ones.
3. **Hierarchy / one focal point per shot,** at most 3 study elements; backdrop signs never out-shine the subject.
4. **Cel look:** flat fills, hard shadow + highlight crescents, coloured outlines, no gradients inside cels, no pure-black lines.
5. **Painted vs cel contrast:** soft airbrushed background, crisp cels; hero accent colour pops.
6. **Light:** backlit signs, headlamps, bloom without blown-out whites (no big pure-white areas, skin not yellow/pink).
7. **Tape layer:** chroma bleed, scanlines, vignette are present but subtle; the picture stays sharp at phone size.
8. **Text:** every piece of on-screen text >= 28 px at 1080p (captions 40-56 px, titles 150+ px), never clipped by a plate/mask or the frame, <= 6 words per caption, held >= 1.8 s. Sign words are generic, no brands. The templates bake in `fitText()` (min 28 px, fit-to-box); do not bypass it.
9. **Shot variety and transitions:** wide, close, title; cuts, white flash or tracking noise only (no dissolves/wipes).
10. **Clean frames:** no black/empty frames, no figure cut by the frame edge, no shot gap, length matches the brief (+-1 s), subtitles clear of faces.

Write down: `{ "scores": [10 ints], "total", "worst": [3 shots with what fails] }`.

## Vertical 9:16 checks (only for 1080 x 1920 films; pass all, or fix first)

- The whole frame is composed for vertical: sky, middle and road bands all painted, no letterbox, pillarbox or scaled-16:9 look, no empty or flat band at the top or bottom.
- Nothing important in the UI zones: text, captions, numbers and faces inside x 90-940, y 250-1470; centred captions at most 800 px wide.
- Every piece of text is >= 44 px at 1080 wide, about 4 words per line, not clipped.
- The subject reads at phone size (rider about 700 px wide, eye about 720 px wide) and there is one focal point per shot.
- ffprobe says 1080x1920, freezedetect has zero hits, and the camera never shows an unpainted (black) edge.

