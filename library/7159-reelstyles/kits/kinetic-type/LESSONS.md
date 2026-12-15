# kinetic-type: lessons from real builds

One line per defect an editor (the viral-Short judge) or a machine check found in a film made with this kit, newest last.
A defect that shows up twice becomes an engine/template fix (then it moves to STYLE.md "Vertical pitfalls").
Format: `date slug score: category: what was wrong`

2026-11-13 look-upgrade 6: look: bold type on a gradient, no place (judge 'simple'). Fixed in the kit: engine/look.js + sets/recipes.js (lit sets, grades, depth, props); 16:9 starts from templates/film-look.js
2026-12-11 story-pack: story: buyer feedback 'simple scenes, limited character movement, camera, transitions, storytelling'. Fixed in the kit: type people with acting + faces (characters/people.js), 6 places (sets/places.js), shot sizes/moves/cuts + word subtitles (engine/story.js), templates/story-v.js, STORY.md
2026-12-11 story-pack art-director: look: type was not the star (stick people with a chest letter, lollipop trees, tiny tower letters). Fixed in the kit: every body IS its initial glyph (people.js _body), trees ARE a giant Y (places.js _ytree), tower windows 74-100 px letters, 3 max (recipes.js _ktSkyline)
2026-12-11 story-pack art-director: labels: subtitle gaps collapsed under the ink stroke, the end card sat on a sound word, BAKERY neon in the caption band. Fixed: gap 0.5 em (story.js drawSubs), fx hidden under the end card, neon at y 590
2026-12-11 story-pack art-director: edges: over-shoulder figure cut at the edge, close-ups cut at the bottom, shop words cut at the frame edge, flat floors. Fixed: close/ecu frame the whole figure (50/56%), ots foreground figure whole inside the frame, no words on edge-running shop strips, one floor light pool + falloff + stronger rim and shadow (places.js _floor, people.js)
