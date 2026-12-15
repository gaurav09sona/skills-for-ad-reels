# CapCut build recipes (desktop CapCut, keyframes — works the same on mobile)

General: one text layer per word/part. Set every text layer: Font **Inter ExtraBold** (tail: **Inter Bold**), Letter spacing about **-3**, Line spacing **0**, Alignment centre, no shadow/stroke/background, colour black or white. Turn OFF built-in text "Animations" unless stated; all motion is done with **Keyframes** (diamond icon) on Position, Scale, Opacity. Easing: right-click keyframe -> **Ease out** for rise/pop/zoom; **Ease in & out** for the wipe. Use frames = seconds x fps (30 fps: 0.1 s = 3 f). Run `scripts/plan_animation.py` for exact numbers.

Unit note: CapCut text "Size" is not pixels. Set size by eye until the word's width matches the planner's `width%` of the frame (use the preview grid/safe lines), then reuse the same size for all beats of the same type.

## A. SINGLE word
1. Add text, position at anchor.
2. Keyframe Scale: frame 0 = 106% (or 140% for 1-2 letters), end of pop (0.17 s = 5 f / 0.27 s = 8 f) = 100%. Ease out.
3. Trim the layer to its beat length. No fade.

## B. ACCUMULATE (words one after another)
For word k (k = 0,1,2...), separate text layer, all placed at final line positions (set at final spot first, then keyframe):
1. Layer starts at k x 0.233 s (7 f per word at 30 fps) and ends when the beat ends (all words end together).
2. Keyframes on that layer: at start: Position Y = final + 0.54 x font height (lower on screen), Opacity 13%. At start + 0.37 s (11 f): Position Y = final, Opacity 100%. Ease out both.
3. Same Y offset for every word. Words in the same line share baseline.
4. Amber hop (pick one):
   - **Method 1 (recommended, 1 layer):** duplicate the whole line (all words) as ONE text layer in amber #FEB101, put above the ink words. Add **Mask -> Rectangle (or Linear)**, shrink it to one letter's width and full text height. Keyframe the mask **Position X** to jump (no easing: set each keyframe to Linear and put the next keyframe 1 frame later) letter to letter at hop times from the planner. Skip every 4th letter. Layer length = hop start to hop end. Use stacked ink text beneath it so only the masked letter shows amber.
   - **Method 2 (exact, more layers):** for each hop make a single amber letter as its own text layer on top of the ink letter, same font/size, positioned over it, length = dwell (0.067 s = 2 f). Use only if Method 1 is off.
5. Beat end: delete all layers at the same frame (hard cut).

## C. KEYWORD (+ tail)
Layers bottom to top: amber box, keyword text, tail text, amber hop layer.
1. **Amber box**: Media -> Library/Materials -> colour/solid clip (#FEB101) or any rectangle shape in amber. Set size to word width + 0.40 em wide (0.20 em each side), 0.92 em high; centre on the keyword's cap-height. Add **Mask -> Linear** (wipe left to right) or animate **Scale X** with the left edge anchored by also keyframing Position X: start width 3 px (the thin bar) -> full width over 0.33 s (10 f) starting 0.067 s (2 f) after the zoom ends, Ease in & out.
2. **Keyword**: black Inter ExtraBold text. Keyframe Scale 49% -> 100% over 0.40 s (12 f), Ease out. Keep box hidden until the wipe starts.
3. **If tail exists** — group the box + keyword (select both -> Group / Compound clip) and keyframe: start state = centred alone, scale = `A` (planner prints it, usually 1.0-1.6 of the final); end state = final left position, scale 100%. Starts 0.07 s (2 f) after the wipe ends, lasts 0.57 s (17 f), Ease out.
4. **Tail**: Inter Bold, ink colour, left-aligned at (keyword box right edge + 0.13 em). Text animation **In -> Typewriter** (no sound), duration = chars x 0.035 s, starts 0.10 s (3 f) after wipe ends.
5. **Tail amber hop**: same as B-4 Method 1 on the tail text only; dwell 0.085 s (2-3 f) while typing, 0.25 s (7-8 f) after typing is complete.
6. Beat end after the last hop + 0.13 s (4 f): cut everything at once.

## Sequencing in CapCut
- Put each beat's layers on tracks above the footage; start each beat at the planner time. Next beat starts 0.10 s (3 f) after the previous beat ends; phrases 0.30 s (9 f) apart (re-time to speech).
- Copy finished beats and just edit the text (re-measure box width). Save one finished beat as a **Compound clip** template.

## Placement in CapCut
- Turn on **Safe zone/guides** in the preview. Keep text inside 6% L/R (8% in 9:16), 8% top, and clear of bottom 18% in 9:16.
- Scrub the clip, mark the face + neck; move the whole text group to the empty zone (lower-middle first, then middle, then side/corner) — never across face or neck. If the person moves mid-phrase, reposition at the next beat (hard cut), not with a slide.

## Colour in CapCut
- Ink: #000000 on bright footage, #FFFFFF on dark. Amber #FEB101 stays. Hex: click colour -> Custom/eyedropper -> enter hex.
- Low contrast? Suggest, do not force: flip ink; or #FF8A00 / #00C2FF accent; or a light dim layer only behind the text with user's OK.
