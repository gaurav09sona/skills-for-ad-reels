---
name: text-animation-skill
description: Recreates the reference "Brands to motion / Motion Designer" kinetic text animation (words rise one by one, amber wipe-box keyword, amber letter hop, hard cuts) in CapCut for any text and any footage, incl. talking-head videos. Use when the user wants this text animation style, typed text timings, or a CapCut build recipe. Text only; never touch backgrounds.
---

# Text Animation Skill

Reproduce ONE fixed text-animation style. Do not invent effects, change fonts, add shadows/outlines, or animate the background. Only adapt size, position and colour contrast to the footage.

Files: `references/capcut_recipes.md` (step-by-step CapCut build), `references/fonts.md` (fonts + Windows install), `scripts/plan_animation.py` (timing sheet generator), `assets/motion_preview.html` (live preview of the exact motion; open in browser).

## 1. Look (never change)
- Font: **Inter** (closest match to reference). Keyword + single words + accumulated words = **ExtraBold 800**. Tail text after a keyword = **Bold 700**. No italics, no outline, no shadow, no all-caps (keep the user's capitalisation, usually Title/sentence case).
- Letter spacing **-3%** (tight). Line height **1.05 x font size**. Cap height ~0.727 em.
- Colours: ink = **#000000** on light footage, **#FFFFFF** on dark footage. Accent = **amber #FEB101** (default, fixed). Keyword text on the amber box is always **#000000**.
- Alignment: centred on the anchor. Reference anchor = x 50%, y 58% of frame (middle / lower-middle).
- Sizes (fraction of frame width W): single word fills ~36% W; 2 words ~54% W; keyword + tail line ~84% W (max line width 84% W). Font size clamps between 5% W and 10.5% W.

## 2. Three beat types (a "beat" = one on-screen state)
Parse the script text: a `*word*` marks the keyword. Words before it form a lead beat; keyword + following words form a keyword beat. No keyword: 1 word = SINGLE, 2+ words = ACCUMULATE.

### A. SINGLE (e.g. "Freelance")
Hard cut in. Scale **106% -> 100%** over **0.17 s** ease-out (word of 1-2 letters: **140% -> 100%** over **0.27 s**). No fade. Pivot = centre.

### B. ACCUMULATE (e.g. "Motion Designer") — words come one after another
- Word k starts at **k x 0.233 s**. Each word: moves **up from 0.54 em below** its final spot, opacity **13% -> 100%**, over **0.37 s**, ease-out cubic. Earlier words stay put (so line grows: "Motion", then "Motion Designer").
- 3+ words: wrap at 84% W, 2-3 lines centred, each line a block (line height 1.05 em); words keep one-after-another order, left-to-right, top-to-bottom. Font gets slightly larger per extra word (fill 54% + 15% per extra word, max 84%).
- **Amber hop** begins **0.03 s** after the last word lands: ONE letter at a time turns amber (#FEB101), rest stays ink. Letter changes every **0.067 s** (reading order, line by line). Skip every 4th letter; never highlight the first letter of the first line; always hit the final letter. After the last hop, wait **0.13 s** then the beat ends (all letters ink again).

### C. KEYWORD (e.g. "*Brands* to motion") — the signature move
1. **Zoom-in**: keyword (black, 800) appears on the plain background at **49% -> 100%** scale over **0.40 s**, ease-out, centred.
2. **Amber box wipe**: starts 0.067 s after the zoom ends. A **3 px amber vertical bar** appears at the box's left edge, then the amber rectangle wipes **left -> right** over **0.33 s** (ease-in-out cubic) behind the word. Box = word width + **0.20 em padding each side**, height **0.92 em**, vertically centred on the cap-height. Keyword stays black.
3. If NO tail: beat ends here (hold).
4. If tail ("to motion"): 0.07 s after wipe ends, keyword + box **scale down to the final size and slide left** over **0.57 s** ease-out so the whole line (box + 0.13 em gap + tail) is centred at 84% W. Tail starts 0.10 s after the wipe ends and **types in letter by letter** (0.035 s per char, Bold 700, ink colour).
5. **Amber hop on tail letters**: dwell 0.085 s per letter while typing, **0.25 s** per letter once typing is done; same skip-every-4th rule; last letter always hit. Hold 0.13 s then end.

## 3. Sequencing
- Hard cut between beats: the previous beat vanishes instantly (no exit animation, no fade-out, no slide-out). Start next beat **0.10 s** after the previous ends.
- Between phrases leave **0.30 s**. Default first phrase starts at 0.4 s. Re-time phrases to the speech (start each beat on the first spoken word of its phrase).
- Exit = instant removal. Never add an outro animation.

## 4. Talking-head & placement rules
1. Detect face + neck box on the busiest frames of the phrase's time range. Text block must stay **>= 4% of frame height away** from face/neck/hands and never overlap them.
2. Preferred zones in order: (a) lower-middle (anchor y 70-80%), (b) middle (58%), (c) upper third beside head, (d) lower corners. Keep text centred in its zone unless the speaker is off-centre; then centre the text in the empty side.
3. Safe margins: **>= 6% W** left/right, **>= 8% H** top; vertical 9:16: keep clear of bottom **18% H** (platform UI) and sides 8% W. Text bounding box (incl. amber box) must fit inside this.
4. If speaker moves, move the text between beats (hard-cut positions), never glide mid-beat.
5. Same style in every orientation: portrait uses the same ratios of W (so ~same look); widths clamp by the 84% W max line.
6. Check readability: sample the pixels behind text; if average luminance > 0.5 use black ink else white. If contrast ratio < 3:1, suggest (do not auto-apply) a fix in this order: switch ink black/white; add a 30-40% black/white dim layer behind the text only if user agrees; for amber vs similar background suggest **#FF8A00** or **#00C2FF**. Default stays amber #FEB101.

## 5. Workflow when the user gives text
1. Run `python scripts/plan_animation.py "*Brands* to motion // Motion Designer // Freelance" --w 1080 --h 1920 --fps 30` (use video size/fps; add `:seconds` after a phrase to pin its start). It prints font sizes, positions, and every keyframe time in seconds and frames.
2. Follow `references/capcut_recipes.md` to build it in CapCut layer by layer.
3. Pick the placement zone using section 4, then apply colour check.
4. Verify against `assets/motion_preview.html` (paste the same text).

## 6. Parameter table (single source of truth)
```
anchor            x .50  y .58 (lower-middle alt .76)
maxLineW          .84 W            fonts  Inter 800 / 700, tracking -0.03 em, lineH 1.05
fill              single .36  two .54  long .84   size clamp .050-.105 W
pop (single)      1.06->1  0.17s    (<=2 letters) 1.40->1  0.27s     easeOutCubic
rise (accumulate) 0.54em up, alpha .13->1, 0.37s, stagger 0.233s       easeOutCubic
keyword zoom      .49->1  0.40s     wipe delay .067  wipe 0.33s        easeInOutCubic
box               pad .20em each side, height .92em, bar 3px
rescale/slide     delay .07, 0.57s easeOutCubic   tailGap .13em   tail starts .10 after wipe
typing            0.035 s/char
hop               dwell .067 (accumulate) .085 (tail typing) .25 (tail after typing); skip every 4th
                  first letter of first line never amber; last letter always amber; clearAfter .13
beat gap .10   phrase gap .30   amber #FEB101   ink #000/#FFF
```
