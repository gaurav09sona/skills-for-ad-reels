# Type design and readability

## Decide how the audience reads

| Role | Design choice | Check at delivery size |
|---|---|---|
| Hero lyric or title | Choose one leading word, strong visual mass, and a deliberate point of arrival. A decorative duplicate or clipped fragment can support it elsewhere. | The word is complete and stays legible long enough after the arrival. Test during action and the quiet reading hold. |
| Dialogue, translation, or accessibility caption | Place a stable line or short block in a protected region. Break by sense and prefer a consistent baseline. Use a backing plate, outline, or grade where the scene changes contrast. Export timed text separately when required. | Inspect the smallest delivery, the busiest background, the shortest cue and the edge after platform crop. Use approved copy, speaking turns, and sound labels when needed. |
| Sign, prop, or environmental type | Design for the material and viewing angle. Set normal and oblique views, edge margin, palette and environmental response. | Inspect foreshortening, lens focus and occlusion throughout the move. |
| Effect lettering or manga marks | Design a silhouette and stroke weight tied to the gesture, sound or emotion. Use supporting symbols from the same shape and ink family. | Confirm readability when the accent carries information, and separate its noise from the face and the main caption. |

Choose the letterforms before committing to motion. A broad gothic can hold a hard accent, a Mincho can give a quiet passage more contrast and cadence, and a narrow Latin face can introduce an editorial rhythm. Check the thinnest stroke, punctuation, counters, descenders, actual glyph extent and fallback before choosing render size. Set tracking and leading in relation to the selected type and motion. Increasing tracking can help isolated words and hurt grouping in a subtitle. Leave enough gap to distinguish tiers. Let backing or color changes solve contrast while preserving the type family.

## Language-specific direction

| Language | Layout decisions | Acceptance checks |
|---|---|---|
| **Japanese** | For tategaki read columns right to left and characters from top to bottom. Balance Mincho/Gothic weight with kana density. Check kinsoku boundaries, opening/closing punctuation, small kana, prolonged marks, and mixed Latin or numerals. Use tate-chu-yoko, ruby, or real vertical glyph variants in a capable typesetting route when the design needs them. | A reader can follow correct column order and the intended line breaks. Compare punctuation and Latin orientation against JLREQ. Preview the actual font's rendered marks. |
| **Korean** | Prefer horizontal eojeol grouping and approved spacing. Choose a Hangul face that fits its block proportions and counters. Preserve syllable blocks when staggering. Where bilingual type shares a frame, size and space each script by optical weight. | Validate approved wording, spacing, Hangul glyph coverage, thin strokes and any Hanja or borrowed Latin. Avoid disassembling jamo in the reading pass. |
| **English** | Break on sensible word groups. Use case, weight, natural kerning, and inter-word space to establish hierarchy. Track display words cautiously. Use a shaped line or word before moving parts when kerning or ligatures matter. | Compare the word shape and baseline before/after the effect. Check apostrophe, quote, dash, diacritic and case coverage. Meaning must survive the break or timing change. |

JIZURA's `vertical` flag rotates selected punctuation and Latin code points with rule-based offsets. Its measured and drawn units are Unicode code points. Normalize eligible input to NFC and use shaped runs or grapheme-cluster assets for combining sequences, emoji, ruby, tate-chu-yoko, strict Japanese layout, or cross-letter shaping. Avoid treating the native font fallback as proof of coverage.

For an upright two-digit group in a vertical column, set the column with `writing-mode: vertical-rl` in CSS and wrap the digits in a span with `text-combine-upright: all`. Alternatively, prepare that group as a shaped graphic. Animate the group as a single unit.

## Set the reading window

- Use the words and the available recording to mark onset, stressed syllable, peak and exit separately. Permit a small pre-read window where it helps. Keep detailed syllable cues separate from line and cut timing. Give translations enough time for their own phrase length.
- Test the motion with the audio muted, then with the mix and neighboring shots. Check whether typography pulls focus away from the expression or lyric on the wrong beat. Keep translation and access cues steady while hero lettering transforms.
- Compare delivery frames at actual display size. Check contrast in context and under focus changes. Confirm that platform presentation, crop margins, or UI overlays preserve essential copy.

[Japanese Layout Requirements](https://www.w3.org/TR/jlreq/) · [Hangul Layout Requirements](https://www.w3.org/TR/klreq/) · [CSS Writing Modes](https://www.w3.org/TR/css-writing-modes-3/) · [Unicode grapheme boundaries](https://www.unicode.org/reports/tr29/) · [WebVTT](https://www.w3.org/TR/webvtt1/)
