# Interface and captions

Read this when you build the game interface overlays and the captions. Use one heavy rounded font,
such as Lilita One (SIL Open Font License), loaded from a local file before the first draw.

## Screen layout

| Band | Content |
| --- | --- |
| From y 46 to 122 | Player chip on the left, clock chip on the right |
| From y 142 down, on the left | "[SYSTEM]" chat |
| At y 196 | Counter in the centre |
| At y 330 | Alert pill in the centre |
| At y 430 | Day card |
| From y 1200 to 1380 | Captions only, including their outline and pop. No set text here |

While a day card is up, keep heads below y 600. Frame faces above or below the caption band.

## Elements

| Element | Recipe |
| --- | --- |
| Player chip | A dark pill of 268 x 76 at the top left with a mini head, "You" in 42 px and a green online dot |
| Clock chip | A dark pill of 230 x 76 at the top right with a clock icon and a time that changes each day, such as 07:00 or 20:00 |
| Counter | A dark pill 92 px high at y 196 with a 60 px value, a small coloured tab above it (such as "FREEZES" in red or "FPS" in green) and an icon. It pops in over 0.32 s, bumps 12 % on each increase, and a green "+1" floats up 70 px over 0.8 s |
| Counter explosion | Grow the value with `60 * (1e6 / 60) ^ (k²)` so it accelerates to one million, with thousands separators, and turn it gold when it lands |
| System chat | Rows 42 px apart from y 176, at most 3 messages, each for 3.4 s. "[SYSTEM]" in yellow `#ffd23f`, the message in white, 30 px with a 7 px outline, squeezed to fit 318 px. Messages slide in from the left with a back ease over 0.25 s |
| Alert pill | A white pill 88 px high, up to 980 px wide, with a coloured circle icon and a 46 px message in the accent colour, such as "PING: 999 ms" in red. It enters with a squash and back ease and leaves with a quick shrink |
| Day card | "DAY 1" at 230 px in yellow with a 38 px outline at y 430. It pops in over 0.22 s with a rotation, wobbles, then grows to 1.15 and collapses by 1.05 s. The spoken "Day 1" gets no caption |
| Shop card | Optional, only when the idea uses a shop. A 600 x 720 white card with a purple header, an item icon, the item name in 64 px purple and a silly price. A grey "SOLD OUT" stamp pops on with a bump on its keyword. The kid never buys anything to win |
| Subscribe button | A red pill of 600 x 164 with the word in 74 px. It shrinks to 0.92 for 0.15 s when pressed, becomes grey "SUBSCRIBED" and a white ripple grows around it. No bell, because the notification bell is off on "made for kids" videos |
| Cursor hand | A white pointing hand at scale 1.3, entering from the bottom right, pressing about the button centre with a 12 % squeeze, and leaving 1.2 s later |

## Captions

- Font size 124 px, centred at y 1290, white with a 24 px dark outline (`#1c1030`) and a soft drop shadow, 30 px between words, scaled down to fit 980 px.
- Each chunk pops: scale from 0.55 with a back ease over 0.16 s.
- Build chunks of 1 to 3 words from the word times. Close a chunk at 3 words, after a word ending in a comma, "!", "?", "." or "...", when it passes 13 characters, or when the next word would push it past 15.
- Never end a chunk on a small function word, such as "a", "the", "of", "to", or Portuguese "de", "do", "pro", "um". Carry it to the next chunk.
- Hand-split a line when the rule breaks a phrase badly.
- A chunk starts on its first word and ends when the next chunk starts. The last chunk of a line ends 0.35 s after the line, or 0.03 s before the next line, whichever comes first.
- Remove commas, full stops and ellipses from the shown words.
- Show keywords in capitals in their meaning colour: red for bad, cyan for system, green for gain, gold for big numbers, pink for the parent, lilac for special items. Other words stay white.
- Skip captions for lines that a day card already shows.
