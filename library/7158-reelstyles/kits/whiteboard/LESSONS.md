# whiteboard: lessons from real builds

One line per defect an editor (the viral-Short judge) or a machine check found in a film made with this kit, newest last.
A defect that shows up twice becomes an engine/template fix (then it moves to STYLE.md "Vertical pitfalls").
Format: `date slug score: category: what was wrong`
- 2026-11-13 kit-vertical: framing: a slide-in toward Max's side pushed him 170 px past the right edge for 0.25 s (layout-check); the slide now always comes from the side away from him.
- 2026-11-13 look-test: look: the sample was judged 4 (empty white, thin lines, plain); the kit now has engine/look.js (grade, light + rim, depth layers, washes, air, grain) and sets/sets.js (interior/outdoor/street).
  Every shot starts from a recipe; a story object stands as a callout next to Max, linked to his hand.
- 2026-12-11 story-pack: story: a buyer's agent got simple, stiff films (1-2 characters, 1-2 sets, no camera or cuts).
  The kit now ships a story pack: 4 acting characters (characters/actors.js), 7 places (sets/places.js), shot sizes + moves + cuts + word subtitles (engine/story.js), templates/story-v.js driven by one shot list, STORY.md.
- 2026-12-11 story-pack: framing: owner 12-11 "characters too zoomed on 9:16": story shot sizes default to 27-41% of the height; film-v.js Max s 1 → 0.82; layout-check fails over 60% on > 20% of the film.
- 2026-12-11 story-pack art director: look: the story demo read as a generic flat watercolour cartoon (board only in one shot), a whip shot ghosted, the SHOP sign sat at the top-left edge in the caption band, the night porch was skyscrapers, the end card was a grey wash, unspoken subtitle words were faint grey, seated/fall shots zoomed to 55-65%. engine/story.js now draws the board in every frame (gloss, tray, magnets, live-written subtitle words, eraser-wiped marks), no sub-frame blending, a pinned credit note instead of endCard, sizes from the standing height (25-40%), a smaller OTS; places.js: porch in front of the house, SHOP on the counter.
