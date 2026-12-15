# Reference video analysis (video-dddd1580.mp4)

Specs: 720x1280, h264, 30 fps, 1128 frames (37.6 s). Audio is mono AAC 48 kHz and fades out by ~35 s. Frame numbers are 1-based at 30 fps (frame / 30 = seconds).

## 0. Corrections to the first description
- The "cursor" is a small square plug-character with a smiley face and a cable trailing behind it. The cable bends, loops around words and drags UI elements. It is the main storytelling device.
- The "price table" is a time-saved table: a counter "شغلك الحين" goes 0 to 14 hours while rows (تصدير +٣س, تحريك +٤س, طبقات +٤س, مونتاج +٣س) are added.
- The reference stretches Arabic with kashida (the connecting bar gets longer, letters stay the same), so the same method as our v4. It adds a live pixel counter ("٥٩٢ بكسل") and a ruler dragged by the cable.
- The audio is a voice-over, not SFX. See section 7.

## 1. Beat-by-beat (frames)
| # | Frames | What appears | Cursor |
|---|---|---|---|
| 1 | 1-30 | Cream grid canvas. Dark text "ما راح" over a burgundy line, then "تصدق" in burgundy with a teal offset shadow. | Hangs at the left end of the line, cable trailing. |
| 2 | 31-48 | Whole-canvas pan left (dx about -44 px/frame at peak). f37-46: burgundy circle wipe grows from the cursor, with concentric echo rings, ending as a panel tilted about 3 degrees. | Is the origin of the wipe. |
| 3 | 46-93 | Burgundy panel. "هالموشن" inside a selection box with corner handles. "جرافيك" then "كله" arrive with a blur-mask reveal. | Bottom, cable horizontal. |
| 4 | 93-126 | Panel pans up and out. Cable gets motion-blur ghost lines. Cream returns with "بدون ما نفتح", revealed in horizontal slices. | Carried by the pan. |
| 5 | 136-171 | "أفتر إفكتس" in heavy burgundy with teal offset. Cursor grazes it. f165-171: teal circle wipe with echo rings. | Triggers the wipe. |
| 6 | 171-226 | Teal panel. "ومو", cable loops round, "قالب" then "جاهز". Cream wipe, then "هذا" with a burgundy block "الذكاء" popping in. | Cable draws the loop. |
| 7 | 226-284 | "الاصطناعي" is added to the block. f256 circle wipe to burgundy: "توصف له / الحركة بالكلام". | Wipe origin. |
| 8 | 287-432 | Cream text box labelled "الوصف:" scales in from the left edge with a feathered edge. Typed letter by letter with a blinking caret (f330-432). Teal "أرسل" button at about f420. | Parked top-left, quiet. |
| 9 | 435-480 | Pan left. f448 teal circle wipe. "شوف الحروف", "كيف", "تتمدد". | |
| 10 | 480-500 | **Stretch beat.** "تتمدد" becomes "تتـــمـــدد" (kashida). A thin ruler with a live pixel counter counts up. The cursor drags it through the cable bracket. Letters keep their shape. | Drags the ruler. |
| 11 | 493-531 | Pan down. Cream "وهذا الانتقال؟" with offset shadow. A burgundy square rises on the cable and fills the frame (f528-531). | Pulls the square. |
| 12 | 531-593 | Whip transition. Macro zoom into a glyph, burgundy/teal split, "إي والله" with confetti dots, canvas rolls about 30 degrees with chromatic trails and multi-line blur. Lands on cream with "والكاميرا تطير" tilted, then a cable loop round "تطير" (f600). The busiest part (peak frame diff 56). | Loops the word. |
| 13 | 603-636 | Horizontal pan. f611 dark-aubergine circle wipe. "شغلك الحين: ٠ ساعة". | |
| 14 | 636-722 | Counter 0 to 14 hours. Task table builds: تصدير +٣س (burgundy), تحريك +٤س (cream), طبقات +٤س (teal), مونتاج +٣س (burgundy). Quiet hold 636-725 apart from the counting. | |
| 15 | 722-757 | Counter falls to 2. Rows slide out diagonally with motion blur and the cable. f748 teal circle wipe. | Pulls rows out. |
| 16 | 757-832 | Teal, "فيديو" and "وصف" tag. Zoom-out reveals a checkerboard of earlier scenes (f775-832). Burgundy label "وهذا الفيديو كله اللي شفته؟" (f787-810). | |
| 17 | 832-866 | Zoom into cream: "كله وصف." with teal tag "بدون مونتاج". | |
| 18 | 871-935 | Burgundy circle wipe. "تبي تتعلم كيف؟" with cream box "اكتب" holding "موشن" (f928-935). | |
| 19 | 937-1034 | Transition to teal. "تبي إعلانك كذا؟ فريقنا يسويه لك" and a cream "كلمني" button (f1034). | |
| 20 | 1038-1072 | Pan to cream. Dark "ب" appears. Cursor docks into its dot (f1069-1072). | Becomes the logo dot. |
| 21 | 1072-1128 | End card: logo letter, an account handle, and a one-line creator credit (names removed). Static from about f1081 (last 2 s, frame diff about 0.8). | Is the logo. |

Pacing: about 17 active segments. Most are 20-45 frames (0.7-1.5 s). Holds between them are 0.5-3 s (longest: f338-420 and f636-725).

## 2. How transitions are built
- **Circle/iris wipe from the cursor** (6 of them: f37, f165, f256, f448, f611, f748, f871 and f937 as a variation). A new colour grows as a circle centred on the cursor over about 8-10 frames, with 2-3 faint echo rings. The new panel lands slightly rotated (about 3 degrees) and settles flat. The old text does not stretch. It is covered.
- **Whole-canvas pans.** The whole canvas (grid, text, cursor) moves as one block. Letters never move relative to each other. Peak speed per frame at 720 px: dx about 44, dy about 76 (6% of frame height). Profile: ease-in over 5-8 frames, cruise 5-8 frames, ease-out over 8-10 frames. Pans: f31-48, 96-121, 160-176, 196-221, 244-268, 440-457, 496-508, 603-620, 735-755, 861-877, 936-957, 1041-1058. They are mostly horizontal or vertical, never diagonal, except the whip at f531-593.
- **Text entry.** Blur-mask reveal, or horizontal slices. No per-letter bounce. Typed text only in the prompt box.
- **Stretch.** Only kashida lengthens the word (f480-500). The glyph bodies are untouched. The whole block does not scale. The ruler and pixel counter prove it is a measurement.
- **Whip (f531-593).** Macro zoom plus roll plus chroma split. This is the only "loud" move.

## 3. Camera
- Mostly locked holds, with pans as punctuation. Holds of 0.5-3 s. Whole-canvas moves have the ease profile above. No handheld drift, no continuous zoom except f757-832 zoom-out, f832-866 zoom-in and the whip.
- Speed is high during the move but the move is short, so the eye reads it as a "flick", then rests.

## 4. Typography (measured on 720x1280 frames)
- Arabic geometric sans in bold/black weight (Cairo/Tajawal-like). All text is centred or right-aligned inside a box. Multi-line stacks are centred.
- Sizes, band height as % of frame height: hero words 15-17% (f30 "ما راح" 16.8%, f1126 end card name 15%), main headline lines 8-11% (f490 line 9.1%, f1000 line 10.4%, f650 line 8.8%), secondary lines 6-7%, small captions and buttons 1.5-3.5%. Text widths: hero 60-95% of frame width, headlines 55-85%.
- Roughly 3 sizes only: hero (about 16%), headline (about 8-10%), caption (about 2-3%).
- Weight: black for the key word, regular/bold for captions. Key words get a 1-3 px offset shadow in teal or burgundy (chromatic offset), never a blur shadow.
- Text colour near #2a1218 on cream, cream on burgundy/teal/aubergine.

## 5. Palette (sampled)
- Cream #ebe1d2 (about 27% of pixels; frame bg reads #ede1d5)
- Burgundy #6d192a (about 24%; panel reads #6f1b2d)
- Teal #1b645f (about 15%; panel reads #1b635d)
- Dark aubergine #291218 (about 5%, only the "شغلك الحين" section; panel reads #270f15)
- Text dark #2a1218
Four flat colours, no gradients, no neon. Each beat is one colour.

## 6. Grid / canvas
Faint square grid on every colour panel (cream, burgundy, teal and aubergine), low contrast (about 1.7 levels std on the aubergine, about 9 on the cream). Measured periodicity about 40 px at 720 width, with sub-peaks around 20 px. It pans with the canvas, so it is also what lets you see the camera moves. Edge-to-edge, no margins.

## 7. Sound
- Measured: mono, no stereo content, no bass (energy 100-1000 Hz), median f0 about 208 Hz, 2-8 Hz syllabic modulation, continuous at -17 to -22 dBFS. That is a voice-over (a Gulf Arabic voice). I cannot transcribe it, and I cannot separate SFX from speech in a mono mix.
- What the data does show: short high-frequency bursts (3-10 kHz) of +14 to +35 dB relative to the previous 0.4 s at 5.2 s, 7.8 s, 24.2 s, 25.7 s (f770, the zoom-out), 31.1 s (f932, the teal transition). That fits whooshes or air sounds on the biggest moves, but it is not proof.
- Speech pauses (below -42 dB, over 0.2 s): 25.38-25.64, 27.08-27.29, 30.29-30.51, 32.86-33.10 s. The pauses sit at the f770 zoom, f812, f909 and f986. So the picture cuts happen on speech breaths.
- Audio ends at about 35 s (silence from 36 s) but the video runs to 37.6 s, so the end card plays in silence.
- My honest reading: sound here is voice-led. The picture is timed to the voice. For ours (SFX only) we need to design the SFX ourselves, one per transition type (see beat sheet).

## 8. Why it feels calm
1. Four flat colours, one per beat, same grid everywhere.
2. One idea per screen, 1-4 words, big.
3. Moves are whole-canvas and straight (horizontal/vertical), eased in and out, so nothing wobbles.
4. Long holds (0.5-3 s) between short moves.
5. One recurring character (cursor + cable) leads the eye and causes every change, so changes feel motivated.
6. No per-letter animation except the single kashida stretch.
7. Voice carries the information, so the picture can stay still.
Busy parts to avoid: the whip (f531-593, confetti, chroma trails, roll), the checkerboard recap (f775-832), and the 100-frame typing (f330-432).

## 9. Map to your 30 s vertical video
Message: "how to make a motion graphics video", and that you have experience and build custom skills. Core idea: the cursor (the dot from our sample, becoming the cable character or just the dot) draws the whole thing on a timeline, ball on a non-straight path. Resolution 1080x1920, 30 fps = 900 frames.

### Keep from the reference
- Cursor + cable as the driver. Circle wipes from it. Whole-canvas eased pans.
- Cream/burgundy/teal (and one dark section) with the grid.
- The kashida stretch with a pixel counter (our v4 already does this).
- A typed prompt box, shortened.
- The time-saved table (reuse as "skills I built").
- Cursor docking into the logo dot as the ending.
### Drop / compress
- Whip with confetti and roll (f531-593): drop.
- Checkerboard recap (f775-832): drop.
- Typing 100 frames: cut to about 45 frames.
- Pitch to the audience ("تبي إعلانك كذا؟") and the long CTA: compress to one line.
- Silence at the end: replace with an SFX tail.

### Proposed beat sheet (30 s = 900 frames; times in seconds)
| # | Time | Frames | Beat | Mechanic |
|---|---|---|---|---|
| 1 | 0.0-2.5 | 0-75 | Hook. Cream grid. A dot sits at a line. Text: "كيف تسوي فيديو موشن جرافيك؟" (hero size) | Hold 1 s, then blur-mask reveal. |
| 2 | 2.5-4.0 | 75-120 | Dot grows to a card (circle wipe) into burgundy. | Wipe + echo rings. |
| 3 | 4.0-8.0 | 120-240 | "تبدأ بفكرة وحدة" then "كلمة وحدة" in Thmanyah Black. | Letters via kashida stretch, pixel counter. |
| 4 | 8.0-9.0 | 240-270 | Pan left to teal. | Eased pan. |
| 5 | 9.0-14.0 | 270-420 | "أنا ما أستخدم قوالب. أبني مهاراتي بنفسي" with a card grid building one card per skill (تحريك، انتقالات، ايقاع، صوت). | Cable-driven cards, 1 per 0.8 s. |
| 6 | 14.0-15.0 | 420-450 | Pan down, cream. | Eased pan. |
| 7 | 15.0-19.5 | 450-585 | Prompt box: short typed line (about 45 frames) "خلّ الكلمة تتمدد"; the word stretches with the ruler and pixel counter. | Typed box + kashida. |
| 8 | 19.5-20.5 | 585-615 | Dark circle wipe. | |
| 9 | 20.5-25.0 | 615-750 | Time-saved table: "خبرة سنين" counter 0 to N, 4 rows (skill, hours). This is where the experience comes through. | Counter + rows. |
| 10 | 25.0-26.0 | 750-780 | Rows slide out, ball starts the non-straight timeline path. | Diagonal motion with blur. |
| 11 | 26.0-29.0 | 780-870 | Ball rides the timeline, passes the beats as dots, lands. | Curved path, eased. |
| 12 | 29.0-30.0 | 870-900 | Cursor docks in the logo/name dot, name + one line. Hold to the end. | Dock + static hold 0.7 s. |

Sound for this cut (SFX only, no voice): soft tick on each text reveal, airy whoosh (3-10 kHz burst, 0.3 s) on each wipe/pan, soft sine rise on the stretch matching the counter, small tick per table row, low pad at -30 dBFS under everything, a tail past the last frame. Keep loudness steady at about -18 dBFS to match the calm feel.

Open decisions: (1) cursor style: plug-character with cable, or our plain dot; (2) the wording of beat 5 and 9 (the real skills and years of experience); (3) the end line.
Nothing has been built.
