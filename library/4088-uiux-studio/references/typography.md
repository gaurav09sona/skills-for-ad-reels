# Typography

Sources: Erik Spiekermann, *Stop Stealing Sheep & Find Out How Type Works* (4th ed., 2022),
referred to here as **Spiekermann**; Tim Brown, *Combining Typefaces* (Five Simple Steps, 2013),
referred to as **Brown**. The web and app defaults in section 4 and the multilingual notes in
section 5 are general practice, labelled as such.

## Contents
1. Type is the voice (Spiekermann)
2. Spacing: how type works (Spiekermann)
3. Choosing and combining typefaces (Brown)
4. Screen defaults (general practice)
5. Multilingual and RTL type (general practice)
6. Typography checklist

---

## 1. Type is the voice

- Type is how a written message gets its tone of voice. The same word set in different faces
  says different things, and readers form an opinion before they have read the word.
  Choosing type is choosing how the brand sounds.
- Match the face to the job, the way you match clothes to an occasion. Text faces for long
  reading should be self-effacing; a short burst can have more verve; display faces can be
  eccentric because they are only seen large.
- **Casual faces** carry the spontaneity of handwriting; **formal scripts** and copperplates
  suit invitations and luxury; **heavy condensed faces** pack impact into little space
  (headlines, sport, sensational news).
- **A workhorse family** (for interfaces, catalogues, forms and instructions) needs:
  - a good regular weight, neither so light it disappears nor so heavy it fills in;
  - at least one bold with enough contrast to be noticed;
  - very legible numerals, because a misread figure (a price, a dose, a time) can be costly or
    dangerous;
  - economy: narrow enough to fit a lot of copy, without being compressed beyond recognition.
- **Families before strangers.** A full family (weights, widths, italics, small caps,
  old-style and tabular figures) solves most text problems. Bring in an outside face when the
  family cannot give the contrast you need; a page set in one face can look grey.
- **Mixing is fine** when the faces share a designer, a period, or deliberately contrast across
  periods.
- Very bold weights at small sizes fill in their counters and become illegible. Extended
  shapes have more open counters, so they are more legible on screen but take more space.
  Condensed faces darken text, so **never solve a space problem by setting long copy
  condensed**.
- Do not let a typographic device turn into a gimmick. In advertising Spiekermann's rule of
  thumb is no more than about eight elements on a page.
- Forms: use a narrower, clearly legible face with a good bold and readable numerals; keep the
  pre-printed text clearly apart from the fill-in areas; field lines and boxes should invite
  writing, not look like prison bars.
- Avoid free fonts of unknown origin in production: incomplete character sets, poor outlines,
  automatic hinting.

## 2. Spacing: how type works

Spiekermann treats spacing as one interlocking system: **change one parameter and you must
re-check the others.**

**Reading distance sets the parameters.**
- *Long-distance reading* (articles, docs, terms) is a marathon: comfortable, steady and
  undisturbed. Lines long enough to hold complete thoughts, generous line space, an
  inconspicuous text face.
- *Short-distance reading* (ads, cards, UI labels, captions) is a sprint: short, compact lines,
  tighter tracking, smaller word and line spaces, and a face with a little more character.

**The rules.**
- Letters must be far enough apart to stay distinct, and close enough to form words. Do not
  letterspace lowercase body text (Goudy's "steal sheep" warning, the book's title).
  Spaced-out capitals in small labels are fine.
- Word spaces should separate words while still letting the eye group them. A lowercase "i"
  is a good word space for headlines; long lines need wider word spaces; short lines need
  tighter ones. Normal (100%) word spacing suits lines of about ten words, just over 50
  characters.
- **Line space must be larger than word space**, or the eye drops to the next line instead of
  travelling along the current one.
- **More words per line means more line space**, and slightly more tracking. Spiekermann's
  worked examples, all at 8 pt:
  - about 25 characters per line: 8/9 (line space barely above the size);
  - about 45 characters: 8/10;
  - about 60 characters: 8/11;
  - about 90 characters: 8/12, which is already almost too wide.
- **Keep the colour even.** Justified text in narrow columns produces loose and tight lines,
  and readers may think the variation means something. On screens, prefer ragged-right (or
  ragged-left in RTL) unless you control hyphenation.
- **Reversed type** (light on dark) looks heavier and its spaces look tighter. Open the
  tracking slightly and use a lighter weight or optical size.
- Light type on a dark sign or screen should not be too bold; backlit type appears bolder still.
- Print text for extended reading sits between 9 and 14 pt for normal book faces; faces with
  unusually large or small x-heights need checking by eye. Point size is an arbitrary
  measure.
- Ascenders and descenders give words their shape; all-caps text loses that and reads slower.
  Keep caps for short labels.
- Turn on the OpenType features you need: kerning, ligatures, tabular figures in tables and
  prices, old-style figures in running text if the face has them, small caps for acronyms.

## 3. Choosing and combining typefaces (Brown)

**Get to know a face** before using it: its designer (and their reasons), its anatomy, its
family (a few styles or a superfamily with serif and sans), its classification (useful as a
lens even though classifications are subjective), and especially the **job it was made for**.
Text faces knit lines into a smooth block; display faces have detail that is lost small;
optical sizes (Caption/Text/Subhead/Display) exist for exactly this reason. If the face is
"all-purpose", look at how it has been used successfully (Fonts In Use, foundry pages).

**Think in chunks, not pages.** A composition is a set of typeset chunks, each with a job:
read comfortably, catch and direct attention, be scanned and referenced, help people navigate,
present data. Each job is a vacancy that a face fills. Compositions also **shift**: at a
different size or device a face may need to give way to another, so define the range in which
each face does its job, and evaluate the whole range together.

**The process:**
1. **Have real goals.** The project's problems and emotional goals give you the authority to
   reject combinations that would be fine elsewhere. Consider the content's hierarchy and which
   element clusters (heading + paragraph, label + value) repeat most.
2. **Choose an anchor typeface.** Usually the body text face, because it carries most of the
   content and text faces survive more conditions than display faces do. It should reflect the
   subject, suit the goals, perform in the contexts that matter and stay understated next to
   everything else. Let this choice be emotional.
3. **Absorb the text.** Read the actual copy. If it does not exist yet, ask the author or
   stakeholders how readers should feel. (This is why the interview asks about copy and tone.)
4. **Absorb the type.** Study specimens, designer and foundry descriptions and reviews; note
   your impressions.
5. **Tech check, then set it.** Confirm the language and script coverage, weights, licensing,
   file size and OpenType features you need, and check rendering on real devices. Then set real
   content the way it will really be used. Make broad decisions quickly and resist finessing.
6. **Find complements.** Time-box the exploration (about an hour). Gather a handful to a dozen
   candidates by gut feel; do not research each one yet, or you will lock in before your eyes
   agree.
7. **Judge the combination** at four distances:
   - *Texture (super-macro):* squint until words become grey masses. Elements meant to stand
     out (headings, pull quotes) must differ clearly in darkness from the body. If every chunk
     is the same grey, the page is too smooth.
   - *Rhythm (macro):* the repeating pattern of black strokes and white spaces. Faces can pair
     on compatible rhythm: a syncopated heading over a steady paragraph, like layers of music.
   - *Proportion (micro):* compare the same letters (try R and a). Shared x-height ratio,
     extender length, width, aperture and stroke contrast relate faces deeply, even when their
     details differ.
   - *Shape (super-micro):* geometric or calligraphic, angular or smooth. Compatibility is not
     similarity: a circle and a square differ but are both geometric.
8. **Lend a helping hand.** Graphic devices (rules, bullets, angles, shared spacing, background
   patterns echoing letter shapes) can introduce two faces to each other, especially when the
   brand or imagery is demanding.
9. **Evaluate from different perspectives:** juxtaposed (side-by-side tabs), backwards (flip
   horizontally to judge balance), later (with fresh eyes) and with other people.

Brown's critiques show that **an anchor need not be a text face**: on an image-led index, a
quiet geometric sans for captions and navigation can set the tone while a serif carries the
long reviews. Faces can also relate more to the content (film close-ups, crafts) than to each
other.

## 4. Screen defaults (general practice)

Starting points; tune them by eye with real copy:
- Body text: 16-18 px on the web, 15-17 pt in apps. Never below 12 px for anything users must
  read.
- Line length: 45-75 characters for long reading (about 66 is comfortable), 30-40 on phones.
  Use `max-width` in `ch` units.
- Line height: 1.4-1.6 for body, 1.1-1.25 for large headings. Longer lines need the top of the
  range (Spiekermann's rule above).
- Type scale: a ratio of about 1.2 for dense UI and about 1.25-1.333 for editorial or marketing.
  Five or six steps usually suffice.
- Use at most two families plus a monospace, and use weights for hierarchy before adding a third
  face.
- Use tabular figures (`font-variant-numeric: tabular-nums`) for prices, tables, timers and
  anything that updates.
- Variable fonts: one file covers the weight and width range. Good for performance and for
  subtle responsive weight shifts. Subset what you ship.
- Use `font-display: swap` or `optional`, and preload the one or two critical files.
- Contrast: WCAG AA is 4.5:1 for body text and 3:1 for large text (24 px, or 18.66 px bold).

## 5. Multilingual and RTL type (general practice)

- Choose a family that covers every script, or a deliberately matched pair. For Arabic + Latin,
  common matched families include IBM Plex Sans Arabic, Noto Sans Arabic / Noto Naskh Arabic,
  Readex Pro, Cairo, Tajawal, Almarai and Alexandria. Check the Arabic weights match the Latin
  ones you use.
- Arabic usually needs a slightly larger size (about 10-15%) and more line height than Latin at
  the same nominal size, because of its smaller apparent x-height and deep descenders.
- **Never letterspace Arabic.** Tracking breaks the joins between letters. Do not fake italics
  in Arabic either; use weight or color for emphasis.
- Mirror the layout for RTL: alignment, navigation order, icons that imply direction (back
  arrows, progress, carousels) and horizontal motion. Do not mirror logos, media controls,
  clocks or numbers.
- Numerals: ask whether the product uses Western digits (123) or Arabic-Indic (١٢٣). Many Gulf
  products use Western digits even in Arabic UI. Keep it consistent.
- Currency: KWD, BHD and OMR have 3 decimals; most currencies have 2; JPY and KRW have none.
  Format with `Intl.NumberFormat` (or the platform equivalent) instead of hand-building strings,
  and decide whether the symbol or code ("KWD", "د.ك") is shown.
- Text length changes with translation. Test both languages with real copy; do not size
  buttons or tabs to the English label.

## 6. Typography checklist

- [ ] Anchor face chosen for the body's job and the brand's three words
- [ ] Every chunk has a named job, and a face/weight assigned to it
- [ ] Tech check passed: scripts, weights, licensing, file size, OpenType features
- [ ] Line length and line height suit the reading distance (marathon or sprint)
- [ ] Headings are visibly darker or lighter than the body when you squint
- [ ] No letterspaced lowercase body text; no letterspaced Arabic
- [ ] Reversed and dark-mode text uses lighter weights and more open tracking
- [ ] Tabular figures for prices and data; currency formatted per locale
- [ ] Contrast meets the agreed WCAG level
- [ ] Checked with real copy in every language, at the smallest and largest breakpoints
