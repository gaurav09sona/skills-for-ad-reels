<!--
Stage 2. One "# scene" per scene, in order. Each scene has:
  VO:     all of its narration, exactly as spoken (numbers spelled out). Runs over
          several lines, up to the next FIELD: line.
  NOTES:  how it looks and moves: shots, what lands on which word, transitions.
          Blank lines make paragraphs and "- " lines make a list. Any other FIELD:
          (VISUAL, ON-SCREEN, ...) is shown as a note too.
Only VO is read by the script. `kit/mo sync` writes it to scenes/<scene>.txt and the
scene order into index.html; voice, check and open run it for you. Never edit
scenes/*.txt. Voice overrides (speed: 0.95, ...) go right under the "# scene" line.
A scene with no VO is silent (title and end cards are).

Put the renderer, the colour meanings and the visual language for the whole film here.

The scenes below match the template's scenes/*.js. Replace them.
-->

# title
NOTES: Title card (kit/cards.js), about 3 s, no narration. The hook claim as a headline with one highlighted phrase, and a sticker that pops in. Footer: episode tag and series on the left, credits on the right.

# main
VO: This is an untitled explainer. One sentence on what it's about. Here's the one idea: forty-two, a number worth remembering. Same picture, one step further. A callout points at the part that matters. And a comparison. Option C is three times the others.

NOTES: A centred title card: eyebrow, title, then the subline on "One" and an accent rule that wipes in on "sentence".

On "Here's" it swaps to a headline on the left, a big counter, and two rings drawing on the right. The counter runs to 42 on "forty-two", and the caption lands on "number".

Same picture, one step further: on "Same" the outer ring tightens, a callout draws to the inner ring on "callout", and the inner ring pulses on "matters".

On "And" it swaps to three horizontal bars that grow in turn. C is the accent and three times as long, and its value pulses on "three".

# end
NOTES: End card (kit/cards.js), about 4.5 s, no narration. The series sign-off, the same on every episode: "And that's how <topic> work." with the topic in the accent colour. A "Science!" sticker pops in, then the same footer as the title card. The music fades out over it.
