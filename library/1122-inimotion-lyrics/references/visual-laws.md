# IniMotion Lyrics — 9 Battle-Tested Visual & Engineering Laws

Every rule below was learned directly from real production iterations (v1 → v5 & multi-genre testing). Never violate them.

1. **Zero Empty Black Voids:**
   Never display isolated floating lyrics over a plain black background. Every active lyric line MUST be embedded inside a dense, authentic textual world with realistic surrounding filler copy, headers, dates, or metadata.

2. **Alternate Dark ↔ Light Material Contrast:**
   Avoid keeping an entire 40–55s video in uniform dark grey boxes. Alternate tactile **Light Paper** worlds (`#E8DFCE`, `#EFE7D8`, `#EBF1F6`, `#F3F4F6`) with **Dark OLED** worlds (`#06080C`, `#0B141A`, `#08090D`). Never use blinding pure `#FFFFFF` as a full-page paper background.

3. **Material-Matched Ink & Highlight Palettes:**
   - **On Light Paper:** Use authentic print/marker inks — Deep Oxblood (`#9B1B24` with `#F6EFE2` text), Vintage Ochre (`rgba(214,168,62,0.56)`), translucent highlighter (`rgba(234,179,8,0.44)`), or Charcoal (`#1A1714`). **NEVER put neon pink `#FF2E4C` or glowing LED `boxShadow` on paper!**
   - **On Dark OLED / Night Billboard / Code:** Neon crimson, amber, and cyan glows are encouraged and look cinematic.

4. **Zero Layout Shift on Physical Surfaces:**
   On receipts, notebooks, newspapers, and scripts, ink NEVER pushes lower paragraphs downward when it appears. Always lock active containers with a fixed `height` or `minHeight`, or pre-render text on a strict `64px` baseline grid (`Scene5Notebook`) and animate only the highlight/circle over it.

5. **100% Authentic UI Proportions & UX Staging:**
   - In **WhatsApp / Chat** scenes, keep lyric bubbles at the exact same font size (`~30px`), weight, and `#005C4B` green bubble style as normal messages—rely on live `TypedSpan` + macro camera zoom rather than giant neon boxes.
   - In **Search Engine** scenes, never show finished results while the user has only typed the first word! Stage it realistically: empty → animated **`SkeletonBar` shimmer loading cards** → staggered crossfade into real results.

6. **No Clutter Underlines Under Stabilo Boxes:**
   Never stack a hand-drawn underline (`HandUnderline`) directly underneath a filled `Stabilo` highlight box—it creates visual clutter. Choose ONE emphasis per word (`Stabilo` OR `HandCircle`, or `HandCircle` around a clean hero word).

7. **Safe 3D Macro Camera Framing (Zero Edge Clipping):**
   Inside `CameraRig`, `translate3d(x, y, z)` shifts the canvas:
   - **Positive `+x`** moves the page RIGHT → brings **left-aligned text** cleanly into view.
   - **Negative `-x`** moves the page LEFT → brings **right-aligned text** into view.
   - Keep macro `z` in the safe sweet spot **`170–235`** (never `> 280` on left-aligned text) so no word ever clips past the `1080px` viewport edges.

8. **Overlap Cross-Whip Transitions + Strategic Blackout:**
   Overlap adjacent `<Sequence>` blocks by `12` frames (`0.2s`) with smooth entry/exit opacity fades paired with `WhipBridge` light-streaks. Exception: right before a major chorus drop, a crisp **0.16s `#000000` OLED blackout** (especially from a Light Paper world into a Dark Neon chorus) delivers maximum impact.

9. **Always Verify Audio Sync with Whisper & Stop at Preview:**
   - Never blindly trust LRCLIB timestamps on `.mp4` music videos or live tracks; verify the real offset with `scripts/transcribe.mjs` first, then slice with `scripts/prep-lyric-audio.mjs`.
   - Include a subtle, non-dominant `<LyricWatermark>` at the bottom (`created by @iniabdulloh | Song — Artist`).
   - Run `npx tsc --noEmit` to guarantee zero errors, and **do NOT auto-render MP4s** unless explicitly asked—let the creator preview & render in Remotion Studio.
